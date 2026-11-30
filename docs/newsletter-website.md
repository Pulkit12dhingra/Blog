# BSBA newsletter website

The public newsletter archive is separate from the regular blog post catalogue.

- Landing/archive: `/Blog/newsletter/` (`newsletter/index.html`)
- Public issue index: `newsletter/issues.json`
- Full editions: `newsletter/issues/YYYY-MM-DD.html`

## Archive behaviour

The page reuses the site's Inter typography, Bootstrap layout, shared theme tokens, navigation, and light/dark theme preference. It features the latest edition, the five-section editorial overview, a searchable archive, year filtering, and links to complete editions.

The manifest is static public JSON. The browser accepts only relative paths matching `issues/YYYY-MM-DD.html`, checks the path against the issue date, validates the essential display fields, and builds the page with DOM nodes and `textContent`. Manifest strings are never interpreted as HTML.

## Adding a new edition

After publishing a daily issue:

1. Add the full HTML under `newsletter/issues/YYYY-MM-DD.html`.
2. Add one unique entry at the beginning of `newsletter/issues.json`, retaining every older entry. Keep `schemaVersion: 1`. Required fields: `date`, `title`, `summary`, `readingMinutes`, `wordCount`, `href`, and `topics`.
3. Use a date-bound relative path exactly matching `issues/YYYY-MM-DD.html`. Do not place arbitrary or external links in the manifest.
4. Add the archive page and issue URL to `sitemap.xml` if they are not already present.
5. Run `make validate` and fetch the committed manifest and issue from GitHub before considering publication complete.
6. Sort entries newest first. Never add newsletter issues under `content/` or into `data/blogData.json`.

The ChatGPT daily generation workflow maintains the issue manifest and sitemap during publication.

## Subscription status

The page does not collect email addresses yet. The private Supabase subscriber/consent table is a backend foundation only. Public opt-in stays disabled until transactional confirmation and unsubscribe email delivery, token expiry, rate limiting, abuse protection, and unsubscribe processing are implemented and tested. The daily Gmail automation remains owner-test-only. Never expose service-role credentials or query subscriber records from the public site.

## Validation

Run `make validate`. The newsletter validator checks manifest structure, unique and sorted dates, strict relative paths, referenced file existence, homepage navigation, and sitemap entries. It uses only the Python standard library.
