#!/usr/bin/env node
// Checks the rules for examples/ and quickstart/ (see examples/README.md). Run from the repository root:
//   node tools/validate-examples.mjs
// Exit code 0 = all rules pass, 1 = at least one problem (each one is printed).
import { readdir, readFile, stat } from "node:fs/promises";
import { join, relative, extname, basename } from "node:path";

const ROOT = process.cwd();
const EX = join(ROOT, "examples");
const QS = join(ROOT, "quickstart");
const DISCLAIMER = "Educational example. FinUties is not a broker and does not give investment advice.";
const TEXT_EXT = new Set([".py", ".mjs", ".js", ".ts", ".sh", ".md", ".ipynb", ".json", ".txt", ".example", ".yml", ".yaml"]);
const DATA_EXT = new Set([".csv", ".tsv", ".parquet", ".feather", ".xlsx", ".xls", ".db", ".sqlite", ".pkl", ".pickle", ".h5", ".npz", ".npy", ".zip", ".gz"]);
const MAX_BYTES = 200 * 1024;
const ALLOWED_HOSTS = new Set([
  "data.finuties.com", "www.finuties.com", "finuties.com", "terminal.finuties.com",
  "www.techuties.com", "github.com", "localhost", "127.0.0.1",
]);
// Licence and terms pages of the original data sources, linked from SOURCES.md only.
const SOURCE_HOSTS = new Set(["www.cftc.gov", "www.bls.gov", "www.eia.gov", "fiscaldata.treasury.gov", "www.sec.gov"]);
const SECRET_PATTERNS = [
  [/fin_sk_[A-Za-z0-9]{8,}/, "FinUties key"],
  [/AKIA[0-9A-Z]{16}/, "AWS access key"],
  [/-----BEGIN [A-Z ]*PRIVATE KEY-----/, "private key"],
  [/eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}/, "JWT"],
  [/Bearer\s+(?![$`{])[A-Za-z0-9_\-.]{16,}/, "literal bearer token"],
];
const BROKER_IMPORT = /^\s*(?:import|from)\s+(MetaTrader5|ib_insync|ibapi|alpaca\w*|ccxt|oandapyV20|requests|urllib|http|socket|websockets?)\b/m;
const ROUTE_RE = /(?<![A-Za-z0-9])\/(?:api\/v[12]\/[A-Za-z0-9_\-/{}.]+|mcp\/jsonrpc|health)(?![A-Za-z0-9_-])/g;
// The API root "/" as code calls it: client.get("/", ...), also inside notebook JSON (escaped quotes).
const ROOT_RE = /\.get\(\s*\\?["']\/\\?["']/;

const problems = [];
const fail = (file, msg) => problems.push(`${relative(ROOT, file)}: ${msg}`);

async function walk(dir) {
  const out = [];
  for (const e of await readdir(dir, { withFileTypes: true })) {
    if (["node_modules", ".venv", "__pycache__", ".ipynb_checkpoints", "dist"].includes(e.name)) continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) out.push(...(await walk(p)));
    else out.push(p);
  }
  return out;
}

function cleanRoute(r) {
  return r.replace(/[.)/,:;]+$/, "");
}

const allowedRoutes = new Set(
  (await readFile(join(EX, "routes.txt"), "utf8")).split("\n").map((l) => l.trim()).filter((l) => l && !l.startsWith("#")),
);
const usedRoutes = new Set();
const files = [...(await walk(EX)), ...(await walk(QS))];
// "$BASE/api/..." and "${BASE}/api/..." (curl, template strings): the variable is not part of the path.
const pathText = (text) => text.replace(/\$\{?[A-Za-z_][A-Za-z0-9_]*\}?(?=\/)/g, " ");

for (const file of files) {
  const name = basename(file);
  const ext = extname(name) || (name.startsWith(".env") ? ".example" : "");
  const size = (await stat(file)).size;
  if (name.startsWith(".env") && name !== ".env.example") fail(file, "only .env.example may be committed");
  if (DATA_EXT.has(ext)) fail(file, "data files are not allowed; fetch data at run time");
  if (size > MAX_BYTES && name !== "package-lock.json") fail(file, `file is larger than ${MAX_BYTES} bytes`);
  if (!TEXT_EXT.has(ext)) {
    fail(file, `file type ${ext || "(none)"} is not on the examples allowlist`);
    continue;
  }
  const text = await readFile(file, "utf8");

  for (const [re, label] of SECRET_PATTERNS) if (re.test(text)) fail(file, `contains a ${label}`);

  for (const m of text.matchAll(/https?:\/\/([A-Za-z0-9.-]+)/g)) {
    const host = m[1].toLowerCase().replace(/\.+$/, "");
    const sourceLink = name === "SOURCES.md" && SOURCE_HOSTS.has(host);
    if (!ALLOWED_HOSTS.has(host) && !sourceLink && !host.endsWith("contributor-covenant.org") && name !== "package-lock.json") {
      fail(file, `address ${host} is not allowed (use data.finuties.com or FINUTIES_API_BASE)`);
    }
  }

  if (name !== "routes.txt" && name !== "package-lock.json") {
    for (const m of pathText(text).matchAll(ROUTE_RE)) {
      const route = cleanRoute(m[0]);
      if (route.includes("no-such-")) continue;
      if (!allowedRoutes.has(route)) fail(file, `route ${route} is not listed in examples/routes.txt`);
      usedRoutes.add(route);
    }
    if (ROOT_RE.test(text)) {
      if (!allowedRoutes.has("/")) fail(file, "route / is not listed in examples/routes.txt");
      usedRoutes.add("/");
    }
  }

  if ([".py", ".mjs", ".js", ".ts", ".sh", ".ipynb"].includes(ext)) {
    if (/(Authorization|X-API-Key)/.test(text) && !/FINUTIES_API_KEY|api_key|apiKey|\$KEY|\bKEY\b/.test(text)) {
      fail(file, "sends a key that does not come from FINUTIES_API_KEY");
    }
  }

  if (name === "README.md") {
    const lastLine = text.trimEnd().split("\n").pop().trim();
    if (lastLine !== DISCLAIMER) fail(file, `README must end with: "${DISCLAIMER}"`);
  }

  if (ext === ".ipynb") {
    const nb = JSON.parse(text);
    for (const [i, cell] of (nb.cells ?? []).entries()) {
      if (cell.cell_type === "code" && ((cell.outputs ?? []).length || cell.execution_count !== null)) {
        fail(file, `cell ${i} has saved outputs; clear them before committing`);
      }
    }
  }

  const rel = relative(EX, file);
  if (rel.startsWith("04-trading-backend") && ext === ".py" && rel.includes("paper_trading") && BROKER_IMPORT.test(text)) {
    fail(file, "the paper trading package must not import broker or network libraries");
  }
}

for (const dir of (await readdir(EX, { withFileTypes: true })).filter((e) => e.isDirectory())) {
  const readme = join(EX, dir.name, "README.md");
  if (!files.includes(readme)) fail(join(EX, dir.name), "every example folder needs a README.md");
}
const loop = await readFile(join(EX, "04-trading-backend", "run_toy_loop.py"), "utf8");
const backendReadme = await readFile(join(EX, "04-trading-backend", "README.md"), "utf8");
for (const [file, text] of [["run_toy_loop.py", loop], ["README.md", backendReadme]]) {
  if (!/toy example, not a strategy/i.test(text)) fail(join(EX, "04-trading-backend", file), 'must label the rule "toy example, not a strategy"');
}
for (const route of allowedRoutes) if (!usedRoutes.has(route)) fail(join(EX, "routes.txt"), `${route} is listed but not used`);
if (!(await readFile(join(EX, ".env.example"), "utf8")).includes("FINUTIES_API_KEY=")) fail(join(EX, ".env.example"), "must contain FINUTIES_API_KEY=");

if (problems.length) {
  console.error(`Example validation failed (${problems.length}):\n- ${problems.join("\n- ")}`);
  process.exit(1);
}
console.log(`Example validation passed for ${files.length} files, ${usedRoutes.size} routes.`);
