---
layout: insight
title: "When to Use Playwright for Web Data"
title_zh: "哪些情況適合用 Playwright 擷取網頁數據"
date: 2026-04-10
tags: [Tutorial, Engineering]
permalink: /insights/playwright-scraping/
thumbnail: terminal
excerpt: "A comparison of ordinary HTTP requests and browser automation, with examples of when Playwright helps and when it adds unnecessary cost."
excerpt_zh: "比較一般 HTTP requests 與瀏覽器自動化，說明 Playwright 適用的情況，以及何時只會增加成本。"
---

<div data-lang="en" markdown="1">

## The era when scraping meant `requests.get`

For about fifteen years, web scraping in Python had a standard shape. You imported `requests`, sent a GET, handed the HTML to BeautifulSoup, looped over the tags and pulled out the fields. Every intro tutorial looks like this:

```python
import requests
from bs4 import BeautifulSoup

r = requests.get("https://example.com/listings")
soup = BeautifulSoup(r.text, "html.parser")
for card in soup.select(".listing-card"):
    print(card.select_one(".title").text, card.select_one(".price").text)
```

It worked because the early web was mostly HTML built from templates on the server. The bytes that came back over the socket were the bytes you saw in the browser, so scraping meant pulling text out of a fixed page.

By 2026 that web has mostly gone. Three things broke the old recipe:

1. **JavaScript-rendered content.** The HTML that `requests` gets back is often an empty shell, a `<div id="root"></div>` plus a JavaScript bundle. The real data arrives later over XHR or is drawn by a client-side framework after the page loads.
2. **Serious bot protection.** Cloudflare, Akamai, DataDome, PerimeterX, and hCaptcha now sit in front of most commercial sites. They fingerprint your TLS handshake, your TCP stack, your HTTP/2 frame ordering, your headers, your mouse movements, and your JavaScript runtime *before* they decide whether to serve you a real page.
3. **Infinite scroll, hidden APIs, and hydration.** The "click to load more" button replaced pagination. Data loads lazily as you scroll. Some of it lives in a hydration JSON blob, some in a GraphQL call, some in a server component stream.

You can still scrape a Wikipedia page with `requests`. You cannot scrape most of the modern web that way.

## Enter Playwright

