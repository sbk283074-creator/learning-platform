/* Unit Practice Papers — progress, filtering and the per-question AI launcher.
   No framework, no build step. Progress lives in localStorage under one key per
   unit, so export/import is a single JSON object. */
(function () {
  "use strict";

  var KEY = "units-progress-v1";
  var state = load();
  var unit = document.body.getAttribute("data-unit") || "unit-1";
  var questions = [].slice.call(document.querySelectorAll(".uq"));
  var filter = "all";

  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      var o = raw ? JSON.parse(raw) : {};
      return (o && typeof o === "object") ? o : {};
    } catch (e) { return {}; }
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  }
  function doneSet() {
    if (!state[unit] || typeof state[unit] !== "object") state[unit] = {};
    return state[unit];
  }

  // ---------------------------------------------------------------- progress
  function refresh() {
    var d = doneSet(), n = 0;
    questions.forEach(function (q) {
      var id = q.getAttribute("data-q");
      var isDone = !!d[id];
      q.classList.toggle("udone", isDone);
      var b = q.querySelector(".udone-btn");
      if (b) {
        b.textContent = isDone ? "✓ Done" : "Mark done";
        b.classList.toggle("udone", isDone);
        b.setAttribute("aria-pressed", isDone ? "true" : "false");
      }
      if (isDone) n++;
    });
    var bar = document.querySelector(".uprogress .utrack i");
    var lab = document.querySelector(".uprogress .ucount");
    if (bar) bar.style.width = (questions.length ? (100 * n / questions.length) : 0) + "%";
    if (lab) lab.textContent = n + " / " + questions.length + " done";
  }

  function toggle(q) {
    var d = doneSet(), id = q.getAttribute("data-q");
    if (d[id]) delete d[id]; else d[id] = 1;
    save();
    refresh();
  }

  // ------------------------------------------------------------------ filter
  function applyFilter() {
    var d = doneSet();
    questions.forEach(function (q) {
      var hide = false;
      if (filter === "todo") hide = !!d[q.getAttribute("data-q")];
      else if (filter === "gdc") hide = q.getAttribute("data-gdc") !== "GDC REQUIRED";
      q.classList.toggle("uhide", hide);
    });
    document.querySelectorAll(".usection").forEach(function (s) {
      var vis = s.querySelectorAll(".uq:not(.uhide)").length;
      s.style.display = vis ? "" : "none";
    });
    document.querySelectorAll(".useg button").forEach(function (b) {
      b.classList.toggle("uon", b.getAttribute("data-filter") === filter);
    });
  }

  // ---------------------------------------------------------------------- AI
  function ask(q) {
    var id = q.getAttribute("data-q");
    var stem = q.querySelector(".ustem");
    var ctx = [];
    if (stem) ctx.push(stem.textContent.trim());
    q.querySelectorAll(".uparts > li").forEach(function (li) {
      var lab = li.querySelector(".ulab"), txt = li.querySelector(".utxt"), m = li.querySelector(".um");
      ctx.push("(" + (lab ? lab.textContent.trim() : "?") + ") " +
        (txt ? txt.textContent.trim() : "") + " [" + (m ? m.textContent.trim() : "") + " marks]");
    });
    var title = document.querySelector("h1");
    var ref = (title ? title.textContent.trim() : "Unit paper") + " · Question " + id;
    if (window.dpAI && typeof window.dpAI.open === "function") {
      window.dpAI.open({
        ref: ref,
        subject: "Math AA HL",
        context: ctx.join("\n"),
        prompt: "Give a full worked solution to every part of this question, with the reasoning shown.",
        display: "Full worked solution",
        autoSend: true
      });
    } else {
      alert("The AI assistant has not loaded yet. Reload the page and try again.");
    }
  }

  // ------------------------------------------------------------------ theme
  // The hub owns this preference: it stores it JSON-encoded under "dp.theme"
  // and sets data-theme on <html> (see assets/js/app.js).  Reading and writing
  // the same key is what makes a theme chosen here carry back to the hub.
  function paintTheme() {
    var b = document.querySelector(".utheme-btn");
    if (!b) return;
    b.textContent = document.documentElement.getAttribute("data-theme") === "dark" ? "\u2600" : "\u263D";
  }
  function toggleTheme() {
    var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try { localStorage.setItem("dp.theme", JSON.stringify(next)); } catch (e) {}
    paintTheme();
  }

  // ------------------------------------------------------------------ wiring
  document.addEventListener("click", function (e) {
    var t = e.target;
    if (!(t instanceof Element)) return;
    if (t.classList.contains("utheme-btn")) { toggleTheme(); return; }
    var q = t.closest ? t.closest(".uq") : null;
    if (t.classList.contains("udone-btn") && q) { toggle(q); return; }
    if (t.classList.contains("uaskai") && q) { ask(q); return; }
    if (t.classList.contains("ureset-btn")) {
      if (confirm("Clear the progress recorded for this unit?")) {
        state[unit] = {}; save(); refresh(); applyFilter();
      }
      return;
    }
    if (t.classList.contains("uprint-btn")) { window.print(); return; }
    var seg = t.closest ? t.closest(".useg button") : null;
    if (seg) { filter = seg.getAttribute("data-filter"); applyFilter(); }
  });

  refresh();
  applyFilter();
  paintTheme();
})();
