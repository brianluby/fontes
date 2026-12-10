# Changelog

Plain-language notes for each release. Newest first.

## 0.1.9 (2026-12-10)

**New**

- Official text as at a date. `get_legislation_provision`, `get_legislation_text` and `get_legislation_toc` take an
  optional `date` (YYYY-MM-DD). Where `list_jurisdictions` shows "Past dates", the answer is the official version in
  force on that date, and the top says which version it is, when it was in force, the date you asked for, and a link to
  that version on the official site. Without `date`, nothing changes. Where a jurisdiction has no dated text, the tool
  says so and points to `get_law_on_date` (Lexifina's record, not the official publisher).
- If the source holds no version for the date (before its first one, in a gap, or a future version not compiled yet),
  the answer says so and names the nearest version it does hold; it never returns that text in its place.
- Australia is the first: Commonwealth Acts and instruments as at a date, from the Federal Register of Legislation
  (for example the NDIS Act 2013, s 34, on 2025-06-01 is Compilation No. 22). The dates are those of the whole
  compilation, not of the one section.
- Then Austria, Spain, Japan, France, the Netherlands, Slovakia and Brazil. Each follows its own source: Japan
  from 2017-04-01 only, France and Spain per article, the Netherlands and Austria per whole law, Slovakia by the
  version list, Brazil per article from the source's own history. Brazil's Penal Code, Code of Criminal Procedure,
  Consumer Code, labour consolidation and Tax Code have no history in the source, so a date there gives Not found.
- Also the United Kingdom, New Zealand, Costa Rica, Albania and Trinidad and Tobago. The UK gives the whole law's
  point-in-time version, from 1991-02-01 for Acts that existed then (an earlier date gives Not found), with a note when
  the editors have not applied all changes yet. New Zealand (with a key) gives the version in force on the date, from
  its as-at date; the as-enacted text, which has no as-at date, is never given for a later date (a date in that gap
  gives Not found). Costa Rica and Albania give the version whose single date is on or before the date, and say that
  date may not be the day it came into force. Trinidad and Tobago gives the latest "as at" snapshot on or before the
  date, flagged as a snapshot, with the 2015 unofficial update and pre-2004 scans marked.

**Fixed**

- Albania: Fontes said the base texts of the Civil, Penal and Labour codes and the 1998 Constitution are not in the
  official archive (QBZ). They are, with consolidated versions from 2019. A search for one now names its id.

## 0.1.8 (2026-12-03)

**New**

- US state statutes read live, with no key, in 30 states (up from 21), and New York with your own key. New this
  release: Idaho, Illinois, Massachusetts, Michigan, Nebraska, New Jersey, Oregon, Rhode Island and Vermont. Most have
  no word search; look a section up by its citation.
- Each answer says what the source says about itself. Idaho, Illinois, Massachusetts, Oregon and Vermont say their text
  is unofficial. Michigan says its information is not intended to replace official versions. Nebraska calls its site
  official but points to the printed edition. New Jersey and Rhode Island do not say whether their text is the
  official version.
- Citations such as "720 ILCS 5/9-1", "M.G.L. c. 266, s. 30", "12 V.S.A. 512" and Nebraska's "28-3,100" are now found
  by section number. Idaho needs the title and chapter, for example "Idaho Code Title 18, Chapter 40, 18-4001" or
  "18/40" as the id; a bare "18-4001" is not found in the live source and is answered from Lexifina's record.
- Fontes has not tested Idaho live; the site was checked by hand on 2026-12-03.
- State court opinions read live, with no key, in 17 states (up from 13). New: Ohio (Supreme Court, Courts of Appeals
  and Court of Claims, 1992 on), Wyoming (Supreme Court only, 2006 on; search matches party names and dockets),
  Delaware and Arkansas (Supreme Court and Court of Appeals).
- Delaware: this year's opinions unless you give a year. Search matches party names and the court's summary line, not
  the full text. The court's site reserves its rights and says its electronic orders can differ from the printed
  versions; the answer quotes both notices.
- Arkansas has not been tested live by Fontes; the site was checked by hand on 2026-12-03.
- Mexico: federal laws, codes and regulations from the Chamber of Deputies (diputados.gob.mx). No case law.
- Tanzania: Acts of Parliament from the POLIS portal. The list covers Acts 1963-1995 and 2015-2026 as enacted, plus 13
  Revised Edition chapters; Acts of 1963-1995 are scans with a rough text layer.
- Zambia: Acts of Parliament from the National Assembly. The site is read slowly, so a search that is not yet cached
  can stop early and says so; repeat it to continue.
- South Africa: Acts read live from gov.za, as enacted in the Government Gazette (not consolidated). gov.za's terms
  allow non-commercial use only; commercial use needs written permission. Consolidated text still comes from
  Lexifina's record, which is not the official publisher.
- Italy: Corte costituzionale decisions (sentenze and ordinanze) from the Court's open-data files, licence CC BY-SA 3.0
  (credit the source and keep the same licence). The files are downloaded once and kept on your disk: about 149 MB for
  2001 to today, and about 140 MB more for 1956 to 2000. The answer says where.
- Switzerland: when bger.ch answers a search or a decision with a bot check or refuses the request, Federal Supreme
  Court decisions come from entscheidsuche.ch, an association's copy, not the court. Every such answer says it is
  unofficial, how current the copy is, and to check the decision at bger.ch.
- The README maps now show the new states.

**Changed**

- Fontes no longer follows robots.txt; it keeps each source's written terms and rate limits. Delays between requests
  still apply, and Fontes still does not get around bot checks or blocks. Each source's notes record what its
  robots.txt says.
- Türkiye: GİB tax rulings (court `gib_ozelge`) are read again. Requests to gib.gov.tr go one at a time, at least 1 s
  apart.
- Mauritius: subordinate-court judgments and the 2024+ legislation library from supremecourt.govmu.org are on again.
  Every answer from that site quotes its terms and conditions and its personal-use line.
- Mozambique: www.ts.gov.mz now shows Fontes a bot check, which Fontes does not bypass. Its Supreme Court and
  appeal-court judgments and its legislation page cannot be read until it stops, and the answer says so. A search over
  all courts still returns Conselho Constitucional results.
- Myanmar: the Union Supreme Court site was rebuilt; Fontes now reads its new list of laws and court procedures.
- Uruguay: the Poder Judicial has replaced its case-law search with a notice, so the answer says search is
  unavailable until the new one opens.
- The README and coverage tables now count 130 jurisdictions with live coverage, up from 125. The four new ones are
  Mexico, South Africa, Tanzania and Zambia. New Zealand is now counted too, because its legislation is live with your
  own key.
- Two more README languages, Swahili and Māori, bring the total to 82. Both are machine-assisted translations, and the
  installer has both languages too.

**Fixed**

- Wyoming statute answers now say the text is not the official record (the site's own disclaimer).

## 0.1.7 (2026-12-02)

**New**

- US state statutes read live, with no key, in 21 states (up from 5), and New York with your own key. New this
  release: Connecticut, Delaware, Hawaii, Iowa, Kentucky, Louisiana, Maine, Maryland, Missouri, North Dakota, South
  Carolina, South Dakota, Utah, Washington, West Virginia and Wyoming. Each answer says what the source is:
  "Official source", "web copy, not always the official version" (the state's own site does not say its text is
  official), or "Unofficial source" (Kentucky, Louisiana and Missouri). Where a site reserves its rights, the
  answer quotes the notice. Most of these have no word search; look a section up by its citation.
- State court opinions read live, with no key, in 13 states (up from 5). New this release: Colorado (Supreme Court,
  current list), Connecticut (Supreme and Appellate Courts; the copyrighted syllabus is left out), DC Court of
  Appeals, Iowa, Maine, Montana, New Mexico and Rhode Island. The other states still use your own CourtListener
  token, and older decisions come from Lexifina's record, which is not the official publisher.
- The README has two US maps, one for statutes and one for court opinions, showing which states are read live.
- Maine citations such as "17-A MRSA 201" and "17-A M.R.S.A. § 201", and Louisiana's "R.S. 14:30" form, are now
  found by section number.

**Fixed**

- US state answers no longer call a state's web copy an "Official source" when the site does not say so.

## 0.1.6 (2026-12-02)

**New**

- New York legislation, live from the NY Senate Open Legislation site (legislation.nysenate.gov), with
  your own free key (`WLM_US_NY_KEY`; the installers ask for it). The key is sent only to
  legislation.nysenate.gov, in the web address, the API's only documented method. The Fontes maintainer read New York's
  terms page on 2026-12-02 and found nothing restricting this use. Without a key, New York
  answers from Lexifina's record as before.
- New Zealand court decisions from OpenLaw NZ, with your own free key (`WLM_NZ_OPENLAW_KEY`, from
  https://www.openlaw.nz/api-key; the installers ask for it). OpenLaw's terms apply, use is non-commercial, and the
  source is unofficial. Its copy of court decisions ends in January 2024 (District Court ACC appeals: August 2019).
  The key is sent only to api.openlaw.nz.
- US state statutes: `us-states` now searches and reads the statutes of 49 states and DC (not New Mexico) without a
  key. Five states are read live (below), and New York with your own key. The other states come from Lexifina's
  record, which is not the official publisher and can be behind it. Pass the state as a filter. Some states are only
  partly held or come from older copies; those answers say so.
- Statutes read live, with no key: Florida, Pennsylvania and Virginia from the official sites, and Minnesota and
  Montana from the legislatures' web sites. Minnesota and Montana have no word search, that web text is not the
  official version, and the printed one prevails.
- State court opinions read live, with no key, from the courts' own sites: Illinois, South Dakota, Washington (about
  the last 14 days), West Virginia (by case name or docket) and Virginia (no text search). Older state decisions come
  from Lexifina's record, which is not the official publisher. Other states still need your own CourtListener token.
- A citation that names two or more sections of a state read live now answers the first one and lists the sections
  it did not read.
- Vermont citations are now found by section number.
- The README has a US map of what each state offers.
- When a search result is cut short, it now says "showing N of M entries; pass `keyword` to narrow the list".
- State citations such as "Cal. Bus. & Prof. Code § 16600", "N.Y. Penal Law § 125.25" and "720 ILCS 5/9-1" are
  understood in `search_legislation` and `get_law_on_date`. Only a section with exactly that number, in the code or
  title named, is given as the answer.

## 0.1.5 (2026-12-01)

**New**

- New Zealand legislation, live from the Parliamentary Counsel Office (legislation.govt.nz), with your
  own free key (`WLM_NZ_LEGISLATION_KEY`; email contact@pco.govt.nz; the installers ask for it).
  Search, table of contents, one section, and full text of Acts and regulations; the as-at date
  comes from the official text. Without a key, New Zealand answers from Lexifina's record as before.
  Agency-published secondary legislation is listed with its links; it is read only when its text is
  on legislation.govt.nz, with a warning (the PCO's terms, clause 8), and not when it is on the agency's site. Past versions still come from Lexifina's record. The key is sent only to the PCO's two hosts.

**Fixed**

- `get_law_on_date` now compares Dutch articles numbered below 100 with the official page. Record
  paths such as `art-005` were sent to wetten.overheid.nl as article "005", which does not exist,
  so the comparison failed.
- When `get_law_on_date` does not compare today's text with the official page, the answer now says
  so and gives the reason in a few words (for example, a path that maps to no single official
  provision, or text over the size limit). Before, some answers said nothing.
- UK legislation: a subsection with more than one paragraph on legislation.gov.uk lost every
  paragraph after the first. That dropped sentences from `get_legislation_provision`, and made
  `get_law_on_date` report differences that were not there. The comparison also no longer counts
  the section number of a section quoted inside an amendment.

## 0.1.4 (2026-11-27)

**New**

- Past versions of a law: `get_law_on_date` (a provision as in force on a date, also in the
  past, with the law that last changed it) and `get_law_history` (every law that changed a
  provision, or the word-by-word change between two dates). They work for any country in
  [Lexifina](https://github.com/lexifina/global-law)'s record. Fontes now has nine tools plus `report_bug`.
- 91 more countries and territories (for example South Africa, Kenya, Mexico, New Zealand,
  South Korea, Ukraine), legislation only, through the existing legislation tools. Coverage per
  country varies a lot; `list_jurisdictions` shows what each holds. The 125 jurisdictions with
  live official coverage are unchanged, except that India's Acts (legislation) now come from Lexifina's
  record too, since India Code's terms bar automated access; India's Supreme Court case law stays live.
- Both come from Lexifina's record of the law, which keeps about 200 countries as git history. Lexifina
  is not the official publisher and its record can lag it: every answer says so, links the official page and
  says how far the record goes. Lexifina's sourcing policy differs from Fontes's: in some countries
  it copies sites whose terms or robots.txt Fontes respects for its own fetching. Fontes is not
  affiliated with Lexifina, which built and maintains the record.
- Privacy: for these tools and countries, search words, citations and dates go to Lexifina's
  server (`global-law.lexifina.com`), which documents that it logs the tool called and how long
  it took, never what was asked. On by default; set `WLM_LEXIFINA=0` to turn it off.
- Checked against the official text: for today's text of Dutch and UK legislation and US Code
  sections, `get_law_on_date` also fetches the official page and says whether Lexifina's record
  matches it, quoting any passages that differ. Other countries are not compared.

**Also new**

- The installer asks, after a successful install, for a star on GitHub if you like Fontes.
- Website: each jurisdiction page says where past versions come from, translated pages are
  listed for search engines, and there is an `llms.txt` for AI assistants.

## 0.1.3 (2026-11-27)

**New**

- US state courts (`us-states`): opinions of the supreme and appellate courts of all 50 states
  and DC, from CourtListener. CourtListener is run by Free Law Project, a non-profit, and is not
  an official source, so every answer says so and links the court's own copy when CourtListener
  has one. It needs your own free CourtListener API token (`WLM_US_COURTLISTENER_KEY`; the installers ask for it).
  State statutes are not covered yet. Asked for on Reddit.

**Fixed**

- Claude Code: a page of a long court decision or law (up to 60,000 characters) was saved to a
  file instead of reaching the conversation, so Claude saw only a short preview. These two tools
  now tell Claude Code to keep pages of up to 100,000 characters inline. Reported on Reddit.
- The website's page for France (and now US state courts) said "legislation" only when its key
  was not set where the page was built.

## 0.1.2 (2026-11-25)

**Fixed**

- Legislation search showed no id for hits without a table of contents, so they could not be
  opened: every Afghan law, Romanian laws other than the Constitution, and scanned Cabo Verde
  laws. These hits now show a `get_legislation_text` line with the id.
- Afghanistan: Official Gazettes whose PDF has no readable text (old fonts or scans, mostly
  before no. 1410) now return the law's record and where to read the PDF, instead of an error.
- Windows installer: the privacy notice now opens in your language, as on the Mac.

**Changed**

- Marked as beta on PyPI (was alpha), matching the rest of the project.
- Depends on plain `mcp` instead of `mcp[cli]`, so fewer packages are installed.

## 0.1.1 (2026-11-18)

**Fixed**

- Windows: jurisdictions from Latvia onwards (alphabetically, 47 of 124, among them the
  Netherlands and the US) did not load, because Windows has no time-zone database. Fontes now
  brings its own (tzdata), and one jurisdiction that fails to load no longer hides the others.
- Windows installer: the window now waits for Enter, so the summary can be read.
- Installer: if no AI app is found, it says so and points to Claude Desktop, instead of
  reporting success.

## 0.1.0 (2026-11-18)

The first public version.

**What you can search**

- Court decisions and legislation in 124 jurisdictions: 108 UN member states, Hong Kong,
  Kosovo, Palestine, Taiwan, the DIFC Courts, and 11 international courts and bodies (among them
  the European Court of Human Rights, the EU, the ICJ, ICSID, ITLOS, the WTO and the UN Treaty
  Collection).
- 72 of the 124 count as covered under a strict rule: the top general court's precedents, or
  the constitution and primary acts, reached completely. [docs/COVERAGE.md](docs/COVERAGE.md)
  lists what each jurisdiction reaches, what it doesn't, and why.
- France needs a free PISTE key; US case-law search works better with a free api.data.gov key.
  Every other jurisdiction needs no key.

**How it works**

- Seven research tools: `list_jurisdictions`, `search_caselaw`, `get_decision`,
  `search_legislation`, `get_legislation_toc`, `get_legislation_provision`,
  `get_legislation_text`. The jurisdiction is a parameter.
- Texts are fetched live from the publisher's website or API when you ask. No database, no bulk
  download, no account.
- Every result names its source and links to the original. Unofficial sources are flagged in
  the answer.
- Each source's licence, terms, robots.txt and rate limits are recorded. Sources whose terms
  need the publisher's permission are off by default (`WLM_PERMITTED`).
- Requests carry an honest User-Agent with a contact address and are spaced per website.
- `--only` limits the server to some jurisdictions. `nl-legal-mcp` and `uk-legal-mcp` remain as
  aliases for the Dutch and UK subsets.

**Install and updates**

- An installer for Mac and Windows that sets up Fontes in Claude Desktop, Codex, Claude Code,
  Cursor, VS Code (Copilot), Windsurf, Gemini CLI, Zed, LM Studio and Cline, in each one it
  finds. It updates Fontes once a day, falling back to the last version that worked. Tested on
  macOS; the Windows version has not yet been run on Windows.
- An optional keys step after installing, and an **Add or change keys** launcher, for the free
  France and US keys. See [docs/KEYS.md](docs/KEYS.md).
- A Claude Desktop extension (`.mcpb`) with optional key fields, and `uvx fontes-mcp` for developers.
- A once-a-day check for a newer version on PyPI (off with `FONTES_NO_UPDATE_CHECK=1`).

**Privacy and reports**

- Nothing is sent to the developer by default. Usage counts are opt-in; a bug report
  (`report_bug` tool, `fontes report-bug`) is sent only after you see it and confirm. See
  [docs/PRIVACY.md](docs/PRIVACY.md).

**Docs**

- README, install guide, privacy notice and landing page in 80 languages.
- A daily health check of the sources, with a public status page.
- [FAQ](docs/FAQ.md), [contributing guide](CONTRIBUTING.md), [code of conduct](CODE_OF_CONDUCT.md)
  and [security policy](SECURITY.md).
