# API keys

Almost every source in Fontes works without a key. Four need a free one:

| Key | Unlocks | Without it |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | France: Judilibre (court decisions) and Légifrance (legislation) | France is off. `list_jurisdictions` shows it as inactive. |
| `WLM_US_GOVINFO_KEY` | United States: govinfo search (federal court opinions, Statutes at Large, public laws) | Fontes uses the shared `DEMO_KEY`: about 10 searches a day per IP address. Opening a known decision and the US Code need no key. |
| `WLM_US_COURTLISTENER_KEY` | US state courts (`us-states`): opinions of the supreme and appellate courts of all 50 states and DC, from CourtListener | CourtListener opinions are off (`list_jurisdictions` shows them as inactive). Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, the District of Columbia, Colorado, Connecticut, Ohio, Wyoming and Delaware courts, and older decisions from Lexifina's record, still answer. |
| `WLM_NZ_LEGISLATION_KEY` | New Zealand: legislation from the Parliamentary Counsel Office (legislation.govt.nz), the official publisher | New Zealand still answers from Lexifina's record, as before (not the official publisher, and it can lag it). |
| `WLM_NZ_OPENLAW_KEY` | New Zealand court decisions from OpenLaw NZ (unofficial; OpenLaw's terms apply; non-commercial use). The copy ends in January 2024 (District Court ACC appeals: August 2019) | New Zealand court decisions are off. |
| `WLM_US_NY_KEY` | New York legislation (NYS Laws) from the NY Senate Open Legislation site, legislation.nysenate.gov | New York statutes still answer from Lexifina's record (not the official publisher, and it can lag it). |

`WLM_LEXIFINA` is not a key. Lexifina's free server (past versions and 86 more countries) needs no
key or account. It is on by default; set `WLM_LEXIFINA=0` to turn it off. See
[PRIVACY.md](PRIVACY.md).

Keys are optional. You can add them later.

## Adding a key

**With the installer.** Once Fontes is set up, the installer offers to add keys. On a Mac, click
**Add keys**, or **Done** to skip; on Windows, answer the question (press Enter to skip). To add
or change keys later, run **Add or change keys**:

- Mac: open the Fontes Installer app again and choose **Add or change keys**.
- Windows: open the Start menu, then **Fontes** → **Add or change keys**.

Typing is hidden. For each key: paste it, press Enter to keep what is there, or type `-` to
remove it. The keys go into every app that already has Fontes.

**With the Claude Desktop extension (.mcpb).** Open Claude > Settings > Extensions > Fontes and
fill in the fields. All of them are optional.

**By hand.** Add the variables to the `env` block of the `fontes` entry in your app's MCP config:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Restart the app after any change.

## France: PISTE (free)

1. Create an account at [piste.gouv.fr](https://piste.gouv.fr). This means accepting the PISTE terms (CGU).
2. Go to API > **Consentement CGU API**. Accept the terms for **JUDILIBRE** and **Légifrance** (production).
3. Create a **production application**. The `APP_SANDBOX` made for you cannot reach production.
   Under "Modifier l'application", tick **JUDILIBRE (production)** and **Légifrance (production)**, then apply.
4. Open the app's **Authentification** tab. Copy the `client_id` and the `client_secret`.
5. Run **Add or change keys** and paste them.

Terms, in short:

- Data: Licence Ouverte / Etalab 2.0. Reuse, including commercial reuse, is allowed with attribution.
- Do not publish or share your credentials. Tell PISTE if they leak.
- The Légifrance API is a beta service. It may be suspended, and it has quotas (per second, minute and day).
- Légifrance texts are not the authentic version. Only the signed Journal officiel PDF is.
- Judilibre: do not use judges' or clerks' names to evaluate, compare or predict their work
  (Code de l'organisation judiciaire art. L111-13; a criminal offence).
- Judilibre: follow the GDPR. Do not try to re-identify the parties.

Your quotas are on PISTE under API Sélectionnées > Actions > Consulter les quotas.

## United States: api.data.gov (free)

1. Go to [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (the key is shown on screen)
   or [api.data.gov/signup](https://api.data.gov/signup/) (the key is emailed to you).
2. Enter your name and email. The "how will you use it" field is optional.
3. Copy the 40-character key.
4. Run **Add or change keys** and paste it as the US key.

Terms, in short:

- With your own key, govinfo allows up to 36,000 requests an hour.
- We found no API-specific terms of service (api.data.gov/terms/ does not exist). Unverified.
  See [govinfo's policies](https://www.govinfo.gov/about/policies) and the
  [data.gov privacy policy](https://data.gov/privacy-policy/).
- Keep the key to yourself.

## US state courts: CourtListener (free)

CourtListener is run by [Free Law Project](https://free.law), a non-profit that has collected US
court opinions since 2010 and makes them free to everyone. By its own count it holds over nine
million decisions. It is not an official source: the courts publish their own opinions, and
CourtListener gathers them from court websites and scanned law reports. Every Fontes answer from
it says so. Fontes is not affiliated with Free Law Project.

1. Create a free account at [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Open your profile and copy your API token.
3. Run **Add or change keys** and paste it as the CourtListener key.

Terms, in short ([full terms](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- The token is yours alone: do not share, pool or resell it, and do not use several accounts.
- You are responsible for what an AI app does with your token.
- Do not present an AI's analysis of their data as produced, endorsed or checked by Free Law Project.
- A free account allows 5 requests a minute, 50 an hour and 125 a day. A search is one request;
  opening a decision is two. A Free Law Project membership raises the limits.
- CourtListener does not guarantee accuracy. Check an opinion against the court's copy before
  you rely on it.

## New Zealand: Parliamentary Counsel Office (free)

With this key, New Zealand legislation (Acts and regulations) is read from the official publisher,
legislation.govt.nz. Without it, New Zealand keeps answering from Lexifina's record.

1. Email contact@pco.govt.nz with your name and why you want a key (for example, "legal research
   with an AI assistant").
2. The key comes by email. The maintainer's arrived within two days; that is not a promise.
3. By using it you agree to the PCO's
   [API terms of use](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/).
4. Run **Add or change keys** and paste it as the New Zealand key.

Terms, in short:

- The key is personal to you: never share it, and do not bundle it with software for others.
- The limit is 10,000 requests a day per key (it resets at midnight New Zealand time), and 2,000
  requests per IP address in 5 minutes.
- Secondary legislation published by an agency (not by the PCO) comes from a pilot service and may
  be inaccurate or incomplete (clause 8). Fontes lists such instruments with their links. It reads
  one only when its text is on legislation.govt.nz, and says so with the warning; when the text is
  on the agency's own site, it shows the links and does not read it.
- With the key, Fontes also reads past versions from the official site: pass `date` to
  `get_legislation_provision`, `get_legislation_text` or `get_legislation_toc`.
  `get_law_on_date` and `get_law_history` still use Lexifina's record.
- The key is sent only to `api.legislation.govt.nz` and `www.legislation.govt.nz`, in a header,
  over https. It is not sent to any other address, even after a redirect.

## New York: Open Legislation (free)

New York needs your own free key. With it, New York statutes (NYS Laws) are read from the NY Senate
Open Legislation site, legislation.nysenate.gov. Without it, New York keeps answering from Lexifina's
record.

1. Get your own free key from the NY Senate Open Legislation site (legislation.nysenate.gov).
2. Run **Add or change keys** and paste it as the New York key.

What to know:

- The key is sent in the web address (the URL query) to legislation.nysenate.gov, the API's only
  documented method. It is not sent to any other address, even after a redirect.
- The Fontes maintainer read New York's terms page on 2026-12-02 and found nothing restricting this use.

## Where keys are stored

- **Installer or by hand:** as plain text in each app's MCP config file, in the `env` block of the
  `fontes` entry. Anyone who can read your user files can read the keys.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` or `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Claude Desktop extension (.mcpb):** Claude keeps these fields in its settings and protects them
  with your system's secure storage (Keychain on Mac, Credential Manager on Windows).

Before each change, the installer saves a copy of the config file next to it
(`<file>.fontes-backup-<time>`). Copies made after you added keys contain the keys too. Delete old
copies you do not need.

## Changing or removing a key

- Run **Add or change keys**. Paste a new key to replace it, or type `-` to remove it.
- Or edit the `env` block by hand and restart the app.
- Uninstalling Fontes removes its whole entry, keys included. It does not delete the backup copies.
- If a key leaked, also replace it at the source: on PISTE, make new credentials for your app;
  for api.data.gov, sign up for a new key.

## Messages you may see

| Message | Meaning |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | No France key. Add one. |
| `Inactive: needs a free PISTE account. ...` (in `list_jurisdictions`) | Same. |
| `PISTE refused the client credentials ...` | The ID or secret is wrong or no longer valid. Copy both again from the Authentification tab. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Your app is not subscribed to that API, or you have not accepted its terms. See steps 2 and 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | No US key. Search works for a few calls a day. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | The demo key is used up. Add your own key. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | The key is wrong, or not yet confirmed from the email. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | The key is missing, wrong or revoked. Copy it again, or ask contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | The key holds a space or another character a key does not have. Paste it again without extra text. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | The site refused the request. Fontes does not work around it; open the page in a browser. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Wait until midnight New Zealand time. |

An empty value counts as no key.

## Permissions (WLM_PERMITTED)

This is not an API key, and the installer does not set it. **Set it only if you hold that
permission yourself.**

Some sources are off by default because their written terms forbid automated use without
permission. If you have permission from the publisher, turn a source on by adding its code to
`WLM_PERMITTED`, comma-separated, in the `env` block: `"WLM_PERMITTED": "in,de"`.

| Code | Source |
|---|---|
| `az` | Azerbaijan: e-qanun.az (Ministry of Justice) |
| `bh` | Bahrain: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Colombia: Función Pública, Gestor Normativo (consolidated legislation) |
| `de` | Germany: NeuRIS (federal legal information portal, trial service) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Greece: National Printing Office, Government Gazette search (search.et.gr) |
| `mu` | Mauritius: Supreme Court (supremecourt.govmu.org) |
| `sg` | Singapore: court judgments (elitigation.sg) |

Without permission, Fontes says: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
