// Tests for tools/ci/boundary-check.mjs. Fake values only, built from parts.
import { test } from "node:test";
import assert from "node:assert/strict";
import { check, parseExceptions } from "../boundary-check.mjs";

const ip = ["10", "0", "0", "5"].join(".");
const marker = "boundary" + "-ok";

test("clean tree passes", () => {
  const r = check([{ path: "README.md", text: "Public data only.\n" }]);
  assert.equal(r.hits.length, 0);
});

test("inline marker no longer exempts a line", () => {
  const r = check([{ path: "a.md", text: `host ${ip} // ${marker}: test\n` }]);
  assert.deepEqual(r.hits.map((h) => h.id), ["private-ip"]);
});

test("exact exception line clears one finding and is not stale", () => {
  const ex = `a.md | private-ip | example ${ip} | documentation example of a private address\n`;
  const r = check([{ path: "a.md", text: `example ${ip} in docs\n` }], ex);
  assert.equal(r.hits.length, 0);
  assert.equal(r.cleared.length, 1);
  assert.equal(r.stale.length, 0);
});

test("exception for another file does not clear, and is stale", () => {
  const ex = `b.md | private-ip | example ${ip} | documentation example of a private address\n`;
  const r = check([{ path: "a.md", text: `example ${ip} in docs\n` }], ex);
  assert.equal(r.hits.length, 1);
  assert.equal(r.stale.length, 1);
});

test("env and key files can never be cleared", () => {
  const { errors } = parseExceptions("x/.env | env-file | something long | a reason here\n");
  assert.equal(errors.length, 1);
  const r = check([{ path: "x/.env", text: "A=1\n" }]);
  assert.deepEqual(r.hits.map((h) => h.id), ["env-file"]);
});

test("globs and short pieces are refused", () => {
  assert.equal(parseExceptions("*.md | private-ip | example text | a reason here\n").errors.length, 1);
  assert.equal(parseExceptions("a.md | private-ip | short | a reason here\n").errors.length, 1);
});

test("real exceptions file parses", async () => {
  const { readFileSync } = await import("node:fs");
  const { errors } = parseExceptions(readFileSync(new URL("../boundary-exceptions.txt", import.meta.url), "utf8"));
  assert.deepEqual(errors, []);
});
