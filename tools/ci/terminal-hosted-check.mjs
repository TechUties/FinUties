#!/usr/bin/env node
// The FinUties Terminal is hosted at terminal.finuties.com and is not part of this repository
// (the community snapshot was retired on 2026-12-08). This check keeps it that way:
//   - there is no terminal/ folder;
//   - README.md points to https://terminal.finuties.com.
// Runs as the required "terminal" check. No network, no dependencies.
import { existsSync, readFileSync } from "node:fs";

const problems = [];
if (existsSync("terminal")) problems.push("terminal/ exists: the Terminal is hosted at terminal.finuties.com and is not part of this repository");
const readme = existsSync("README.md") ? readFileSync("README.md", "utf8") : "";
if (!readme.includes("https://terminal.finuties.com")) problems.push("README.md does not point to https://terminal.finuties.com");
if (!/^## Terminal$/m.test(readme)) problems.push('README.md has no "## Terminal" section');

if (problems.length) {
  for (const p of problems) console.error(`terminal-hosted-check: ${p}`);
  process.exit(1);
}
console.log("terminal-hosted-check: no terminal/ folder, README points to https://terminal.finuties.com");
