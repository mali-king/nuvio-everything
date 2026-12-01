// Full-page screenshot of a local page once fonts and every image have loaded.
// Usage: node shot.cjs page.html out.jpg [width] [height-if-not-full-page]
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "/Users/elmarco/Projects/kabacade-hq/node_modules/@playwright/test");
(async () => {
  const [html, out, width, height] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: Number(width || 1440), height: Number(height || 900) }, deviceScaleFactor: 1 });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("requestfailed", (r) => errors.push("failed: " + r.url().slice(-80)));
  await page.goto(html.startsWith("http") ? html : "file://" + html, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  if (process.env.WAITREADY) await page.waitForFunction(() => document.body.dataset.ready === "1", null, { timeout: 60000 });
  await page.waitForTimeout(800);
  await page.evaluate(() => document.querySelectorAll("img[loading=lazy]").forEach((i) => (i.loading = "eager")));
  await page.waitForFunction(() => Array.from(document.images).every((i) => i.complete), null, { timeout: 60000 });
  await page.evaluate(() => Promise.all(Array.from(document.images).map((i) => (i.decoding = "sync", i.decode().catch(() => null)))));
  for (let y = 0, H = await page.evaluate(() => document.body.scrollHeight); y < H; y += 700) {
    await page.evaluate((v) => window.scrollTo(0, v), y);
    await page.waitForTimeout(60);
  }
  await page.evaluate(() => window.scrollTo(0, 0));
  if (process.env.WAITREADY) await page.waitForFunction(() => document.body.dataset.ready === "1", null, { timeout: 60000 });
  await page.waitForTimeout(1200);
  if (process.env.DUMP) console.log(JSON.stringify(await page.evaluate(() => window.PLACED || null)));
  await page.screenshot({ path: out, fullPage: !height, type: "jpeg", quality: 72 });
  console.log("errors:", errors.length ? errors.join(" | ") : "none");
  await browser.close();
})();
