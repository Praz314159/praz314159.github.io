// Replace the LaTeX that pandoc leaves in its HTML (`--mathjax` spans) with
// MathML rendered by Temml, so the page needs no JavaScript to show math.
// Usage: pandoc ... --mathjax | node render-math.mjs > index.html
import temml from "temml";

const unescape = s => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">")
  .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, "&");
const macros = {};   // \def / \gdef persist across the document

const chunks = [];
for await (const chunk of process.stdin) chunks.push(chunk);
let html = Buffer.concat(chunks).toString("utf8");

let errors = 0;
html = html.replace(
  /<span class="math (inline|display)">\\[(\[]([\s\S]*?)\\[)\]]<\/span>/g,
  (_, kind, tex) => {
    const src = unescape(tex);
    try {
      return temml.renderToString(src, {
        displayMode: kind === "display", macros, throwOnError: true, trust: false,
      });
    } catch (e) {
      errors++;
      console.error(`math error: ${e.message}\n  in: ${src}`);
      return `<code class="math-error" title="${e.message.replace(/"/g, "&quot;")}">${tex}</code>`;
    }
  });

process.stdout.write(html);
if (errors) console.error(`${errors} math error(s); shown in red on the page`);
