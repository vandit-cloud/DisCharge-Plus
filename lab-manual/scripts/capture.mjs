// Runs every practical in headless Chrome and saves the screenshots and
// console/API output used in the lab manual.  Run: npm run capture
import { chromium } from "playwright-core";
import express from "express";
import { spawn } from "child_process";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SHOTS = path.join(ROOT, "screenshots");
const OUT = path.join(ROOT, "outputs");
fs.mkdirSync(SHOTS, { recursive: true });
fs.mkdirSync(OUT, { recursive: true });

const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const only = process.argv[2]; // e.g. "p03" to capture one practical

function serveStatic(dir, port) {
  const app = express();
  app.use(express.static(path.join(ROOT, dir)));
  return new Promise((resolve) => {
    const server = app.listen(port, () => resolve(server));
  });
}

// Start a practical's own Node server and keep what it prints
function startNode(dir, port) {
  const proc = spawn(process.execPath, ["server.js"], { cwd: path.join(ROOT, dir), env: { ...process.env, PORT: port } });
  proc.log = "";
  proc.stdout.on("data", (d) => (proc.log += d));
  proc.stderr.on("data", (d) => (proc.log += d));
  return wait(1200).then(() => proc);
}

const browser = await chromium.launch({ executablePath: CHROME, headless: true });

async function newPage(opts = {}) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 760 }, ...opts });
  return context.newPage();
}

const shot = (page, name, fullPage = false) => page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage });
const save = (name, text) => fs.writeFileSync(path.join(OUT, `${name}.txt`), text.trim() + "\n");
const json = (data) => JSON.stringify(data, null, 2);

