// FinUties quickstart in TypeScript (Node 22.18 or newer runs .ts files directly: node quickstart.ts).
// One call without a key, one with a free key. Built-in fetch, no packages.
const BASE = (process.env.FINUTIES_API_BASE ?? "https://data.finuties.com").replace(/\/$/, "");
const KEY = (process.env.FINUTIES_API_KEY ?? "").trim();

async function get(path: string, key = ""): Promise<any> {
  const res = await fetch(BASE + path, { headers: key ? { Authorization: `Bearer ${key}` } : {} });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText} for ${path}`);
  return res.json();
}

async function main(): Promise<void> {
  const brief = await get("/api/v2/brief"); // 1. no key: the market brief
  console.log(`Brief (${brief.as_of}): ${brief.data.headline}`);
  if (!KEY) return console.log("Set FINUTIES_API_KEY (a free account key from finuties.com) for the second call.");
  const facts = await get("/api/v1/cftc/legacy_futures-facts?commodity=WHEAT&limit=3", KEY); // 2. free key
  for (const row of facts.items) console.log(row.report_date_as_yyyy_mm_dd, row.contract_market_name, "open interest", row.open_interest_all);
}

main().catch((err) => {
  console.error(String(err));
  process.exit(1);
});
