# Contributing to Awesome Papers

Thanks for helping keep this list accurate. Changes arrive as pull requests, one topic per PR.

## What belongs here

- a primary or official source — a lab, publisher, venue, repository, or data provider — rather than a blog post or a news story about one;
- a stable public HTTPS URL, preferably the canonical page without tracking or filter parameters;
- a resource that still collects and publishes material. Retired portals, announcement pages, and dead projects are removed rather than kept with a warning.

Paywalled and partially paywalled sources are fine when the public catalogue, search, or metadata is genuinely usable. Say so in the description ("some content requires a subscription", "licensed access") instead of leaving it implicit.

## What does not belong here

- promotional, affiliate, or SEO pages, and mirrors of an entry that is already listed;
- a second URL for a source that is present under a different host name;
- individual papers or posts — this is a directory of sources, not a bibliography.

## Entry format

```markdown
- [Name](https://example.org/) — lowercase description ending with a period.
```

- one entry per line, no wrapping;
- the em dash (—) with one space on each side;
- descriptions start lowercase (proper nouns and acronyms excepted), explain what the source actually publishes, and stay within roughly 25–200 characters;
- no trailing whitespace, no tabs.

## Placement

- entries are alphabetized by name inside their section. The linter compares names through a normalized key, so case, accents, and punctuation do not matter;
- add a source to the existing section that best fits it. Open an issue first if you believe a new section is genuinely needed;
- keep the contents table in step with the `##` headings.

## Checking links

When you touch an entry, open the link and confirm it still resolves to the source rather than to a redirect chain or an error page. A pull request that only fixes a URL is welcome.

To sweep the whole file:

```bash
python scripts/check_links.py
```

The script probes every URL concurrently and reports dead links. Publishers that reject automated clients (401, 403, 429) are listed as blocked rather than dead, so they do not fail the run. A manual `Links` workflow in Actions runs the same check.

## Running the checks

```bash
python scripts/lint.py
```

The linter verifies entry format, alphabetical order, duplicate names and URLs, description endings, and the contents table. The same script runs in CI on every pull request.
