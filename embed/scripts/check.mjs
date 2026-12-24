// The files in dist/ are built and tested where the board is, and copied here ready to publish. This checks what would go out.
import { readFileSync, readdirSync } from "node:fs";
import { gzipSync } from "node:zlib";
const want = ["react.esm.js", "tracker-embed.esm.js", "tracker-embed.min.js"];
const have = readdirSync("dist").sort();
const bad = [];
if (JSON.stringify(have) !== JSON.stringify(want)) bad.push(`dist holds ${have.join(", ")}`);
for (const f of have) {
  const b = readFileSync(`dist/${f}`), gz = gzipSync(b, { level: 9 }).length;
  console.log(`${f}: ${b.length} B, ${gz} B gzip`);
  if (gz >= 10 * 1024) bad.push(`${f}: over 10 KB gzip`);
  if (/sourceMappingURL/.test(b)) bad.push(`${f}: a source map`);
  // a customer's users should not read our name in the customer's page
  const name = /(?<![a-z])ains(?![a-z])|ai-no-te|project[ -]?mate|union[ -]?mate/i.exec(b.toString("utf8"));
  if (name) bad.push(`${f}: names us (${name[0]})`);
}
if (bad.length) { console.error(bad.join("\n")); process.exit(1); }
