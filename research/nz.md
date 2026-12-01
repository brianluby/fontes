# New Zealand (nz): legislation, live, with the user's own key

Status: built 2026-11-30 (phase 1). `src/world_legal_mcp/jurisdictions/nz.py`, offline tests in
`tests/test_nz_key.py`, live tests in `tests/live/test_nz.py`.

## Source
- Publisher: Parliamentary Counsel Office (PCO). API: `api.legislation.govt.nz` (OpenAPI at `/docs/`,
  `spec.json`). Text: the XML the API links on `www.legislation.govt.nz`.
- Key: free, personal, from contact@pco.govt.nz; header `X-Api-Key` (env `WLM_NZ_LEGISLATION_KEY`). It
  cannot be bundled or shared (terms cl. 4-6). Without the key, the XML returns a WAF challenge
  (HTTP 202, `x-amzn-waf-action`, empty body); with a wrong key, the API answers 401. Fontes reports
  both as errors and does not retry, solve the challenge or change its User-Agent.
- Terms (read 2026-11-30): no copyright in NZ legislation, free reproduction if accurate (cl. 10-12);
  agency-published secondary legislation is a pilot and may be inaccurate (cl. 8); not legal advice
  (cl. 9); 10,000 requests per key per day, 2,000 per IP per 5 minutes (cl. 13-16). Spacing here: 1 s per host.
- robots.txt of www: `Disallow: /items/` and `/*?`. No www URL with a query string or under /items is requested.

## API behaviour (measured)
- `GET /v0/works/?search_term=&search_field=title|content&legislation_type=act|secondary_legislation|bill|...&legislation_status=&page=&per_page<=100`:
  metadata and links only. `latest_matching_version` holds title and `formats` (html, pdf, xml).
- (The versions call takes only `sort`; `per_page` is not in the spec and is not sent. Without it the API returns up to 20 versions, newest first; the adapter takes the first.)
- `GET /v0/works/{id}/versions/?sort=desc`, `GET /v0/versions/{version_id}/`. An unknown work id is HTTP 200
  with an empty list (the adapter turns that into NotFound).
- Ids: `act_public_2020_31`, `secondary-legislation_pco-drafted_2020_194`; version ids add `_en_2026-10-08`.
  Agency-drafted secondary legislation (`..._agency-drafted_...`) links to the agency's own site.
- Search hit `number` is `year/number` from the work id (e.g. 2020/194), never a series prefix: the API gives none.
- Search default order is the API's (oldest first for broad words); the adapter does not re-rank.

## XML (PCO) facts the reader depends on
- Root `<act>`/`<regulation>`, `date.as.at` on the root ("nulldate" on some regulations: the version id's date is used then).
- `<body>` > `<part>`/`<subpart>` > `<prov>` (`label`, `heading`, `prov.body` > `subprov` > `para` > `text`, `label-para`);
  schedules in `<schedule.group>`. Tables are `legtable` > `table`; cells can hold bare text or `emphasis`.
- Repealed provisions stay in the file with `deletion-status="repealed"`; numbers are reused (Crimes Act 1961 has two
  s 253 and two s 254). The adapter lists the repealed ones as `253 (repealed)` and returns the one not marked repealed for `253` (the file does not say which is in force).
- Wording of other laws sits in `<amend>`, `<instrument.amend>`, `<quote.in>`, `<skeleton.act>`: never returned as the
  law's own section (not in the contents, not found by number; shown as a `>` quotation inside the amending section).
- Front matter (`front`: long-title, preamble, pursuant) is part of the full text. Crossheads in `body`/`part` are in the full text, not in the contents. A missing `label` or `heading` is tolerated (`_inline(None)` is ""); the Income Tax Act 2007 reads in full.
- Amendment history notes (`notes/history`) are left out and the answer says so.

## Design
- `NewZealand` extends the Lexifina base. No key: every flag (`via_lexifina`, `lexifina_legislation`, `sources`, `gaps`,
  `samples`, `notes`, filters, `languages`) and every method is the Lexifina one; checked equal to `Lexifina_nz`
  (search and TOC results compared). Key set: official source. The flags are properties read at call time
  (server.py reads them with `getattr` per call); nothing is decided at import.
- `nz` overrides the generated `Lexifina_nz` because the registry keeps the last class per code and loads modules in sorted order.
- The key is sent only to https `api.legislation.govt.nz` / `www.legislation.govt.nz` (exact host match, no userinfo,
  no port), never with `follow_redirects` (any 3xx is an error), never in a URL, error, Source or cache.
- A key with a space or any character outside letters, digits and `. _ ~ + / = -` gives an error that does not repeat the value, and no request is sent.
- Memory cache only (3 documents, 5 minutes). No disk cache, no bulk.
- Search defaults to Acts then secondary legislation; Bills and amendment papers are not searched.
- As-at date: the XML root's, compared with the version id; a mismatch is stated.

## Limits
- Past versions: get_law_on_date / get_law_history stay with Lexifina (not built here). The adapter reads the newest version
  (or a version id given).
- Agency-published secondary legislation: listed with its links. `_doc` refuses (every path: toc, provision, text, by work id or version id) when the XML link is not on www.legislation.govt.nz; when it is, the text is read with the clause 8 warning. Offline tests: `test_agency_*`.
- No case law. Search is title-only by default (`search_in=content` for the full text, which the API ranks).
- Tables are rendered as markdown tables; a few complex layouts (nested tables, images, formulae) are plain text.
