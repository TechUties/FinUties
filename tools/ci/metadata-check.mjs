#!/usr/bin/env node
// Metadata check (required): who wrote the new commits, and what their messages and the pull
// request say. It reads only git and the event payload GitHub gives every workflow, so it needs no
// secrets and works on pull requests from forks.
//
//   - every author and committer e-mail of the new commits must match tools/ci/metadata-allowlist.txt
//     (GitHub noreply addresses and GitHub's own web-flow committer);
//   - commit messages, the pull request title and the pull request body must not contain agent
//     session links or trailers, attribution blocks, private network addresses or e-mail addresses
//     that are not on the allowlist; Co-authored-by trailers need an allowlisted address.
// Only commits this push or pull request adds are checked; older history is not re-read.
//
// Env: GITHUB_EVENT_NAME, GITHUB_EVENT_PATH (set by GitHub Actions). Local use:
//   node tools/ci/metadata-check.mjs --range A..B [--pr-file event.json]
import { execFileSync } from "node:child_process";
import { readFileSync, existsSync, appendFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const ZERO = "0000000000000000000000000000000000000000";

export function loadAllowlist(file = join(HERE, "metadata-allowlist.txt")) {
  return readFileSync(file, "utf8")
    .split("\n")
    .map((l) => l.trim())
    .filter((l) => l && !l.startsWith("#"))
    .map((l) => new RegExp(l, "i"));
}

const EMAIL = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g;
// Built from parts so this file does not trip its own rules when the boundary check reads it.
const TEXT_RULES = [
  { id: "agent-session-link", re: new RegExp("cl" + "aude\\.ai\\b", "i") },
  { id: "agent-session-trailer", re: new RegExp("^\\s*Cl" + "aude-Session\\s*:", "im") },
  { id: "attribution-block", re: new RegExp("cl" + "aude-projects-attribution|Requested by \\*\\*", "i") },
  { id: "agent-footer", re: new RegExp("Generated (with|by) \\[?Cl" + "aude|cl" + "aude\\.com/cl" + "aude-code", "i") },
  { id: "agent-link", re: /cursor\.com\/(agents|background-agent)/i },
  {
    id: "private-ip",
    re: /\b(?:10\.(?:\d{1,3}\.){2}\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3})\b/,
  },
];
const PUBLIC_TEXT_EMAILS = /^(security|conduct|info|support|hello|noreply)@(finuties|techuties)\.com$|^[^@]+@example\.(com|org|test)$/i;

export function mask(s) {
  return s.length <= 4 ? s : s.slice(0, 2) + "*".repeat(s.length - 4) + s.slice(-2);
}

export function emailAllowed(email, allow) {
  return allow.some((re) => re.test(email));
}

// Findings for one text. opts.emails: check e-mail addresses in the text (off for bot release notes).
export function textFindings(text, where, allow, opts = { emails: true }) {
  const out = [];
  for (const rule of TEXT_RULES) {
    const m = text.match(rule.re);
    if (m) out.push({ where, id: rule.id, excerpt: mask(m[0]) });
  }
  for (const line of text.split("\n")) {
    const t = line.match(/^\s*Co-authored-by\s*:\s*(.*)$/i);
    if (t) {
      const e = (t[1].match(EMAIL) || [""])[0];
      if (!e || !emailAllowed(e, allow)) out.push({ where, id: "co-author", excerpt: mask(t[1].trim()) });
      continue;
    }
    if (!opts.emails) continue;
    for (const e of line.match(EMAIL) || []) {
      if (!emailAllowed(e, allow) && !PUBLIC_TEXT_EMAILS.test(e)) out.push({ where, id: "email", excerpt: mask(e) });
    }
  }
  return out;
}

export function commitFindings(c, allow) {
  const where = `commit ${c.sha.slice(0, 9)}`;
  const out = [];
  if (!emailAllowed(c.ae, allow)) out.push({ where, id: "author-email", excerpt: mask(c.ae) });
  if (!emailAllowed(c.ce, allow)) out.push({ where, id: "committer-email", excerpt: mask(c.ce) });
  const bot = /\[bot\]$/.test(c.an);
  return out.concat(textFindings(c.msg, `${where} message`, allow, { emails: !bot }));
}

export function commitsIn(range) {
  const args = ["log", "--format=%H%x00%an%x00%ae%x00%cn%x00%ce%x00%B%x1e", ...range.split(" ")];
  const raw = execFileSync("git", args, { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
  return raw
    .split("\x1e")
    .map((r) => r.replace(/^\n+/, ""))
    .filter(Boolean)
    .map((r) => {
      const [sha, an, ae, cn, ce, msg] = r.split("\x00");
      return { sha, an, ae, cn, ce, msg: msg || "" };
    });
}

export function rangeFor(eventName, event) {
  if (eventName === "pull_request" || eventName === "pull_request_target") {
    return `${event.pull_request.base.sha}..${event.pull_request.head.sha}`;
  }
  if (eventName === "push") {
    const before = event.before;
    if (!before || before === ZERO) return `-1 ${event.after}`;
    try {
      execFileSync("git", ["cat-file", "-e", `${before}^{commit}`], { stdio: "ignore" });
      return `${before}..${event.after}`;
    } catch {
      return `-1 ${event.after}`;
    }
  }
  return "-1 HEAD";
}

function main() {
  const argv = process.argv.slice(2);
  const allow = loadAllowlist();
  let range;
  let event = {};
  const eventName = process.env.GITHUB_EVENT_NAME || "";
  if (argv[0] === "--range") {
    range = argv[1];
    if (argv[2] === "--pr-file") event = JSON.parse(readFileSync(argv[3], "utf8"));
  } else {
    if (process.env.GITHUB_EVENT_PATH && existsSync(process.env.GITHUB_EVENT_PATH)) {
      event = JSON.parse(readFileSync(process.env.GITHUB_EVENT_PATH, "utf8"));
    }
    range = rangeFor(eventName, event);
  }
  const commits = commitsIn(range);
  let findings = commits.flatMap((c) => commitFindings(c, allow));
  const pr = event.pull_request;
  if (pr) {
    const bot = /\[bot\]$/.test(pr.user?.login || "");
    findings = findings.concat(textFindings(pr.title || "", "PR title", allow));
    findings = findings.concat(textFindings(pr.body || "", "PR body", allow, { emails: !bot }));
  }
  for (const f of findings) console.log(`::error title=metadata/${f.id}::${f.where}: ${f.excerpt}`);
  const summary = [
    "### Metadata check",
    "",
    `Range: \`${range}\`, ${commits.length} commit(s)${pr ? ", PR title and body" : ""}.`,
    "",
    findings.length
      ? "| Where | Rule | Excerpt |\n| --- | --- | --- |\n" + findings.map((f) => `| ${f.where} | ${f.id} | ${f.excerpt} |`).join("\n")
      : "No findings.",
    "",
  ].join("\n");
  if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, summary + "\n");
  console.log(`metadata-check: ${commits.length} commit(s), ${findings.length} finding(s)`);
  process.exit(findings.length ? 1 : 0);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) main();
