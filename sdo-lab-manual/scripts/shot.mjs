// Screenshot pages that the codespace forwards to localhost.
//   node scripts/shot.mjs <name> <url> [more name/url pairs...]
// Set SHOT_W / SHOT_H for the viewport and FULL=1 for a full-page shot.
import { chromium } from "playwright-core";
import path from "path";
import { fileURLToPath } from "url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const args = process.argv.slice(2);
const width = Number(process.env.SHOT_W || 1280);
const height = Number(process.env.SHOT_H || 720);

const browser = await chromium.launch({ executablePath: CHROME, headless: true });
const page = await browser.newPage({ viewport: { width, height } });
for (let i = 0; i < args.length; i += 2) {
  const [name, url] = [args[i], args[i + 1]];
  await page.goto(url, { waitUntil: "networkidle", timeout: 60000 });
  await page.waitForTimeout(Number(process.env.SHOT_WAIT || 500));
  await page.screenshot({ path: path.join(ROOT, "screenshots", `${name}.png`), fullPage: !!process.env.FULL });
  console.log("saved", name);
}
await browser.close();
