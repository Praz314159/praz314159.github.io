"""Lightweight local static builder for praz314159.github.io (no Jekyll required).

Renders index.md, writing/index.html, _posts/*.html, and assets/
into ../_site/ using the repository's actual _config.yml and _layouts/*.html so
you can inspect the full site locally before committing or pushing.

Usage:
    python3 tools/preview_site.py          # build ../_site/
    python3 tools/preview_site.py --serve [port]
"""
import datetime, glob, http.server, os, re, shutil, subprocess, sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
WRITING_DIR = os.path.dirname(TOOLS_DIR)
SITE_DIR = os.path.dirname(WRITING_DIR)
OUT_DIR = os.path.join(SITE_DIR, "_site")


def parse_simple_yaml(text):
    data = {}
    for line in text.splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#") or raw.startswith("-"):
            continue
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", raw)
        if not m:
            continue
        k, v = m.group(1), m.group(2).strip()
        if len(v) >= 2 and v[0] in ('"', "'"):
            q = v[0]
            end = v.find(q, 1)
            if end != -1:
                v = v[1:end].replace(f"\\{q}", q)
        else:
            v = re.sub(r"\s+#.*$", "", v).strip()
        data[k] = v
    return data


def split_front_matter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        return {}, text
    return parse_simple_yaml(m.group(1)), m.group(2)


def md_to_html(md_text):
    r = subprocess.run(
        ["pandoc", "--from", "markdown", "--to", "html5", "--wrap=preserve"],
        input=md_text,
        capture_output=True,
        text=True,
        check=True,
    )
    return r.stdout


