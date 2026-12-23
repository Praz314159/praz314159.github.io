// Give every TikZ SVG figure the same type scale on the page: tag each <img>
// of an SVG figure with its natural width in pt (--w), which essay.css divides
// by the widest figure's. Also rewrite local figure/media/script prefixes when
// publishing into the Jekyll site.
// Usage: ... | node size-figures.mjs <figures-dir> [--prefix <url-prefix>]
import { existsSync, readFileSync } from "node:fs";
import { join, basename } from "node:path";

const args = process.argv.slice(2);
const dir = args[0];
let prefix = null;
for (let i = 1; i < args.length; i++) {
  if (args[i] === "--prefix" && args[i + 1]) {
    prefix = args[++i];
    if (!prefix.endsWith("/")) prefix += "/";
  }
}

const chunks = [];
for await (const chunk of process.stdin) chunks.push(chunk);
let html = Buffer.concat(chunks).toString("utf8");

html = html.replace(/<img src="(figures|media)\/([^"]+)"/g, (tag, folder, file) => {
  const newSrc = prefix ? `${prefix}${file}` : `${folder}/${file}`;
  if (folder === "figures" && file.endsWith(".svg")) {
    const svgPath = join(dir, basename(file));
    if (existsSync(svgPath)) {
      const svg = readFileSync(svgPath, "utf8").slice(0, 500);
      const w = svg.match(/<svg[^>]*\swidth="([\d.]+)pt"/);
      if (w) {
        return `<img src="${newSrc}" style="--w: ${(+w[1]).toFixed(1)}"`;
      }
      console.error(`size-figures: no width in ${file}`);
    } else {
      console.error(`size-figures: missing ${svgPath}`);
    }
  }
  return `<img src="${newSrc}"`;
});

if (prefix) {
  html = html.replace(/<script src="([^"/:]+\.js)"/g, (_, script) => {
    return `<script src="${prefix}${script}"`;
  });
}

process.stdout.write(html);
