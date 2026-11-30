# Byte-Sized Brilliance Blog

The public BSBA site hosts technical articles and a separate daily AI/ML newsletter archive.

## Project structure

```text
.
├── index.html
├── data/ (blogData.json, style.css, blog-post assets)
├── content/ (regular standalone blog articles)
├── newsletter/
│   ├── index.html
│   ├── newsletter.css
│   ├── newsletter.js
│   ├── issues.json
│   └── issues/YYYY-MM-DD.html
├── docs/
├── img/
├── notebooks/
├── scripts/
├── supabase/
└── sitemap.xml
```

## Blog articles

The homepage loads article metadata from `data/blogData.json`. Regular standalone articles live under `content/`. Read [the editorial and writing guidelines](docs/blog-writing-guidelines.md) before writing or materially editing an article.

Newsletter editions are separate from regular blog posts. Do not add daily issues to `content/` or `data/blogData.json`.

## Newsletter archive

The public archive is available at **https://pulkit12dhingra.github.io/Blog/newsletter/**. It features the latest edition, the five-section editorial overview, searchable/year-filtered archive, and links to the full source-linked issues.

The public issue manifest is `newsletter/issues.json`; full editions remain under `newsletter/issues/YYYY-MM-DD.html`. When publishing a new edition, insert one date-unique manifest entry at the beginning, retain older issues, sort newest first, and add the canonical page URL to `sitemap.xml`. The daily ChatGPT publishing workflow maintains both indexes. Browser rendering accepts only date-bound relative issue paths and uses DOM text nodes rather than HTML injection.

See [the newsletter website guide](docs/newsletter-website.md) and [the backend guide](docs/newsletter-generation-backend.md).

## Subscription status

Public email sign-ups are not open yet. The private Supabase consent ledger is prepared, but delivery remains disabled until transactional confirmation/unsubscribe email, double opt-in, and abuse controls are configured and tested. Daily Gmail delivery remains owner-test-only. Never commit subscriber records, addresses, credentials, or tokens.

## Local development

Start the static site with `make serve`. Run `make validate` to validate blog metadata and the newsletter archive. The newsletter validator checks manifest structure, unique/sorted dates, strict relative issue paths, referenced file existence, homepage navigation, and sitemap entries; it uses only the Python standard library.

The site uses Bootstrap 5, Bootstrap Icons, and Inter from public CDNs. Google Analytics remains deferred and uses the existing site property.

## Technical blog engine

The editorial automation is separate from the daily newsletter. It maintains an approved-project inventory, a personal-exploration backlog, article health assessments, and series progress. Its weekly run selects at most one material content task: a verified article correction/update/retirement or a new article based on approved engineering work or personally explored technology. It may skip a week; there is no publication quota.

Repository eligibility is default-deny and is held in the private Supabase `blog_private` schema. A repository must be explicitly approved with a non-empty scope before its code can be inspected for article discovery. The private allowlist and exclusion reasons are not stored in this public repository. Existing articles are first inventoried as `unassessed`; age alone is not an outdated-content signal.

Read [the blog-engine security boundary](docs/blog-engine-security.md). Run `make validate-blog test-blog` to validate the article catalogue and policy/security helpers. The weekly publishing workflow creates a PR as an audit trail and only merges after the required checks and independent editorial/security review pass.