const practicals = {
  async p01() {
    const server = await serveStatic("p01-website", 4101);
    const page = await newPage();
    await page.goto("http://localhost:4101/");
    await shot(page, "p01-1-home");
    await page.click(".filter[data-cat=coffee]");
    await page.locator("#menu").screenshot({ path: path.join(SHOTS, "p01-2-menu-filter.png") });
    await page.fill("#name", "Rudra");
    await page.fill("#email", "rudra@mail");
    await page.click("#contactForm button");
    await page.locator("#contact").screenshot({ path: path.join(SHOTS, "p01-3-form-error.png") });
    await page.fill("#email", "rudra@gmail.com");
    await page.fill("#message", "Do you take party orders?");
    await page.click("#contactForm button");
    await page.locator("#contact").screenshot({ path: path.join(SHOTS, "p01-4-form-success.png") });
    await page.click("#themeBtn");
    await page.evaluate(() => scrollTo(0, 0));
    await shot(page, "p01-5-dark-mode");
    server.close();
  },

  async p02() {
    const server = await serveStatic("p02-chat", 4102);
    const page = await newPage();
    await page.goto("http://localhost:4102/");
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    await page.click("li:has-text('Aarav')");
    for (const text of ["Hi Aarav!", "Are we meeting at the library today?"]) {
      await page.fill("#messageInput", text);
      await page.press("#messageInput", "Enter");
      await wait(1500);
    }
    await page.fill("#messageInput", "Bring the FSD notes please");
    await page.press("#messageInput", "Enter");
    await wait(300);
    await shot(page, "p02-1-typing");
    await wait(1500);
    await page.fill("#messageInput", "Okay, 4 pm then.");
    await page.press("#messageInput", "Enter");
    await page.click("li:has-text('Diya')"); // switch before Aarav replies -> unread badge
    await wait(1500);
    await page.fill("#messageInput", "Hey Diya, did you finish the practical?");
    await page.press("#messageInput", "Enter");
    await wait(1500);
    await shot(page, "p02-2-unread-badge");
    await page.fill("#search", "me");
    await shot(page, "p02-3-search");
    server.close();
  },

  async p03() {
    const proc = await startNode("p03-quiz", 3001);
    const base = "http://localhost:3001";
    const page = await newPage();
    await page.goto(base);
    await page.waitForSelector(".topic");
    await shot(page, "p03-1-topics");
    await page.click("text=JAVASCRIPT");
    await page.waitForSelector(".question");
    const picks = [1, 2, 0, 0]; // three right, one wrong
    for (const [i, value] of picks.entries()) await page.check(`input[name="q${i + 1}"][value="${value}"]`);
    await shot(page, "p03-2-quiz", true);
    await page.click("button[type=submit]");
    await page.waitForURL("**/result.html");
    await shot(page, "p03-3-result", true);

    const topics = await (await fetch(`${base}/api/topics`)).json();
    const questions = await (await fetch(`${base}/api/questions/nodejs`)).json();
    const submit = await (await fetch(`${base}/api/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic: "nodejs", answers: { 1: 1, 2: 2, 3: 0, 4: 1 } }),
    })).json();
    save("p03-console", proc.log);
    save("p03-api",
      `GET /api/topics\n${json(topics)}\n\nGET /api/questions/nodejs  (first question, no answer sent)\n${json(questions[0])}\n\n` +
      `POST /api/submit  {"topic":"nodejs","answers":{"1":1,"2":2,"3":0,"4":1}}\n` +
      json({ ...submit, review: submit.review.slice(2, 3) }).replace('"review": [', '"review": [ ... 4 items, item 3 shown:'));
    proc.kill();
  },

  async p04() {
    const server = await serveStatic("p04-login/dist", 4104);
    const page = await newPage();
    await page.goto("http://localhost:4104/");
    await page.click("button[type=submit]");
    await shot(page, "p04-1-empty-errors");
    await page.fill("input[name=email]", "student@ait.ac.in");
    await page.fill("input[name=password]", "wrong123");
    await page.click("button[type=submit]");
    await shot(page, "p04-2-invalid-login");
    await page.fill("input[name=password]", "React@123");
    await page.click("text=Show");
    await page.check("input[name=remember]");
    await shot(page, "p04-3-show-password");
    await page.click("button[type=submit]");
    await shot(page, "p04-4-welcome");
    server.close();
  },

  async p06() {
    const server = await serveStatic("p06-event-app/dist", 4106);
    const page = await newPage();
    await page.goto("http://localhost:4106/");
    await page.fill("input[name=title]", "Riya's 21st Birthday");
    await page.selectOption("select[name=type]", "birthday");
    await page.fill("input[name=guests]", "50");
    await page.fill("input[name=date]", "2026-11-14");
    await page.click("text=Suggest Venues");
    await shot(page, "p06-1-birthday-suggestions", true);
    await page.click(".card >> nth=0 >> button");
    await page.fill("input[name=title]", "Annual Music Night");
    await page.selectOption("select[name=type]", "concert");
    await page.fill("input[name=guests]", "800");
    await page.fill("input[name=date]", "2026-12-20");
    await page.click("text=Suggest Venues");
    await page.click(".card >> nth=0 >> button");
    await page.fill("input[name=title]", "Quarterly Review");
    await page.selectOption("select[name=type]", "meeting");
    await page.fill("input[name=guests]", "20");
    await page.fill("input[name=date]", "2026-11-03");
    await page.click("text=Suggest Venues");
    await shot(page, "p06-2-meeting-suggestions", true);
    await page.click(".card >> nth=0 >> button");
    await page.fill("input[name=guests]", "5000");
    await page.selectOption("select[name=type]", "wedding");
    await page.click("text=Suggest Venues");
    await shot(page, "p06-3-events-and-no-match", true);
    server.close();
  },

  async p07() {
    const proc = await startNode("p07-event-backend", 3002);
    const base = "http://localhost:3002";
    // Pretend the user is at AIT, Gota, Ahmedabad
    const page = await newPage({ geolocation: { latitude: 23.1007, longitude: 72.5408 }, permissions: ["geolocation"] });
    await page.goto(base);
    await page.waitForSelector(".type");
    await page.fill("#title", "Q3 Sales Review");
    await page.fill("#date", "2026-11-05");
    await page.click("#locBtn");
    await wait(500);
    await page.click("#findBtn");
    await page.waitForSelector(".card");
    await shot(page, "p07-1-meeting-my-location", true);
    await page.click(".card >> nth=0 >> button");
    await wait(400);

    await page.click(".type:has-text('Birthday')");
    await page.fill("#title", "Aarav Turns 10");
    await page.fill("#date", "2026-11-14");
    await page.click("#findBtn");
    await page.waitForSelector(".card");
    await page.click(".card >> nth=0 >> button");
    await wait(400);

    await page.click(".type:has-text('Concert')");
    await page.fill("#title", "Navratri Beats Live");
    await page.fill("#date", "2026-12-20");
    await page.reload(); // forget "my location", use the city dropdown instead
    await page.waitForSelector(".type");
    await page.click(".type:has-text('Concert')");
    await page.fill("#title", "Navratri Beats Live");
    await page.fill("#date", "2026-12-20");
    await page.selectOption("#area", { label: "Gandhinagar" });
    await page.click("#findBtn");
    await page.waitForSelector(".card");
    await page.click(".card >> nth=0 >> button");
    await wait(400);
    await page.fill("#title", "Second Concert Same Day");
    await page.click(".card >> nth=0 >> button"); // same venue, same date -> 409
    await wait(400);
    await shot(page, "p07-2-concert-and-bookings", true);

    const q = (s) => fetch(base + s).then((r) => r.json());
    const types = await q("/api/event-types");
    const suggest = await q("/api/venues/suggest?type=birthday&guests=50&lat=23.0225&lng=72.5714");
    const bad = await q("/api/venues/suggest?type=wedding&guests=50&lat=23&lng=72");
    const events = await q("/api/events");
    save("p07-console", proc.log);
    save("p07-api",
      `GET /api/event-types   (meeting shown)\n${json({ meeting: types.meeting })}\n\n` +
      `GET /api/venues/suggest?type=birthday&guests=50&lat=23.0225&lng=72.5714\n` +
      `${json({ ...suggest, venues: suggest.venues.map(({ name, city, capacity, distanceKm }) => ({ name, city, capacity, distanceKm })) })}\n\n` +
      `GET /api/venues/suggest?type=wedding&guests=50&lat=23&lng=72\n${json(bad)}\n\n` +
      `GET /api/events\n${json(events)}`);
    proc.kill();
  },

  async p08() {
    const server = await serveStatic("p08-todo/dist", 4108);
    const page = await newPage();
    await page.goto("http://localhost:4108/");
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    const add = async (text, priority, due = "") => {
      await page.fill("input[placeholder^='What']", text);
      await page.selectOption("select", priority);
      await page.fill("input[type=date]", due);
      await page.click("text=Add");
    };
    await add("Submit FSD lab manual", "high", "2026-10-20");
    await add("Prepare viva for minor project", "high", "2026-10-30");
    await add("Buy printer paper", "low");
    await add("Revise React hooks", "medium", "2026-11-02");
    await add("Call project guide", "medium");
    await page.locator(".todo:has-text('Buy printer paper') input[type=checkbox]").check();
    await add("submit fsd lab manual", "low"); // duplicate -> error
    await shot(page, "p08-1-list-and-duplicate", true);
    await page.fill("input[placeholder^='What']", "");
    await page.locator(".todo:has-text('Call project guide') .text").dblclick();
    await page.fill(".todo .edit", "Call project guide about deployment");
    await page.press(".todo .edit", "Enter");
    await page.locator(".todo:has-text('Revise React') input[type=checkbox]").check();
    await page.click(".toolbar >> text=completed");
    await shot(page, "p08-2-completed-filter", true);
    await page.click(".toolbar >> text=all");
    await page.fill(".toolbar input", "project");
    await shot(page, "p08-3-search", true);
    await page.fill(".toolbar input", "");
    await page.click("text=Clear completed");
    await page.reload(); // proves localStorage persistence
    await shot(page, "p08-4-after-clear-and-reload", true);
    server.close();
  },

  async p09() {
    const server = await serveStatic("p09-voting/dist", 4109);
    const page = await newPage();
    await page.goto("http://localhost:4109/");
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    const votes = [["ABC1234567", "Riya"], ["GJX7654321", "Arjun"], ["KLM1112223", "Riya"], ["PQR9998887", "Neha"], ["STU5554443", "Riya"]];
    for (const [id, name] of votes) {
      await page.fill("form > input", id);
      await page.click(`.candidate:has-text('${name}')`);
      await page.click(".vote-btn");
    }
    await shot(page, "p09-1-vote-success");
    await page.fill("form > input", "ABC1234567");
    await page.click(".candidate:has-text('Arjun')");
    await page.click(".vote-btn");
    await shot(page, "p09-2-already-voted");
    await page.fill("form > input", "12345");
    await page.click(".vote-btn");
    await shot(page, "p09-3-invalid-id");
    await page.click(".tabs >> text=Results");
    await shot(page, "p09-4-results");
    server.close();
  },

  async p10() {
    const dir = "p10-travel-log";
    fs.rmSync(path.join(ROOT, dir, "posts.json"), { force: true });
    const proc = await startNode(dir, 3003);
    const base = "http://localhost:3003";
    const post = (url, body) =>
      fetch(base + url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).then((r) => r.json());

    const seed = [
      { title: "Sunrise at Kutch", place: "Rann of Kutch", author: "Meera", visitedOn: "2025-12", rating: 5, story: "Stayed in a bhunga hut during Rann Utsav. The white desert under the full moon looked unreal. Carry warm clothes, nights are cold." },
      { title: "Monsoon trek to Saputara", place: "Saputara", author: "Kabir", visitedOn: "2026-07", rating: 4, story: "Green hills, waterfalls and fog everywhere. Gira waterfall is a must. Roads get slippery, so drive carefully." },
    ];
    const created = [];
    for (const p of seed) created.push(await post("/api/posts", p));
    await post(`/api/posts/${created[0].id}/like`);
    await post(`/api/posts/${created[0].id}/like`);
    await post(`/api/posts/${created[0].id}/comments`, { name: "Diya", text: "Adding this to my list!" });

    const page = await newPage();
    await page.goto(base);
    await page.waitForSelector(".post");
    await page.click("text=+ Share Experience");
    await page.click("text=Post"); // empty -> error from the server
    await shot(page, "p10-1-share-form-error", true);
    await page.fill("input[name=title]", "Weekend in Udaipur");
    await page.fill("input[name=place]", "Udaipur");
    await page.fill("input[name=author]", "Rudra");
    await page.fill("input[name=visitedOn]", "2026-09");
    await page.fill("textarea[name=story]", "Boat ride on Lake Pichola at sunset and the City Palace museum. Try the dal baati at a local dhaba.");
    await page.click("text=Post");
    await page.waitForSelector(".post:has-text('Udaipur')");
    const udaipur = page.locator(".post:has-text('Udaipur')");
    await udaipur.locator(".like").click();
    await udaipur.locator("input[placeholder=Name]").fill("Aarav");
    await udaipur.locator("input[placeholder^=Write]").fill("Which month is best to visit?");
    await udaipur.locator("text=Reply").click();
    await wait(400);
    await shot(page, "p10-2-feed", true);
    await page.fill("header input", "waterfall");
    await wait(500);
    await shot(page, "p10-3-search");

    const all = await (await fetch(`${base}/api/posts`)).json();
    const bad = await post("/api/posts", { title: "No story" });
    save("p10-console", proc.log);
    save("p10-api", `GET /api/posts  (newest first, 1 of ${all.length} shown)\n${json(all[0])}\n\nPOST /api/posts  {"title":"No story"}\n${json(bad)}`);
    proc.kill();
  },

  async p11() {
    const server = await serveStatic("p11-food/dist", 4111);
    const page = await newPage();
    await page.goto("http://localhost:4111/");
    await page.click("text=Recommend Food");
    await shot(page, "p11-1-veg-maintain", true);
    await page.selectOption("select[name=gender]", "female");
    await page.fill("input[name=age]", "45");
    await page.fill("input[name=weight]", "78");
    await page.fill("input[name=height]", "158");
    await page.selectOption("select[name=activity]", "light");
    await page.selectOption("select[name=goal]", "lose");
    await page.check("input[name=diabetic]");
    await page.click("text=Recommend Food");
    await shot(page, "p11-2-diabetic-weight-loss", true);
    await page.selectOption("select[name=gender]", "male");
    await page.fill("input[name=age]", "22");
    await page.fill("input[name=weight]", "65");
    await page.fill("input[name=height]", "178");
    await page.selectOption("select[name=activity]", "active");
    await page.selectOption("select[name=goal]", "gain");
    await page.selectOption("select[name=diet]", "nonveg");
    await page.uncheck("input[name=diabetic]");
    await page.click("text=Recommend Food");
    await shot(page, "p11-3-nonveg-muscle-gain", true);
    server.close();
  },
};

for (const [name, run] of Object.entries(practicals)) {
  if (only && name !== only) continue;
  process.stdout.write(`${name} ... `);
  await run();
  console.log("done");
}
await browser.close();
