// Everything v5 covers: every folder's still and hover loop, drawn by design/v5/cover.html.
// Usage: node build/v5/export.cjs OUT_DIR            (KEYS=a,b to render only some; NOANIM=1 / ONLYANIM=1)
//   node build/v5/export.cjs --place                 run V5.place() on every cover, write design/v5/final/place.json
//   node build/v5/export.cjs --score OUT.json        score the candidates in design/v5/site/cand5
//   node build/v5/export.cjs --sheet OUT.jpg         a contact sheet of every cover as placed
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
const PORT = 8767;
const PAGE = `http://127.0.0.1:${PORT}/design/v5/cover.html`;
const FRAMES = 40;
const covers = JSON.parse(fs.readFileSync(path.join(ROOT, "dist", "v5", "folders.json"), "utf8")).covers;

async function serve() {
  const srv = spawn("python3", ["-m", "http.server", String(PORT), "--bind", "127.0.0.1"], { cwd: ROOT, stdio: "ignore" });
  for (let i = 0; i < 50; i++) {
    try { const r = await fetch(`http://127.0.0.1:${PORT}/README.md`); if (r.ok) return srv; } catch (_) {}
    await new Promise((r) => setTimeout(r, 100));
  }
  throw new Error("server did not start");
}

async function sheet(browser, query, width) {
  const page = await browser.newPage({ viewport: { width: width || 2020, height: 1000 }, deviceScaleFactor: 1 });
  page.on("pageerror", (e) => console.error(e.message));
  await page.goto(`${PAGE}?${query}`, { waitUntil: "load" });
  await page.waitForFunction(() => document.body.dataset.ready === "1", null, { timeout: 600000 });
  const err = await page.evaluate(() => window.renderError);
  if (err) throw new Error(err);
  return page;
}

(async () => {
  const args = process.argv.slice(2);
  const srv = await serve();
  const browser = await chromium.launch();
  try {
    if (args[0] === "--place" || args[0] === "--score") {
      const page = await sheet(browser, args[0] === "--place" ? "sheet=1&retune=1" : "cands=1");
      const placed = await page.evaluate(() => window.PLACED);
      const dst = args[0] === "--place" ? path.join(ROOT, "design", "v5", "final", "place.json") : args[1];
      fs.writeFileSync(dst, JSON.stringify(placed, null, 1));
      const fore = Object.entries(placed).filter(([, v]) => v.front).map(([k]) => k);
      console.log(`${Object.keys(placed).length} placed, ${fore.length} with the name in front${args[0] === "--place" ? ": " + fore.join(" ") : ""}`);
      return;
    }
    if (args[0] === "--sheet") {
      const page = await sheet(browser, "sheet=1");
      await page.evaluate(() => Promise.all([...document.images].map((i) => i.decode().catch(() => null))));
      await page.screenshot({ path: args[1], fullPage: true, type: "jpeg", quality: 70 });
      return;
    }
    const out = args[0];
    const keys = process.env.KEYS ? process.env.KEYS.split(",") : Object.keys(covers);
    const ctx = await browser.newContext({ deviceScaleFactor: 1 });
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "v5covers-"));
    const exists = (kind, k) => process.env.SKIP && fs.existsSync(path.join(out, kind === "still" ? "covers" : "anim", ...k.split("--")) + ".webp");
    const queue = [...(process.env.ONLYANIM ? [] : keys.map((k) => ["still", k])), ...(process.env.NOANIM ? [] : keys.map((k) => ["anim", k]))]
      .filter(([kind, k]) => !exists(kind, k));
    const total = queue.length;
    let done = 0;
    const failed = [];
    const encodes = [];
    async function open(key, w, h) {
      const page = await ctx.newPage();
      await page.setViewportSize({ width: w, height: h });
      await page.goto(`${PAGE}?k=${encodeURIComponent(key)}`, { waitUntil: "load" });
      await page.waitForFunction(() => window.renderReady === true || window.renderError, null, { timeout: 60000 });
      const err = await page.evaluate(() => window.renderError);
      if (err) throw new Error(err);
      return page;
    }
    async function render(kind, key) {
      const [row, slug] = key.split("--");
      if (kind === "still") {
        const page = await open(key, 1600, 900);
        const png = path.join(tmp, `${key}.png`);
        await page.screenshot({ path: png, type: "png" });
        await page.close();
        const dst = path.join(out, "covers", row, `${slug}.webp`);
        fs.mkdirSync(path.dirname(dst), { recursive: true });
        execFileSync("cwebp", ["-quiet", "-q", "84", "-m", "6", "-sharp_yuv", png, "-o", dst]);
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
        const dst = path.join(out, "anim", row, `${slug}.webp`);
        fs.mkdirSync(path.dirname(dst), { recursive: true });
        // Encoding runs off the event loop, so the other workers keep capturing while a loop encodes.
        encodes.push(execFileP("img2webp", ["-loop", "0", "-kmin", "0", "-kmax", "1", "-lossy", "-q", "66", "-m", "4", "-d", "100", ...frames, "-o", dst])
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
        if (done % 25 === 0 || done === total) console.log(`${done}/${total}`);
      }
    }
    await Promise.all(Array.from({ length: 5 }, worker));
    await Promise.all(encodes);
    fs.rmSync(tmp, { recursive: true, force: true });
    if (failed.length) { console.error("FAILED\n" + failed.join("\n")); process.exitCode = 1; }
  } finally {
    await browser.close();
    srv.kill();
  }
})();
