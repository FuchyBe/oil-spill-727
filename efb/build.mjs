// SPDX-License-Identifier: GPL-3.0-or-later
// Builds the MSFS 2024 Community package: dist/fuchybe-oilspill727-efb/ (manifest, layout, app files).
import { build } from "esbuild";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const APP = "OilSpill727"; // also the name in main.js: file, folder and internal name must be the same
const PKG = "fuchybe-oilspill727-efb";
const dist = path.join(here, "dist");
const out = path.join(dist, PKG);
const app = path.join(out, "html_ui", "efb_ui", "efb_apps", APP);
const core = fs.readFileSync(path.join(here, "..", "oilspill", "core.py"), "utf8");
const version = core.match(/^VERSION = "([^"]+)"/m)[1];

fs.rmSync(dist, { recursive: true, force: true });
fs.mkdirSync(path.join(app, "Assets"), { recursive: true });
await build({
  entryPoints: [path.join(here, "src", "main.js")],
  outfile: path.join(app, `${APP}.js`),
  bundle: true, format: "iife", target: "es2017", keepNames: true, legalComments: "inline", logLevel: "warning",
  banner: { js: `/* oil-spill-727 ${version} EFB app - (C) 2026 Fabian Fuchs - GPL-3.0-or-later. Contains @microsoft/msfs-efb-api (MIT, Asobo Studio). */` },
  plugins: [{ // the simulator provides the SDK as the global msfssdk
    name: "msfssdk",
    setup(b) {
      b.onResolve({ filter: /^@microsoft\/msfs-sdk$/ }, () => ({ path: "msfssdk", namespace: "sim" }));
      b.onLoad({ filter: /.*/, namespace: "sim" }, () => ({ contents: "module.exports = msfssdk;", loader: "js" }));
    },
  }],
});
fs.copyFileSync(path.join(here, "src", "style.css"), path.join(app, `${APP}.css`));
fs.copyFileSync(path.join(here, "assets", "app-icon.svg"), path.join(app, "Assets", "app-icon.svg"));
fs.copyFileSync(path.join(here, "THIRD_PARTY.txt"), path.join(app, "LICENSES.txt"));

const files = [];
(function walk(dir) {
  fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p); else files.push(p);
  });
})(out);
const filetime = (Date.now() + 11644473600000) * 10000; // Windows FILETIME
const content = files.sort().map((p) => ({ path: path.relative(out, p).split(path.sep).join("/"), size: fs.statSync(p).size, date: filetime }));
fs.writeFileSync(path.join(out, "layout.json"), JSON.stringify({ content }, null, 2));
fs.writeFileSync(path.join(out, "manifest.json"), JSON.stringify({
  dependencies: [], content_type: "MISC", title: "Oil Spill 727 (EFB app)", manufacturer: "", creator: "Fabian Fuchs",
  package_version: version.split("-")[0], minimum_game_version: "1.2.7", release_notes: { neutral: { LastUpdate: "", OlderHistory: "" } },
  total_package_size: String(content.reduce((a, c) => a + c.size, 0)).padStart(20, "0"),
}, null, 2));
console.log(`${PKG} ${version}: ${content.length} files`);
