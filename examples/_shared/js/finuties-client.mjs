// A tiny FinUties API client for the examples (Node 22, no dependencies).
//
// - The key comes from FINUTIES_API_KEY.
// - The address comes from FINUTIES_API_BASE and defaults to https://data.finuties.com.
// - Retries on rate limits (429, honouring Retry-After) and temporary server errors (502, 503, 504).
// - Throws FinUtiesError with a plain message for every other error (401, 402, 403, 404, ...).
// - FINUTIES_MODE=fixtures replays the synthetic responses in examples/_fixtures: no key, no network.
//
//   import { FinUtiesClient, provenance } from "../_shared/js/finuties-client.mjs";
//   const client = new FinUtiesClient();
//   const params = { commodity: "WHEAT", limit: 5 };
//   const payload = await client.get("/api/v1/cftc/legacy_futures-facts", params);
//   console.log(provenance("GET", "/api/v1/cftc/legacy_futures-facts", payload, params));
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const DEFAULT_BASE = "https://data.finuties.com";
export const FIXTURES_DIR = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..", "_fixtures");
const RETRY_STATUSES = new Set([429, 502, 503, 504]);
const MODES = ["live", "fixtures"];

const HINTS = {
  400: "The request was not understood. Check the query parameters.",
  401: "The key is missing, wrong or expired. Copy a fresh key from your finuties.com settings.",
  402: "This route is not part of your plan. The examples only use routes a free account can read.",
  403: "Your key is not allowed to read this route.",
  404: "Route or item not found. Check the path for typos.",
  429: "Rate limit reached. Wait for the time in Retry-After and try again.",
};

export class FinUtiesError extends Error {
  constructor(status, message, path = "", retryAfter = null) {
    super(status ? `HTTP ${status} for ${path}: ${message}` : `${path}: ${message}`);
    this.name = "FinUtiesError";
    this.status = status;
    this.path = path;
    this.retryAfter = retryAfter;
  }
}

// File name of the fixture for an API path: /api/v1/economics/eia-series -> api_v1_economics_eia_series.json, / -> root.json.
export function fixtureName(path) {
  const slug = path.replace(/^\/+|\/+$/g, "").replace(/[^A-Za-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
  return `${slug || "root"}.json`;
}

function page(body, params) {
  const limit = params.has("limit") ? Number.parseInt(params.get("limit"), 10) : null;
  const offset = Number.parseInt(params.get("offset") ?? "0", 10) || 0;
  const cut = (list) => (limit === null ? list.slice(offset) : list.slice(offset, offset + limit));
  if (Array.isArray(body)) return cut(body);
  if (body && typeof body === "object" && Array.isArray(body.items)) {
    return { ...body, items: cut(body.items), total: body.items.length, offset, ...(limit === null ? {} : { limit }) };
  }
  return body;
}

// A fetch replacement that answers from examples/_fixtures/*.json (synthetic data, no network).
export function fixtureFetch(directory = process.env.FINUTIES_FIXTURES_DIR || FIXTURES_DIR) {
  return async (url) => {
    const u = new URL(url);
    const file = join(directory, fixtureName(u.pathname));
    const json = (status, body, headers = {}) =>
      new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", ...headers } });
    if (!existsSync(file)) return json(404, { detail: `no fixture for ${u.pathname}; add one to examples/_fixtures` });
    const fixture = JSON.parse(readFileSync(file, "utf8"));
    if (fixture.synthetic !== true) throw new Error(`${file}: fixtures must carry "synthetic": true`);
    for (const option of fixture.responses ?? []) {
      const match = option.match ?? {};
      if (Object.entries(match).every(([k, v]) => u.searchParams.get(k) === String(v))) {
        const status = option.status ?? 200;
        const body = status === 200 ? page(option.body, u.searchParams) : option.body;
        return json(status, body, { "x-finuties-fixture": fixtureName(u.pathname), ...(option.headers ?? {}) });
      }
    }
    return json(404, { detail: `${fixtureName(u.pathname)} has no response for ${u.search}` });
  };
}

export class FinUtiesClient {
  constructor({
    apiKey = process.env.FINUTIES_API_KEY,
    baseUrl = process.env.FINUTIES_API_BASE || DEFAULT_BASE,
    mode = process.env.FINUTIES_MODE || "live",
    timeoutMs = 30_000,
    maxRetries = 3,
    backoffMs = 1_000,
    maxRetryWaitMs = 60_000,
    fetchImpl,
    sleep = (ms) => new Promise((r) => setTimeout(r, ms)),
  } = {}) {
    this.apiKey = (apiKey || "").trim();
    this.baseUrl = String(baseUrl).replace(/\/+$/, "");
    if (!/^(https:\/\/|http:\/\/(localhost|127\.0\.0\.1))/.test(this.baseUrl)) {
      throw new Error("FINUTIES_API_BASE must start with https:// (plain http only for localhost)");
    }
    this.mode = String(mode).trim().toLowerCase();
    if (!MODES.includes(this.mode)) throw new Error(`FINUTIES_MODE must be one of ${MODES.join(", ")}`);
    fetchImpl ??= this.mode === "fixtures" ? fixtureFetch() : globalThis.fetch;
    Object.assign(this, { timeoutMs, maxRetries, backoffMs, maxRetryWaitMs, fetchImpl, sleep });
    this.lastHeaders = {};
  }

  // True when routes that need a key can be called (a key is set, or fixtures replay them).
  get hasKey() {
    return Boolean(this.apiKey) || this.mode === "fixtures";
  }

  async get(path, params = {}, { auth = true } = {}) {
    if (auth && !this.hasKey) {
      throw new FinUtiesError(0, "FINUTIES_API_KEY is not set. Create a free account at https://www.finuties.com and copy your key from Settings.", path);
    }
    const query = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== null).map(([k, v]) => [k, String(v)]),
    ).toString();
    const url = `${this.baseUrl}${path}${query ? `?${query}` : ""}`;
    const headers = { Accept: "application/json", "User-Agent": "finuties-examples/0.2" };
    if (auth && this.apiKey) headers.Authorization = `Bearer ${this.apiKey}`;

    for (let attempt = 0; ; attempt++) {
      let res;
      try {
        res = await this.fetchImpl(url, { headers, signal: AbortSignal.timeout(this.timeoutMs) });
      } catch (err) {
        if (attempt >= this.maxRetries) throw new FinUtiesError(0, `network error: ${err.message}`, path);
        await this.sleep(this.backoffMs * 2 ** attempt);
        continue;
      }
      this.lastHeaders = Object.fromEntries([...res.headers.entries()].map(([k, v]) => [k.toLowerCase(), v]));
      if (res.ok) return res.json();
      const retryAfter = Number.parseFloat(this.lastHeaders["retry-after"] ?? "");
      let detail = "";
      const readDetail = async () => {
        try {
          const body = await res.json();
          const raw = body?.detail ?? body?.error ?? body?.message ?? "";
          detail = typeof raw === "object" && raw !== null ? String(raw.message ?? raw.code ?? "") : String(raw);
        } catch {
          /* not JSON */
        }
      };
      if (RETRY_STATUSES.has(res.status) && attempt < this.maxRetries) {
        const waitMs = Number.isFinite(retryAfter) ? retryAfter * 1000 : this.backoffMs * 2 ** attempt;
        if (waitMs <= this.maxRetryWaitMs) {
          await this.sleep(waitMs);
          continue;
        }
        await readDetail();
        throw new FinUtiesError(res.status, `${[detail, HINTS[res.status]].filter(Boolean).join(" ")} The API asks to wait ${Math.round(waitMs / 1000)} s, longer than this example waits.`, path, retryAfter);
      }
      await readDetail();
      const hint = HINTS[res.status] ?? (res.status >= 500 ? "Temporary problem on the server. Try again later." : "");
      throw new FinUtiesError(res.status, [detail, hint].filter(Boolean).join(" ") || "request failed", path,
        Number.isFinite(retryAfter) ? retryAfter : null);
    }
  }

  async *iterPages(path, params = {}, { pageSize = 200, maxPages = 5 } = {}) {
    for (let p = 0; p < maxPages; p++) {
      const rows = FinUtiesClient.rows(await this.get(path, { ...params, limit: pageSize, offset: p * pageSize }));
      yield rows;
      if (rows.length < pageSize) return;
    }
  }

  static rows(payload) {
    let items = [];
    if (Array.isArray(payload)) items = payload;
    else if (payload && typeof payload === "object") {
      const key = ["items", "data", "rows", "results"].find((k) => Array.isArray(payload[k]));
      items = key ? payload[key] : [];
    }
    return items.map((row) =>
      row && typeof row.payload === "object" && row.payload !== null && !Array.isArray(row.payload)
        ? { ...row.payload, ...Object.fromEntries(Object.entries(row).filter(([k]) => k !== "payload")) }
        : row,
    );
  }

  rateLimit() {
    return Object.fromEntries(
      Object.entries(this.lastHeaders).filter(([k]) => k.startsWith("x-ratelimit-") || k === "retry-after"),
    );
  }
}

