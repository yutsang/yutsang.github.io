/* v2 pages: filter chips and the home-page CBBC chart. Language toggling lives in js/i18n.js. */
(function () {
  "use strict";
  var html = document.documentElement;

  // ---- Filter chips (Writing, Projects) ----
  var chips = document.getElementById("chips");
  if (chips) {
    var apply = function (f) {
      var shown = 0;
      document.querySelectorAll("#list [data-tags]").forEach(function (it) {
        var ok = !f || it.getAttribute("data-tags").split(/\s+/).indexOf(f) !== -1;
        it.hidden = !ok;
        if (ok) shown++;
      });
      document.querySelectorAll("#list .year").forEach(function (y) {
        var n = y.nextElementSibling, any = false;
        while (n && !n.classList.contains("year")) { if (!n.hidden) any = true; n = n.nextElementSibling; }
        y.hidden = !any;
      });
      var em = document.getElementById("empty");
      if (em) em.hidden = shown > 0;
    };
    var select = function (f) {
      chips.querySelectorAll(".chip").forEach(function (c) {
        c.setAttribute("aria-pressed", c.getAttribute("data-f") === f ? "true" : "false");
      });
      apply(f);
    };
    chips.addEventListener("click", function (ev) {
      var b = ev.target.closest(".chip");
      if (!b) return;
      var f = b.getAttribute("data-f");
      select(f);
      try { history.replaceState(null, "", f ? "#" + f : location.pathname); } catch (e) {}
    });
    var initial = decodeURIComponent(location.hash.slice(1)).toLowerCase();
    if (initial && chips.querySelector('.chip[data-f="' + initial.replace(/"/g, "") + '"]')) select(initial);
  }

  // ---- CBBC chart (home) ----
  var svg = document.getElementById("cbbc");
  if (!svg) return;
  var NS = "http://www.w3.org/2000/svg";
  var fmt = function (n) { return Math.round(n).toLocaleString("en-US"); };
  var MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  var D = null;

  function el(t, a, txt) {
    var n = document.createElementNS(NS, t);
    for (var k in a) n.setAttribute(k, a[k]);
    if (txt != null) n.textContent = txt;
    svg.appendChild(n);
    return n;
  }

  function prepare(json) {
    var u = json && json.underlyings && json.underlyings.HSI;
    if (!u || !u.buckets || !u.spot) return null;
    var step = 200, span = 3200, spot = u.spot;
    var lo = Math.floor((spot - span) / step) * step;
    var hi = Math.ceil((spot + span) / step) * step;
    var bins = {};
    u.buckets.forEach(function (b) {
      var lv = b[0];
      if (lv < lo || lv >= hi) return;
      var k = Math.floor(lv / step) * step;
      bins[k] = bins[k] || [k, 0, 0];
      bins[k][1] += b[1] || 0;
      bins[k][2] += b[2] || 0;
    });
    var rows = [];
    for (var v = lo; v < hi; v += step) rows.push(bins[v] || [v, 0, 0]);
    var date = null, m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})/.exec(json.updated || "");
    if (m) date = { d: +m[1], m: +m[2], y: +m[3] };
    return { spot: spot, step: step, lo: lo, hi: hi, rows: rows, date: date };
  }

  function texts() {
    var below = D.rows.filter(function (r) { return r[0] + D.step <= D.spot; });
    if (!below.length) return;
    var pk = below.reduce(function (a, b) { return b[1] > a[1] ? b : a; });
    var gap = Math.max(100, Math.round((D.spot - (pk[0] + D.step / 2)) / 100) * 100);
    var t = document.getElementById("cbbc-title");
    var when = D.date ? D.date.d + " " + MON[D.date.m - 1] + " " + D.date.y + ": " : "";
    if (t) t.textContent = when + "Hang Seng bull contracts are stacked about " + fmt(gap) + " points below the index";
    var s = document.getElementById("cbbc-date");
    if (s && D.date) s.textContent = D.date.d + " " + MON[D.date.m - 1] + " " + D.date.y;
    var tx = document.getElementById("cbbc-text");
    if (tx) {
      var above = D.rows.filter(function (r) { return r[0] >= D.spot; });
      var span = function (r) { return fmt(r[0]) + " to " + fmt(r[0] + D.step); };
      var msg = "Text version" + (D.date ? ", " + D.date.d + " " + MON[D.date.m - 1] + " " + D.date.y : "") + ": the Hang Seng Index was at " + fmt(D.spot) + ". The largest stack of bull contracts, " + fmt(pk[1]) + " units, had call levels from " + span(pk) + ".";
      if (above.length) {
        var ap = above.reduce(function (a, b) { return b[2] > a[2] ? b : a; });
        if (ap[2]) msg += " The largest stack of bear contracts, " + fmt(ap[2]) + " units, had call levels from " + span(ap) + ".";
      }
      tx.textContent = msg;
    }
  }

  function draw() {
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    if (!D) return;
    var W = svg.clientWidth, H = svg.clientHeight;
    if (!W || !H) return;
    var pad = { l: 40, r: 4, t: 44, b: 30 };
    var rows = D.rows, lo = D.lo, hi = D.hi;
    var x = function (v) { return pad.l + (v - lo) / (hi - lo) * (W - pad.l - pad.r); };
    var max = Math.max.apply(null, rows.map(function (r) { return r[1] + r[2]; })) || 1;
    var y = function (v) { return (H - pad.b) - v / max * (H - pad.t - pad.b); };
    var bw = Math.max(2, x(lo + D.step) - x(lo) - 2);
    // Vertical axis: gridlines and tick labels, so bar heights can be read as units.
    var raw = max / 4, mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10)), step = mag;
    [1, 2, 2.5, 5, 10].some(function (m) { step = m * mag; return step >= raw; });
    var kfmt = function (n) { return n ? (n / 1000) + "k" : "0"; };
    for (var g = 0; g <= max; g += step) {
      el("line", { x1: pad.l, x2: W - pad.r, y1: y(g), y2: y(g), stroke: "var(--line)" });
      el("text", { x: pad.l - 6, y: y(g) + 4, "text-anchor": "end", "font-size": 12, fill: "var(--muted)" }, kfmt(g));
    }
    rows.forEach(function (r) {
      var v = r[1] + r[2];
      if (!v) return;
      el("rect", { x: x(r[0]) + 1, y: y(v), width: bw, height: (H - pad.b) - y(v), fill: r[1] >= r[2] ? "var(--ink)" : "var(--bear)" });
    });
    var sx = x(D.spot);
    el("line", { x1: sx, x2: sx, y1: pad.t - 22, y2: H - pad.b, stroke: "var(--ink)", "stroke-dasharray": "3 3" });
    el("text", { x: sx, y: pad.t - 28, "text-anchor": "middle", "font-size": 13, "font-weight": 700, fill: "var(--ink)" }, "HSI " + fmt(D.spot));
    var below = rows.filter(function (r) { return r[0] < D.spot; });
    var above = rows.filter(function (r) { return r[0] > D.spot; });
    var lab = function (r, v, txt, anchor, dx) {
      el("text", { x: x(r[0]) + bw / 2 + dx, y: y(v) - 8, "text-anchor": anchor, "font-size": 12.5, fill: "var(--soft)" }, txt);
    };
    if (below.length) {
      var bp = below.reduce(function (a, b) { return b[1] > a[1] ? b : a; });
      if (bp[1]) lab(bp, bp[1] + bp[2], "Bull peak " + fmt(bp[1]), "end", -6);
    }
    if (above.length) {
      var ap = above.reduce(function (a, b) { return b[2] > a[2] ? b : a; });
      if (ap[2]) lab(ap, ap[1] + ap[2], "Bear peak " + fmt(ap[2]), "start", 6);
    }
    var tick = W < 480 ? 2000 : 1000;
    for (var v = Math.ceil(lo / tick) * tick; v <= hi; v += tick) {
      el("text", { x: x(v), y: H - 10, "text-anchor": "middle", "font-size": 12, fill: "var(--muted)" }, fmt(v));
    }
  }

  fetch("/data/cbbc-latest.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (json) {
      D = prepare(json);
      if (!D) throw new Error("no HSI data");
      texts();
      draw();
      if (window.ResizeObserver) new ResizeObserver(draw).observe(svg);
      else window.addEventListener("resize", draw);
    })
    .catch(function () {
      var f = svg.closest("figure");
      if (f) f.hidden = true;
    });
})();
