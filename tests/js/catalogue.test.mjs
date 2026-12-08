// Tests for tools/catalogue.mjs (node --test): the catalogue in examples/README.md is up to date,
// every example has a valid front matter, and the checks catch the mistakes they are meant to catch.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { check, codeRoutes, collect, keylessRoutes, parseFrontMatter, render, splice } from "../../tools/catalogue.mjs";

const ROOT = fileURLToPath(new URL("../..", import.meta.url));
const KEYLESS = new Set(["/health", "/api/v2/brief"]);

test("catalogue in examples/README.md is up to date (run `node tools/catalogue.mjs` when this fails)", () => {
  const { entries, problems } = collect(ROOT);
  assert.deepEqual(problems, []);
  const readme = readFileSync(join(ROOT, "examples", "README.md"), "utf8");
  assert.equal(splice(readme, render(ROOT, entries)), readme);
});

test("every example is in the catalogue", () => {
  const { entries } = collect(ROOT);
  assert.ok(entries.length >= 20, `only ${entries.length} examples found`);
  const files = entries.map((e) => e.file);
  assert.ok(files.includes("00-basics/00_start_without_a_key.ipynb"));
  assert.ok(!files.some((f) => f.startsWith("_shared/") || f.includes("/paper_trading/")), "helpers are not examples");
});

test("keyless routes come from the 'No key needed' section of routes.txt", () => {
  const k = keylessRoutes("# No key needed\n/\n/health\n\n# A free account key\n/api/v1/auth/me\n");
  assert.deepEqual([...k].sort(), ["/", "/health"]);
});

test("front matter: script comment block, JavaScript comment block, notebook metadata", () => {
  const py = parseFrontMatter('# finuties-example:\n#   question: Up?\n#   routes: /health\n"""Doc."""\nget("/health")\n', ".py");
  assert.equal(py.fields.question, "Up?");
  assert.ok(!py.body.includes("finuties-example"));
  const sh = parseFrontMatter("#!/usr/bin/env bash\n# finuties-example:\n#   key: none\n# not a field line\n", ".sh");
  assert.equal(sh.fields.key, "none");
  assert.ok(sh.body.includes("# not a field line"));
  const js = parseFrontMatter("// finuties-example:\n//   level: beginner\n", ".mjs");
  assert.equal(js.fields.level, "beginner");
  const nb = parseFrontMatter(JSON.stringify({ metadata: { finuties_example: { key: "free" } }, cells: [{ source: ["x"] }] }), ".ipynb");
  assert.equal(nb.fields.key, "free");
  assert.equal(parseFrontMatter('print("no front matter")\n', ".py"), null);
});

test("routes after $BASE or ${BASE} (curl, template strings) are found", () => {
  assert.deepEqual([...codeRoutes('curl "$BASE/api/v1/auth/me"; fetch(`${BASE}/api/v2/brief`)')].sort(), ["/api/v1/auth/me", "/api/v2/brief"]);
  assert.deepEqual([...codeRoutes('get("/api/v1/cftc/no-such-resource")')], []);
});

const entry = (fields, body) => ({ file: "x.py", fields: { question: "Q?", level: "beginner", runtime: "under 1 s", ...fields }, body });

test("a front matter that matches the file passes", () => {
  assert.deepEqual(check(entry({ routes: "/health, /api/v1/auth/me", key: "free" }, 'get("/health"); get("/api/v1/auth/me")'), KEYLESS), []);
  assert.deepEqual(check(entry({ routes: "none", key: "none" }, "print(1)"), KEYLESS), []);
});

test("checks catch wrong routes, wrong key class, bad fields", () => {
  const p1 = check(entry({ routes: "/health", key: "none" }, 'get("/health"); get("/api/v1/auth/me")'), KEYLESS);
  assert.ok(p1.some((m) => m.includes("uses /api/v1/auth/me")));
  const p2 = check(entry({ routes: "/health, /api/v2/brief", key: "none" }, 'get("/health")'), KEYLESS);
  assert.ok(p2.some((m) => m.includes("does not use it")));
  const p3 = check(entry({ routes: "/api/v1/auth/me", key: "none" }, 'get("/api/v1/auth/me")'), KEYLESS);
  assert.ok(p3.some((m) => m.includes("needs a free key")));
  const p4 = check(entry({ routes: "/health", key: "free" }, 'get("/health")'), KEYLESS);
  assert.ok(p4.some((m) => m.includes('use "none"')));
  const p5 = check(entry({ routes: "none", key: "maybe", level: "expert", question: "No question mark", extra: "x" }, ""), KEYLESS);
  for (const word of ["key must be", "level must be", "question mark", 'unknown front matter field "extra"']) {
    assert.ok(p5.some((m) => m.includes(word)), word);
  }
});

test("splice refuses a README without the markers", () => {
  assert.throws(() => splice("# Examples\n", "x"), /catalogue markers/);
});