const LIST_KEYS = ["items", "data", "rows", "results", "recipes", "entries", "instruments", "markets", "domains"];

function count(payload) {
  if (Array.isArray(payload)) return [payload.length, null];
  if (!payload || typeof payload !== "object") return [null, null];
  const total = Number.isInteger(payload.total) ? payload.total : null;
  for (const holder of [payload, payload.data]) {
    if (!holder || typeof holder !== "object" || Array.isArray(holder)) continue;
    for (const key of LIST_KEYS) {
      const value = holder[key];
      if (Array.isArray(value)) return [value.length, total];
      if (key === "domains" && value && typeof value === "object") return [Object.keys(value).length, total];
    }
  }
  return [null, null];
}

// One line that lets anyone rerun the query: method, path and parameters, pull time (UTC), as_of,
// row count ("empty" or "partial" when that is the case) and the source the response names.
export function provenance(method, path, payload, params = {}, { mode = process.env.FINUTIES_MODE || "live" } = {}) {
  const q = new URLSearchParams(
    Object.entries(params ?? {}).filter(([, v]) => v !== undefined && v !== null).map(([k, v]) => [k, String(v)]),
  ).toString();
  const parts = [`${method} ${path}${q ? `?${q}` : ""}`, `pulled_at=${new Date().toISOString().replace(/\.\d{3}Z$/, "Z")}`];
  const stamp = ["as_of", "generated_at", "updated_at"].find((k) => payload && typeof payload === "object" && payload[k]);
  if (stamp) parts.push(`${stamp}=${payload[stamp]}`);
  const [n, total] = count(payload);
  const offset = Number.parseInt(String(params?.offset ?? "0"), 10) || 0;
  if (n === null) parts.push("rows=object");
  else if (n === 0) parts.push("rows=empty");
  else if (total !== null && total > offset + n) parts.push(`rows=${n} of ${total} (partial: page with offset for more)`);
  else parts.push(`rows=${n}`);
  let source = payload && typeof payload === "object" ? payload.source || payload.source_family || payload.provider : null;
  if (mode === "fixtures" || payload?.synthetic === true) source = "synthetic fixture (FINUTIES_MODE=fixtures), not real data";
  parts.push(`source=${typeof source === "string" && source ? source : "FinUties API"}`);
  return parts.join(" ");
}
