// Convert Pandoc footnotes (<section class="footnotes">) into inline Tufte-style
// sidenotes (<span class="sidenote-wrap">...) and normalize unnumbered margin
// annotations (<div class="marginnote"> / <span class="marginnote">) with the
// house open-diamond mark.
// Usage: ... | node tools/sidenotes.mjs

const chunks = [];
for await (const chunk of process.stdin) chunks.push(chunk);
let html = Buffer.concat(chunks).toString("utf8");

// 1. Extract Pandoc end-of-document footnotes and inline them at their callouts.
const fnSectionRe = /<section\b[^>]*\bclass="[^"]*\bfootnotes\b[^"]*"[^>]*>([\s\S]*?)<\/section>/;
const fnMatch = html.match(fnSectionRe);

if (fnMatch) {
  const notes = new Map();
  const liRe = /<li\b[^>]*\bid="fn([^"]+)"[^>]*>([\s\S]*?)<\/li>/g;
  let m;
  while ((m = liRe.exec(fnMatch[1])) !== null) {
    const id = m[1];
    let body = m[2].trim();
    // Strip Pandoc's back-reference link (↩︎)
    body = body.replace(/\s*<a\b[^>]*\bclass="[^"]*\bfootnote-back\b[^"]*"[^>]*>[\s\S]*?<\/a>/g, "");
    // Unwrap <p> tags into inline-safe HTML so <span class="sidenote"> stays valid inside <p>
    const paras = [];
    const pRe = /<p\b[^>]*>([\s\S]*?)<\/p>/g;
    let pm;
    let lastEnd = 0;
    while ((pm = pRe.exec(body)) !== null) {
      const inner = pm[1].trim();
      if (inner) paras.push(inner);
      lastEnd = pRe.lastIndex;
    }
    if (paras.length > 0 && lastEnd >= body.length - 4) {
      body = paras.join('<span class="sn-para"></span>');
    } else {
      body = body.replace(/^<p\b[^>]*>/, "").replace(/<\/p>$/, "").trim();
    }
    notes.set(id, body);
  }

  let replacedAny = false;
  const refRe = /<a\b[^>]*\bhref="#fn([^"]+)"[^>]*\bclass="[^"]*\bfootnote-ref\b[^"]*"[^>]*>[\s\S]*?<\/a>|<a\b[^>]*\bclass="[^"]*\bfootnote-ref\b[^"]*"[^>]*\bhref="#fn([^"]+)"[^>]*>[\s\S]*?<\/a>/g;
  html = html.replace(refRe, (full, id1, id2) => {
    const id = id1 || id2;
    if (!notes.has(id)) return full;
    replacedAny = true;
    const body = notes.get(id);
    const numMatch = full.match(/<sup>([^<]+)<\/sup>/);
    const num = numMatch ? numMatch[1] : id;
    return (
      `<span class="sidenote-wrap">` +
      `<button type="button" class="sidenote-ref" id="snref-${id}" aria-expanded="false" aria-controls="sn-${id}" aria-label="Note ${num}"><sup>${num}</sup></button>` +
      `<span class="sidenote" id="sn-${id}" role="note"><span class="sidenote-num" aria-hidden="true">${num}.</span>${body}</span>` +
      `</span>`
    );
  });

  if (replacedAny) {
    html = html.replace(fnSectionRe, "");
  }
}

function replaceBalancedTag(src, tag, classToken, transform) {
  const openRe = new RegExp(`<${tag}\\b([^>]*)\\bclass="([^"]*\\b${classToken}\\b[^"]*)"([^>]*)>`, "g");
  let out = "";
  let pos = 0;
  let m;
  while ((m = openRe.exec(src)) !== null) {
    const start = m.index;
    const innerStart = openRe.lastIndex;
    // Walk forward tracking nested <tag> / </tag>
    const tokenRe = new RegExp(`<(\\/?)${tag}\\b[^>]*>`, "g");
    tokenRe.lastIndex = innerStart;
    let depth = 1;
    let tm;
    let innerEnd = -1;
    let tagEnd = -1;
    while ((tm = tokenRe.exec(src)) !== null) {
      if (tm[1] === "/") depth -= 1;
      else depth += 1;
      if (depth === 0) {
        innerEnd = tm.index;
        tagEnd = tokenRe.lastIndex;
        break;
      }
    }
    if (innerEnd === -1) break;
    out += src.slice(pos, start);
    out += transform(m[1], m[2], m[3], src.slice(innerStart, innerEnd));
    pos = tagEnd;
    openRe.lastIndex = tagEnd;
  }
  return out + src.slice(pos);
}

// 2. Transform block margin notes: ::: {.marginnote} ... ::: -> <aside class="marginnote">
let mnCount = 0;
html = replaceBalancedTag(html, "div", "marginnote", (pre, cls, post, inner) => {
  mnCount += 1;
  let content = inner.trim();
  const mark = `<span class="mn-mark" aria-hidden="true">◇</span>`;
  if (/^<p\b[^>]*>/.test(content)) {
    content = content.replace(/^<p\b([^>]*)>/, `<p$1>${mark}`);
  } else {
    content = `<p>${mark}${content}</p>`;
  }
  return `<aside${pre}class="${cls}"${post} id="mn-${mnCount}" role="note">${content}</aside>`;
});

// 3. Transform inline margin notes: [text]{.marginnote} -> clickable ◇ toggle + sidenote
html = replaceBalancedTag(html, "span", "marginnote", (_pre, _cls, _post, inner) => {
  mnCount += 1;
  const body = inner.trim();
  return (
    `<span class="sidenote-wrap">` +
    `<button type="button" class="sidenote-ref mn-ref" id="mnref-${mnCount}" aria-expanded="false" aria-controls="mn-${mnCount}" aria-label="Margin note"><sup>◇</sup></button>` +
    `<span class="sidenote marginnote-inline" id="mn-${mnCount}" role="note"><span class="mn-mark" aria-hidden="true">◇</span>${body}</span>` +
    `</span>`
  );
});

process.stdout.write(html);
