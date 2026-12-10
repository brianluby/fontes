> ⴰⵙⵓⵖⵍ ⴰⴷ ⵉⵜⵜⵓⵙⴽⴰⵔ ⵙ ⵜⵡⵉⵙⵉ ⵏ ⵜⵎⴰⵙⵉⵏⵜ. ⵜⴰⵏⵖⵍⴰ ⵙ ⵜⵏⴳⵍⵉⵣⵜ ⴰⵢⴷ ⵢⵓⵙⵎⵔⵙⵏ.

# ⵜⵉⵙⴰⵔⵓⵜⵉⵏ API

ⵎⴰⵙⵙⴰ ⴽⵓ ⴰⵙⴰⴳⵎ ⴳ Fontes ⵉⵜⵜⵅⴷⴰⵎ ⴱⵍⴰ ⵜⴰⵙⴰⵔⵓⵜ. ⴽⴽⵓⵣ ⵔⴰⵏ ⵢⴰⵜ ⵜⵙⴰⵔⵓⵜ ⵜⴰⵍⵍⴰⵡⴰⵏⵜ:

| ⵜⴰⵙⴰⵔⵓⵜ | ⵎⴰⴷ ⵜⵔⵥⵎ | ⴱⵍⴰ ⵜⴰⵙⴰⵔⵓⵜ |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | ⴼⵔⴰⵏⵚⴰ: Judilibre (ⵜⵉⴳⵜⵜⴰⵡⵉⵏ ⵏ ⵜⵎⵃⴽⵎⵉⵏ) ⴷ Légifrance (ⵉⵣⵔⴼⴰⵏ) | ⴼⵔⴰⵏⵚⴰ ⵜⵇⵇⵏ. `list_jurisdictions` ⵉⵙⵎⴰⵍⴰ ⵜⵜ ⵓⵔ ⵜⵅⴷⴷⵎ. |
| `WLM_US_GOVINFO_KEY` | ⵜⵉⵡⵉⵍⴰⵢⵉⵏ ⵉⵎⵓⵏⵏ: ⴰⵔⵣⵣⵓ ⴳ govinfo (ⵜⵉⴳⵜⵜⴰⵡⵉⵏ ⵏ ⵜⵎⵃⴽⵎⵉⵏ ⵜⵉⴼⵉⴷⵉⵔⴰⵍⵉⵏ, Statutes at Large, public laws) | Fontes ⵉⵙⵙⵎⵔⴰⵙ `DEMO_KEY` ⵉⵜⵜⵓⴱⴹⴰⵏ: ⵎⴰⵙⵙⴰ 10 ⵏ ⵓⵔⵣⵣⵓ ⴳ ⵡⴰⵙⵙ ⵉ ⴽⵓ ⵜⴰⵏⵙⴰ IP. ⴰⵕⵥⵎ ⵏ ⵢⴰⵜ ⵜⴳⵜⵜⴰⵡⵜ ⵉⵜⵜⵓⵙⵙⵏⵏ ⴷ US Code ⵓⵔ ⵔⴰⵏ ⵜⴰⵙⴰⵔⵓⵜ. |
| `WLM_US_COURTLISTENER_KEY` | ⵜⵎⵃⴽⵎⵉⵏ ⵏ ⵜⵡⵉⵍⴰⵢⵉⵏ ⵏ US (`us-states`): ⵉⵣⵔⴼⴰⵏ ⵏ ⵜⵎⵃⴽⵎⵉⵏ ⵜⵉⵎⵥⵥⵉⵢⵉⵏ ⴷ ⵜⵉⵏⴰ ⵏ ⵓⵙⵏⴼⵍ ⵏ ⵜⵡⵉⵍⴰⵢⵉⵏ 50 ⴷ DC, ⵙⴳ CourtListener | ⵓⵔ ⵜⵉⵏⵉ, ⵜⵉⵎⵥⵥⵉⵢⵉⵏ ⵏ CourtListener ⵜⵙⵙⵓⵙⴼⴰⵏ (`list_jurisdictions` ⵜⵙⵙⴽⵏ ⵜⵜ ⴰⵎⵎ ⵓⵔ ⵜⵙⵙⴰⵡⴰⵍ). ⵜⵉⵎⵥⵥⵉⵢⵉⵏ ⵏ Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, District of Columbia, Colorado, Connecticut, Ohio, Wyoming ⴷ Delaware, ⴷ ⵉⵥⵥⵉⵢⵏ ⵜⴰⵙⴰⵔⵉⵏ ⵙⴳ Lexifina, ⴷⴰⵜⵜⴰⵡⴰⵍ ⴰⴷ. |
| `WLM_NZ_LEGISLATION_KEY` | ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ: ⵉⵙⵙⵎⵔⴰⵙⵏ ⵏ ⵜⵉⵡⵉⵍⴰⵢⵉⵏ ⵙⴳ Parliamentary Counsel Office (legislation.govt.nz), ⴰⵎⴰⵙⴰⵢ ⵓⵎⵓⵔⴰⵏ ⵏ ⵜⵓⵙⵙⵓⵜ | ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ ⵜⵜⵓⵔⵔⴰ ⴷⴰⵔⴷ ⵙ ⵜⵓⵔⵏⴰ ⵏ Lexifina ⴰⵎ ⴷⴼⴼⵉⵔ (ⵓⵔ ⴷ ⴰⵎⴰⵙⴰⵢ ⵓⵎⵓⵔⴰⵏ, ⴷ ⵖⵔ ⵙⴳ ⴳ ⵓⵔⴰ). |
| `WLM_NZ_OPENLAW_KEY` | ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ: ⵉⵙⵙⵎⵔⴰⵙⵏ ⵏ ⵜⵓⵔⵎⴰⵏⵜ ⵙⴳ OpenLaw NZ (ⵓⵔ ⵜⵉⵙⵉ ⵓⵔ ⵜⵙⵓⵍⵜ; ⵉⵙⵙⵓⵎⵙⵏ ⵏ OpenLaw ⵜⵜⵓⵙⵙⵓⵏ; ⵓⵔ ⵜⵙⵙⵏⴰⵢ ⵙ ⵜⴳⵔⴰⵔⵜ. copy ⵜⵙⵎⵎⵓⵔ ⴰⵔ ⵢⴰⵏⴰⵢⵔ 2024, ACC appeals ⴳ District Court: ⵖⵓⵛⵜ 2019) | ⵉⵙⵙⵎⵔⴰⵙⵏ ⵏ ⵜⵓⵔⵎⴰⵏⵜ ⵏ ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ ⵜⵜⵓⵙⵙⵓⵏ. |
| `WLM_US_NY_KEY` | ⵉⵙⵙⵎⵔⴰⵙⵏ ⵏ ⵏⵢⵓ ⵢⵓⵔⴽ (NYS Laws) ⵙⴳ NY Senate Open Legislation, legislation.nysenate.gov | ⵉⵙⵙⵎⵔⴰⵙⵏ ⵏ ⵏⵢⵓ ⵢⵓⵔⴽ ⴳⴰⵏⵜ ⴰⴷ ⵜⵙⵓⵔⵔⴰ ⵙ ⵜⵓⵔⵏⴰ ⵏ Lexifina (ⵓⵔ ⵜⵉⵙⵉ ⴰⵙⴼⵓⵔ ⴰⵎⴰⵢⵏⵓ, ⴷ ⵢⴰⵏⵉ ⵉⵎⵉⵏ ⴰⵙⵓⵔⴰⵏ). |

