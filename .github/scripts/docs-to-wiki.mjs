#!/usr/bin/env node
// Convert docs/ into GitHub Wiki pages.
//
//   node .github/scripts/docs-to-wiki.mjs <docs-dir> <out-dir> <file-url-base>
//
// The wiki is a flat set of pages named after their file, so each doc becomes
// `<Its-H1-title>.md` (docs/README.md becomes Home.md) and its H1 is dropped
// (the wiki shows the page name as the title). Links between docs are
// rewritten to page names; links to anything else in the repository (images
// included) become absolute URLs under <file-url-base>, e.g.
// https://github.com/OWNER/REPO/raw/SHA, so they render without copying files.
// A _Sidebar.md and _Footer.md are generated too. No dependencies.

import { mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, posix, relative, resolve, sep } from "node:path";

const [docsArg, outArg, fileUrlBase] = process.argv.slice(2);
if (!docsArg || !outArg || !fileUrlBase) {
  console.error("usage: docs-to-wiki.mjs <docs-dir> <out-dir> <file-url-base>");
  process.exit(2);
}
const docsDir = resolve(docsArg);
const repoRoot = dirname(docsDir);
const outDir = resolve(outArg);

const toPosix = (p) => p.split(sep).join("/");

function walk(dir) {
  return readdirSync(dir).flatMap((name) => {
    const full = join(dir, name);
    return statSync(full).isDirectory() ? walk(full) : [full];
  });
}

const docs = walk(docsDir)
  .filter((f) => f.endsWith(".md"))
  .sort();

/** Page name from the first H1, with characters the wiki can't use removed. */
function pageName(file, text) {
  if (toPosix(relative(docsDir, file)) === "README.md") return "Home";
  const h1 = text.match(/^# (.+)$/m)?.[1] ?? file;
  return h1
    .replace(/[`*_]/g, "")
    .replace(/[\\/:?#"<>|,]/g, " ")
    .trim()
    .replace(/\s+/g, "-");
}

const pages = new Map(); // absolute path -> { name, text }
for (const file of docs) {
  const text = readFileSync(file, "utf8");
  pages.set(file, { name: pageName(file, text), text });
}
const names = [...pages.values()].map((p) => p.name);
const dupes = names.filter((n, i) => names.indexOf(n) !== i);
if (dupes.length) {
  console.error(`duplicate page names: ${[...new Set(dupes)].join(", ")}`);
  process.exit(1);
}

/** Rewrite one link target found in `file`. */
function rewrite(file, target) {
  if (/^[a-z][a-z0-9+.-]*:/i.test(target) || target.startsWith("#")) return target;
  const [path, fragment] = target.split("#", 2);
  const abs = resolve(dirname(file), path);
  const page = pages.get(abs);
  if (page) return page.name + (fragment ? `#${fragment}` : "");
  const repoPath = toPosix(relative(repoRoot, abs));
  if (repoPath.startsWith("..")) throw new Error(`${file}: link leaves the repository: ${target}`);
  return `${fileUrlBase}/${posix.normalize(repoPath)}` + (fragment ? `#${fragment}` : "");
}

/** Apply `fn` to prose only, leaving fenced code blocks untouched. */
function outsideCode(text, fn) {
  return text
    .split(/(^```[\s\S]*?^```[^\n]*$)/m)
    .map((part, i) => (i % 2 ? part : fn(part)))
    .join("");
}

mkdirSync(outDir, { recursive: true });
for (const [file, { name, text }] of pages) {
  const body = outsideCode(text.replace(/^# .+\n+/, ""), (prose) =>
    prose
      .replace(/(\]\()([^)\s]+)(\))/g, (_, a, t, b) => a + rewrite(file, t) + b)
      .replace(/(\bsrc=")([^"]+)(")/g, (_, a, t, b) => a + rewrite(file, t) + b),
  );
  writeFileSync(join(outDir, `${name}.md`), body);
}

// Sidebar: the four landing pages, with the tutorials listed (they're few and
// meant to be taken in order).
const byRel = (rel) => pages.get(resolve(docsDir, rel));
const link = (rel, label) => `[${label ?? byRel(rel).name.replace(/-/g, " ")}](${byRel(rel).name})`;
const tutorials = docs
  .filter((f) => toPosix(relative(docsDir, f)).startsWith("tutorials/") && !f.endsWith("README.md"))
  .map((f) => `  - [${pages.get(f).text.match(/^# (.+)$/m)[1]}](${pages.get(f).name})`);
writeFileSync(
  join(outDir, "_Sidebar.md"),
  [
    `**${link("README.md", "Home")}**`,
    "",
    `- **${link("tutorials/README.md", "Tutorials")}**`,
    ...tutorials,
    `- **${link("how-to/README.md", "How-to guides")}**`,
    `- **${link("reference/README.md", "Reference")}**`,
    `- **${link("explanation/README.md", "Explanation")}**`,
    "",
  ].join("\n"),
);
writeFileSync(
  join(outDir, "_Footer.md"),
  "This wiki is generated from [`docs/`](" +
    fileUrlBase.replace(/\/raw\/[^/]+$/, "/tree/main") +
    "/docs) in the repository. Edit the files there; changes made here are overwritten.\n",
);

console.log(`wrote ${pages.size} pages to ${outDir}`);
