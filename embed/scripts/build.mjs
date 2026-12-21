import { build } from "esbuild";
import { gzipSync } from "node:zlib";
import { readFileSync, mkdirSync } from "node:fs";

mkdirSync("dist", { recursive: true });
const common = {
  entryPoints: ["src/index.ts"],
  bundle: true,
  minify: true,
  target: "es2019",
  sourcemap: false,
  legalComments: "none",
};
await build({ ...common, format: "esm", outfile: "dist/tracker-embed.esm.js" });
await build({ ...common, format: "iife", globalName: "TrackerEmbed", outfile: "dist/tracker-embed.min.js" });

let bad = false;
for (const f of ["dist/tracker-embed.esm.js", "dist/tracker-embed.min.js"]) {
  const b = readFileSync(f);
  const gz = gzipSync(b, { level: 9 }).length;
  console.log(`${f}: ${b.length} B min, ${gz} B gzip`);
  if (gz >= 10 * 1024) {
    console.error("over 10 KB gzip");
    bad = true;
  }
  const t = b.toString("utf8");
  if (/gitea|gitter|sourceMappingURL/i.test(t)) {
    console.error("forbidden word in " + f);
    bad = true;
  }
}
if (bad) process.exit(1);
