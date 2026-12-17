// Everything v5 looks (the four, and the Cinema set): every folder's still and hover loop in one look, drawn by design/v5/looks.html.
// Usage: node build/v5/export_looks.cjs LOOK [OUT_DIR]       LOOK: tc | bo | sg | fp | cl | dt | am; OUT_DIR defaults to v5/looks/<name>
//          (KEYS=a,b to render only some; NOANIM=1 / ONLYANIM=1; SKIP=1 keeps files already rendered)
//        node build/v5/export_looks.cjs LOOK --sheet OUT.jpg [ROW] [P]   a contact sheet (P: the hover pose, 0 to 1)
//        node build/v5/export_looks.cjs fp --place      Focus Pull: frame each cover clear of its text -> design/v5/looks/place-fp.json
// OUT_DIR/covers/<row>/<slug>.webp   1600x900 still (Nuvio's coverImageUrl)
// OUT_DIR/anim/<row>/<slug>.webp     576x324 (a Mac tile at 2x), 40 frames at 10 fps, every frame a keyframe (focusGifUrl)
// Frame i is drawn at t = i / 40, so frame 0 is the still and the loop closes. Serves the repo root itself.
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "/Users/elmarco/Projects/kabacade-hq/node_modules/@playwright/test");
const { execFileSync, execFile, spawn } = require("child_process");
const { promisify } = require("util");
const execFileP = promisify(execFile);
const fs = require("fs");
const os = require("os");
const path = require("path");

const ROOT = path.resolve(__dirname, "..", "..");
const PORT = 8768;
const PAGE = `http://127.0.0.1:${PORT}/design/v5/looks.html`;
const FRAMES = 40;
const NAMES = { tc: "title-card", bo: "breakout", sg: "stage", fp: "focus-pull", cl: "clearlogo", dt: "duotone", am: "ambient" };
const data = JSON.parse(fs.readFileSync(path.join(ROOT, "design", "v5", "looks", "data.json"), "utf8")).data;

async function serve() {
  const srv = spawn("python3", ["-m", "http.server", String(PORT), "--bind", "127.0.0.1"], { cwd: ROOT, stdio: "ignore" });
  for (let i = 0; i < 50; i++) {
    try { const r = await fetch(`http://127.0.0.1:${PORT}/README.md`); if (r.ok) return srv; } catch (_) {}
    await new Promise((r) => setTimeout(r, 100));
  }
  throw new Error("server did not start");
}

