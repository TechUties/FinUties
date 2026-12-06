#!/usr/bin/env node
// Notebooks must be committed without outputs or execution counts, so no
// API responses, data or keys end up in the repository.
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";

const files = execFileSync("git", ["ls-files", "*.ipynb"], { encoding: "utf8" })
  .split("\n")
  .filter(Boolean);

let bad = 0;
for (const file of files) {
  const nb = JSON.parse(readFileSync(file, "utf8"));
  (nb.cells || []).forEach((cell, idx) => {
    if (cell.cell_type !== "code") return;
    const outputs = Array.isArray(cell.outputs) ? cell.outputs.length : 0;
    if (outputs > 0 || cell.execution_count != null) {
      bad++;
      console.log(
        `::warning file=${file}::cell ${idx} has saved output (${outputs}) or an execution count; clear outputs before committing`,
      );
    }
  });
}

console.log(`notebook-outputs-check: ${files.length} notebooks, ${bad} cells with saved output`);
process.exit(bad ? 1 : 0);
