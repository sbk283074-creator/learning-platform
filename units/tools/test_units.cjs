// Interaction test for the Unit Practice Papers space.
//
//   NODE_PATH=/Users/lucas.ma/.workbuddy-ai/binaries/node/workspace/node_modules \
//   node units/tools/test_units.cjs
//
// Drives the real page in the system Chrome: marks questions done, checks the
// counter and localStorage, exercises both filters, and confirms the source
// .docx link resolves.
//
// The last two checks are a regression pin.  On 2026-10-06 this page rendered
// 107 elements matching `.q` for 100 questions: the shared ai-widget.js emits
// `<span class="q">` for its quota chip, our stylesheet styled it, and
// querySelectorAll(".q") counted it -- so the progress counter and both filters
// were wrong.  No other gate could see it.  Every class this space owns is now
// prefixed `u-`, and these checks fail if a bare name ever comes back.
const { chromium } = require("playwright-core");
const path = require("path");

// Resolved from this file, not hard-coded, so the suite tests whichever copy of
// the space it was run from (the working tree, a worktree, a fresh clone).
const PAGE = "file://" + path.resolve(__dirname, "..", "unit-1.html");
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME });
  const page = await browser.newPage({ viewport: { width: 1180, height: 900 } });
  const problems = [];
  const ok = (cond, msg) => { if (!cond) problems.push(msg); console.log((cond ? "  ok   " : "  FAIL ") + msg); };

  // Any uncaught error fails the suite.  This is not belt-and-braces: the
  // 2026-10-06 class rename turned `document.body` into `document.unote-body`,
  // which is valid SYNTAX (subtraction) and so passed `node --check` while
  // throwing at load and killing every click handler on the page.  Only a
  // runtime error hook sees that.
  const errs = [];
  page.on("pageerror", e => errs.push("pageerror: " + e.message));
  page.on("console", m => { if (m.type() === "error") errs.push("console: " + m.text()); });

  await page.goto(PAGE, { waitUntil: "load" });
  await page.waitForTimeout(1500);

  ok(errs.length === 0, `the page loads without an uncaught error (${errs.join(" | ") || "none"})`);

  // --- structure
  const nQ = await page.locator(".uq").count();
  ok(nQ === 100, `100 question cards rendered (found ${nQ})`);
  const nS = await page.locator(".usection").count();
  ok(nS === 5, `5 sections rendered (found ${nS})`);
  const marks = await page.locator(".uq-head .umarks").allTextContents();
  ok(marks.length === 100, `every card carries a marks badge (${marks.length})`);
  const gdc = await page.locator(".uq-head .ugdc").count();
  ok(gdc === 100, `every card carries a GDC badge (${gdc})`);

  // the marks badges must sum to the total the paper states
  const sum = marks.reduce((a, t) => a + parseInt(t.replace(/\D/g, ""), 10), 0);
  ok(sum === 1206, `marks badges sum to 1206 (got ${sum})`);

  // --- progress
  await page.locator('.uq[data-q="1"] .udone-btn').click();
  await page.locator('.uq[data-q="2"] .udone-btn').click();
  await page.waitForTimeout(150);
  let count = await page.locator(".uprogress .ucount").textContent();
  ok(/2\s*\/\s*100/.test(count), `counter reads 2 / 100 (reads "${count.trim()}")`);
  const stored = await page.evaluate(() => localStorage.getItem("units-progress-v1"));
  ok(stored && JSON.parse(stored)["unit-1"] && JSON.parse(stored)["unit-1"]["1"] === 1,
     "progress is written to localStorage under unit-1");

  // --- filter: still to do
  await page.locator('.useg button[data-filter="todo"]').click();
  await page.waitForTimeout(150);
  let visible = await page.locator(".uq:not(.uhide)").count();
  ok(visible === 98, `"Still to do" hides the 2 done questions (${visible} visible)`);

  // --- filter: GDC required
  await page.locator('.useg button[data-filter="gdc"]').click();
  await page.waitForTimeout(150);
  visible = await page.locator(".uq:not(.uhide)").count();
  const expected = await page.locator('.uq[data-gdc="GDC REQUIRED"]').count();
  ok(visible === expected, `"GDC required" shows exactly the flagged ones (${visible} vs ${expected})`);

  // --- back to all
  await page.locator('.useg button[data-filter="all"]').click();
  await page.waitForTimeout(150);
  visible = await page.locator(".uq:not(.uhide)").count();
  ok(visible === 100, `"All questions" restores every card (${visible})`);

  // --- the download is a real file
  const href = await page.locator(".actions a.ubtn.primary").getAttribute("href");
  ok(!!href && /\.docx$/.test(href), `the download link points at a .docx (${href})`);

  // --- maths actually rendered
  const mj = await page.locator("mjx-container").count();
  ok(mj > 200, `MathJax rendered the equations (${mj} containers)`);

  // --- regression pin: the shared widget's bare classes must not be ours
  //
  // The widget is allowed its own bare names -- the check is that OUR markup
  // never uses one, because a shared name means a shared stylesheet and a
  // shared querySelectorAll count.  "Ours" is every element inside our two
  // containers, which is unambiguous even while the widget is loaded.
  const collision = await page.evaluate(() => {
    const bare = ["q", "chip", "meta", "on", "sub", "top", "nm", "ic", "dot",
                  "off", "ok", "ref", "collapsed", "gear", "tlab"];
    const bad = [];
    document.querySelectorAll(".uwrap *, .utopbar *").forEach(el => {
      const hit = [...el.classList].filter(c => bare.includes(c));
      if (hit.length) bad.push(hit.join(",") + " on <" + el.tagName.toLowerCase() + ">");
    });
    return bad;
  });
  ok(collision.length === 0,
     `our markup uses no bare class of the shared widget (${collision.slice(0, 5).join("; ") || "none"})`);
  const widgetUp = await page.evaluate(() => document.querySelectorAll(".dp-ai-launch").length);
  ok(widgetUp > 0, `the shared widget really is loaded, so the check above means something (${widgetUp})`);

  // --- theme: the space must share the hub's preference, not invent its own
  //
  // "No flash" is an ordering property, not a behavioural one: the reader is
  // dark only if the theme is applied before the stylesheet is first used, so
  // the bootstrap script has to precede the <link>.  Checked statically.
  const src = require("fs").readFileSync(PAGE.replace("file://", ""), "utf8");
  ok(src.indexOf('localStorage.getItem("dp.theme")') > -1 &&
     src.indexOf('localStorage.getItem("dp.theme")') < src.indexOf('rel="stylesheet"'),
     "the theme bootstrap is inline and runs before the stylesheet (no white flash)");

  await page.evaluate(() => localStorage.removeItem("dp.theme"));
  await page.reload({ waitUntil: "load" });
  await page.waitForTimeout(1200);
  let th = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  ok(th !== "dark", `with no stored preference the page is light (data-theme=${th})`);

  await page.locator(".utheme-btn").click();
  await page.waitForTimeout(150);
  th = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  const storedTheme = await page.evaluate(() => localStorage.getItem("dp.theme"));
  ok(th === "dark", `the topbar toggle switches to dark (data-theme=${th})`);
  ok(storedTheme === '"dark"',
     `and writes the hub's own key, JSON-encoded (dp.theme=${storedTheme})`);

  await page.reload({ waitUntil: "load" });
  await page.waitForTimeout(1200);
  th = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  ok(th === "dark", `the choice survives a reload (data-theme=${th})`);

  await browser.close();
  console.log(problems.length ? `\n${problems.length} PROBLEM(S)` : "\nall checks passed");
  process.exit(problems.length ? 1 : 0);
})();
