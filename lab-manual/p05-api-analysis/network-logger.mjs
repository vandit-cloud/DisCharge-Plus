// Records the API calls (fetch / XHR) that amazon.in makes while a user
// opens the home page, searches for a product and opens the first result.
// This does the same job as the Network tab (filter: Fetch/XHR) in DevTools.
//
// Run: node p05-api-analysis/network-logger.mjs
import { chromium } from "playwright-core";

const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const calls = [];
let sampleSuggestion = null;

const browser = await chromium.launch({ executablePath: CHROME, headless: false });
const page = await browser.newPage({ viewport: { width: 1366, height: 800 } });

page.on("response", (res) => {
  const req = res.request();
  if (!["fetch", "xhr"].includes(req.resourceType())) return;
  const url = new URL(req.url());
  calls.push({
    method: req.method(),
    status: res.status(),
    host: url.hostname,
    path: url.pathname.slice(0, 60),
    type: res.headers()["content-type"]?.split(";")[0] || "-",
  });
  // Keep one search-suggestion response to see what data the backend sends
  if (url.pathname === "/suggestions" && url.searchParams.get("prefix") === "laptop") {
    res.json().then((body) => (sampleSuggestion = body)).catch(() => {});
  }
});

const step = async (label, action) => {
  const before = calls.length;
  await action();
  await page.waitForTimeout(4000);
  console.log(`\n=== ${label}: ${calls.length - before} API calls ===`);
  calls.slice(before).forEach((c) =>
    console.log(`${c.method.padEnd(5)} ${String(c.status).padEnd(4)} ${c.type.padEnd(18)} ${c.host}${c.path}`)
  );
};

await step("1. Open home page", () => page.goto("https://www.amazon.in/", { waitUntil: "domcontentloaded" }));
await step("2. Type in search box (suggestions)", () => page.locator("#twotabsearchtextbox").pressSequentially("laptop", { delay: 150 }));
await step("3. Submit search", () => page.keyboard.press("Enter"));
await step("4. Open first product", async () => {
  const href = await page.locator("div[data-component-type='s-search-result'] a.a-link-normal").first().getAttribute("href");
  await page.goto(new URL(href, "https://www.amazon.in").href, { waitUntil: "domcontentloaded" });
});

console.log("\n=== Sample response of GET /suggestions?prefix=laptop ===");
console.log("Suggestions:", sampleSuggestion?.suggestions?.slice(0, 6).map((s) => s.value));

await page.screenshot({ path: "p05-api-analysis/product-page.png" });
await browser.close();
