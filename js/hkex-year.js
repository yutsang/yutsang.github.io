/* "2026 so far" section on /projects/hkex-data/.
   Everything shown is computed in the browser from the history files the daily pipeline writes
   to /data. Each row states the dates it really covers. Where a measure has no stored history,
   the row says so and no number is shown. Nothing here is estimated.
   Southbound total = HKEX's official monthly totals for finished months + the daily rows of
   any month not yet published. Mandatory calls = distinct CBBC with MCE=Y per last trading
   date in HKEX's monthly files (see scripts/build_cbbc_data.py). */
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

  function bn(x) { return (x >= 0 ? "+" : "") + (x / 1000).toFixed(1) + " billion HKD"; }
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  function mname(ym) { return MONTHS[+ym.split("-")[1] - 1]; }

  Promise.all([
    get("/data/shortselling-history.json"),
    get("/data/marketpulse-history.json"),
    get("/data/stockconnect-history.json"),
    get("/data/mce-history.json")
  ]).then(function (res) {
    var ss = res[0].filter(function (h) { return h.ratio > 0; });
    var mp = res[1].filter(function (h) { return h.decliners > 0; });
    var scMonths = res[2].months || [], scDays = res[2].days || [];
    var mce = res[3].days || [];
    if (!ss.length || !mp.length) throw new Error("empty history");
    var year = ss[ss.length - 1].date.slice(0, 4);
    mce = mce.filter(function (r) { return r[0].slice(0, 4) === year; });
    scMonths = scMonths.filter(function (r) { return r[0].slice(0, 4) === year; });
    scDays = scDays.filter(function (r) { return r[0].slice(0, 4) === year; });

    var ssFirst = ss[0].date, ssLast = ss[ss.length - 1].date;
    var mpFirst = mp[0].date, mpLast = mp[mp.length - 1].date;
    var ssCover = d(ssFirst) + " to " + d(ssLast) + " (" + ss.length + " trading days)";
    var mpCover = d(mpFirst) + " to " + d(mpLast) + " (" + mp.length + " trading days)";

    var ssHi = pick(ss, function (h) { return h.ratio; }, true);
    var ssLo = pick(ss, function (h) { return h.ratio; }, false);
    function adr(h) { return h.advancers / h.decliners; }
    var best = pick(mp, adr, true), worst = pick(mp, adr, false);
    function breadth(h) { return n(h.advancers) + " advancers, " + n(h.decliners) + " decliners"; }

    // southbound: official monthly totals plus daily rows for months not yet published
    // a day HKEX published blank is stored as derived (monthly total minus the other days);
    // it only matters here for a month whose own monthly total is not out yet
    var scDerived = (res[2].derived || []).filter(function (r) { return r[0].slice(0, 4) === year; });
    var sbKnown = {}; scMonths.forEach(function (r) { sbKnown[r[0]] = true; });
    var sbTail = scDays.concat(scDerived).filter(function (r) { return !sbKnown[r[0].slice(0, 7)]; })
      .sort(function (a, b) { return a[0] < b[0] ? -1 : 1; });
    var sbTotal = null, sbCover = "", sbFirst = "";
    if (scMonths.length || sbTail.length) {
      sbTotal = scMonths.reduce(function (t, r) { return t + (+r[1]); }, 0) + sbTail.reduce(function (t, r) { return t + (+r[1]); }, 0);
      sbFirst = scMonths.length ? scMonths[0][0] + "-01" : sbTail[0][0];
      var parts = [];
      if (scMonths.length) {
        var m0 = scMonths[0][0], m1 = scMonths[scMonths.length - 1][0];
        parts.push((m0 === m1 ? mname(m0) : mname(m0) + " to " + mname(m1)) + " from HKEX's monthly totals (" + scMonths.length + " months)");
      }
      if (sbTail.length) {
        parts.push(d(sbTail[0][0]) + " to " + d(sbTail[sbTail.length - 1][0]) + " from the daily files (" + sbTail.length + " trading days)");
      }
      sbCover = parts.join(", then ");
    }
    if (sbTotal !== null) {
      row(rows, "Southbound net buying, total for the year", bn(sbTotal), sbCover);
    } else {
      row(rows, "Southbound net buying, total for the year", "Not available", "No Stock Connect history is stored.", true);
    }

    row(rows, "Best breadth day (highest advancers to decliners)", breadth(best) + " on " + d(best.date), mpCover);
    row(rows, "Weakest breadth day (lowest advancers to decliners)", breadth(worst) + " on " + d(worst.date), mpCover);
    row(rows, "Short-selling ratio, highest day", pct(ssHi.ratio) + " on " + d(ssHi.date), ssCover);
    row(rows, "Short-selling ratio, lowest day", pct(ssLo.ratio) + " on " + d(ssLo.date), ssCover);

    var mceTotal = null, mceBusy = null, mceCover = "";
    if (mce.length) {
      mceTotal = mce.reduce(function (t, r) { return t + (+r[1]); }, 0);
      mceBusy = mce.reduce(function (a, b) { return b[1] > a[1] ? b : a; });
      mceCover = d(mce[0][0]) + " to " + d(mce[mce.length - 1][0]) + " (" + mce.length + " trading days)";
      row(rows, "CBBC mandatory call events, total for the year", n(mceTotal), mceCover);
      row(rows, "CBBC mandatory call events, busiest day", n(mceBusy[1]) + " on " + d(mceBusy[0]), mceCover);
    } else {
      row(rows, "CBBC mandatory call events", "Not available", "No event history is stored.", true);
    }

    var text = "From " + d(ssFirst) + " to " + d(ssLast) + ", the market short-selling ratio ranged from " +
      pct(ssLo.ratio) + " on " + d(ssLo.date) + " to " + pct(ssHi.ratio) + " on " + d(ssHi.date) + ". " +
      "Market breadth was weakest on " + d(worst.date) + " (" + breadth(worst) + ") and strongest on " + d(best.date) + " (" + breadth(best) + ").";
    if (sbTotal !== null) {
      text += " Southbound Stock Connect net buying totalled " + bn(sbTotal) + " over the period in the table.";
    }
    if (mceTotal !== null) {
      text += " " + n(mceTotal) + " CBBC were called, with the busiest day on " + d(mceBusy[0]) + " (" + n(mceBusy[1]) + ").";
    }
    var t = document.getElementById("hkex-year-text"); t.textContent = text; t.hidden = false;

    // gap note: say which series do not reach back to the start of the year
    var yearStart = year + "-01-10";
    var short = [];
    if (ssFirst > yearStart) short.push("short-selling history starts on " + d(ssFirst));
    if (mpFirst > yearStart) short.push("breadth history starts on " + d(mpFirst));
    if (sbTotal !== null && sbFirst > yearStart) short.push("the southbound total starts on " + d(sbFirst));
    if (mceTotal !== null && mce[0][0] > yearStart) short.push("the mandatory call count starts on " + d(mce[0][0]));
    var note = short.length
      ? "This does not cover the whole calendar year: " + short.join("; ") + "."
      : "Every row covers the calendar year from its first trading days.";
    if (sbTotal !== null) {
      note += " HKEX publishes daily Stock Connect files only from 20 May 2026, and a few of those are blank, so the southbound total uses HKEX's own monthly totals for finished months, which include every day.";
    }
    if (mceTotal !== null) {
      note += " Mandatory calls are counted from HKEX's monthly CBBC files (a CBBC marked MCE is called on its last trading date). Against the counts the live event list had recorded for 24 trading days (4 November to 4 December) the two were identical. On 11 December the live list was empty after the close while the monthly file shows 204, so the file figure is used.";
    }
    var g = document.getElementById("hkex-year-gaps");
    g.textContent = note;
    g.hidden = false;
    status.hidden = true;
    document.getElementById("hkex-year-scroll").hidden = false;
  }).catch(function () {
    status.textContent = "The history files did not load, so no year figures are shown. The files are in the data folder of this site's repository on GitHub.";
  });
})();
