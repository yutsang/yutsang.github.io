---
layout: insight
title: "When to Use Playwright for Web Data"
date: 2026-04-10
tags: [Tutorial, Engineering]
permalink: /insights/playwright-scraping/
thumbnail: terminal
excerpt: "A comparison of ordinary HTTP requests and browser automation, with examples of when Playwright helps and when it adds unnecessary cost."
---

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

