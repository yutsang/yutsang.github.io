/* "2026 so far" section on /projects/hkex-data/.
   Everything shown is computed in the browser from the history files the daily pipeline writes
   to /data. Each row states the dates it really covers. Where a measure has no stored history,
   the row says so and no number is shown. Nothing here is estimated. */
(function () {
  var MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function d(iso) { var p = iso.split("-"); return +p[2] + " " + MON[+p[1] - 1] + " " + p[0]; }
  function n(x) { return Number(x).toLocaleString("en-GB"); }
  function pct(x) { return (x * 100).toFixed(1) + "%"; }
  function get(url) {
    return fetch(url).then(function (r) { if (!r.ok) throw new Error(url + " " + r.status); return r.json(); });
  }
  function pick(arr, f, high) {
    return arr.reduce(function (a, b) { return (high ? f(b) > f(a) : f(b) < f(a)) ? b : a; });
  }
  function row(tbody, measure, figure, covers, gap) {
    var tr = document.createElement("tr");
    var th = document.createElement("th"); th.scope = "row"; th.textContent = measure; tr.appendChild(th);
    var td1 = document.createElement("td"); td1.textContent = figure; if (gap) td1.className = "gap"; tr.appendChild(td1);
    var td2 = document.createElement("td"); td2.textContent = covers; tr.appendChild(td2);
    tbody.appendChild(tr);
  }
  var status = document.getElementById("hkex-year-status");
  var rows = document.getElementById("hkex-year-rows");
  if (!status || !rows) return;

  Promise.all([
    get("/data/shortselling-history.json"),
    get("/data/marketpulse-history.json"),
    get("/data/stockconnect-latest.json")
  ]).then(function (res) {
    var ss = res[0].filter(function (h) { return h.ratio > 0; });
    var mp = res[1].filter(function (h) { return h.decliners > 0; });
    var sc = res[2].southbound || {};
    var trend = sc.trend || [], days = res[2].trading_days || [];
    if (!ss.length || !mp.length) throw new Error("empty history");
    var ssFirst = ss[0].date, ssLast = ss[ss.length - 1].date;
    var mpFirst = mp[0].date, mpLast = mp[mp.length - 1].date;
    var ssCover = d(ssFirst) + " to " + d(ssLast) + " (" + ss.length + " trading days)";
    var mpCover = d(mpFirst) + " to " + d(mpLast) + " (" + mp.length + " trading days)";

    var ssHi = pick(ss, function (h) { return h.ratio; }, true);
    var ssLo = pick(ss, function (h) { return h.ratio; }, false);
    function adr(h) { return h.advancers / h.decliners; }
    var best = pick(mp, adr, true), worst = pick(mp, adr, false);
    function breadth(h) { return n(h.advancers) + " advancers, " + n(h.decliners) + " decliners"; }

    row(rows, "Southbound net buying, running total for the year", "Not available",
        "The pipeline keeps only the latest " + (trend.length || 28) + " trading days of Stock Connect data and stores no running total.", true);
    var sbSum = null;
    if (trend.length && days.length) {
      sbSum = trend.reduce(function (t, r) { return t + (+r[1]); }, 0);
      row(rows, "Southbound net buying, latest " + trend.length + " trading days", (sbSum >= 0 ? "+" : "") + (sbSum / 1000).toFixed(1) + " billion HKD",
          d(days[days.length - trend.length]) + " to " + d(days[days.length - 1]) + ". Not a year figure.");
    }
    row(rows, "Best breadth day (highest advancers to decliners)", breadth(best) + " on " + d(best.date), mpCover);
    row(rows, "Weakest breadth day (lowest advancers to decliners)", breadth(worst) + " on " + d(worst.date), mpCover);
    row(rows, "Short-selling ratio, highest day", pct(ssHi.ratio) + " on " + d(ssHi.date), ssCover);
    row(rows, "Short-selling ratio, lowest day", pct(ssLo.ratio) + " on " + d(ssLo.date), ssCover);
    row(rows, "CBBC mandatory call events", "Not available",
        "The pipeline records the event count for the latest day only and stores no history.", true);

    var text = "Between " + d(ssFirst) + " and " + d(ssLast) + ", the market short-selling ratio ranged from " +
      pct(ssLo.ratio) + " on " + d(ssLo.date) + " to " + pct(ssHi.ratio) + " on " + d(ssHi.date) + ". " +
      "Market breadth was weakest on " + d(worst.date) + " (" + breadth(worst) + ") and strongest on " + d(best.date) + " (" + breadth(best) + ").";
    if (sbSum !== null) {
      text += " Southbound Stock Connect net buying totalled " + (sbSum >= 0 ? "+" : "") + (sbSum / 1000).toFixed(1) +
        " billion HKD over the latest " + trend.length + " trading days.";
    }
    var t = document.getElementById("hkex-year-text"); t.textContent = text; t.hidden = false;

    var first = ssFirst < mpFirst ? ssFirst : mpFirst;
    var yearStart = first.slice(0, 4) + "-01-10";
    var g = document.getElementById("hkex-year-gaps");
    g.textContent = first > yearStart
      ? "This does not cover the whole calendar year. Short-selling and breadth history starts on " + d(first) +
        ", and no southbound running total or mandatory call event count has been stored, so those two rows are empty."
      : "Short-selling and breadth history starts on " + d(first) + ". No southbound running total or mandatory call event count has been stored, so those two rows are empty.";
    g.hidden = false;
    status.hidden = true;
    document.getElementById("hkex-year-scroll").hidden = false;
  }).catch(function () {
    status.textContent = "The history files did not load, so no year figures are shown. The files are in the data folder of this site's repository on GitHub.";
  });
})();