ⵜⵉⵙⴰⵔⵓⵜⵉⵏ ⵓⵔ ⴳⵉⵏⵜ ⵜⵉⵎⵍⵣⴰⵎⵉⵏ. ⵜⵣⵎⵔⴷ ⴰⴷ ⵜⵏⵜ ⵜⵔⵏⵓⴷ ⴷⴼⴼⵉⵔ.

## ⴰⵔⵏⵓ ⵏ ⵢⴰⵜ ⵜⵙⴰⵔⵓⵜ

**ⵙ ⵓⵎⵙⵔⵙ.** ⵎⴽ ⵉⵜⵜⵓⵙⵔⵙ Fontes, ⴰⵎⵙⵔⵙ ⴰⴷ ⴽ ⵉⵙⵇⵙⴰ ⵎⴰ ⵜⵔⵉⴷ ⴰⴷ ⵜⵔⵏⵓⴷ ⵜⵉⵙⴰⵔⵓⵜⵉⵏ. ⴳ Mac, ⴽⵍⵉⴽⵉ ⴼ
**ⵔⵏⵓ ⵜⵉⵙⵓⵔⴰ**, ⵏⵖ ⴼ **ⵉⴽⵎⵍ** ⵎⴰ ⵜⵔⵉⴷ ⴰⴷ ⵜⵣⵔⵉⴷ; ⴳ Windows, ⵔⴰⵔ ⴼ ⵓⵙⵇⵙⵉ (ⴷⴼⵄ Enter ⵎⴰ ⵜⵔⵉⴷ ⴰⴷ ⵜⵣⵔⵉⴷ).
ⵉ ⵓⵔⵏⵓ ⵏⵖ ⴰⴱⴷⴷⵍ ⵏ ⵜⵙⴰⵔⵓⵜⵉⵏ ⴷⴼⴼⵉⵔ, ⵙⵙⵓⵙⵔ **Add or change keys**:

- Mac: ⵕⵥⵎ ⴰⵙⵏⵙ Fontes Installer ⵜⵉⴽⴽⵍⵜ ⵢⴰⴹⵏ ⵜⵙⵜⵢⴷ **ⵔⵏⵓ ⵏⵖ ⵙⵏⴼⵍ ⵜⵉⵙⵓⵔⴰ**.
- Windows: ⵕⵥⵎ Start menu, ⵢⴰⴹⵏ **Fontes** → **ⵔⵏⵓ ⵏⵖ ⵙⵏⴼⵍ ⵜⵉⵙⵓⵔⴰ**.

ⵎⴰⴷ ⵜⴰⵔⴰⴷ ⵓⵔ ⵉⵜⵜⴱⴰⵢⴰⵏ. ⵉ ⴽⵓ ⵜⴰⵙⴰⵔⵓⵜ: ⵙⵙⵏⴹⵢ ⵜⵜ, ⴷⴼⵄ Enter ⵎⴰ ⵜⵔⵉⴷ ⴰⴷ ⵜⵃⴹⵓⴷ ⵜⵉⵏ ⵍⵍⴰⵏ, ⵏⵖ ⴰⵔ `-` ⴰⴷ ⵜⵜ ⵜⴽⴽⵙⴷ.
ⵜⵉⵙⴰⵔⵓⵜⵉⵏ ⴽⵛⵛⵎⵏⵜ ⵖⵔ ⴽⵓ ⴰⵙⵏⵙ ⵍⵍⵉ ⴳ ⵉⵍⵍⴰ Fontes.

**ⵙ ⵓⵙⵖⵣⴼ ⵏ Claude Desktop (.mcpb).** ⵕⵥⵎ Claude > Settings > Extensions > Fontes ⵜⴰⵔⴰⴷ ⵉⴳⵔⴰⵏ.
ⴽⵓⵍⵍⵓ ⵓⵔ ⴳⵉⵏ ⵉⵎⵍⵣⴰⵎⵏ.

**ⵙ ⵓⴼⵓⵙ.** ⵔⵏⵓ ⵉⵎⵙⵏⴼⴰⵍⵏ ⵖⵔ ⵓⵃⵔⵉⴼ `env` ⵏ ⵓⴽⵛⵛⵓⵎ `fontes` ⴳ ⵓⴼⴰⵢⵍⵓ ⵏ ⵜⵡⵍⴰ MCP ⵏ ⵓⵙⵏⵙ ⵏⵏⴽ:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

ⴰⵍⵙ ⴰⵙⵏⵙ ⴷⴼⴼⵉⵔ ⴽⵓ ⴰⵙⵏⴼⵍ.

## ⴼⵔⴰⵏⵚⴰ: PISTE (ⵙ ⵓⵖⴰⵔ)

