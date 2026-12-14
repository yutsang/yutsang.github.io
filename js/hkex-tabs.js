/**
 * Tab switching and shared freshness bar for the combined HKEX data page
 * (/projects/hkex-data/). The three dashboards (CBBC, Stock Connect,
 * short-selling) are built by their own independent chart scripts, which
 * still each fetch their own JSON; this file only owns navigation between
 * them and the single "last updated" readout, since all three JSON files
 * are now committed together by one daily pipeline run.
 */
(function () {
  "use strict";

  var TABS = ["cbbc", "stock-connect", "short-selling", "market-pulse"];

  function activate(name) {
    if (TABS.indexOf(name) === -1) name = TABS[0];
    document.querySelectorAll(".hkex-tab").forEach(function (btn) {
      btn.classList.toggle("is-active", btn.getAttribute("data-tab") === name);
    });
    document.querySelectorAll(".hkex-panel").forEach(function (panel) {
      panel.hidden = panel.getAttribute("data-tab") !== name;
    });
    // Panels were sized at 0 width while hidden; let each chart re-measure.
    window.dispatchEvent(new Event("resize"));
  }

  document.querySelectorAll(".hkex-tab").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var name = btn.getAttribute("data-tab");
      activate(name);
      history.replaceState(null, "", "#" + name);
    });
  });

  activate((location.hash || "#" + TABS[0]).slice(1));

  /* ---------- shared freshness bar ---------- */

  // Hong Kong market holidays that fall on weekdays (YYYY-MM-DD): full-day closures only.
  // Half-day sessions (2027-02-05, 2027-12-24, 2027-12-31) trade and publish data as usual, so
  // they are not listed. Add each year's dates from HKEX's securities market holiday circular.
  // A weekday holiday missing from this list shows as "stale", and the wording says so.
  var HOLIDAYS = [
    "2026-12-25",
    "2027-01-01", "2027-02-08", "2027-02-09", "2027-03-26", "2027-03-29", "2027-04-05",
    "2027-05-13", "2027-06-09", "2027-07-01", "2027-09-16", "2027-10-01", "2027-10-08",
    "2027-12-27"
  ];

  function ms(s) { var p = s.split("-"); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  function shift(s, n) { return new Date(ms(s) + n * 864e5).toISOString().slice(0, 10); }
  function isWeekend(s) { var w = new Date(ms(s)).getUTCDay(); return w === 0 || w === 6; }
  function isClosed(s) { return isWeekend(s) || HOLIDAYS.indexOf(s) !== -1; }
  function prevTradingDay(s) { var d = shift(s, -1); while (isClosed(d)) d = shift(d, -1); return d; }

  // `now` is a Date whose UTC fields hold Hong Kong time (UTC+8).
  function freshnessState(dataDate, now) {
    var today = now.toISOString().slice(0, 10);
    var hm = now.getUTCHours() * 100 + now.getUTCMinutes();
    var tradingToday = !isClosed(today);
    // During the session the figures are still the previous finished day's. Say "market hours" only
    // when the data really is that recent; otherwise fall through to the stale checks below.
    if (tradingToday && hm >= 930 && hm <= 1610 && dataDate && dataDate >= prevTradingDay(today)) return "live";
    // The newest session that has finished by now.
    var expected = tradingToday && hm > 1610 ? today : prevTradingDay(today);
    if (dataDate && dataDate >= expected) {
      if (tradingToday) return "fresh";
      return isWeekend(today) ? "weekend" : "holiday";
    }
    // One session behind is normal for up to a day after the close, while the pipeline catches up.
    var closeAt = ms(expected) + (16 * 60 + 10) * 6e4;
    if (dataDate && dataDate >= prevTradingDay(expected) && now.getTime() - closeAt < 864e5) return "pending";
    return "stale";
  }

  // The status line shows one of three things: waiting, the data date, or a failure notice.
  function setMeta(name) {
    ["wait", "ok", "fail"].forEach(function (k) {
      var el = document.getElementById("hkex-meta-" + k);
      if (el) el.hidden = k !== name;
    });
  }

  function loadFreshness(bust) {
    return fetch("/data/shortselling-latest.json" + (bust ? "?t=" + Date.now() : ""))
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) {
        document.querySelectorAll(".hkex-asof").forEach(function (el) { el.textContent = d.date || "unknown"; });
        document.querySelectorAll(".hkex-generated").forEach(function (el) {
          el.textContent = (d.generated || "unknown").replace(" UTC", "");
        });
        setMeta("ok");
        var stateName = freshnessState(d.date, new Date(Date.now() + 8 * 36e5));
        ["live", "fresh", "pending", "weekend", "holiday", "stale"].forEach(function (s) {
          var el = document.getElementById("hkex-state-" + s);
          if (el) el.hidden = s !== stateName;
        });
      });
  }

  loadFreshness(false).catch(function () { setMeta("fail"); });

  var rb = document.getElementById("hkex-refresh");
  if (rb) rb.addEventListener("click", function () {
    rb.disabled = true;
    window.dispatchEvent(new Event("hkex:refresh-all"));   // each chart module re-fetches + redraws
    loadFreshness(true).catch(function () {}).then(function () {
      setTimeout(function () { rb.disabled = false; }, 600);
    });
  });
})();
