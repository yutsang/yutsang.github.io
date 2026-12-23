---
layout: insight
title: "When to Use Playwright for Web Data"
date: 2026-04-10
updated: 2026-12-23
tags: [Tutorial, Engineering]
permalink: /insights/playwright-scraping/
hero_image: https://ytsang.com/images/og/playwright-scraping.png
thumbnail: terminal
excerpt: "When plain HTTP requests are enough to collect web data, when you need a real browser through Playwright, and where the extra cost isn't worth it."
---

## Why `requests.get` stopped being enough

For about fifteen years, web scraping in Python had a standard shape. You imported `requests`, sent a GET, handed the HTML to BeautifulSoup, looped over the tags and pulled out the fields:

```python
import requests
from bs4 import BeautifulSoup

r = requests.get("https://example.com/listings")
soup = BeautifulSoup(r.text, "html.parser")
for card in soup.select(".listing-card"):
    print(card.select_one(".title").text, card.select_one(".price").text)
```

It worked because most pages were HTML built from templates on the server. The bytes that came back over the socket were the bytes you saw in the browser.

On much of today's web that is no longer true. The HTML that `requests` receives is often an empty shell, a `<div id="root"></div>` plus a JavaScript bundle, and the real data arrives later through API calls or is drawn by a client-side framework. Data loads as you scroll, or sits in a hydration JSON blob or a GraphQL response. And commercial sites increasingly sit behind bot protection from Cloudflare, Akamai, DataDome and others, which inspects your TLS handshake, headers and JavaScript runtime before deciding whether to serve a real page. You can still scrape Wikipedia with `requests`. Many other sites you can't.

## Deciding what to use

Work through these in order. The order decides whether you need a browser at all.

1. Inspect the site first. Open DevTools, watch the Network tab and look for the XHR or GraphQL calls that carry the data. If the data already arrives as JSON, leave the rendered HTML alone and request that endpoint directly. When this works it is still the fastest and most reliable approach.
2. If the page is static HTML, `requests` and BeautifulSoup are enough. Documentation, Wikipedia, arXiv and most government data fall here.
3. If the data only appears after JavaScript runs, or the API calls are hard to reproduce on their own, use Playwright. Start with `playwright codegen` and tidy up what it records. Prefer reading the page's network responses over parsing the HTML.
4. Check how the site treats automation before investing much time. A two-minute run with default Playwright tells you whether it blocks you straight away. If it does, that is usually the point to look for another source, an official API or a data licence, rather than an evasion project.
5. If the goal is getting page content into an LLM rather than extracting exact fields, skip raw Playwright and use Crawl4AI or Firecrawl (below). Raw Playwright is for the cases that need fine control.

<figure class="post-figure" style="max-width:480px"><img decoding="async" width="480" height="556" src="/images/posts/playwright-flow.svg" alt="Decision flowchart. Inspect the site first. If the data already arrives as JSON, request that endpoint directly. If the page is static HTML, use requests and BeautifulSoup. If the data only appears after JavaScript runs, use Playwright. If the site blocks default Playwright straight away, look for another source, such as an official API or a data licence, not an evasion project. A side question: if you want page content for an LLM rather than exact fields, skip raw Playwright and use Crawl4AI or Firecrawl." loading="lazy"><figcaption>The same steps as the list above. The order decides whether you need a browser at all.</figcaption></figure>

Whatever the tool, three habits make scrapers last. Cache the raw HTML to disk before parsing, so a change to the parser never means hitting the site again; that saves your time and their bandwidth. Write the parser as a pure function, `parse_listing(html) -> Listing`, and test it against the cached pages, so a parser change can be checked without touching the site. And monitor in production with alerts for zero results, a parse error rate above 1%, or a drop in the average number of fields per record, because sites get redesigned and a scraper without alerts quietly starts returning empty records.

## Playwright

