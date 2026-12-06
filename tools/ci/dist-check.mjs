#!/usr/bin/env node
// Fails when a build output folder contains source maps or env/key files.
// Usage: node dist-check.mjs <dist-dir>
import { readdir } from "node:fs/promises";
import { join, relative } from "node:path";

const root = process.argv[2];
if (!root) {
  console.error("usage: dist-check.mjs <dist-dir>");
  process.exit(2);
}

const banned = [
  { test: (n) => n.endsWith(".map"), why: "source map" },
  { test: (n) => /^\.env(\..*)?$/.test(n), why: "env file" },
  { test: (n) => /\.(pem|key|p12|pfx)$/.test(n), why: "key file" },
];

async function walk(dir) {
  const out = [];
  for (const e of await readdir(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) out.push(...(await walk(p)));
    else out.push(p);
  }
  return out;
}

const hits = [];
for (const file of await walk(root)) {
  const name = file.split("/").pop();
  for (const rule of banned) {
    if (rule.test(name)) hits.push(`${relative(root, file)} (${rule.why})`);
  }
}

if (hits.length) {
  for (const h of hits) console.log(`::error::build output contains ${h}`);
  process.exit(1);
}
console.log(`dist-check: ${root} clean`);
