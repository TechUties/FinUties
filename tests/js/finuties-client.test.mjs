// Offline tests for the JavaScript example client (node --test). No network, no key.
import assert from "node:assert/strict";
import test from "node:test";
import { DEFAULT_BASE, FinUtiesClient, FinUtiesError, fixtureName, provenance } from "../../examples/_shared/js/finuties-client.mjs";

function fake(responses) {
  const calls = [];
  const fetchImpl = async (url, init) => {
    calls.push({ url, headers: init.headers });
    const [status, body, headers = {}] = responses.shift();
    return new Response(JSON.stringify(body), { status, headers });
  };
  const sleeps = [];
  return { calls, sleeps, fetchImpl, sleep: async (ms) => sleeps.push(ms) };
}

const make = (responses, opts = {}) => {
  const f = fake(responses);
  return [new FinUtiesClient({ apiKey: "k", baseUrl: "https://api.example.test", mode: "live", fetchImpl: f.fetchImpl, sleep: f.sleep, ...opts }), f];
};

test("defaults and refusal of plain http", () => {
  assert.equal(new FinUtiesClient({ apiKey: "k", baseUrl: undefined }).baseUrl, DEFAULT_BASE);
  assert.throws(() => new FinUtiesClient({ apiKey: "k", baseUrl: "http://api.example.test" }));
});

test("missing key fails before a request", async () => {
  const [c, f] = make([], { apiKey: "" });
  await assert.rejects(c.get("/api/v1/auth/me"), /FINUTIES_API_KEY is not set/);
  assert.equal(f.calls.length, 0);
});

test("bearer header, query and rows", async () => {
  const [c, f] = make([[200, { items: [{ date: "d", payload: { close: 1 } }] }]]);
  const rows = FinUtiesClient.rows(await c.get("/api/v1/x/y", { limit: 5, skip: undefined }));
  assert.equal(f.calls[0].url, "https://api.example.test/api/v1/x/y?limit=5");
  assert.equal(f.calls[0].headers.Authorization, "Bearer k");
  assert.deepEqual(rows, [{ close: 1, date: "d" }]);
});

test("429 honours Retry-After, 404 is not retried", async () => {
  const [c, f] = make([[429, {}, { "retry-after": "2" }], [200, { items: [] }], [404, { detail: "x" }]]);
  await c.get("/a");
  assert.deepEqual(f.sleeps, [2000]);
  await assert.rejects(c.get("/b"), (err) => err instanceof FinUtiesError && err.status === 404);
  assert.equal(f.calls.length, 3);
});

test("paging stops on a short page", async () => {
  const page = (n) => [200, { items: Array.from({ length: n }, (_, i) => ({ i })) }];
  const [c] = make([page(2), page(1)]);
  const sizes = [];
  for await (const rows of c.iterPages("/a", {}, { pageSize: 2, maxPages: 5 })) sizes.push(rows.length);
  assert.deepEqual(sizes, [2, 1]);
});

test("long Retry-After is not waited out", async () => {
  const [c, f] = make([[429, { detail: { code: "RATE_LIMITED" } }, { "retry-after": "1800" }]]);
  await assert.rejects(c.get("/api/v2/brief", {}, { auth: false }), (err) => err.status === 429 && /RATE_LIMITED.*1800 s/.test(err.message));
  assert.deepEqual(f.sleeps, []);
});

test("fixture mode answers from examples/_fixtures without a key", async () => {
  assert.equal(fixtureName("/api/v1/cftc/legacy_futures-facts"), "api_v1_cftc_legacy_futures_facts.json");
  assert.equal(fixtureName("/"), "root.json");
  const c = new FinUtiesClient({ apiKey: "", baseUrl: "https://data.finuties.com", mode: "fixtures" });
  assert.equal(c.hasKey, true);
  const params = { commodity: "WHEAT", limit: 5 };
  const payload = await c.get("/api/v1/cftc/legacy_futures-facts", params);
  assert.equal(FinUtiesClient.rows(payload).length, 5);
  const line = provenance("GET", "/api/v1/cftc/legacy_futures-facts", payload, params, { mode: "fixtures" });
  assert.match(line, /rows=5 of \d+ \(partial/);
  assert.match(line, /source=synthetic fixture/);
  await assert.rejects(c.get("/api/v1/cftc/no-such-resource"), (err) => err.status === 404);
});

test("live mode without a key refuses, bad mode throws", async () => {
  const c = new FinUtiesClient({ apiKey: "", baseUrl: "https://data.finuties.com", mode: "live", fetchImpl: () => assert.fail("no request") });
  assert.equal(c.hasKey, false);
  await assert.rejects(c.get("/api/v1/auth/me"), /FINUTIES_API_KEY is not set/);
  assert.throws(() => new FinUtiesClient({ apiKey: "", mode: "replay" }));
});

test("provenance labels", () => {
  assert.match(provenance("GET", "/p", { items: [] }, {}, { mode: "live" }), /rows=empty source=FinUties API$/);
  assert.match(provenance("GET", "/p", { status: "online" }, {}, { mode: "live" }), /rows=object/);
  assert.match(provenance("GET", "/p", { items: [{}], total: 4, source: "BLS" }, { limit: 1 }, { mode: "live" }), /^GET \/p\?limit=1 pulled_at=\S+ rows=1 of 4 \(partial: page with offset for more\) source=BLS$/);
});