[Playwright](https://playwright.dev/) is Microsoft's browser automation library, built by engineers who had earlier worked on Puppeteer at Google, and its [Python version](https://playwright.dev/python/) is the usual choice once `requests` isn't enough. Instead of imitating a browser by faking headers, cookies and JavaScript execution, you drive a real browser from code and read what a user would see.

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://example.com/listings")

    # The banner does not appear on every visit, so check that it exists before clicking.
    accept = page.get_by_role("button", name="Accept cookies")
    if accept.count() > 0:
        accept.first.click()

    # Wait for the thing you need, not for the network to go quiet.
    page.locator(".listing-card").first.wait_for()

    for _ in range(5):
        page.keyboard.press("End")
        page.wait_for_timeout(600)

    cards = page.locator(".listing-card")
    for i in range(cards.count()):
        card = cards.nth(i)
        title = card.locator(".title").first.inner_text()
        price = card.locator(".price").first.inner_text()
        print(title, price)

    browser.close()
```

The JavaScript runs, and loading more results is a real scroll. Content that appears after hydration is there because the page really hydrated. Two details in that code matter. Playwright's documentation discourages `wait_until="networkidle"`, because a page with analytics pings or long polling may never go quiet, so the example waits for the first `.listing-card` instead. And a locator that matches several elements raises an error when you call `click()` or `inner_text()` on it, which Playwright calls strict mode, so the example narrows with `.first` or `.nth(i)` first. A cookie banner is the usual case where an unconditional click fails: on a second visit it may simply not be there.

Selenium could do most of this, and people used it for years. Playwright won on practical details. Its locators wait on their own: `page.locator(".price").inner_text()` blocks until the element is attached, visible and stable, which removes the `time.sleep(3)` hacks behind most flaky Selenium runs. Its [user-facing locators](https://playwright.dev/python/docs/locators) (`get_by_role`, `get_by_label`, `get_by_text`) find elements by accessible text and role instead of CSS classes, so a redesign that turns `div.price-v2-new` into `span.listing__price` doesn't break the scraper. For a scraper that runs for months, that saves a lot of maintenance.

Request interception is often a big gain. You can see every network request the page makes, read API responses as JSON, and block images and trackers to save bandwidth:

```python
# Skip images and fonts, which a parser never reads.
page.route("**/*.{png,jpg,jpeg,gif,webp,woff2}", lambda route: route.abort())

# Read the JSON the page itself fetches, instead of parsing the rendered HTML.
with page.expect_response("**/api/listings*") as response_info:
    page.goto("https://example.com/listings")
data = response_info.value.json()
```

Many modern sites are a single-page app calling a REST or GraphQL backend, so instead of parsing rendered HTML you can read the same JSON the page reads.

The same code also runs against Chromium, Firefox and WebKit. And two tools help with development: `playwright codegen https://example.com` opens a browser, records your clicks and writes the Python for them, and the [trace viewer](https://playwright.dev/python/docs/trace-viewer) shows a timeline of every action, network call, console message and DOM snapshot when a run fails.

## Bot protection, and where to stop

Playwright makes many sites readable again. It does not make you invisible. Bot protection looks at three layers: the network (TLS fingerprints such as JA3 and JA4, HTTP/2 frame order), the browser (whether `navigator.webdriver` is true, whether canvas and WebGL fingerprints look like a real install), and behaviour (mouse movement, timing, typing rhythm). Plain `requests` stands out at the network layer because its TLS fingerprint is distinctive, and default Playwright fails several browser-layer checks.

Before deciding how far to go, consider the legal and ethical side, because it should shape the decision. Whether getting around bot protection is lawful depends on the jurisdiction, the site's terms, what you do with the data, and whether the pages are public or behind a login. US courts have so far been more tolerant of logged-out scraping of public pages. In [*hiQ v. LinkedIn*](https://cdn.ca9.uscourts.gov/datastore/opinions/2022/04/18/17-16783.pdf) (see also [EFF's case page](https://www.eff.org/cases/hiq-v-linkedin)) the Ninth Circuit reasoned in 2022 that LinkedIn probably could not use the CFAA against scraping of public profiles, which need no login. That was a ruling on a preliminary injunction, not a final judgment on whether the scraping was lawful. [*Meta v. Bright Data*](https://www.courtlistener.com/docket/66706470/meta-platforms-inc-v-bright-data-ltd/) turned on the difference between logged-in scraping and logged-out scraping of public data, and its 2024 ruling is commonly reported as finding that Meta's terms did not cover the logged-out kind. The order itself was not checked for this post, so read it before relying on it, and note that any such result is tied to Meta's wording. Both are US cases, and neither is a licence to scrape anything. `robots.txt` is a request to crawlers, and [RFC 9309](https://datatracker.ietf.org/doc/html/rfc9309) states plainly that it is not a form of access authorisation; ignoring it gives you no legal safe harbour, and a good-faith argument gets much harder once you have worked around a site's explicit blocks.

Personal data needs separate thought: Hong Kong's privacy regulator joined other regulators in a [2023 statement](https://www.pcpd.org.hk/english/news_events/media_statements/files/IEWGDataScraping.pdf) that publicly accessible personal data is still protected, so collecting people's profiles is a different matter from collecting prices. None of this is legal advice.

Reasonable ground rules: check `robots.txt` and the terms before starting, rate-limit yourself, identify the bot honestly where you can, stay out of anything behind a login, and do not collect anything you could not defend in front of a regulator or a judge. A CAPTCHA or a hard block is the site saying no. If the only route to the data is through the block, the advice here is to look for another source; there is no clean answer for the case where none exists.

Within those limits, a few tools are worth knowing. [curl_cffi](https://github.com/lexiforest/curl_cffi) makes plain Python HTTP requests with a browser-like TLS fingerprint, which helps on public sites that only object to Python's default client and don't need JavaScript. For Playwright, [playwright-stealth](https://github.com/Mattwmaster58/playwright_stealth) (the maintained fork published on PyPI; its author calls it a proof-of-concept starting point) and [rebrowser-patches](https://github.com/rebrowser/rebrowser-patches) hide the most obvious automation markers. These pull against the advice above to identify the bot honestly, and the trade-off is a narrow one: they are for a public page that rejects an ordinary automated visit for no reason tied to the site's policy, and not for getting past a block the site has put up on purpose, which the ground rules rule out. At larger scale, commercial proxy networks such as [Bright Data](https://brightdata.com/), [Oxylabs](https://oxylabs.io/) and [Decodo](https://decodo.com/) (formerly Smartproxy) are common; they are expensive, and if you use residential proxies, check how the provider sources its IP addresses.

## Tools built on top of Playwright

Instead of writing raw Playwright for every job, you can use a layer on top. These tools were current when this post was first written, in April 2026; check how active each project is before relying on it.

[Crawl4AI](https://github.com/unclecode/crawl4ai) is built for LLM pipelines. It runs Playwright underneath, copes with JavaScript-heavy pages, and outputs clean Markdown ready for a language model, with extraction by CSS, XPath or an LLM and batch processing. If the job is getting the content of 500 URLs into a model, it saves a lot of boilerplate.

[Firecrawl](https://www.firecrawl.dev/) is a hosted service that takes a URL and returns Markdown or structured data. It runs the browsers, cleans the pages and handles rate limits for you, and its API is simple enough to call from an LLM agent.

[ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai) lets you describe what you want in plain language and uses an LLM to work out the extraction. Results vary and it is rarely the cheapest option at scale, but for a one-off research scrape it is quick.

[browser-use](https://github.com/browser-use/browser-use) pairs Playwright with an LLM that decides what to click. You describe the task, such as finding the price of a product at five retailers, and the agent drives the browser itself. [Steel](https://www.steel.dev/) and [Browserbase](https://www.browserbase.com/) host the browsers that agents like this run in. With these tools collecting web data becomes partly a prompting task, and the same rules about terms, rate limits and personal data still apply to whatever the agent clicks on.

For static pages, `requests` and BeautifulSoup remain the right tool. For JavaScript-heavy sites the default is Playwright, with Crawl4AI or Firecrawl on top when the aim is feeding content to an LLM rather than extracting exact fields.

## Further reading

- [Playwright for Python, official docs](https://playwright.dev/python/docs/intro)
- [Playwright best practices](https://playwright.dev/python/docs/best-practices): locator design, auto-waiting, trace viewer
- [ZenRows, The State of Web Scraping 2025](https://www.zenrows.com/blog/web-scraping-trends): published by a scraping vendor, but a useful overview of how bot detection works
- [Crawl4AI](https://github.com/unclecode/crawl4ai)
- [Firecrawl](https://www.firecrawl.dev/)
- [browser-use](https://github.com/browser-use/browser-use)
