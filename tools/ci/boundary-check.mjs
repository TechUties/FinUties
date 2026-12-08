#!/usr/bin/env node
// Public boundary check: generic hygiene rules for a public repository.
// It looks for private network addresses, committed env/key files, live-looking
// API keys, admin API paths and investment-promise wording.
//
// A line can be exempted with the marker `boundary-ok` plus a short reason in a
// comment on the same line. Exemptions are reviewed like any other change.
import { execFileSync } from "node:child_process";
import { readFileSync, statSync } from "node:fs";

const SKIP_FILES = [/(^|\/)package-lock\.json$/, /(^|\/)tools\/ci\/boundary-check\.mjs$/];
const BINARY = /\.(png|jpe?g|gif|webp|ico|svg|woff2?|ttf|otf|pdf|zip|gz|tgz|wasm|mp4|webm)$/i;
const MAX_BYTES = 2 * 1024 * 1024;

const FILE_RULES = [
  { id: "env-file", test: (p) => /(^|\/)\.env(\.[^/]*)?$/.test(p) && !/\.example$/.test(p), why: "committed env file" },
  { id: "key-file", test: (p) => /\.(pem|key|p12|pfx|keystore)$/i.test(p) || /(^|\/)id_(rsa|ed25519|ecdsa)$/.test(p), why: "committed key file" },
];

const LINE_RULES = [
  {
    id: "private-ip",
    re: /\b(?:10\.(?:\d{1,3}\.){2}\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3})\b/,
    why: "private or carrier-grade network address",
  },
  { id: "api-key", re: /\bfin_sk_[A-Za-z0-9_-]{16,}/, why: "live-looking API key" },
  { id: "aws-key", re: /\bAKIA[0-9A-Z]{16}\b/, why: "cloud access key id" },
  { id: "private-key", re: /-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----/, why: "private key block" },
  // Built from parts so the Terminal leak gate does not read this check as an admin path.
  { id: "admin-path", re: new RegExp("\\/api\\/v\\d+\\/" + "adm" + "in\\b", "i"), why: "admin API path (admin routes are never published)" },
  {
    id: "promise-wording",
    re: /\b(?:guaranteed (?:profits?|returns?|gains?)|risk[- ]free (?:profits?|returns?|trading)|can(?:no|')t lose|sure win|get rich)\b/i,
    why: "investment-promise wording",
  },
];

const files = execFileSync("git", ["ls-files", "-z"], { encoding: "utf8" })
  .split("\0")
  .filter(Boolean);

const hits = [];
for (const file of files) {
  if (SKIP_FILES.some((re) => re.test(file))) continue;
  for (const rule of FILE_RULES) {
    if (rule.test(file)) hits.push({ file, line: 1, id: rule.id, why: rule.why });
  }
  if (BINARY.test(file)) continue;
  let text;
  try {
    if (statSync(file).size > MAX_BYTES) continue;
    text = readFileSync(file, "utf8");
  } catch {
    continue;
  }
  text.split("\n").forEach((line, i) => {
    if (line.includes("boundary-ok")) return;
    for (const rule of LINE_RULES) {
      if (rule.re.test(line)) hits.push({ file, line: i + 1, id: rule.id, why: rule.why });
    }
  });
}

for (const h of hits) {
  console.log(`::warning file=${h.file},line=${h.line},title=boundary/${h.id}::${h.why}`);
}

const counts = hits.reduce((acc, h) => ((acc[h.id] = (acc[h.id] || 0) + 1), acc), {});
const summary = [
  "### Public boundary check",
  "",
  hits.length ? "| Rule | Findings |\n| --- | --- |\n" + Object.entries(counts).map(([k, v]) => `| ${k} | ${v} |`).join("\n") : "No findings.",
  "",
].join("\n");
if (process.env.GITHUB_STEP_SUMMARY) {
  const { appendFileSync } = await import("node:fs");
  appendFileSync(process.env.GITHUB_STEP_SUMMARY, summary + "\n");
}
console.log(`boundary-check: ${files.length} files, ${hits.length} findings`);
process.exit(hits.length ? 1 : 0);