[Playwright](https://playwright.dev/) is Microsoft's browser automation library, built by the engineers who had earlier made Puppeteer at Google. In Python, [`playwright`](https://playwright.dev/python/) has become the default for anything beyond trivial scraping. It turns the old problem around. Instead of pretending to be a browser by faking headers, cookies, TLS fingerprints and JavaScript execution, you drive a real browser from code and read what a user would see.

A working Playwright scrape looks like this:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://example.com/listings", wait_until="networkidle")
    page.get_by_role("button", name="Accept cookies").click()

    for _ in range(5):
        page.keyboard.press("End")
        page.wait_for_timeout(600)

    cards = page.locator(".listing-card")
    for i in range(cards.count()):
        title = cards.nth(i).locator(".title").inner_text()
        price = cards.nth(i).locator(".price").inner_text()
        print(title, price)

    browser.close()
```

Everything that broke with `requests` now works. The JavaScript runs, cookies are handled, and scrolling to load more is a real scroll. Content that appears after hydration is there because the page really hydrated. The locator API finds elements by what the user sees (text, role, label), so a redesign that renames CSS classes doesn't break it.

## What Playwright actually changed

Selenium could do most of this, and people used it for years. Playwright became the default for practical reasons.

### 1. Auto-waiting

In Selenium, most flaky runs came from `time.sleep(3)` hacks that waited for elements to appear. Playwright's locators wait on their own: `page.locator(".price").inner_text()` blocks until the element is attached to the DOM, visible, stable and enabled. That one design choice removes most of the "works on my machine" failures of older browser automation.

### 2. A locator API designed for reality

Playwright's [user-facing locators](https://playwright.dev/python/docs/locators) (`get_by_role`, `get_by_label`, `get_by_text`, `get_by_placeholder`) rely on accessibility attributes instead of CSS selectors. Your scraper survives a redesign that turns `div.price-v2-new` into `span.listing__price`, because the text and role stay the same. For scrapers that run for months, that saves a lot of maintenance.

### 3. Native request interception

You can intercept every network request the page makes. Read XHR responses as JSON, block images and trackers to save bandwidth, or replay requests with changed headers:

```python
page.route("**/api/listings*", lambda route: route.continue_())
page.on("response", lambda r: print(r.url) if "api/listings" in r.url else None)
```

This is often the biggest win. Instead of parsing rendered HTML, you watch the API calls the page makes to its own backend and read the JSON straight from the response. Underneath, most modern sites are a single-page app calling a REST or GraphQL backend, and Playwright hands you that backend on a plate.

### 4. Cross-browser, same API

The same Python code runs against Chromium, Firefox, and WebKit. WebKit support in particular is unusually good, which matters when a site's bot detector treats Chromium differently from Safari. Being able to say `p.webkit.launch()` and retry is sometimes the entire solution.

### 5. Codegen and trace viewer

`playwright codegen https://example.com` opens a real browser, records your clicks and writes the Python code for them. It is a good way to start a scraper: click through the page, read the generated code, then tidy it up. When something breaks, the [trace viewer](https://playwright.dev/python/docs/trace-viewer) shows a timeline of every action, network call, console message and DOM snapshot, which makes it a debugger for scrapers.

## The bot-protection arms race

Playwright makes scraping *possible* again. It does not make it *undetectable*. Scrape anything commercial and you will meet bot protection, so it helps to know how it works.

Modern bot protection stacks fingerprint three layers:

1. **Network layer.** TLS fingerprint (JA3/JA4), HTTP/2 frame order, TCP quirks. Plain `requests` is obvious because its TLS fingerprint is uniquely Python. Curl-impersonate ([`curl_cffi`](https://github.com/lexiforest/curl_cffi)) solves this at the HTTP level without a browser.
2. **Browser layer.** Does `navigator.webdriver` return true? Is `window.chrome` defined? Are there weird plugin arrays? Is the canvas/WebGL fingerprint consistent with a real Chrome install? Default Playwright fails several of these unless you patch them.
3. **Behaviour layer.** Mouse movement patterns, timing between clicks, scroll smoothness, typing cadence, whether you focus inputs before filling them. The most aggressive detectors work at this layer.

The tools people use in 2026 to get past these layers:

- **[playwright-stealth](https://github.com/AtuboDad/playwright_stealth) / [rebrowser-patches](https://github.com/rebrowser/rebrowser-patches)**. Patches for Playwright that hide the most obvious automation tells. Rebrowser is the more actively maintained of the two.
- **[undetected-chromedriver](https://github.com/ultrafunkamsterdam/undetected-chromedriver)**. Selenium-specific, but the patches it applies are instructive if you want to understand what "stealth" means.
- **[curl_cffi](https://github.com/lexiforest/curl_cffi)**. Impersonates Chrome's TLS fingerprint from plain Python, no browser needed. Useful for the large category of sites that fingerprint the network layer but don't actually need JS.
- **Residential proxies.** [Bright Data](https://brightdata.com/), [Oxylabs](https://oxylabs.io/), [Smartproxy](https://smartproxy.com/), [IPRoyal](https://iproyal.com/). Expensive, but hard to avoid at scale, because protected sites block datacentre IPs at once.
- **CAPTCHA solvers.** [2Captcha](https://2captcha.com/), [Anti-Captcha](https://anti-captcha.com/), [CapSolver](https://www.capsolver.com/). They pay people to solve CAPTCHAs for you through an API, which is sometimes the cheapest route.

A word on ethics and law. Whether bypassing bot protection is legal depends on the jurisdiction, the terms of service, what you do with the data, and whether the pages are public or behind a login. US courts have so far been more tolerant of logged-out scraping of public pages. In *hiQ v. LinkedIn* the Ninth Circuit held that scraping public profiles likely doesn't violate the CFAA, yet hiQ still lost for breaching LinkedIn's user agreement and settled in 2022. In *Meta v. Bright Data* (2024) a district court found that Meta's terms didn't cover logged-off scraping of public data, a ruling tied to Meta's wording. Both are US cases and neither is a licence to scrape anything. `robots.txt` is a request to crawlers, and [RFC 9309](https://datatracker.ietf.org/doc/html/rfc9309) says in so many words that it is not a form of access authorization. Ignoring it carries no legal safe harbour, and a good-faith argument gets harder to make once you've worked around a site's explicit blocks with stealth patches or CAPTCHA solvers. Personal data needs its own thought: Hong Kong's privacy regulator joined other regulators in a [2023 statement](https://www.pcpd.org.hk/english/news_events/media_statements/files/IEWGDataScraping.pdf) that publicly accessible personal data is still protected, so collecting people's profiles is a different matter from collecting prices. None of this is legal advice. My rules: **check `robots.txt` and the terms before you start, rate-limit yourself, identify your bot honestly when you can, stay out of anything behind a login, and don't scrape anything you couldn't defend in front of a judge.**

## Tools built on top of Playwright

Since 2025 many people have stopped writing raw Playwright and use tools built on top of it instead. Four are worth knowing.

### Crawl4AI

[Crawl4AI](https://github.com/unclecode/crawl4ai) is built for LLM pipelines. It runs Playwright underneath and outputs clean Markdown ready for a language model. It copes with JavaScript-heavy pages, extracts with CSS, XPath or an LLM, and processes pages in batches. If the goal is "get the content of these 500 URLs into an LLM", it saves a lot of boilerplate.

### Firecrawl

[Firecrawl](https://www.firecrawl.dev/) is a hosted service that takes a URL and returns Markdown or structured data. It runs the browsers, cleans the pages and handles rate limits for you, so it suits anyone who would rather not run browsers. Its API is simple enough that many LLM agents use it as their default scraping backend.

### ScrapeGraphAI

[ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai) lets you describe what you want to scrape in natural language and uses an LLM to work out the selectors and extraction logic. The results are sometimes magical and sometimes expensive, and it is rarely the cheapest option at scale. For a one-off research scrape, though, nothing gets you from "I want this data" to "I have this data" faster.

### Browser-use and agent-driven scraping

[browser-use](https://github.com/browser-use/browser-use) pairs Playwright with an LLM that *decides what to click*. You describe the task ("find the price of this product on each of these five retailers") and the agent drives the browser itself. [Steel](https://www.steel.dev/) and [Browserbase](https://www.browserbase.com/) host the browsers that agents like this run in. With these tools scraping becomes a prompting task instead of a coding task, and this is where scraping and agents meet.

## How this changes my workflow

This is how I scrape in April 2026:

1. **Inspect the site first.** Open DevTools, watch the Network tab and find the XHR or GraphQL calls. If the data already arrives as JSON, leave the rendered HTML alone and call the API directly. When this works it is still the fastest and most reliable approach.
2. **If the API is guarded or obfuscated, reach for Playwright.** Use `playwright codegen` to get started, then clean it up. Prefer request interception over HTML parsing when you can.
3. **Measure bot defences before investing.** A two-minute check with default Playwright tells you whether the site blocks you immediately. If yes, decide whether it's worth the stealth/proxy investment or whether to find another source.
4. **For structured "get content into LLM" tasks, skip Playwright and use Crawl4AI or Firecrawl.** The time saved is worth it. I use raw Playwright only when I need fine control.
5. **Cache everything.** Write the raw HTML to disk before parsing. Then a change to the parser never means hitting the site again, which saves your time and their bandwidth.
6. **Write the parser as a pure function.** `parse_listing(html) -> Listing`. Test it with the cached HTML. Of everything on this list, this does the most to make a scraper reliable.
7. **Monitor in production.** Scrapers decay. Add alerts for "zero results returned", "parse error rate > 1%" and "average fields per record dropped". Sites get redesigned, and without alerts your scraper quietly starts returning empty records.

## Where this goes next

Two things I'd bet on for the next 12 months:

**The browser becomes the agent's universal tool.** Most agent frameworks now ship a browser tool, usually built on Playwright, because a browser reaches any website without an API, a partnership or a reverse-engineered protocol. As agents follow instructions better, "find this for me" becomes the normal way to use the many sites that have no proper API.

**Bot protection gets much harder, and LLM-driven scrapers get through anyway.** Detectors are now very good at spotting scripted automation. They are worse at spotting something that pauses and clicks like a person because a frontier model is deciding each step. The same progress that made scripted Playwright harder to hide made agent-driven browsing easier to hide.

`requests` plus BeautifulSoup will stay in use for documentation, Wikipedia, arXiv, government data and anything else served as static HTML. For the rest, the default is now Playwright, with one of the tools above on top when the goal is feeding content to an LLM instead of extracting exact fields.

## Further reading

- [Playwright for Python, official docs](https://playwright.dev/python/docs/intro): the only tutorial you actually need
- [Playwright best practices](https://playwright.dev/python/docs/best-practices): locator design, auto-waiting, trace viewer
- [ZenRows, The State of Web Scraping 2025](https://www.zenrows.com/blog/web-scraping-trends): vendor-branded but a good snapshot of the bot-detection landscape
- [Crawl4AI](https://github.com/unclecode/crawl4ai): LLM-optimised scraping on top of Playwright
- [Firecrawl](https://www.firecrawl.dev/): managed crawl-to-Markdown service
- [browser-use](https://github.com/browser-use/browser-use): agent-driven browser automation

</div>

<div data-lang="zh" markdown="1">

## 「爬蟲就是 `requests.get`」的那個時代

大約十五年來，Python 爬蟲都是同一個樣子。匯入 `requests`，發一個 GET，把 HTML 交給 BeautifulSoup，逐個標籤迴圈，把欄位抽出來。入門教學全部長這樣：

```python
import requests
from bs4 import BeautifulSoup

r = requests.get("https://example.com/listings")
soup = BeautifulSoup(r.text, "html.parser")
for card in soup.select(".listing-card"):
    print(card.select_one(".title").text, card.select_one(".price").text)
```

它行得通，因為早期的網頁大多是伺服器用模板 render 好的 HTML。從 socket 收到的 bytes，就是瀏覽器裏看到的 bytes，所以爬蟲只是從固定頁面抽取文字。

到了 2026 年，這樣的網頁已經所剩無幾。有三件事打破了舊方法。

1. **JavaScript 動態 render 的內容。** `requests` 拿回來的 HTML 多半只是一個空殼，即一個 `<div id="root"></div>` 加一包 JavaScript bundle。真正的數據要等頁面載入後經 XHR 取回，或由 client side 框架畫出來。
2. **認真的反爬蟲防護。** Cloudflare、Akamai、DataDome、PerimeterX、hCaptcha 現在守在大多數商業網站前面。決定給不給你真頁面之前，它們**先**為你的 TLS handshake、TCP 堆疊、HTTP/2 frame 次序、headers、滑鼠動作和 JavaScript runtime 做指紋辨識。
3. **無限滾動、隱藏 API、hydration。**「載入更多」按鈕取代了分頁，數據要等你往下滾才載入。有些在 hydration JSON 裏，有些來自 GraphQL 呼叫，有些在 server component stream 裏。

你還是可以用 `requests` 爬 Wikipedia。但現代 web 的大部分，你無法那樣爬。

## Playwright 登場

[Playwright](https://playwright.dev/) 是 Microsoft 的瀏覽器自動化 library，開發團隊正是早年在 Google 做 Puppeteer 的那批工程師。在 Python 世界，[`playwright`](https://playwright.dev/python/) 已經成為玩具級以外爬蟲的預設選擇。它把舊問題倒轉過來。以前要偽造 headers、cookies、TLS 指紋和 JS 執行來**假扮**瀏覽器，現在直接用程式驅動一個**真的**瀏覽器，讀取用戶會看到的畫面。

一段能跑的 Playwright 爬蟲像這樣：

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://example.com/listings", wait_until="networkidle")
    page.get_by_role("button", name="Accept cookies").click()

    for _ in range(5):
        page.keyboard.press("End")
        page.wait_for_timeout(600)

    cards = page.locator(".listing-card")
    for i in range(cards.count()):
        title = cards.nth(i).locator(".title").inner_text()
        price = cards.nth(i).locator(".price").inner_text()
        print(title, price)

    browser.close()
```

在 `requests` 上壞掉的東西，現在都 work 了。JavaScript 會跑，cookie 自動處理，往下滾載入更多是真的在滾。hydration 之後出現的內容看得到，因為頁面真的 hydrate 了。Locator API 按**用戶看到的東西**（文字、role、label）找元素，網站改版換了 CSS class 也不會壞。

## Playwright 真正改變了什麼

這些 Selenium 大多也做得到，大家也用了很多年。Playwright 成為預設，原因都很實際。

### 1. 自動等待（auto-waiting）

以前 Selenium 跑得不穩，多數源於用 `time.sleep(3)` 等元素出現的 hack。Playwright 的 locator 會自己等，`page.locator(".price").inner_text()` 會一直等到元素已接上 DOM、可見、穩定、可操作為止。單是這個設計，就消除了舊式瀏覽器自動化大部分「在我電腦上明明可以」的失敗。

### 2. 面向真實使用者的 locator API

Playwright 的[用戶導向 locator](https://playwright.dev/python/docs/locators)（`get_by_role`、`get_by_label`、`get_by_text`、`get_by_placeholder`）依靠無障礙屬性，不靠 CSS selector。網站把 `div.price-v2-new` 改成 `span.listing__price`，你的爬蟲照樣能用，因為文字和 role 沒變。要長期運作的爬蟲，可以省下大量維護功夫。

### 3. 原生請求攔截

你可以攔截頁面發出的每一個 network request，直接讀 XHR 的 JSON 回應，封鎖圖片和追蹤器節省頻寬，或者改了 header 再重發：

```python
page.route("**/api/listings*", lambda route: route.continue_())
page.on("response", lambda r: print(r.url) if "api/listings" in r.url else None)
```

最大的好處往往在這裏。與其解析 render 過的 HTML，不如看頁面怎樣呼叫自家後端的 API，直接從 response 讀 JSON。多數現代網站底下都是一個單頁 app 在呼叫 REST 或 GraphQL 後端，Playwright 等於把那個後端送到你面前。

### 4. 跨瀏覽器、同一套 API

同一段 Python 程式可以跑在 Chromium、Firefox、WebKit 上。WebKit 支援特別好，這件事在網站的反爬蟲對 Chromium 和 Safari 有不同行為時很重要。能寫一句 `p.webkit.launch()` 再試一次，有時候整個問題就解了。

### 5. Codegen 和 trace viewer

`playwright codegen https://example.com` 會開啟一個真瀏覽器，錄下你的點擊，再輸出對應的 Python 程式碼。用它起一個爬蟲很方便，點一遍頁面，讀生成的程式，再整理。出問題時，[trace viewer](https://playwright.dev/python/docs/trace-viewer) 會列出每個動作、網絡呼叫、console 訊息和 DOM 快照的時間軸，等於爬蟲專用的 debugger。

## 反爬蟲的軍備競賽

Playwright 令爬蟲**重新可行**，卻不會令你**隱形**。一開始爬商業網站，就會碰上反爬蟲機制，最好先知道它們怎樣運作。

現代反爬蟲在三層做指紋辨識：

1. **網絡層。** TLS 指紋（JA3/JA4）、HTTP/2 frame 順序、TCP 小細節。純 `requests` 很顯眼，因為它的 TLS 指紋就是 Python 獨有的。[`curl_cffi`](https://github.com/lexiforest/curl_cffi)（curl-impersonate 的 Python 綁定）不用瀏覽器，在 HTTP 層就能解決。
2. **瀏覽器層。** `navigator.webdriver` 回 true 嗎？`window.chrome` 有沒有定義？plugin 陣列是不是怪怪的？canvas / WebGL 指紋是不是一個真實 Chrome 安裝該有的？預設的 Playwright 在不打 patch 的情況下會在好幾項上露餡。
3. **行為層。** 滑鼠軌跡、點擊之間的時間、滾動的平滑度、打字節奏、你有沒有在填 input 之前先 focus。最進取的偵測器就在這一層。

2026 年大家用來繞過這幾層的工具如下。

- **[playwright-stealth](https://github.com/AtuboDad/playwright_stealth) / [rebrowser-patches](https://github.com/rebrowser/rebrowser-patches)**，Playwright 的 patch，隱藏最明顯的自動化特徵。兩者中 rebrowser 更新更積極。
- **[undetected-chromedriver](https://github.com/ultrafunkamsterdam/undetected-chromedriver)**，Selenium 專用，但如果你想搞懂「stealth」到底在做什麼，它打的 patch 是很好的教材。
- **[curl_cffi](https://github.com/lexiforest/curl_cffi)**，從純 Python 模擬 Chrome 的 TLS 指紋，不需要瀏覽器。對於「網路層指紋嚴、但其實不需要 JS」的那一大類網站很有用。
- **住宅代理（Residential proxies）。** [Bright Data](https://brightdata.com/)、[Oxylabs](https://oxylabs.io/)、[Smartproxy](https://smartproxy.com/)、[IPRoyal](https://iproyal.com/)。貴，但大規模爬有防護的網站就避不開，這些網站會立即封鎖 datacentre IP。
- **CAPTCHA 解題服務。** [2Captcha](https://2captcha.com/)、[Anti-Captcha](https://anti-captcha.com/)、[CapSolver](https://www.capsolver.com/)。它們安排真人透過 API 替你解 CAPTCHA，有時這是最便宜的做法。

說一下道德和法律。繞過反爬蟲是否合法，取決於司法管轄區、服務條款、數據用途，以及你存取的是公開頁面還是登入後的介面。美國法院至今對未登入、爬取公開頁面相對寬容。*hiQ v. LinkedIn* 一案，Ninth Circuit 認為爬取公開個人檔案大概不違反 CFAA，但 hiQ 仍因違反 LinkedIn 的用戶協議敗訴，2022 年和解。*Meta v. Bright Data*（2024）一案，地區法院認為 Meta 的條款管不到未登入狀態下爬取公開數據，裁決只針對 Meta 的條文寫法。兩者都是美國案例，也都不代表甚麼都可以爬。`robots.txt` 只是對爬蟲的請求，[RFC 9309](https://datatracker.ietf.org/doc/html/rfc9309) 明文寫著它不是一種存取授權。無視它沒有任何法律上的保障，而當你用 stealth patch 或 CAPTCHA 解題服務繞過網站的明確封鎖，要主張自己是善意行事只會更難。個人數據要另外考慮。香港的私隱專員公署與其他地區的監管機構在 [2023 年的聯合聲明](https://www.pcpd.org.hk/english/news_events/media_statements/files/IEWGDataScraping.pdf)中指出，公開可見的個人數據仍然受保護，所以爬取人的個人檔案和爬取商品價格是兩回事。以上不是法律意見。我的原則是**開始前先看 `robots.txt` 和服務條款、自我限速、能坦白說自己是 bot 時就坦白、不碰登入後的內容、不要爬你在法官面前辯護不了的東西。**

## 長在 Playwright 之上的新工具

2025 年起，很多人不再直接寫 Playwright，改用建在它上面的工具。以下四個值得認識。

### Crawl4AI

[Crawl4AI](https://github.com/unclecode/crawl4ai) 專為 LLM pipeline 而設。它底下用 Playwright，輸出乾淨、適合直接交給語言模型的 Markdown，處理得了大量 JS 的頁面，可以用 CSS、XPath 或 LLM 抽取內容，也能批次處理頁面。目標是「把這 500 個 URL 的內容放進 LLM」的話，它能省掉大量樣板程式。

### Firecrawl

[Firecrawl](https://www.firecrawl.dev/) 是託管服務，給它一個 URL，它就交回 Markdown 或結構化數據。瀏覽器、頁面清理和限速都由它負責，適合**不想自己跑瀏覽器**的人。它的 API 夠簡潔，很多 LLM agent 都把它當作預設的爬蟲後端。

### ScrapeGraphAI

[ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai) 讓你用自然語言描述想爬的東西，再用 LLM 來想 selector 和抽取邏輯。效果有時很神奇，有時很貴，大規模使用時也很少是最便宜的選擇。不過做一次性的研究爬蟲，由「我想要這些數據」到「我拿到這些數據」，沒有比它更快的路。

### Browser-use 與 agent 驅動的爬蟲

[browser-use](https://github.com/browser-use/browser-use) 把 Playwright 和一個**決定要點哪裏的 LLM** 接在一起。你描述任務（「在這五家零售商各找出這件商品的價錢」），agent 就自己驅動瀏覽器。[Steel](https://www.steel.dev/) 和 [Browserbase](https://www.browserbase.com/) 則負責託管這類 agent 用的瀏覽器。有了它們，爬蟲由寫程式變成寫提示，爬蟲和 agent 也在這裏會合。

## 我現在怎樣爬

以下是我在 2026 年 4 月實際的做法。

1. **先檢查網站。** 打開 DevTools，看 Network 分頁，找出 XHR 或 GraphQL 呼叫。如果數據已經以 JSON 傳送，就**別碰 render 後的 HTML**，直接呼叫 API。行得通的話，這仍然是最快、最可靠的做法。
2. **API 有保護或經過混淆，才動用 Playwright。** 先用 `playwright codegen` 起一版，再清理。能用請求攔截就不要硬解 HTML。
3. **投入之前先測反爬蟲強度。** 用預設 Playwright 試兩分鐘，就知道會不會一連上就遭封鎖。會的話，決定這個網站值不值得花 stealth 和 proxy 的成本，還是乾脆換一個數據來源。
4. **如果目的是「把內容餵進 LLM」，直接用 Crawl4AI 或 Firecrawl，不用自己寫 Playwright。** 省下的時間很值得。我只在需要精細控制時才用原始 Playwright。
5. **甚麼都快取。** 解析之前，先把原始 HTML 寫進磁碟。之後改 parser 就不用再打擾對方網站，省你的時間，也省他們的頻寬。
6. **把 parser 寫成純函式。** `parse_listing(html) -> Listing`。用快取的 HTML 做測試。比起臨時拼湊的爬蟲腳本，這一步對可靠度的幫助最大。
7. **上線後要監控。** 爬蟲會慢慢失效。為「回傳零筆結果」、「解析錯誤率 > 1%」、「每筆紀錄平均欄位數下降」設告警。網站會改版，沒有告警，你的爬蟲就會靜靜地交回空白紀錄。

## 接下來會走向哪裡

未來 12 個月我願意下注的兩件事：

**瀏覽器會成為 agent 的通用工具。** 大部分 agent 框架現在都附帶瀏覽器工具，多數建基於 Playwright，因為瀏覽器不需要 API、合作協議或逆向工程，就能進入任何網站。agent 愈來愈懂得照指令辦事，對大量沒有像樣 API 的網站，「幫我找這個」會成為最普遍的用法。

**反爬蟲會難得多，但 LLM 驅動的爬蟲仍然過得了關。** 偵測器已經很擅長抓腳本式的自動化，卻不太抓得到會停頓、像人一樣點擊的東西，因為每一步都由前沿模型**臨場**決定。諷刺的是，令腳本式 Playwright 更難隱藏的那些進步，同時令 agent 驅動的瀏覽更容易隱藏。

`requests` 加 BeautifulSoup 仍會長期用在文件、Wikipedia、arXiv、政府開放數據和其他靜態 HTML 上。其餘的情況，預設答案已經是 Playwright。目標是把內容交給 LLM、不需要精確抽取欄位時，再在上面加一層上述的工具。

## 延伸閱讀

- [Playwright for Python 官方文件](https://playwright.dev/python/docs/intro)，你真正需要的唯一教學
- [Playwright best practices](https://playwright.dev/python/docs/best-practices)，locator 設計、自動等待、trace viewer
- [ZenRows, The State of Web Scraping 2025](https://www.zenrows.com/blog/web-scraping-trends)，帶廠牌，但對反爬蟲現況的快照很好
- [Crawl4AI](https://github.com/unclecode/crawl4ai)，在 Playwright 之上為 LLM 優化的爬蟲
- [Firecrawl](https://www.firecrawl.dev/)，託管式的 crawl-to-Markdown 服務
- [browser-use](https://github.com/browser-use/browser-use)，agent 驅動的瀏覽器自動化

</div>
