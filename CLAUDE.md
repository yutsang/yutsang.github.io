# Project notes for Claude Code

## Commit rules

- **Do NOT add a co-author trailer** to commits. Never append `Co-Authored-By: Claude <noreply@anthropic.com>`, `Co-Authored-By: Cursor <...>`, or any `Co-Authored-By:` line, regardless of which AI tool or agent made the change. Commit messages should contain only the human-authored subject and body.
- Do not add "Generated with Claude Code", "Generated with Cursor", or similar attribution/footer lines from any agent in commit messages.
- Keep commit messages concise and focused on the "why".

## Language

The site is English only. The Chinese copy and the language toggle were removed in December 2026.

- Write new pages and posts in English, with British spelling (colour, organise, analyse).
- Do not add `data-lang` pairs, `title_zh` or `excerpt_zh`.
- `js/i18n.js` is kept so older page scripts that call `SiteI18n.current()` still work; it always applies English.
- The Power BI deck and manual under `pbi-design/` keep their own internal language code, but open in English with the switch hidden.

## Design

The home page, Writing, Projects, Photos, About and the `insight` and `photo` layouts use `css/v2.css`, `js/v2.js` and the `_includes/v2-*.html` partials: light grey background, dark ink, one yellow highlight, no card grids. Older pages still load `css/site.css`.

## Writing style for posts

Plain, specific prose. Avoid heavy bold, a heading every few paragraphs, quotable one-line section endings, em dashes, and stock phrases ("landscape", "honestly assessed", "In short"). Do not change a post's date when editing it.

## Site conventions

- Insights posts live in `_posts/` and use `layout: insight`. `hero_image:` in front matter sets the post's share image (`og:image`) only; the v2 layout does not render it on the page. Every post has one: a 1200×630 title card in `images/og/<slug>.png` (use an absolute `https://ytsang.com/images/...` URL), or a custom hero for the three posts that have one.
- Post thumbnails on the insights index can be either a keyword (`sparkles`, `terminal`, `database`) or an image URL — the template in `insights/index.html` handles both.
- Do not hotlink images from other sites (stock libraries, shops, manufacturers). Put images under `images/` and use local paths. The default share image is `images/og-default.png`; `hero_image:` in front matter overrides it for one post.
- `css/insights.css` owns the `.insight-thumb`, `.insight-card`, `.post-body`, and `.post-hero` styling. Global styles for older pages live in `css/site.css`.
- `js/i18n.js` owns language state. `js/site-ui.js` handles nav, anchors, and forms and calls `SiteI18n.init()` as a safety net — don't duplicate language logic elsewhere.

## Sitemap

`sitemap.xml` is a custom template, not the jekyll-sitemap output. Posts use `updated` (else `date`) for `lastmod`; Home and Writing use the newest post date. Other pages are listed in `_data/sitemap_pages.yml`: add a new page there, and bump its `lastmod` when you edit it. Leave out redirect stubs, 404 and `noindex` pages.

## Hidden elements

`css/v2.css` and `css/site.css` both carry `[hidden] { display: none !important; }`. Keep it. Without it, any class that sets `display` (flex, grid, inline-flex) beats the `hidden` attribute and the element stays visible. That happened twice: the Recommendations filters and the HKEX freshness bar both showed every item at once.

- Show and hide with the `hidden` attribute (`el.hidden = true`), not `style.display`.
- A page that loads neither stylesheet needs the same line in its own `<style>` (the PBI guide and slides have it).
- After adding an element that a script hides, check it in the browser: `el.hidden = true; getComputedStyle(el).display` must be `"none"`.
