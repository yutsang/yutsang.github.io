/* Recommendations tabs. The four sections are all in the HTML, so without this
   script every section shows and the tab links just jump down the page. */
(function () {
  "use strict";
  var nav = document.getElementById("rec-tabs");
  var wrap = document.getElementById("all");
  if (!nav || !wrap) return;

  var tabs = Array.prototype.slice.call(nav.querySelectorAll("[data-tab]"));
  var panels = Array.prototype.slice.call(wrap.querySelectorAll(".rec-panel"));
  var names = tabs.map(function (t) { return t.getAttribute("data-tab"); });
  var DEFAULT = "ai-tools";
  var LEGACY = { ai: "ai-tools", courses: "open-courses" };

  // Give the panels new ids once the script runs. Without it the browser
  // scrolls down to the section named in the URL hash after the page loads,
  // which hides the tab bar. The plain ids stay in the HTML for no-JS visitors.
  panels.forEach(function (p) { p.setAttribute("data-panel", p.id); p.id = "panel-" + p.id; });
  wrap.setAttribute("data-panel", "all");
  wrap.id = "panel-all";
  function panel(name) { return document.getElementById("panel-" + name); }

  nav.setAttribute("role", "tablist");
  tabs.forEach(function (t) {
    var n = t.getAttribute("data-tab");
    t.id = "tab-" + n;
    t.setAttribute("role", "tab");
    t.setAttribute("aria-controls", "panel-" + n);
  });

  function fromHash() {
    var h = "";
    try { h = decodeURIComponent(location.hash.slice(1)).toLowerCase(); } catch (e) {}
    if (LEGACY[h]) h = LEGACY[h];
    return names.indexOf(h) !== -1 ? h : null;
  }

  function show(name) {
    tabs.forEach(function (t) {
      var on = t.getAttribute("data-tab") === name;
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
    });
    var all = name === "all";
    wrap.removeAttribute("role");
    wrap.removeAttribute("aria-labelledby");
    panels.forEach(function (p) {
      p.hidden = !all && p.getAttribute("data-panel") !== name;
      p.removeAttribute("role");
      p.removeAttribute("aria-labelledby");
    });
    var active = panel(name);
    active.setAttribute("role", "tabpanel");
    active.setAttribute("aria-labelledby", "tab-" + name);
  }

  function setHash(name, replace) {
    var url = location.pathname + location.search + "#" + name;
    try { history[replace ? "replaceState" : "pushState"](null, "", url); } catch (e) {}
  }

  nav.addEventListener("click", function (ev) {
    var t = ev.target.closest("[data-tab]");
    if (!t) return;
    ev.preventDefault();
    var n = t.getAttribute("data-tab");
    show(n);
    if (fromHash() !== n) setHash(n, false);
  });

  nav.addEventListener("keydown", function (ev) {
    var t = ev.target.closest("[data-tab]");
    if (!t) return;
    var i = tabs.indexOf(t), j = -1;
    if (ev.key === "ArrowRight") j = (i + 1) % tabs.length;
    else if (ev.key === "ArrowLeft") j = (i - 1 + tabs.length) % tabs.length;
    else if (ev.key === "Home") j = 0;
    else if (ev.key === "End") j = tabs.length - 1;
    if (j < 0) return;
    ev.preventDefault();
    tabs[j].focus();
    var n = tabs[j].getAttribute("data-tab");
    show(n);
    setHash(n, true);
  });

  function sync() { show(fromHash() || DEFAULT); }
  window.addEventListener("popstate", sync);
  window.addEventListener("hashchange", sync);

  show(fromHash() || DEFAULT);
})();