(async () => {
  const [look, ...args] = process.argv.slice(2);
  if (!NAMES[look]) throw new Error("LOOK must be one of " + Object.keys(NAMES).join(", "));
  const srv = await serve();
  const browser = await chromium.launch();
  try {
    if (args[0] === "--place") {
      // Focus Pull only: work out each cover's framing (looks.html placeFp) row by row -> design/v5/looks/place-fp.json
      if (look !== "fp") throw new Error("--place is for fp");
      const rows = JSON.parse(fs.readFileSync(path.join(ROOT, "design", "v5", "looks", "data.json"), "utf8")).rows.map((r) => r[1]);
      const placed = {};
      for (const row of rows) {
        const page = await browser.newPage({ viewport: { width: 2020, height: 1000 }, deviceScaleFactor: 1 });
        await page.goto(`${PAGE}?look=fp&sheet=1&place=1&row=${row}`, { waitUntil: "load" });
        await page.waitForFunction(() => document.body.dataset.ready === "1", null, { timeout: 600000 });
        const err = await page.evaluate(() => window.renderError);
        if (err) throw new Error(`${row}: ${err}`);
        Object.assign(placed, await page.evaluate(() => window.PLACED));
        await page.close();
      }
      const keep = Object.fromEntries(Object.entries(placed).filter(([, v]) => !v.kept).map(([k, v]) => [k, { W: v.W, ox: v.ox, oy: v.oy }]));
      fs.writeFileSync(path.join(ROOT, "design", "v5", "looks", "place-fp.json"), JSON.stringify(keep, null, 1) + "\n");
      for (const [k, v] of Object.entries(placed)) console.log(`${k.padEnd(40)} ${v.kept ? "kept   " : "placed "} text on star ${v.was.covered} -> ${(v.now || v.best).covered}, star cropped ${v.was.loss} -> ${(v.now || v.best).loss}${v.now ? `, still W ${v.W} at ${v.ox},${v.oy} (tile uncovered ${v.now.gap})` : ""}`);
      return;
    }
    if (args[0] === "--sheet") {
      const page = await browser.newPage({ viewport: { width: 2020, height: 1000 }, deviceScaleFactor: 1 });
      page.on("pageerror", (e) => console.error(e.message));
      const q = new URLSearchParams({ look, sheet: "1", ...(args[2] && args[2] !== "all" ? { row: args[2] } : {}), ...(args[3] ? { p: args[3] } : {}) });
      await page.goto(`${PAGE}?${q}`, { waitUntil: "load" });
      await page.waitForFunction(() => document.body.dataset.ready === "1", null, { timeout: 600000 });
      const err = await page.evaluate(() => window.renderError);
      if (err) throw new Error(err);
      await page.screenshot({ path: args[1], fullPage: true, type: "jpeg", quality: 72 });
      return;
    }
    const out = args[0] || path.join(ROOT, "v5", "looks", NAMES[look]);
    const keys = process.env.KEYS ? process.env.KEYS.split(",") : data.map((f) => f.k);
    const ctx = await browser.newContext({ deviceScaleFactor: 1 });
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), `looks-${look}-`));
    const dst = (kind, k) => path.join(out, kind === "still" ? "covers" : "anim", ...k.split("--")) + ".webp";
    const queue = [...(process.env.ONLYANIM ? [] : keys.map((k) => ["still", k])), ...(process.env.NOANIM ? [] : keys.map((k) => ["anim", k]))]
      .filter(([kind, k]) => !(process.env.SKIP && fs.existsSync(dst(kind, k))));
    const total = queue.length;
    let done = 0;
    const failed = [];
    const encodes = [];
    async function open(key, w, h) {
      const page = await ctx.newPage();
      await page.setViewportSize({ width: w, height: h });
      await page.goto(`${PAGE}?look=${look}&k=${encodeURIComponent(key)}`, { waitUntil: "load" });
      await page.waitForFunction(() => window.renderReady === true || window.renderError, null, { timeout: 60000 });
      const err = await page.evaluate(() => window.renderError);
      if (err) { await page.close(); throw new Error(err); }
      return page;
    }
    async function render(kind, key) {
      const file = dst(kind, key);
      fs.mkdirSync(path.dirname(file), { recursive: true });
      if (kind === "still") {
        const page = await open(key, 1600, 900);
        const png = path.join(tmp, `${key}.png`);
        await page.screenshot({ path: png, type: "png" });
        await page.close();
        execFileSync("cwebp", ["-quiet", "-q", "84", "-m", "6", "-sharp_yuv", png, "-o", file]);
        fs.rmSync(png);
      } else {
        const page = await open(key, 576, 324);
        const dir = fs.mkdtempSync(path.join(tmp, `${key}-`));
        const frames = [];
        for (let i = 0; i < FRAMES; i++) {
          await page.evaluate((t) => { window.setT(t); return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); }, i / FRAMES);
          const f = path.join(dir, `f${String(i).padStart(2, "0")}.png`);
          await page.screenshot({ path: f, type: "png" });
          frames.push(f);
        }
        await page.close();
        // Encoding runs off the event loop, so the other workers keep capturing while a loop encodes.
        encodes.push(execFileP("img2webp", ["-loop", "0", "-kmin", "0", "-kmax", "1", "-lossy", "-q", "66", "-m", "4", "-d", "100", ...frames, "-o", file])
          .then(() => fs.rmSync(dir, { recursive: true, force: true })));
      }
    }
    async function worker() {
      while (queue.length) {
        const job = queue.shift();
        try { await render(...job); } catch (e) {
          try { await render(...job); } catch (e2) { failed.push(`${job.join(" ")}: ${e2.message.split("\n")[0]}`); }
        }
        done++;
        if (done % 25 === 0 || done === total) console.log(`${NAMES[look]} ${done}/${total}`);
      }
    }
    await Promise.all(Array.from({ length: 6 }, worker));
    await Promise.all(encodes);
    fs.rmSync(tmp, { recursive: true, force: true });
    if (failed.length) { console.error("FAILED\n" + failed.join("\n")); process.exitCode = 1; }
  } finally {
    await browser.close();
    srv.kill();
  }
})().catch((e) => { console.error(e); process.exit(1); });
