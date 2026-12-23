"""Preview server with live reload for any essay in _writing/essays/<slug>/.

Usage:
    python3 tools/serve.py <slug> [port]
    (or `make -C _writing serve ESSAY=<slug>`)

Rebuilds the essay into _writing/.preview/<slug>/ whenever essay.md, macros.md,
preview-template.html, or a figure SVG changes, and reloads open browser tabs
while keeping scroll position. Serves shared /assets/writing/* directly from
the site's assets/writing/ directory so CSS edits reload live too.
"""
import glob, http.server, os, subprocess, sys, threading, time

if len(sys.argv) < 2:
    sys.exit("Usage: python3 serve.py <essay-slug> [port]")

SLUG = sys.argv[1]
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8000

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
WRITING_DIR = os.path.dirname(TOOLS_DIR)
SITE_DIR = os.path.dirname(WRITING_DIR)
ESSAY_DIR = os.path.join(WRITING_DIR, "essays", SLUG)
PREVIEW_DIR = os.path.join(WRITING_DIR, ".preview", SLUG)
ASSETS_DIR = os.path.join(SITE_DIR, "assets", "writing")

if not os.path.isdir(ESSAY_DIR):
    sys.exit(f"Essay directory not found: {ESSAY_DIR}")

SOURCES = [
    os.path.join(ESSAY_DIR, "essay.md"),
    os.path.join(WRITING_DIR, "macros.md"),
    os.path.join(TOOLS_DIR, "preview-template.html"),
]
CSS_FILES = [
    os.path.join(ASSETS_DIR, "essay.css"),
    os.path.join(ASSETS_DIR, "math.css"),
]

version = 0
changed = threading.Condition()

RELOAD = b"""<script>
(() => {
  const key = "scroll:" + location.pathname;
  const y = sessionStorage.getItem(key);
  if (y !== null) { addEventListener("load", () => scrollTo(0, +y)); sessionStorage.removeItem(key); }
  new EventSource("/__reload").onmessage = () => { sessionStorage.setItem(key, scrollY); location.reload(); };
})();
</script>"""


def mtimes(paths):
    return {p: os.path.getmtime(p) for p in paths if os.path.exists(p)}


def source_files():
    return (
        SOURCES
        + glob.glob(os.path.join(ESSAY_DIR, "figures", "*.svg"))
        + glob.glob(os.path.join(ESSAY_DIR, "scripts", "*.js"))
    )


def output_files():
    return (
        [os.path.join(PREVIEW_DIR, "index.html")]
        + CSS_FILES
        + glob.glob(os.path.join(PREVIEW_DIR, "figures", "*"))
        + glob.glob(os.path.join(PREVIEW_DIR, "*.js"))
    )


def rebuild():
    r = subprocess.run(
        ["make", "-s", "preview", f"ESSAY={SLUG}"],
        cwd=WRITING_DIR,
        capture_output=True,
        text=True,
    )
    msg = (r.stderr or r.stdout).strip()
    print(msg or f"rebuilt preview for {SLUG}", flush=True)


def watch():
    global version
    src, out = mtimes(source_files()), mtimes(output_files())
    while True:
        time.sleep(0.25)
        now = mtimes(source_files())
        if now != src:
            src = now
            rebuild()
        now = mtimes(output_files())
        if now != out:
            out = now
            with changed:
                version += 1
                changed.notify_all()


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        clean = path.split("?", 1)[0].split("#", 1)[0]
        if clean.startswith("/assets/writing/"):
            rel = clean[len("/assets/writing/"):]
            return os.path.join(ASSETS_DIR, rel)
        rel = clean.lstrip("/")
        return os.path.join(PREVIEW_DIR, rel)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path == "/__reload":
            return self.events()
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            path = os.path.join(path, "index.html")
        if path.endswith(".html") and os.path.exists(path):
            with open(path, "rb") as f:
                body = f.read().replace(b"</body>", RELOAD + b"</body>")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def events(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        seen = version
        try:
            while True:
                with changed:
                    changed.wait(timeout=15)
                    v = version
                self.wfile.write(b"data: reload\n\n" if v != seen else b": ping\n\n")
                self.wfile.flush()
                seen = v
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    rebuild()
    threading.Thread(target=watch, daemon=True).start()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    server.daemon_threads = True
    print(f"Previewing '{SLUG}' at http://localhost:{PORT} (Ctrl-C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
