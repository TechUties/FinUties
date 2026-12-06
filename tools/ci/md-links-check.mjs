#!/usr/bin/env node
// Checks that relative links in tracked Markdown files point to files that exist.
// External links are not checked here (they are flaky).
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, normalize } from "node:path";

const files = execFileSync("git", ["ls-files", "*.md"], { encoding: "utf8" })
  .split("\n")
  .filter(Boolean);

const link = /\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g;
let bad = 0;

for (const file of files) {
  const lines = readFileSync(file, "utf8").split("\n");
  let inFence = false;
  lines.forEach((line, i) => {
    if (/^\s*(```|~~~)/.test(line)) inFence = !inFence;
    if (inFence) return;
    for (const m of line.matchAll(link)) {
      const target = m[1];
      if (/^(https?:|mailto:|#|data:)/i.test(target)) continue;
      const path = decodeURI(target.split("#")[0].split("?")[0]);
      if (!path) continue;
      const resolved = path.startsWith("/") ? normalize(path.slice(1)) : normalize(join(dirname(file), path));
      if (!existsSync(resolved)) {
        bad++;
        console.log(`::warning file=${file},line=${i + 1}::broken relative link: ${target}`);
      }
    }
  });
}

console.log(`md-links-check: ${files.length} files, ${bad} broken relative links`);
process.exit(bad ? 1 : 0);
