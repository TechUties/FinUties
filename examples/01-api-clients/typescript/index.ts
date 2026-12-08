// finuties-example:
//   question: How do I call the API from TypeScript with typed rows?
//   routes: /api/v1/rates/treasury-yield-series
//   key: free
//   level: beginner
//   runtime: live only

// Calling the API from TypeScript with the built-in fetch (Node 22).
//
//   cd examples/01-api-clients/typescript
//   npm ci
//   FINUTIES_API_KEY=... npm start
//
// Route: GET /api/v1/rates/treasury-yield-series?limit=5

interface ListResponse<T> {
  items: T[];
  limit: number;
  offset: number;
  total: number | null;
}

interface SeriesRow {
  series_id: string;
  period: string;
  value: number | string | null;
}

const BASE = (process.env.FINUTIES_API_BASE ?? "https://data.finuties.com").replace(/\/+$/, "");
const KEY = (process.env.FINUTIES_API_KEY ?? "").trim();

export async function getJson<T>(path: string, params: Record<string, string | number> = {}): Promise<T> {
  if (!KEY) throw new Error("Set FINUTIES_API_KEY (free account key from finuties.com Settings).");
  const query = new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)]));
  const res = await fetch(`${BASE}${path}?${query}`, {
    headers: { Authorization: `Bearer ${KEY}`, Accept: "application/json" },
    signal: AbortSignal.timeout(30_000),
  });
  if (!res.ok) {
    const body = (await res.json().catch(() => ({}))) as { detail?: string };
    throw new Error(`HTTP ${res.status} for ${path}: ${body.detail ?? res.statusText}`);
  }
  return (await res.json()) as T;
}

async function main(): Promise<void> {
  const data = await getJson<ListResponse<SeriesRow>>("/api/v1/rates/treasury-yield-series", { limit: 5 });
  for (const row of data.items) console.log(row.series_id, row.period, row.value);
}

main().catch((err: unknown) => {
  console.error(err instanceof Error ? err.message : err);
  process.exit(1);
});
