// Offline tests for quickstart/ (node --test). A local server answers from the synthetic fixtures in
// examples/_fixtures, so the four quickstarts run with no key and no network. Each one must:
// make the keyless call first, print the hint without a key, and make the free-key call with one.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { join } from "node:path";
import test, { after, before } from "node:test";
import { fileURLToPath } from "node:url";
import { keylessRoutes } from "../../tools/catalogue.mjs";

const ROOT = fileURLToPath(new URL("../..", import.meta.url));
const FIXTURES = join(ROOT, "examples", "_fixtures");
const KEYLESS = keylessRoutes(readFileSync(join(ROOT, "examples", "routes.txt"), "utf8"));
const TEST_KEY = "test-key-not-real";
const PYTHON = process.env.PYTHON ?? (process.platform === "win32" ? "python" : "python3");
const MCP_TOOLS = { jsonrpc: "2.0", id: 1, result: { tools: [{ name: "synthetic_tool_one" }, { name: "synthetic_tool_two" }] } };

let server;
let base;
const seen = [];

function fixtureAnswer(url) {
  const name = url.pathname === "/" ? "root.json" : `${url.pathname.slice(1).replace(/[/-]/g, "_")}.json`;
  const fixture = JSON.parse(readFileSync(join(FIXTURES, name), "utf8"));
  assert.equal(fixture.synthetic, true, `${name} must be synthetic`);
  const query = Object.fromEntries(url.searchParams);
  const fits = (r) => Object.entries(r.match ?? {}).every(([k, v]) => String(query[k]) === String(v));
  const answer = fixture.responses.find((r) => r.match && fits(r)) ?? fixture.responses.find((r) => !r.match);
  const body = structuredClone(answer.body);
  if (Array.isArray(body?.items) && query.limit) body.items = body.items.slice(0, Number(query.limit));
  return [answer.status ?? 200, body];
}

before(async () => {
  server = createServer((req, res) => {
    const url = new URL(req.url, "http://127.0.0.1");
    const auth = req.headers.authorization ?? "";
    seen.push({ method: req.method, path: url.pathname, auth: auth === `Bearer ${TEST_KEY}` });
    const send = (status, body) => {
      res.writeHead(status, { "content-type": "application/json" });
      res.end(JSON.stringify(body));
    };
    if (!KEYLESS.has(url.pathname) && auth !== `Bearer ${TEST_KEY}`) return send(401, { detail: "key missing" });
    if (url.pathname === "/mcp/jsonrpc" && req.method === "POST") return send(200, MCP_TOOLS);
    try {
      return send(...fixtureAnswer(url));
    } catch {
      return send(404, { detail: "no fixture" });
    }
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  base = `http://127.0.0.1:${server.address().port}`;
});

after(() => server.close());

function run(cmd, args, key) {
  const env = { ...process.env, FINUTIES_API_BASE: base, FINUTIES_API_KEY: key };
  return new Promise((resolve) => {
    const child = spawn(cmd, args, { cwd: ROOT, env });
    let out = "";
    child.stdout.on("data", (d) => (out += d));
    child.stderr.on("data", (d) => (out += d));
    child.on("error", (err) => resolve({ code: -1, out: String(err) }));
    child.on("close", (code) => resolve({ code, out }));
  });
}

const QUICKSTARTS = [
  ["curl", "bash", ["quickstart/quickstart.sh"], /"headline"/, /WHEAT/],
  ["python", PYTHON, ["quickstart/quickstart.py"], /^Brief \(/m, /open interest \d+/],
  ["typescript", process.execPath, ["quickstart/quickstart.ts"], /^Brief \(/m, /open interest \d+/],
  ["mcp", PYTHON, ["quickstart/mcp.py"], /^Server: /m, /- synthetic_tool_one/],
];

for (const [name, cmd, args, first, second] of QUICKSTARTS) {
  test(`quickstart ${name}: without a key it makes the keyless call and prints the hint`, async (t) => {
    if (name === "typescript" && !process.features?.typescript) return t.skip("this Node cannot run .ts files");
    seen.length = 0;
    const r = await run(cmd, args, "");
    assert.equal(r.code, 0, r.out);
    assert.match(r.out, first);
    assert.match(r.out, /Set FINUTIES_API_KEY/);
    assert.ok(seen.length >= 1 && seen.every((s) => KEYLESS.has(s.path) && !s.auth), JSON.stringify(seen));
  });

  test(`quickstart ${name}: with a free key it makes the keyless call first, then the keyed call`, async (t) => {
    if (name === "typescript" && !process.features?.typescript) return t.skip("this Node cannot run .ts files");
    seen.length = 0;
    const r = await run(cmd, args, TEST_KEY);
    assert.equal(r.code, 0, r.out);
    assert.match(r.out, first);
    assert.match(r.out, second);
    assert.equal(seen.length, 2, JSON.stringify(seen));
    assert.ok(KEYLESS.has(seen[0].path) && !seen[0].auth, "first call: keyless, no key sent");
    assert.ok(!KEYLESS.has(seen[1].path) && seen[1].auth, "second call: a route that needs the free key");
  });
}