1. ⵙⵏⵓⵍⴼⵓ ⴰⵎⵉⴹⴰⵏ ⴳ [piste.gouv.fr](https://piste.gouv.fr). ⴰⵢⴰ ⵉⵙⵙⴽⵏ ⵉⵙ ⵜⵇⴱⵍⴷ ⵜⵉⵡⵜⵉⵍⵉⵏ ⵏ PISTE (CGU).
2. ⴷⴷⵓ ⵖⵔ API > **Consentement CGU API**. ⵇⴱⵍ ⵜⵉⵡⵜⵉⵍⵉⵏ ⵏ **JUDILIBRE** ⴷ **Légifrance** (production).
3. ⵙⵏⵓⵍⴼⵓ ⵢⴰⵏ **production application**. `APP_SANDBOX` ⵍⵍⵉ ⴽ ⵉⵜⵜⵓⵙⵏⵓⵍⴼⴰⵏ ⵓⵔ ⵉⵣⵎⵉⵔ ⴰⴷ ⵢⴰⵡⴹ production.
   ⴳ "Modifier l'application", ⵙⵜⵢ **JUDILIBRE (production)** ⴷ **Légifrance (production)**, ⵙⵙⵏⵜⵉ ⵜⵙⵙⵓⵙⵔⴷ.
4. ⵕⵥⵎ ⴰⵙⵎⵙⵍ **Authentification** ⵏ ⵓⵙⵏⵙ. ⵙⵏⵖⵍ `client_id` ⴷ `client_secret`.
5. ⵙⵙⵓⵙⵔ **Add or change keys** ⵜⵙⵙⵏⴹⵢⴷ ⵜⵏ.

ⵜⵉⵡⵜⵉⵍⵉⵏ, ⵙ ⵓⵙⵎⴰⵔⵓⵙ:

- ⵉⵙⴼⴽⴰ: Licence Ouverte / Etalab 2.0. ⴰⵙⵙⵎⵔⵙ ⵜⵉⴽⴽⵍⵜ ⵢⴰⴹⵏ, ⵓⵍⴰ ⴰⵙⵙⵎⵔⵙ ⴰⵎⵙⴱⴰⴷⵍ, ⵉⵜⵜⵓⵙⵓⵔⵔⵓ ⵎⴰ ⵉⵜⵜⵓⵙⵎⴰⵍ ⵓⵙⴰⴳⵎ.
- ⵓⵔ ⵙⵙⵓⴼⵖ ⵓⵍⴰ ⵜⴱⴹⵓⴷ ⵜⵉⵙⴰⵔⵓⵜⵉⵏ ⵏⵏⴽ. ⵎⴰ ⴼⴼⵖⵏⵜ, ⵉⵏⵉ ⵜ ⵉ PISTE.
- API ⵏ Légifrance ⴷ ⵜⴰⵏⴰⴼⵓⵜ beta. ⵜⵣⵎⵔ ⴰⴷ ⵜⵃⴱⵙ, ⴷ ⵖⵓⵔⵙ ⵜⵉⵍⴰⵙ (ⵉ ⵜⵙⵉⵏⵜ, ⵜⵓⵙⴷⵉⴷⵜ ⴷ ⵡⴰⵙⵙ).
- ⵉⴹⵕⵉⵚⵏ ⵏ Légifrance ⵓⵔ ⴳⵉⵏ ⵜⴰⵏⵖⵍⴰ ⵜⴰⵏⵚⵍⵉⵜ. ⵖⴰⵙ PDF ⵉⵜⵜⵓⵙⵎⵔⴰⵏ ⵏ Journal officiel ⴰⵢⴷ ⵉⴳⴰⵏ ⴰⵏⵚⵍⵉ.
- Judilibre: ⵓⵔ ⵙⵙⵎⵔⴰⵙ ⵉⵙⵎⴰⵡⵏ ⵏ ⵉⵏⴰⴹⴰⵏ ⵏⵖ ⵉⵎⴰⵔⴰⵢⵏ ⴰⴷ ⵜⵙⵙⵓⴷⵙⴷ, ⵜⵙⵎⵣⴰⵣⴰⵍⴷ ⵏⵖ ⵜⵙⵙⵏⵜⵍⴷ ⵜⵉⵡⵓⵔⵉ ⵏⵏⵙⵏ
  (Code de l'organisation judiciaire art. L111-13; ⴷ ⴰⴱⵓⵔⵔⵓ ⴰⵏⵙⵎⵓⵏ).
- Judilibre: ⴹⴼⵕ GDPR. ⵓⵔ ⵜⵔⴰⵔⴷ ⴰⴷ ⵜⵙⵙⵏⴷ ⵉⵎⴷⵓⴽⴰⵍ ⵉⵜⵜⵓⴼⴼⵔⵏ.

ⵜⵉⵍⴰⵙ ⵏⵏⴽ ⵍⵍⴰⵏⵜ ⴳ PISTE ⴷⴷⴰⵡ API Sélectionnées > Actions > Consulter les quotas.

## ⵜⵉⵡⵉⵍⴰⵢⵉⵏ ⵉⵎⵓⵏⵏ: api.data.gov (ⵙ ⵓⵖⴰⵔ)

1. ⴷⴷⵓ ⵖⵔ [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (ⵜⴰⵙⴰⵔⵓⵜ ⵜⵜⴱⴰⵢⴰⵏ ⴳ ⵓⴳⴷⵉⴷ)
   ⵏⵖ [api.data.gov/signup](https://api.data.gov/signup/) (ⵜⴰⵙⴰⵔⵓⵜ ⵜⵜⴰⵙⴷ ⵙ ⵜⵉⵔⵉⵜ ⵜⴰⵍⵉⴽⵜⵕⵓⵏⵉⵜ).
2. ⴰⵔ ⵉⵙⵎ ⵏⵏⴽ ⴷ ⵜⵉⵔⵉⵜ ⵏⵏⴽ ⵜⴰⵍⵉⴽⵜⵕⵓⵏⵉⵜ. ⴰⵢⴳⵔ "how will you use it" ⵓⵔ ⵉⴳⵉ ⴰⵎⵍⵣⴰⵎ.
3. ⵙⵏⵖⵍ ⵜⴰⵙⴰⵔⵓⵜ ⵏ 40 ⵏ ⵉⵙⴽⴽⵉⵍⵏ.
4. ⵙⵙⵓⵙⵔ **Add or change keys** ⵜⵙⵙⵏⴹⵢⴷ ⵜⵜ ⴰⵎⵎ ⵜⴰⵙⴰⵔⵓⵜ ⵏ US.

ⵜⵉⵡⵜⵉⵍⵉⵏ, ⵙ ⵓⵙⵎⴰⵔⵓⵙ:

- ⵙ ⵜⵙⴰⵔⵓⵜ ⵏⵏⴽ, govinfo ⵉⵙⵓⵔⵔⵓ ⴰⵔ 36 000 ⵏ ⵜⵓⵜⵔⵉⵡⵉⵏ ⴳ ⵜⵙⵔⴰⴳⵜ.
- ⵓⵔ ⵏⵓⴼⵉ ⵜⵉⵡⵜⵉⵍⵉⵏ ⵏ ⵓⵙⵙⵎⵔⵙ ⵉⵥⵍⵉⵏ ⵙ API (api.data.gov/terms/ ⵓⵔ ⵉⵍⵍⵉ). ⵓⵔ ⵉⵜⵜⵓⵙⵏⵇⴷ.
  ⵥⵕ [ⵜⵉⵙⵔⵜⵉⵜⵉⵏ ⵏ govinfo](https://www.govinfo.gov/about/policies) ⴷ
  [ⵜⴰⵙⵔⵜⵉⵜ ⵏ ⵜⵓⴼⵍⴰ ⵏ data.gov](https://data.gov/privacy-policy/).
- ⴰⵔⵔ ⵜⴰⵙⴰⵔⵓⵜ ⵖⵓⵔⴽ ⵡⴰⵃⴷⴽ.

## ⵜⵎⵃⴽⵎⵉⵏ ⵏ ⵜⵡⵉⵍⴰⵢⵉⵏ ⵏ US: CourtListener (ⵙ ⵓⵖⴰⵔ)

CourtListener ⵉⵙⵙⵎⵔⴰⵙ ⵜⵜ [Free Law Project](https://free.law), ⵜⴰⵎⵙⵙⵓⵔⵜ (non-profit) ⵉⵜⵜⵓⵔⵏⵏⵓⵏ ⵉⵣⵔⴼⴰⵏ ⵏ ⵜⵎⵃⴽⵎⵉⵏ ⵏ US ⵙⴳ ⵓⵙⴳⵡⴰⵙ 2010, ⵜⵙⵙⵓⴼⵖ ⵜⵏⵜ ⵙ ⵓⵖⴰⵔ ⵉ ⵡⴰⵔ ⴽⵓ ⵢⴰⵏ. ⵙ ⵓⵙⵎⵎⵓⵜⵜⵉ ⵏⵏⵙ, ⵉⵍⵍⴰ ⴳⵉⵙ ⵓⴳⴰⵔ ⵏ ⵜⵙⵄⴰ ⵏ ⵎⵉⵍⵢⵓⵏ ⵏ ⵉⵣⵔⴼⴰⵏ. ⵓⵔ ⵉⴳⵉ ⴰⵙⴰⴳⵎ ⴰⵏⵚⵍⵉ: ⵜⵎⵃⴽⵎⵉⵏ ⴷ ⵉⵜⵜⵓⵙⴼⵖⵏ ⵉⵣⵔⴼⴰⵏ ⵏⵏⵙⵏ, ⴷ CourtListener ⵜⵙⵎⵓⵏ ⵜⵏⵜ ⵙⴳ ⵜⵉⵏⴰⵡⵉⵏ ⵏ ⵜⵎⵃⴽⵎⵉⵏ ⴷ ⵙⴳ ⵉⵎⵓⵏⵏ ⵏ ⵉⵣⵔⴼⴰⵏ ⵉⵜⵜⵓⵙⴽⴰⵏⵏ (scanned). ⴽⵓ ⵜⴰⵔⵔⴰⵢⵜ ⵏ Fontes ⵙⴳ ⵜⵏⵏ ⵜⵙⵙⵏⵓⵎⵎⴰⵍ ⴰⵢⴰ. Fontes ⵓⵔ ⵉⵍⵍⵉ ⴷ Free Law Project ⵜⵉⵍⵍⵉ.

1. ⵙⵏⵓⵍⴼⵓ ⴰⵎⵉⴹⴰⵏ ⴰⵍⴰⵡⴰⵏ ⴳ [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. ⵔⵣⵓ ⵜⴰⵎⵓⵔⵜ ⵏⵏⴽ ⵜⵙⵏⵖⵍⴷ API token ⵏⵏⴽ.
3. ⵙⵙⵓⵙⵔ **Add or change keys** ⵜⵙⵙⵏⴹⵢⴷ ⵜⵜ ⴰⵎⵎ ⵜⴰⵙⴰⵔⵓⵜ ⵏ CourtListener.

ⵜⵉⵡⵜⵉⵍⵉⵏ, ⵙ ⵓⵙⵎⴰⵔⵓⵙ ([ⵜⵉⵡⵜⵉⵍⵉⵏ ⵜⵉⵙⴽⴽⵉⵍⵉⵏ](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- token ⵉⴳⴰ ⵏⵏⴽ ⵖⴰⵙ: ⴰⵔ ⵜⵜ ⵜⵙⴱⴹⵓⵜ, ⴰⵔ ⵜⵜ ⵜⵙⵎⵓⵏⵜ ⴷ ⵜⵉⵏⴰ ⵏ ⵜⵓⵜⵔⴰ ⵏⵏ, ⴰⵔ ⵜⵜ ⵜⵙⵓⵣⵣⵓⵜ, ⴷ ⴰⵔ ⵜⵙⵙⵎⵔⵙⴷ ⵜⵉⵎⵉⴹⴰⵏⵉⵏ ⵉⵎⵣⵡⵓⵔⴰ.
- ⵏⵏⵉⵜ ⴰⵢⴷ ⵉⵎⴰⵍⴰⵏ ⵎⴰⵢ ⵉⴼⵓⴽⵏ ⵓⵙⵏⵙ ⵏ AI ⵙ token ⵏⵏⴽ.
- ⴰⵔ ⵜⵙⵙⵏⵓⵎⵎⴰⵍⵜ ⴰⵙⵏⴼⵍⵓⵍ ⵏ AI ⵏ ⵉⵙⴼⴽⴰ ⵏⵏⵙⵏ ⵎⵎⵉ ⵉⵜⵜⵓⵙⵏⴼⵍⵍⴰ, ⵉⵜⵜⵓⵙⵏⵎⵍⴰ ⵏⵖ ⵉⵜⵜⵓⵙⵏⵇⴷ ⵙ Free Law Project.
- ⴰⵎⵉⴹⴰⵏ ⴰⵍⴰⵡⴰⵏ ⵉⵙⵓⵔⵔⵓ ⵏ 5 ⵏ ⵜⵓⵜⵔⵉⵡⵉⵏ ⴳ ⵜⵙⵔⴰⴳⵜ, 50 ⴳ ⵜⵙⴰⵄⵜ ⴷ 125 ⴳ ⵡⴰⵙⵙ. ⴰⵔⵣⵣⵓ ⵢⴰⵏ ⵉⴳⴰ ⵜⵓⵜⵔⴰ ⵢⴰⵜ; ⴰⵔⵣⵣⵓ ⵏ ⵓⵣⵔⴼ ⵉⴳⴰ ⵙⵉⵏ ⵜⵓⵜⵔⵉⵡⵉⵏ. ⵜⴰⵎⵙⵙⵓⵔⵜ ⵏ Free Law Project ⵜⵙⵙⵓⵖⴰⵍ ⵉⵎⴰⵙⵏ ⴰⴷ ⴷⴰⴷⴷⴰ.
- CourtListener ⵓⵔ ⵜⵙⵙⵏⵏⴰⵎ ⵜⵉⴷⴷⵉ ⵏ ⵉⵙⵎⵔⵙⵏ. ⵙⵏⵇⴷ ⴰⵣⵔⴼ ⵙ ⵜⵏⵏⴰⵙⵓⵙⵓⵏⵜ ⵏ ⵜⵎⵃⴽⵎⵜ ⴷⴰⵜ ⵏ ⵓⵙⵏⵙ ⵏⵏⴽ ⴼⵍⵍⴰⵙ.

## ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ: Parliamentary Counsel Office (ⴰⵎⴷⴰⵍ)

ⵙ ⵓⵙⴰⵔⵓⵜ ⴰⵢ, ⵜⵉⵙⵓⵔⵔⴰⵙ ⵏ ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ (Acts ⴷ regulations) ⵜⵜⵓⵔⵔⴰⵏ ⵙⴳ ⴰⵎⴰⵙⴰⵢ ⵓⵎⵓⵔⴰⵏ legislation.govt.nz. ⵓⵔ ⵜⵙⵏⴰⵢ, ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ ⵜⵜⵓⵔⵔⴰ ⵙ ⵜⵓⵔⵏⴰ ⵏ Lexifina.

1. ⵙⵔⵙ ⵉⵎⵉⴰⵍ ⴷ contact@pco.govt.nz ⴷ ⵙⵎ ⵉⵙⵎ ⵏⵏⴽ ⴷ ⵜⴰⵢⵓⵏ ⵉⴷ ⵜⵙⵓⴰⵍⴷ ⴰⴷ ⵜⵙⵓⵔⵔⴷ ⴰⵙⴰⵔⵓⵜ (ⴼⵓⵔ ⴰⵏⴰⵍⵓⴽ, "ⵜⵓⵙⵙⵏⵜ ⵏ ⵜⵉⵙⴰⵔⵓⵜ ⵙ ⵓⴽⵓⵏⵜ AI").
2. ⴰⵙⴰⵔⵓⵜ ⴷⴰ ⴷⴰⵔⴷ ⵙ ⵉⵎⵉⴰⵍ. ⴰⵙⴰⵔⵓⵜ ⵏ maintainer ⴷⴰⵔⴷ ⵙ ⵙⵉⴷⴷⴰⵏ ⴷⴼⴼⵉⵔ; ⵓⵔ ⴰⵢⴷ ⴰⵎⵙⴰⵎⴷⵉ.
3. ⵙ ⵓⵙⴰⵔⵜ ⵏⵏⴽ, ⵓⵔⵔⴰ ⴰⴷ ⴰⵔⴰⵏ [API terms of use](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) ⵏ PCO.
4. ⴷⴼⴼⵓⵔ **Add or change keys** ⴷ ⵙⴰⴳⵓⵍ ⴰⵙⴰⵔⵓⵜ ⴰⵢ ⴰⵙⴰⵔⵓⵜ ⵏ ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ.

ⵙ ⵉⵎⴰⵙⵙⵓⵏ ⵏ ⵜⵡⵉⵍⴰⵢⵉⵏ:

- ⴰⵙⴰⵔⵓⵜ ⴰⵢ ⵏⵏⴽ: ⵓⵔ ⵜⵙⵙⴰⵢⵙⵙⵓ ⵙ ⴽⵔⴰ, ⴷ ⵓⵔ ⵜⵙⵓⵔⵔⴷ ⴷⴼⴼⵉⵔ ⴰⵙⴰⵔⵓⵜ ⴷ ⵙⴳ ⵓⵙⵏⵙ ⵏ ⵢⴰⵏ.
- ⵜⴰⵙⵙⴰⵢⵏⵜ 10,000 ⵜⵙⵓⵔⵔⴼⵉⵏ ⴰⵙⵙ ⵉ ⵓⵙⴰⵔⵓⵜ ⵢⴰⵏ (ⵜⵙⵓⵔⵔⴰⵏ ⵙ ⵓⴳⴰⵏⵉ ⴳ ⵓⵙⵙⴰⵏ ⵏ ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ), ⴷ 2,000 ⵜⵙⵓⵔⵔⴼⵉⵏ ⵏ ⴰⴷⵔⴰⵙ IP ⵢⴰⵏ ⴳ 5 ⵙⵓⴷⴷⴰⵙ.
- ⵜⵉⵎⴰⵙⴰⵢⵏⵉⵏ ⵜⵉⵙⵔⵉⵙⵉⵏ ⵏ ⵉⵙⴰⴳⵎⵏ ⵉⵎⴰⵙⴰⵢ ⵓⵔ ⵙⵓⴳⴳⵍ ⵙ ⵉⵙⴰⴳⵎⵏ ⵏ ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ ⴳ ⵓⵎⵥⴼⴰⵕ (PCO ⵓⵔ), ⴷⴰ ⵜⵙⵓⵔⵔⴰ ⵙ ⵜⵙⴰⴳⵍⵜ ⵜⴰⵙⴰⴽⴽⵏⵜ, ⴷ ⵖⵔ ⵓⵔ ⵜⵙⵏⵙⵏ ⵏⵖ ⴰⵢⴷ ⵓⵔ ⵜⵙⵙⵓⵜⵔ (ⵜⵉⵎⴰⵢⵏⵓⵜ 8). Fontes ⵜⵙⵔⵔⵉ ⵜⵉⵙⵙⵓⵔⴰⵏ ⴷ ⵜⵉⵙⴰⵔⵓⵜⵉⵏ.
- ⵙ ⵜⴰⵙⴰⵔⵓⵜ, Fontes ⵜⵜⵓⵔⵔⴰ ⴰⴷ ⵜⵉⵎⵓⵔⴰⵙⵉⵏ ⵜⵉⵎⵏⵉⴷⵉⵏ ⵙⴳ ⵓⵙⴰⴳⵎ ⵉⵏⵚⵉⴱⵏ: ⵙⵙⵓⵜⵔ `date` ⵖⵔ `get_legislation_provision`, `get_legislation_text` ⵏⵖ `get_legislation_toc`. `get_law_on_date` ⴷ `get_law_history` ⴰⵔ ⵙⵙⵎⵔⵙⵏ ⵜⴰⵎⵓⵔⵏⴰ ⵏ Lexifina.
- ⴰⵙⴰⵔⵓⵜ ⵜⵜⵓⵙⵙⵓⵏ ⵙ `api.legislation.govt.nz` ⴷ `www.legislation.govt.nz` ⴰⴽⴽⵏ, ⴳ ⵜⴰⵔⵔⵓⵜ, ⵙ https. ⵓⵔ ⵜⵜⵓⵙⵙⵓⵏ ⴳ ⵜⵙⵏⵙⵏⵜ ⵏⵏⵙⵏ ⴰⴽⴽⵏ ⴳ ⵓⴷⴷⵓⵏ ⴰⵙⵎⵏⵓⵔ.

## ⵏⵢⵓ ⵢⵓⵔⴽ: Open Legislation (ⵙ ⵓⵖⴰⵔ)

ⵏⵢⵓ ⵢⵓⵔⴽ ⵜⵓⵙⵙⵓⵍ ⴰⵙⴰⵔⵓⵜ ⵏⵏⴽ ⵜⴰⵎⵓⵔⴰⵏⵜ. ⴷⴼⴼⵓⵔ ⵏⵏⵙ, ⵉⵙⵙⵎⵔⴰⵙⵏ ⵏ ⵏⵢⵓ ⵢⵓⵔⴽ (NYS Laws) ⵜⵜⵓⵔⵔⴰⵏ ⵙⴳ NY Senate Open Legislation, legislation.nysenate.gov. ⵓⵔ ⵜⵙⵏⴰⵢ ⵙ ⵓⵙⴰⵔⵓⵜ, ⵏⵢⵓ ⵢⵓⵔⴽ ⴰⴽⴽⴰ ⵜⵙⵓⵔⵔⴰ ⵙ ⵜⵓⵔⵏⴰ ⵏ Lexifina.

1. ⵙⵙⵓⵍ ⴰⵙⴰⵔⵓⵜ ⵏⵏⴽ ⵜⴰⵎⵓⵔⴰⵏⵜ ⵙⴳ NY Senate Open Legislation ⴷ legislation.nysenate.gov ⵙ ⵓⵙⵏⵙⵉ ⵏ ⵜⵙⵓⵍⵜ .
2. ⴷⴼⴼⵓⵔ **ⵔⵏⵓ ⵏⵖ ⵙⵏⴼⵍ ⵜⵉⵙⵓⵔⴰ** ⴷ ⵙⴳⴰⵍ ⴰⵙⴰⵔⵓⵜ ⴰⵢ ⴰⵙⴰⵔⵓⵜ ⵏ ⵏⵢⵓ ⵢⵓⵔⴽ.

ⵙ ⵉⵎⴰⵙⵙⵓⵏ ⵏ ⵜⵡⵉⵍⴰⵢⵉⵏ:

- ⴰⵙⴰⵔⵓⵜ ⵜⵜⵓⵙⵙⵓⵏ ⴳ ⵜⴰⵙⵙⵓⵏⵜ ⵏ ⵡⴰⵏⵓ (URL query) ⵙ legislation.nysenate.gov ⵓⵔ ⵜⵉⵎⴰⵙⵙⵓⵏ ⵏ ⵜⴰⵏⴰ ⵓⵍⴰ. ⵓⵔ ⵜⵜⵓⵙⵙⵓⵏ ⴳ ⵜⵙⵏⵙⵏⵜ ⵏⵏⵙⵏ, ⴷ ⴰⴷ ⴰⵙⵙⵏⵓⵍ ⵉⵙⵓⴳⴳⵍⵏ.
- ⵓⵙⵙⵓⵍ ⵏ Fontes ⵙⵓⵔⵔⴷ ⵜⴰⵙⵏⴼⵍⵜ ⵏ ⵏⵢⵓ ⵢⵓⵔⴽ ⴳ 2026-12-02 ⴷ ⵓⵔ ⴳⵉⵍ ⴰⵡⴰⵍ ⵢⴰⵏ ⵉⵙⵙⵓⵎⵙⵏ ⵏ ⵓⵙⵎⵙⵓⵔ ⴰⵢⴰ.

## ⵎⴰⵏⵉ ⴳ ⵜⵜⵓⵃⴹⴰⵏⵜ ⵜⵙⴰⵔⵓⵜⵉⵏ

- **ⵙ ⵓⵎⵙⵔⵙ ⵏⵖ ⵙ ⵓⴼⵓⵙ:** ⴰⵎⵎ ⴰⴹⵕⵉⵚ ⴰⵎⴰⴳⵓ ⴳ ⵓⴼⴰⵢⵍⵓ ⵏ ⵜⵡⵍⴰ MCP ⵏ ⴽⵓ ⴰⵙⵏⵙ, ⴳ ⵓⵃⵔⵉⴼ `env` ⵏ ⵓⴽⵛⵛⵓⵎ
  `fontes`. ⴽⵓ ⵢⴰⵏ ⵉⵣⵎⵔⵏ ⴰⴷ ⵉⵖⵔ ⵉⴼⴰⵢⵍⵓⵜⵏ ⵏⵏⴽ ⵉⵣⵎⵔ ⴰⴷ ⵉⵖⵔ ⵜⵉⵙⴰⵔⵓⵜⵉⵏ.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` ⵏⵖ `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **ⴰⵙⵖⵣⴼ ⵏ Claude Desktop (.mcpb):** Claude ⵉⵃⴹⴰ ⵉⴳⵔⴰⵏ ⴰⴷ ⴳ ⵉⵙⵖⵜⴰⵢⵏ ⵏⵏⵙ ⵉⴳⴷⵍ ⵜⵏ ⵙ ⵓⵃⵟⵟⵓ ⴰⵎⵏⵏⴰⵢ ⵏ ⵓⵏⴳⵔⴰⵡ ⵏⵏⴽ
  (Keychain ⴳ Mac, Credential Manager ⴳ Windows).

ⵇⴱⵍ ⴽⵓ ⴰⵙⵏⴼⵍ, ⴰⵎⵙⵔⵙ ⵉⵃⴹⴰ ⵢⴰⵜ ⵜⵓⵏⵖⵉⵍⵜ ⵏ ⵓⴼⴰⵢⵍⵓ ⵏ ⵜⵡⵍⴰ ⵖⵔ ⵜⴰⵎ ⵏⵏⵙ (`<file>.fontes-backup-<time>`).
ⵜⵓⵏⵖⵉⵍⵉⵏ ⵍⵍⵉ ⵜⵜⵓⵙⴽⴰⵔⵏⵉⵏ ⴷⴼⴼⵉⵔ ⵎⴰ ⵜⵔⵏⵉⴷ ⵜⵉⵙⴰⵔⵓⵜⵉⵏ ⵙⵔⵏⵜ ⵜⵉⵙⴰⵔⵓⵜⵉⵏ ⴰⵏⵏ. ⴽⴽⵙ ⵜⵓⵏⵖⵉⵍⵉⵏ ⵜⵉⵇⴱⵓⵔⵉⵏ ⵓⵔ ⵜⵔⵉⴷ.

## ⴰⴱⴷⴷⵍ ⵏⵖ ⴰⴽⴽⵓⵙ ⵏ ⵢⴰⵜ ⵜⵙⴰⵔⵓⵜ

- ⵙⵙⵓⵙⵔ **Add or change keys**. ⵙⵙⵏⴹⵢ ⵜⴰⵙⴰⵔⵓⵜ ⵜⴰⵎⴰⵢⵏⵓⵜ ⴰⴷ ⵜⵜ ⵜⴱⴷⴷⵍⴷ, ⵏⵖ ⴰⵔ `-` ⴰⴷ ⵜⵜ ⵜⴽⴽⵙⴷ.
- ⵏⵖ ⵙⵏⴼⵍ ⴰⵃⵔⵉⴼ `env` ⵙ ⵓⴼⵓⵙ ⵜⴰⵍⵙⴷ ⴰⵙⵏⵙ.
- ⴰⴽⴽⵓⵙ ⵏ Fontes ⵉⴽⴽⴰⵙ ⴰⴽⵛⵛⵓⵎ ⵏⵏⵙ ⴰⴽⴽⵡ, ⵙ ⵜⵙⴰⵔⵓⵜⵉⵏ. ⵓⵔ ⵉⴽⴽⴰⵙ ⵜⵓⵏⵖⵉⵍⵉⵏ ⵏ ⵓⵃⵟⵟⵓ.
- ⵎⴰ ⵜⴼⴼⵖ ⵢⴰⵜ ⵜⵙⴰⵔⵓⵜ, ⴱⴷⴷⵍ ⵜⵜ ⵓⵍⴰ ⴳ ⵓⵙⴰⴳⵎ ⵏⵏⵙ: ⴳ PISTE, ⵙⵏⵓⵍⴼⵓ ⵜⵉⵙⴰⵔⵓⵜⵉⵏ ⵜⵉⵎⴰⵢⵏⵓⵜⵉⵏ ⵉ ⵓⵙⵏⵙ ⵏⵏⴽ;
  ⵉ api.data.gov, ⵙⵙⵓⵜⵔ ⵢⴰⵜ ⵜⵙⴰⵔⵓⵜ ⵜⴰⵎⴰⵢⵏⵓⵜ.

## ⵜⵓⵣⵉⵏⵉⵏ ⵍⵍⵉ ⵜⵣⵎⵔⴷ ⴰⴷ ⵜⵥⵕⴷ

| ⵜⵓⵣⵉⵏⵜ | ⴰⵏⴰⵎⴽ ⵏⵏⵙ |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | ⵓⵔ ⵜⵍⵍⵉ ⵜⴰⵙⴰⵔⵓⵜ ⵏ ⴼⵔⴰⵏⵚⴰ. ⵔⵏⵓ ⵢⴰⵜ. |
| `Inactive: needs a free PISTE account. ...` (ⴳ `list_jurisdictions`) | ⵢⴰⵜ ⵜⵖⴰⵡⵙⴰ. |
| `PISTE refused the client credentials ...` | ID ⵏⵖ secret ⵓⵔ ⵉⵚⵃⵉⵃ ⵏⵖ ⵓⵔ ⵉⵇⵇⵉⵎ ⵉⵜⵜⵅⴷⴰⵎ. ⵙⵏⵖⵍ ⵙⵉⵏ ⵜⵉⴽⴽⵍⵜ ⵢⴰⴹⵏ ⵙⴳ ⵓⵙⵎⵙⵍ Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | ⴰⵙⵏⵙ ⵏⵏⴽ ⵓⵔ ⵉⵎⵎⴰⵏ ⴳ API ⴰⵏⵏ, ⵏⵖ ⵓⵔ ⵜⵇⴱⵍⴷ ⵜⵉⵡⵜⵉⵍⵉⵏ ⵏⵏⵙ. ⵥⵕ ⵜⵉⴳⵓⵔⵉⵡⵉⵏ 2 ⴷ 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | ⵓⵔ ⵜⵍⵍⵉ ⵜⴰⵙⴰⵔⵓⵜ ⵏ US. ⴰⵔⵣⵣⵓ ⵉⵜⵜⵅⴷⴰⵎ ⵉ ⴽⵔⴰ ⵏ ⵜⵉⵖⵓⵔⵉⵡⵉⵏ ⴳ ⵡⴰⵙⵙ. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | ⵜⴰⵙⴰⵔⵓⵜ ⵏ ⵓⵙⴽⴰⵏ ⵜⴽⵎⵎⵍ. ⵔⵏⵓ ⵜⴰⵙⴰⵔⵓⵜ ⵏⵏⴽ. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | ⵜⴰⵙⴰⵔⵓⵜ ⵓⵔ ⵜⵚⵃⵉⵃ, ⵏⵖ ⵓⵔ ⵜⵜⵓⵙⵏⵇⴷ ⵙⴳ ⵜⵉⵔⵉⵜ ⵜⴰⵍⵉⴽⵜⵕⵓⵏⵉⵜ. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | ⴰⵙⴰⵔⵓⵜ ⵓⵔ ⵜⵍⵍⵉ, ⵏⵖ ⵜⵍⵍⵉ ⵙ ⵓⴳⴳⴰⵔ, ⵏⵖ ⵜⵙⵙⵏⴼⵍⵏ. ⵙⵔⵙ ⵓⵙⵙⵏⴽⴰⵔ, ⵏⵖ ⵙⵙⴰⵢⵍ contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | ⴰⵙⴰⵔⵓⵜ ⴳⵉⵙ ⴰⵙⵏⴰⵢ ⴷ ⴰⵙⵙⵏⵓⴳ ⵏⵖ ⴰⵙⵏⴰⵢ ⵓⵔ ⵜⵍⵍⵉ ⵙ ⴰⵙⴰⵔⵓⵜ. ⵙⵔⵙ ⵓⵙⵙⵏⴽⴰⵔ ⵓⵔ ⵜⵙⵏⴰⵢ ⵜⵓⵙⵙⵓⵜ ⴷ ⵉⵙⵏⴰⵢⵏ ⵉⵜⵏⵉⵏ. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | ⴰⵙⵉⵜⴻ ⵜⵙⵎⵙⴼⵕ ⴰⵙⵙⵓⵜⵔ. Fontes ⵓⵔ ⵜⵜⵓⵙⵙⴰⴼⵔⵓ ⵙ ⴰⴳⵍⴰⴷ; ⵙⵔⵙ ⵜⵙⵙⵏⴼⵍⴷ ⴰⴳⴳⵓⵔ ⴳ ⵜⵙⵓⵔⵜ ⴰⵎⵓⵔⴰⵏ. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | ⵙⵙⴰⵢⵍ ⵜⴰⵙⵙⵏⵜ ⴳ ⵓⴳⴰⵏⵉ ⴳ ⵓⵙⴰⵏ ⵏ ⵏⵢⵓ ⵣⵉⵍⴰⵏⴷ. |

ⴰⵣⴰⵍ ⵢⵓⵔⴰⵏ ⵉⵜⵜⵓⵃⵙⴰⴱ ⴰⵎⵎ ⵓⵔ ⵜⵍⵍⵉ ⵜⴰⵙⴰⵔⵓⵜ.

## ⵜⵉⵙⵓⵔⵔⴰ (WLM_PERMITTED)

ⵡⴰ ⵓⵔ ⵉⴳⵉ ⵜⴰⵙⴰⵔⵓⵜ API, ⴷ ⴰⵎⵙⵔⵙ ⵓⵔ ⵜ ⵉⵙⵖⵜⴰⵢ. **ⵙⵖⵜⵉ ⵜ ⵖⴰⵙ ⵎⴰ ⵖⵓⵔⴽ ⵜⴰⵙⵓⵔⵔⴰ ⴰⵏⵏ ⵙ ⵢⵉⵅⴼ ⵏⵏⴽ.**

ⴽⵔⴰ ⵏ ⵉⵙⴰⴳⵎⵏ ⵇⵇⵏⵏ ⵙ ⵓⵙⵍⵖⵓ ⴰⵛⴽⵓ ⵜⵉⵡⵜⵉⵍⵉⵏ ⵏⵏⵙⵏ ⵏⵖ ⴳ ⵜⵉⵙⵙⵓⵜⵔⴰ ⵏⵏⵙⵏ ⵜⵜⴳⴷⵍⵏ ⴰⵙⵙⵎⵔⵙ ⴰⵡⵓⵔⵎⴰⵏ ⴱⵍⴰ ⵜⴰⵙⵓⵔⵔⴰ.
ⵎⴰ ⵖⵓⵔⴽ ⵜⴰⵙⵓⵔⵔⴰ ⵙⴳ ⵓⵎⵙⵙⵓⴼⵖ, ⵕⵥⵎ ⴰⵙⴰⴳⵎ ⵙ ⵓⵔⵏⵓ ⵏ ⵓⵏⴳⵍ ⵏⵏⵙ ⵖⵔ `WLM_PERMITTED`, ⵙ ⵜⵉⵍⴽⵉⵎⵜ ⴳⵔⴰⵙⵏ, ⴳ ⵓⵃⵔⵉⴼ
`env`: `"WLM_PERMITTED": "in,de"`.

| ⴰⵏⴳⵍ | ⴰⵙⴰⴳⵎ |
|---|---|
| `az` | ⴰⴷⵔⴰⴱⵉⵊⴰⵏ: e-qanun.az (ⵜⴰⵎⴰⵡⵙⵉⵡⵜ ⵏ ⵜⵏⵣⵣⴰⵔⵜ) |
| `bh` | ⴱⴰⵃⵔⴰⵢⵏ: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | ⴽⵓⵍⵓⵎⴱⵢⴰ: Función Pública, Gestor Normativo (ⵉⵣⵔⴼⴰⵏ ⵉⵜⵜⵓⵙⵎⵓⵏⵏ) |
| `de` | ⴰⵍⵎⴰⵏⵢⴰ: NeuRIS (ⴰⵙⵉⵜ ⴰⴼⵉⴷⵉⵔⴰⵍ ⵏ ⵉⵏⵖⵎⵉⵙⵏ ⵉⵣⵔⴼⴰⵏⵏ, ⵜⴰⵏⴰⴼⵓⵜ ⵏ ⵓⵔⵎⵎ) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | ⵍⵢⵓⵏⴰⵏ: ⵜⴰⵙⵙⵓⴳⵓⵔⵜ ⵜⴰⵏⴰⵎⵓⵔⵜ, ⴰⵔⵣⵣⵓ ⴳ ⵜⵖⵓⵔⵉ ⵜⵓⵏⵚⵉⴱⵜ (search.et.gr) |
| `mu` | ⵎⵓⵔⵉⵙ: ⵜⴰⵎⵃⴽⵎⵜ ⵜⴰⵏⴼⵍⵉⵜ (supremecourt.govmu.org) |
| `sg` | ⵙⵏⵖⴰⴼⵓⵔⴰ: ⵜⵉⴳⵜⵜⴰⵡⵉⵏ ⵏ ⵜⵎⵃⴽⵎⵉⵏ (elitigation.sg) |

ⴱⵍⴰ ⵜⴰⵙⵓⵔⵔⴰ, Fontes ⵉⵜⵜⵉⵏⵉ: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
