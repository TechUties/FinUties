#!/usr/bin/env node
// Public boundary check (required): generic hygiene rules for a public repository.
// It looks for private network addresses, committed env/key files, live-looking API keys,
// admin API paths and investment-promise wording in every tracked file.
//
// There is no inline exemption marker. A finding is cleared only by an exact line in
// tools/ci/boundary-exceptions.txt (file path, rule id, a piece of the flagged line, reason),
// which is reviewed like any other change. Lines that clear nothing fail the check.
import { execFileSync } from "node:child_process";
import { readFileSync, statSync, existsSync, appendFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SKIP_FILES = [/(^|\/)package-lock\.json$/, /(^|\/)tools\/ci\/boundary-check\.mjs$/];
const BINARY = /\.(png|jpe?g|gif|webp|ico|svg|woff2?|ttf|otf|pdf|zip|gz|tgz|wasm|mp4|webm)$/i;
const MAX_BYTES = 2 * 1024 * 1024;
const NEVER_CLEARED = new Set(["env-file", "key-file"]);

const FILE_RULES = [
  { id: "env-file", test: (p) => /(^|\/)\.env(\.[^/]*)?$/.test(p) && !/\.example$/.test(p), why: "committed env file" },
  { id: "key-file", test: (p) => /\.(pem|key|p12|pfx|keystore)$/i.test(p) || /(^|\/)id_(rsa|ed25519|ecdsa)$/.test(p), why: "committed key file" },
];

export const LINE_RULES = [
  {
    id: "private-ip",
    re: /\b(?:10\.(?:\d{1,3}\.){2}\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3})\b/,
    why: "private or carrier-grade network address",
  },
  { id: "api-key", re: /\bfin_sk_[A-Za-z0-9_-]{16,}/, why: "live-looking API key" },
  { id: "aws-key", re: /\bAKIA[0-9A-Z]{16}\b/, why: "cloud access key id" },
  { id: "private-key", re: /-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----/, why: "private key block" },
  // Built from parts so the export's leak gate does not read this check as an admin path.
  { id: "admin-path", re: new RegExp("\\/api\\/v\\d+\\/" + "adm" + "in\\b", "i"), why: "admin API path (admin routes are never published)" },
  {
    id: "promise-wording",
    re: /\b(?:guaranteed (?:profits?|returns?|gains?)|risk[- ]free (?:profits?|returns?|trading)|can(?:no|')t lose|sure win|get rich)\b/i,
    why: "investment-promise wording",
  },
];

export function parseExceptions(text) {
  const entries = [];
  const errors = [];
  text.split("\n").forEach((raw, i) => {
    const line = raw.trim();
    if (!line || line.startsWith("#")) return;
    const parts = line.split(" | ");
    if (parts.length !== 4) return errors.push(`line ${i + 1}: expected 4 fields separated by " | "`);
    const [path, rule, piece, reason] = parts.map((p) => p.trim());
    if (/[*?[\]]/.test(path)) errors.push(`line ${i + 1}: no globs in the file path`);
    else if (NEVER_CLEARED.has(rule)) errors.push(`line ${i + 1}: ${rule} findings are never cleared`);
    else if (!LINE_RULES.some((r) => r.id === rule)) errors.push(`line ${i + 1}: unknown rule ${rule}`);
    else if (piece.length < 8) errors.push(`line ${i + 1}: the text piece must be at least 8 characters`);
    else if (reason.length < 10) errors.push(`line ${i + 1}: the reason must be at least 10 characters`);
    else entries.push({ lineNo: i + 1, path, rule, piece, reason, used: false });
  });
  return { entries, errors };
}

// files: [{ path, text|null }]; returns { hits, cleared, stale, errors }
export function check(files, exceptionsText = "") {
  const { entries, errors } = parseExceptions(exceptionsText);
  const hits = [];
  const cleared = [];
  for (const { path, text } of files) {
    if (SKIP_FILES.some((re) => re.test(path))) continue;
    for (const rule of FILE_RULES) if (rule.test(path)) hits.push({ file: path, line: 1, id: rule.id, why: rule.why });
    if (text == null) continue;
    text.split("\n").forEach((line, i) => {
      for (const rule of LINE_RULES) {
        if (!rule.re.test(line)) continue;
        const ex = entries.find((e) => e.path === path && e.rule === rule.id && line.includes(e.piece));
        if (ex) {
          ex.used = true;
          cleared.push({ file: path, line: i + 1, id: rule.id, exception: ex.lineNo });
        } else hits.push({ file: path, line: i + 1, id: rule.id, why: rule.why });
      }
    });
  }
  const stale = entries.filter((e) => !e.used);
  return { hits, cleared, stale, errors };
}

function trackedFiles() {
  return execFileSync("git", ["ls-files", "-z"], { encoding: "utf8" }).split("\0").filter(Boolean);
}

function main() {
  const exFile = process.env.BOUNDARY_EXCEPTIONS || join(HERE, "boundary-exceptions.txt");
  const exText = existsSync(exFile) ? readFileSync(exFile, "utf8") : "";
  const files = trackedFiles().map((path) => {
    if (BINARY.test(path)) return { path, text: null };
    try {
      if (statSync(path).size > MAX_BYTES) return { path, text: null };
      return { path, text: readFileSync(path, "utf8") };
    } catch {
      return { path, text: null };
    }
  });
  const { hits, cleared, stale, errors } = check(files, exText);
  for (const h of hits) console.log(`::error file=${h.file},line=${h.line},title=boundary/${h.id}::${h.why}`);
  for (const e of errors) console.log(`::error title=boundary/exceptions::${e}`);
  for (const s of stale) console.log(`::error title=boundary/stale-exception::line ${s.lineNo} (${s.path} | ${s.rule}) clears nothing; delete it`);
  const counts = hits.reduce((acc, h) => ((acc[h.id] = (acc[h.id] || 0) + 1), acc), {});
  const problems = hits.length + errors.length + stale.length;
  const summary = [
    "### Public boundary check",
    "",
    hits.length ? "| Rule | Findings |\n| --- | --- |\n" + Object.entries(counts).map(([k, v]) => `| ${k} | ${v} |`).join("\n") : "No findings.",
    "",
    `Cleared by reviewed exceptions: ${cleared.length}. Stale exception lines: ${stale.length}. Malformed lines: ${errors.length}.`,
    "",
  ].join("\n");
  if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, summary + "\n");
  console.log(`boundary-check: ${files.length} files, ${hits.length} findings, ${cleared.length} cleared, ${stale.length} stale, ${errors.length} malformed`);
  process.exit(problems ? 1 : 0);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) main();
