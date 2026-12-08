// Tests for tools/ci/metadata-check.mjs. Fake values only; sensitive-looking strings are built
// from parts so the repository's own scanners do not read this file as a finding.
import { test } from "node:test";
import assert from "node:assert/strict";
import { textFindings, commitFindings, loadAllowlist, emailAllowed } from "../metadata-check.mjs";

const allow = loadAllowlist();
const at = "@";
const noreply = "12345+someone" + at + "users.noreply.github.com";
const personal = "some.person" + at + "gmail.com";
const agent = "Cl" + "aude";
const ids = (f) => f.map((x) => x.id).sort();

test("noreply, web-flow and bot addresses are allowed", () => {
  assert.ok(emailAllowed(noreply, allow));
  assert.ok(emailAllowed("noreply" + at + "github.com", allow));
  assert.ok(emailAllowed("49699333+dependabot[bot]" + at + "users.noreply.github.com", allow));
  assert.ok(!emailAllowed(personal, allow));
});

test("public contact addresses may appear in PR and commit texts", () => {
  const text = "Contact: hello" + at + "finuties.com\nSecurity problems: security" + at + "finuties.com\n";
  assert.deepEqual(textFindings(text, "pr-body", allow), []);
  assert.deepEqual(ids(textFindings(text + personal + "\n", "pr-body", allow)), ["email"]);
});

test("a personal author e-mail fails", () => {
  const c = { sha: "a".repeat(40), an: "Someone", ae: personal, cn: "GitHub", ce: "noreply" + at + "github.com", msg: "Docs\n" };
  assert.deepEqual(ids(commitFindings(c, allow)), ["author-email"]);
});

test("a clean commit passes", () => {
  const c = { sha: "b".repeat(40), an: "TechUties", ae: noreply, cn: "TechUties", ce: noreply, msg: "Examples: new notebook\n" };
  assert.deepEqual(commitFindings(c, allow), []);
});

test("agent session trailer and link fail", () => {
  const msg = "Fix\n\n" + agent + "-Session: https://" + "cl" + "aude.ai/code/session_x\n";
  assert.deepEqual(ids(textFindings(msg, "m", allow)), ["agent-session-link", "agent-session-trailer"]);
});

test("attribution block and agent footer in a PR body fail", () => {
  const body = "<!-- cl" + "aude-projects-attribution: {} -->\n_Requested by **Someone**_\n\nGenerated with [" + agent + " Code](x)\n";
  assert.deepEqual(ids(textFindings(body, "PR body", allow)), ["agent-footer", "attribution-block"]);
});

test("co-author trailer needs an allowlisted address", () => {
  assert.deepEqual(ids(textFindings("x\n\nCo-authored-by: A <" + personal + ">\n", "m", allow)), ["co-author"]);
  assert.deepEqual(textFindings("x\n\nCo-authored-by: A <" + noreply + ">\n", "m", allow), []);
});

test("private address in a PR body fails", () => {
  const ip = ["192", "168", "1", "7"].join(".");
  assert.deepEqual(ids(textFindings("runs on " + ip, "PR body", allow)), ["private-ip"]);
});

test("e-mails in bot release notes are not checked, agent links still are", () => {
  const body = "changelog by " + personal + "\nhttps://" + "cl" + "aude.ai/x";
  assert.deepEqual(ids(textFindings(body, "PR body", allow, { emails: false })), ["agent-session-link"]);
});