def render_default(site, page, content):
    title_prefix = f"{page['title']} | " if page.get("title") else ""
    is_home = bool(page.get("home"))
    url = page.get("url", "/")
    brand = "" if is_home else f"<b>{site['first_name']}</b> {site['last_name']}"
    year = datetime.date.today().year
    about_cls = ' class="active"' if is_home else ""
    writing_cls = ' class="active"' if "/writing/" in url else ""
    is_writing_idx = bool(page.get("writing_index"))
    extra_css = '\n  <link rel="stylesheet" href="/assets/writing/index.css?v=2">' if is_writing_idx else ""
    body_cls = ' class="writing-index"' if is_writing_idx else ""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title_prefix}{site['title']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap">
  <link rel="stylesheet" href="/assets/css/style.css?v=5">{extra_css}
</head>
<body{body_cls}>
  <header class="navbar">
    <div class="container nav-inner">
      <a class="brand" href="/">{brand}</a>
      <nav>
        <a href="/#about"{about_cls}>about</a>
        <a href="/writing/"{writing_cls}>writing</a>
        <a href="/#projects">projects</a>
        <a href="/#papers">papers</a>
        <a href="/#talks">talks</a>
        <a href="/#background">background</a>
      </nav>
    </div>
  </header>
  <main class="container">
    {content}
  </main>
  <footer>
    <div class="container">© Copyright {year} {site['title']}.</div>
  </footer>
</body>
</html>
"""


def render_post(site, page, content):
    canonical = f'  <link rel="canonical" href="{page["original_url"]}">\n' if page.get("original_url") else ""
    if page.get("byline"):
        byline_html = f'    <p class="byline">{page["byline"]}</p>\n'
    elif page.get("date_obj"):
        d = page["date_obj"].strftime("%B %-d, %Y")
        byline_html = f'    <p class="byline">{site["title"]} · {d}</p>\n'
    else:
        byline_html = ""
    prov_html = ""
    if page.get("publication"):
        d_str = f' on {page["date_obj"].strftime("%B %-d, %Y")}' if page.get("date_obj") else ""
        orig_link = f' <a href="{page["original_url"]}" rel="noopener">Read the original ↗</a>' if page.get("original_url") else ""
        prov_html = f'  <aside class="authors-note">\n    <p><strong>Originally Published</strong> in <em>{page["publication"]}</em>{d_str}.{orig_link}</p>\n  </aside>\n\n'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{page['title']} | {site['title']}</title>
{canonical}  <link rel="stylesheet" href="/assets/writing/math.css">
  <link rel="stylesheet" href="/assets/writing/essay.css?v=3">
</head>
<body>
  <nav class="essay-nav" aria-label="Site navigation">
    <a href="/writing/">← Writing</a>
    <a href="/" class="essay-nav-home">{site['title']}</a>
  </nav>
<article>

  <header>
    <h1>{page['title']}</h1>
{byline_html}    <span class="ornament" aria-hidden="true"></span>
  </header>

{prov_html}{content}

  <footer class="essay-footer">
    <a href="/writing/">← All writing</a>
    <a href="/">{site['title']}</a>
  </footer>
</article>
<script defer src="/assets/writing/sidenotes.js?v=1"></script>
</body>
</html>
"""


def build():
    site = parse_simple_yaml(open(os.path.join(SITE_DIR, "_config.yml")).read())
    if os.path.exists(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(OUT_DIR, exist_ok=True)

    # Copy assets/
    shutil.copytree(os.path.join(SITE_DIR, "assets"), os.path.join(OUT_DIR, "assets"))

    # Collect & render _posts/*
    posts = []
    for path in sorted(glob.glob(os.path.join(SITE_DIR, "_posts", "*"))):
        fname = os.path.basename(path)
        m = re.match(r"^(\d{4})-(\d{2})-(\d{2})-(.+)\.(html|md)$", fname)
        if not m:
            continue
        year, month, day, slug, ext = m.groups()
        fm, body = split_front_matter(open(path).read())
        body = re.sub(r"\{%\s*raw\s*%\}\s*", "", body)
        body = re.sub(r"\s*\{%\s*endraw\s*%\}", "", body)
        if ext == "md":
            body = md_to_html(body)
        date_obj = datetime.date(int(year), int(month), int(day))
        slug = fm.get("slug") or slug
        url = f"/writing/{year}/{month}/{slug}/"
        post = dict(fm, slug=slug, url=url, date_obj=date_obj)
        posts.append(post)

        out_post_dir = os.path.join(OUT_DIR, "writing", year, month, slug)
        os.makedirs(out_post_dir, exist_ok=True)
        with open(os.path.join(out_post_dir, "index.html"), "w") as f:
            f.write(render_post(site, post, body))

    posts.sort(key=lambda p: p["date_obj"], reverse=True)

    # Render index.md (home)
    fm, body = split_front_matter(open(os.path.join(SITE_DIR, "index.md")).read())
    body_html_full = md_to_html(body)
    m_h3 = re.search(r"<h3\b", body_html_full)
    if m_h3:
        intro_html = body_html_full[:m_h3.start()]
        rest_html = body_html_full[m_h3.start():]
    else:
        intro_html = body_html_full
        rest_html = ""

    link_items = []
    if fm.get("email"):
        link_items.append(f'<li><a href="mailto:{fm["email"]}">Email</a></li>')
    if fm.get("scholar"):
        link_items.append(f'<li><a href="{fm["scholar"]}">Google Scholar</a></li>')
    if fm.get("github"):
        link_items.append(f'<li><a href="{fm["github"]}">GitHub</a></li>')
    if fm.get("x"):
        link_items.append(f'<li><a href="{fm["x"]}">X</a></li>')
    links_html = f'<ul class="hero-links">{"".join(link_items)}</ul>' if link_items else ""

    if fm.get("photo_animated") == "pabu":
        portrait_html = """<div class="hero-portrait">
    <div class="pabu-stage" role="button" tabindex="0" aria-label="Illustrated portrait of Pabu the fire ferret — click to say hi" title="Say hi to Pabu">
      <img class="pabu-layer pabu-tail" src="/assets/img/pabu/pabu-tail.webp" alt="" width="660" height="720" fetchpriority="high" decoding="async">
      <img class="pabu-layer pabu-back-collar" src="/assets/img/pabu/pabu-back-collar.webp" alt="" width="660" height="720" fetchpriority="high" decoding="async">
      <div class="pabu-head-group">
        <img class="pabu-layer pabu-ear-l" src="/assets/img/pabu/pabu-ear-l.webp" alt="" width="660" height="720" fetchpriority="high" decoding="async">
        <img class="pabu-layer pabu-ear-r" src="/assets/img/pabu/pabu-ear-r.webp" alt="" width="660" height="720" fetchpriority="high" decoding="async">
        <img class="pabu-layer pabu-head-neck" src="/assets/img/pabu/pabu-head-neck.webp" alt="" width="660" height="720" fetchpriority="high" decoding="async">
        <img class="pabu-layer pabu-blink-half" src="/assets/img/pabu/pabu-blink-half.webp" alt="" width="660" height="720" style="opacity:0" fetchpriority="low" decoding="async">
        <img class="pabu-layer pabu-blink-closed" src="/assets/img/pabu/pabu-blink-closed.webp" alt="" width="660" height="720" style="opacity:0" fetchpriority="low" decoding="async">
      </div>
      <img class="pabu-front-body" src="/assets/img/pabu/pabu-front-body.webp" alt="Editorial ink illustration of Pabu the fire ferret" width="660" height="720" fetchpriority="high" decoding="async">
    </div>
    <script defer src="/assets/js/pabu.js"></script>
  </div>"""
    elif fm.get("photo"):
        portrait_html = f'<div class="hero-portrait"><img class="hero-photo" src="{fm["photo"]}" alt="Photo of {site["title"]}"></div>'
    else:
        portrait_html = ""

    role_html = f'<p class="desc">{fm["role"]}</p>' if fm.get("role") else ""
    home_inner = f"""<section id="about" class="hero">
  <div class="hero-text">
    <h1 class="title"><b>{site['first_name']}</b> {site['last_name']}</h1>
    {role_html}
    <div class="hero-bio">
      {intro_html}
    </div>
    {links_html}
  </div>
  {portrait_html}
</section>
<div class="content">
{rest_html}
</div>"""
    with open(os.path.join(OUT_DIR, "index.html"), "w") as f:
        f.write(render_default(site, {"home": True, "url": "/"}, home_inner))

    # Render writing/index.html (editorial magazine layout: Essays feature rows + 2-col Portrait Gallery)
    essays = [p for p in posts if p.get("section") != "published"]
    published = [p for p in posts if p.get("section") == "published"]

    essay_items = []
    for p in essays:
        d = p["date_obj"].strftime("%B %Y")
        pub = f'{p["publication"]} · ' if p.get("publication") else ""
        thumb = f'<span class="essay-thumb"><img src="{p["thumbnail"]}" alt="" loading="lazy" decoding="async"></span>' if p.get("thumbnail") else ""
        desc = f'<span class="essay-deck">{p["description"]}</span>' if p.get("description") else ""
        essay_items.append(
            f'      <li><a class="essay-row-link" href="{p["url"]}">{thumb}'
            f'<span class="essay-body"><span class="essay-eyebrow">{pub}{d}</span>'
            f'<span class="essay-title">{p["title"]}</span>{desc}</span></a></li>'
        )

    gallery_items = []
    for p in published:
        d = p["date_obj"].strftime("%B %Y")
        pub = f'{p["publication"]} · ' if p.get("publication") else ""
        thumb = f'<span class="gallery-art"><img src="{p["thumbnail"]}" alt="" loading="lazy" decoding="async"></span>' if p.get("thumbnail") else ""
        desc = f'<span class="gallery-deck">{p["description"]}</span>' if p.get("description") else ""
        gallery_items.append(
            f'      <li><a class="gallery-link" href="{p["url"]}">{thumb}'
            f'<span class="gallery-rule" aria-hidden="true"></span>'
            f'<span class="gallery-eyebrow">{pub}{d}</span>'
            f'<span class="gallery-title">{p["title"]}</span>{desc}</a></li>'
        )

    sections = []
    if essay_items:
        sections.append(
            '  <section aria-labelledby="heading-essays">\n'
            '    <h2 id="heading-essays" class="writing-section-head">Essays</h2>\n'
            '    <ul class="essay-rows">\n' + "\n".join(essay_items) + "\n    </ul>\n  </section>"
        )
    if essay_items and gallery_items:
        sections.append('  <div class="writing-divider" aria-hidden="true"><span></span></div>')
    if gallery_items:
        sections.append(
            '  <section aria-labelledby="heading-interviews">\n'
            '    <h2 id="heading-interviews" class="writing-section-head">Interviews &amp; Criticism</h2>\n'
            '    <ul class="gallery-grid">\n' + "\n".join(gallery_items) + "\n    </ul>\n  </section>"
        )
    body_writing = "\n\n".join(sections) if sections else '  <p class="muted">No posts yet.</p>'
    writing_inner = f"""<div class="writing-shell">
  <header class="writing-header">
    <h1>Writing</h1>
    <span class="writing-ornament" aria-hidden="true"></span>
  </header>

{body_writing}
</div>"""
    os.makedirs(os.path.join(OUT_DIR, "writing"), exist_ok=True)
    with open(os.path.join(OUT_DIR, "writing", "index.html"), "w") as f:
        f.write(render_default(site, {"title": "writing", "url": "/writing/", "writing_index": True}, writing_inner))

    print(f"Built local site preview in {OUT_DIR} ({len(posts)} post(s))", flush=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=OUT_DIR, **k)

    def do_GET(self):
        # Prevent stale 304 responses when _site/ is rebuilt locally
        if "If-Modified-Since" in self.headers:
            del self.headers["If-Modified-Since"]
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        idx = sys.argv.index("--serve")
        port = int(sys.argv[idx + 1]) if len(sys.argv) > idx + 1 else 4000
        server = http.server.ThreadingHTTPServer(("127.0.0.1", port), QuietHandler)
        print(f"Serving local site preview at http://127.0.0.1:{port} (Ctrl-C to stop)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
