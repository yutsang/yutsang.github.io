(function () {
  "use strict";
  var app = document.getElementById("app");
  var D = null, cache = {};

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  // 雙語成對標記，由 site 的 CSS 按 html[lang] 顯示其中一邊
  function T(en, zh) { return '<span data-lang="en">' + esc(en) + '</span><span data-lang="zh">' + esc(zh) + "</span>"; }
  function pair(o) { return T(o.en, o.zh); }
  function chap(id) { return D.concepts[id]; }

  function chip(id) { var c = chap(id); return c ? '<a href="#/' + id + '">' + T(c.en, c.name) + "</a>" : ""; }

  function renderMd(md) {
    var math = [], code = [];
    function keep(list, item, tag) { return "@@" + tag + (list.push(item) - 1) + "@@"; }
    md = md.replace(/```[\s\S]*?```|`[^`\n]*`/g, function (m) { return keep(code, m, "C"); })
      .replace(/\$\$([\s\S]+?)\$\$/g, function (m, t) { return keep(math, [t, true], "M"); })
      .replace(/\$([^$\n]+?)\$/g, function (m, t) { return keep(math, [t, false], "M"); })
      .replace(/@@C(\d+)@@/g, function (m, i) { return code[i]; });
    var box = document.createElement("div");
    box.className = "article";
    box.innerHTML = marked.parse(md).replace(/@@M(\d+)@@/g, function (m, i) {
      return katex.renderToString(math[i][0], {displayMode: math[i][1], throwOnError: false, strict: "ignore"});
    });
    box.querySelectorAll("a").forEach(function (a) { if (/^https?:/.test(a.getAttribute("href") || "")) { a.target = "_blank"; a.rel = "noopener"; } });
    box.querySelectorAll("table").forEach(function (t) { var w = document.createElement("div"); w.className = "scroll"; t.replaceWith(w); w.append(t); });
    return box;
  }

  function indexView() {
    var h = '<div class="box"><h3>' + T("About these notes", "關於這些筆記") + "</h3><p>" +
      T("Most chapters were written with AI assistance from textbook knowledge and have not been checked line by line against the books. Chapters marked as adapted from a book follow an openly licensed source but are condensed and translated. Proofs are not formally verified. Check any theorem against the original before citing it. Chapter text is in Traditional Chinese.",
        "多數章節由 AI 協助、按教科書知識撰寫，沒有逐句對照原書。標明「改寫自」的章節對照開放授權的原書，但已濃縮和翻譯。證明沒有形式化驗證，引用任何定理前請回原書核對。") +
      "</p></div>";
    h += '<p class="lead"><a href="#/intro">' + T("Start here: how to use these notes →", "先讀：怎樣使用這套筆記 →") + "</a></p>";
    D.stages.forEach(function (s) {
      h += '<section class="stage"><h2>' + pair(s.title) + '</h2><p class="hint">' + pair(s.hint) + '</p><div class="list">';
      s.items.forEach(function (id) { var c = chap(id); h += '<a href="#/' + id + '"><div class="n">' + T(c.en, c.name) + '</div><div class="e">' + T(c.name, c.en) + "</div></a>"; });
      h += "</div></section>";
    });
    h += "<details><summary>" + T("Glossary", "詞彙表") + '</summary><dl class="gloss">' +
      D.glossary.map(function (g) { return "<dt>" + esc(g.en) + " " + esc(g.zh) + "</dt><dd>" + esc(g.desc) + "</dd>"; }).join("") + "</dl></details>";
    h += "<details><summary>" + T("Books to read alongside", "配合閱讀的書") + '</summary><ul class="books">' +
      D.books.map(function (b) { return '<li><a href="' + esc(b.url) + '" target="_blank" rel="noopener">' + esc(b.title) + '</a> <span class="lic">' + esc(b.lic) + "</span><br>" + esc(b.use) + "</li>"; }).join("") + "</ul></details>";
    app.innerHTML = h;
    document.title = "OR Study Notes - Yuu";
  }

  function licenceBlock(c) {
    if (!c.licence) return "";
    return '<div class="licence">' + T(c.licence.en, c.licence.zh) +
      ' <a href="' + esc(c.licence.url) + '" target="_blank" rel="noopener">' + esc(c.licence.name) + "</a></div>";
  }

  function chapterView(id) {
    var c = chap(id);
    if (!c) { app.innerHTML = '<p class="err">' + T("Chapter not found.", "找不到這一章。") + '</p><p><a href="#/">' + T("Back to index", "返回目錄") + "</a></p>"; return; }
    var at = D.order.indexOf(id);
    var prev = at > 0 ? D.order[at - 1] : null, next = at < D.order.length - 1 ? D.order[at + 1] : null;
    var after = D.order.filter(function (x) { return chap(x).prereq.indexOf(id) >= 0; });
    var stage = D.stages.filter(function (s) { return s.items.indexOf(id) >= 0; })[0];
    var h = '<div class="crumbs"><a href="#/">' + T("All chapters", "全部章節") + "</a> · " + pair(stage.title) + "</div>";
    h += "<h1>" + T(c.en, c.name) + '</h1><div class="meta">' + T(c.name, c.en) + "</div>";
    h += '<div class="note-lang meta">Chapter text is in Traditional Chinese.</div>';
    app.innerHTML = h + '<p class="meta">…</p>';
    document.title = c.en + " - OR Study Notes - Yuu";
    function show(text) {
      var body = renderMd(text), heads = [].slice.call(body.querySelectorAll("h3"));
      var out = h;
      if (c.what) out += '<p class="lead">' + esc(c.what) + "</p>";
      app.innerHTML = out;
      if (heads.length >= 5) {
        var toc = document.createElement("div"); toc.className = "box";
        toc.innerHTML = "<h3>" + T("In this chapter", "本章目錄") + '</h3><div class="chips"></div>';
        heads.forEach(function (hd, i) { hd.id = "s" + i; var a = document.createElement("a"); a.href = "#/" + id; a.textContent = hd.textContent; a.onclick = function (e) { e.preventDefault(); hd.scrollIntoView({behavior: "smooth"}); }; toc.lastChild.appendChild(a); });
        app.appendChild(toc);
      }
      app.appendChild(body);
      var tail = document.createElement("div");
      tail.innerHTML = '<div class="pager">' +
        (prev ? '<a href="#/' + prev + '">‹ ' + T(chap(prev).en, chap(prev).name) + "</a>" : "<span></span>") +
        (next ? '<a href="#/' + next + '">' + T(chap(next).en, chap(next).name) + " ›</a>" : "<span></span>") + "</div>" +
        (c.prereq.length ? '<div class="box"><h3>' + T("Read first if this is hard", "看不懂的話先讀") + '</h3><div class="chips">' + c.prereq.map(chip).join("") + "</div></div>" : "") +
        (after.length ? '<div class="box"><h3>' + T("Continues in", "讀完可以接") + '</h3><div class="chips">' + after.map(chip).join("") + "</div></div>" : "") +
        licenceBlock(c);
      app.appendChild(tail);
    }
    if (cache[id]) return show(cache[id]);
    fetch("/notes/data/c/" + id + ".txt").then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (t) { cache[id] = t; show(t); })
      .catch(function (e) { app.insertAdjacentHTML("beforeend", '<p class="err">' + T("Could not load this chapter: ", "讀不到這一章：") + esc(e.message) + "</p>"); });
  }

  function route() {
    if (!D) return;
    var id = decodeURIComponent((location.hash || "").replace(/^#\/?/, ""));
    if (id) chapterView(id); else indexView();
    window.scrollTo(0, 0);
  }

  fetch("/notes/data/index.json").then(function (r) { return r.json(); })
    .then(function (j) { D = j; route(); window.addEventListener("hashchange", route); })
    .catch(function (e) { app.innerHTML = '<p class="err">' + esc(e.message) + "</p>"; });
})();
