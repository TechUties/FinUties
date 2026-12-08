#!/usr/bin/env node
// Wording gate for the public examples: notebooks (every cell) and Markdown files must not use
// trading-call words or two internal abbreviations. Whole words, case-insensitive; the two
// abbreviations match in exact case only (so a date format such as YYYY-MM-DD is fine). The
// abbreviations are assembled from parts so this file never spells them out.
// Run from the repository root: node tools/ci/wording-check.mjs
import { readdir, readFile } from "node:fs/promises";
import { extname, join, relative } from "node:path";

const ROOT = process.cwd();
const ABBR = [["M", "M"].join(""), ["P", "0"].join("")];
const WORDS = [
  [/\bsignals?\b/gi, "signal"],
  [/\bbuy(s|ing)?\b/gi, "buy"],
  [/\bsell(s|ing)?\b/gi, "sell"],
  [/\bentry\b/gi, "entry"],
  [new RegExp(`(?<![-A-Za-z])${ABBR[0]}(?![-A-Za-z])`, "g"), "internal abbreviation"],
  [new RegExp(`\\b${ABBR[1]}\\b`, "g"), "internal abbreviation"],
];
const SKIP = new Set(["node_modules", ".venv", "__pycache__", ".ipynb_checkpoints", "dist", "_fixtures"]);

async function walk(dir) {
  const out = [];
  for (const e of await readdir(dir, { withFileTypes: true })) {
    if (SKIP.has(e.name)) continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) out.push(...(await walk(p)));
    else if ([".ipynb", ".md"].includes(extname(e.name))) out.push(p);
  }
  return out;
}

const files = [
  ...(await walk(join(ROOT, "examples"))),
  ...(await walk(join(ROOT, "quickstart"))),
  join(ROOT, "README.md"),
  join(ROOT, "CONTRIBUTING.md"),
];
const problems = [];
for (const file of files) {
  let text = await readFile(file, "utf8");
  if (file.endsWith(".ipynb")) {
    text = JSON.parse(text).cells.map((c) => (Array.isArray(c.source) ? c.source.join("") : c.source)).join("\n");
  }
  text.split("\n").forEach((line, i) => {
    for (const [re, word] of WORDS) {
      for (const m of line.matchAll(re)) problems.push(`${relative(ROOT, file)}:${i + 1}: "${m[0]}" (${word})`);
    }
  });
}
if (problems.length) {
  console.error(`Wording check failed (${problems.length}):\n- ${problems.join("\n- ")}`);
  process.exit(1);
}
console.log(`Wording check passed for ${files.length} files.`);
