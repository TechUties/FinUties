// finuties-example:
//   question: How do I connect, page through results and handle errors in JavaScript?
//   routes: /health, /api/v1/auth/me, /api/v1/cftc/legacy_futures-facts, /api/v1/economics/bls-series
//   key: free
//   level: beginner
//   runtime: under 1 s

// The four basics in JavaScript (Node 22): connect, first request, paging, errors.
//
//   export FINUTIES_API_KEY=...
//   node examples/00-basics/basics.mjs
//
// Routes: GET /health, GET /api/v1/auth/me, GET /api/v1/cftc/legacy_futures-facts,
//         GET /api/v1/economics/bls-series
import { FinUtiesClient, FinUtiesError } from "../_shared/js/finuties-client.mjs";

const client = new FinUtiesClient();
console.log(`API address: ${client.baseUrl}`);

// 1. Connect and check the key.
const health = await client.get("/health", {}, { auth: false });
console.log(`GET /health -> status=${health.status}`);
try {
  const me = await client.get("/api/v1/auth/me");
  console.log(`GET /api/v1/auth/me -> key accepted; fields: ${Object.keys(me).sort().join(", ")}`);
} catch (err) {
  if (err instanceof FinUtiesError) {
    console.error(`Key check failed: ${err.message}`);
    process.exit(1);
  }
  throw err;
}

// 2. First request.
const cot = await client.get("/api/v1/cftc/legacy_futures-facts", { commodity: "WHEAT", limit: 5 });
for (const row of FinUtiesClient.rows(cot)) {
  console.log(`${row.report_date_as_yyyy_mm_dd} | ${row.contract_market_name}`);
}

// 3. Paging: 100 rows per page, at most 3 pages.
let page = 0;
for await (const rows of client.iterPages("/api/v1/economics/bls-series", { series_id: "CUUR0000SA0" }, { pageSize: 100, maxPages: 3 })) {
  console.log(`page ${++page}: ${rows.length} rows`);
}

// 4. Errors and rate limits.
try {
  await client.get("/api/v1/cftc/no-such-resource", { limit: 1 });
} catch (err) {
  console.log(`typo in path: status=${err.status} -> ${err.message}`);
}
console.log("rate limit headers:", client.rateLimit());
