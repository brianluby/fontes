> Ìtúmọ̀ yìí ni a ṣe pẹ̀lú ìrànlọ́wọ́ ẹ̀rọ. Ẹ̀dà Gẹ̀ẹ́sì ni ó ní àṣẹ.

# Àwọn kọ́kọ́rọ́ API

Fere gbogbo orísun nínú Fontes ń ṣiṣẹ́ láìsí kọ́kọ́rọ́. Mẹ́rin nílò kọ́kọ́rọ́ ọ̀fẹ́:

| Kọ́kọ́rọ́ | Ohun tí ó ń ṣí | Láìsí i |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | France: Judilibre (ìdájọ́ ilé-ẹjọ́) àti Légifrance (òfin) | France wà ní pípa. `list_jurisdictions` ń fi í hàn gẹ́gẹ́ bí èyí tí kò ṣiṣẹ́. |
| `WLM_US_GOVINFO_KEY` | United States: ìwádìí govinfo (èrò ilé-ẹjọ́ àpapọ̀, Statutes at Large, public laws) | Fontes ń lo `DEMO_KEY` tí a pín: ìwádìí bíi 10 lójoojúmọ́ fún àdírẹ́sì IP kọ̀ọ̀kan. A kò nílò kọ́kọ́rọ́ láti ṣí ìdájọ́ tí a mọ̀ àti US Code. |
| `WLM_US_COURTLISTENER_KEY` | Àwọn ilé-ẹjọ́ ìpínlẹ̀ US (`us-states`): àwọn ìdájọ́ àwọn ilé-ẹjọ́ gíga àti ti ẹjọ́ àtúnyẹ̀wò ní gbogbo ìpínlẹ̀ 50 àti DC, láti CourtListener | Láìsí i, àwọn ìdájọ́ CourtListener wà ní pípa (`list_jurisdictions` fi wọ́n hàn bí aláìṣiṣẹ́). Àwọn ilé-ẹjọ́ Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, Agbegbe Columbia, Colorado, Connecticut, Ohio, Wyoming àti Delaware, àti àwọn ìpinnu àtijọ́ láti àkọsílẹ̀ Lexifina, ṣì ń dáhùn. |
| `WLM_NZ_LEGISLATION_KEY` | New Zealand: òfin láti ọ̀dọ̀ Parliamentary Counsel Office (legislation.govt.nz), oníṣẹ́ ìtẹ̀jáde ìjọba | New Zealand ṣì ń dáhùn láti àkọsílẹ̀ Lexifina bí ó ti rí tẹ́lẹ̀ (kì í ṣe oníṣẹ́ ìtẹ̀jáde ìjọba, ó sì lè pẹ́ sí i). |
| `WLM_NZ_OPENLAW_KEY` | Ìdájọ́ ilé ẹjọ́ New Zealand láti OpenLaw NZ (kì í ṣe ti ìjọba; àwọn òfin OpenLaw kan; lílò tí kì í ṣe ti òwò). Ẹ̀dà náà parí ní January 2024 (ẹjọ́ ACC ní District Court: August 2019) | Ìdájọ́ ilé ẹjọ́ New Zealand wà ní pípa. |
| `WLM_US_NY_KEY` | Ofin New York (NYS Laws) láti ojúlé NY Senate Open Legislation, legislation.nysenate.gov | Àwọn òfin New York ṣì ń dáhùn láti inú àkọsílẹ̀ Lexifina (kì í ṣe olùtẹ̀jáde aláṣẹ, ó sì lè pẹ́). |

Àwọn kọ́kọ́rọ́ kò pọn dandan. O lè fi wọ́n kún un lẹ́yìn náà.

## Fífi kọ́kọ́rọ́ kún un

**Pẹ̀lú ẹ̀rọ ìfisílẹ̀.** Lẹ́yìn tí a bá ti ṣètò Fontes, ẹ̀rọ ìfisílẹ̀ yóò fún ọ ní àǹfààní láti fi
kọ́kọ́rọ́ kún un. Lórí Mac, tẹ **Fi kọ́kọ́rọ́ kún**, tàbí **Ó ti parí** láti fò ó; lórí Windows,
dáhùn ìbéèrè náà (tẹ Enter láti fò ó). Láti fi kọ́kọ́rọ́ kún un tàbí yí wọn padà lẹ́yìn náà, ṣe
ìfilọ́lẹ̀ **Add or change keys**:

- Mac: tún áàpù Fontes Installer ṣí kí o sì yan **Fi kọ́kọ́rọ́ kún tàbí yí i padà**.
- Windows: ṣí Start menu, lẹ́yìn náà **Fontes** → **Fi kọ́kọ́rọ́ kún tàbí yí i padà**.

Ohun tí o bá tẹ kò ní hàn. Fún kọ́kọ́rọ́ kọ̀ọ̀kan: lẹ̀ ẹ́, tẹ Enter láti pa èyí tí ó ti wà mọ́, tàbí tẹ `-`
láti yọ ọ́ kúrò. Àwọn kọ́kọ́rọ́ náà ń lọ sí gbogbo áàpù tí ó ti ní Fontes.

**Pẹ̀lú àfikún Claude Desktop (.mcpb).** Ṣí Claude > Settings > Extensions > Fontes kí o sì kún àwọn àyè
náà. Gbogbo wọn kò pọn dandan.

**Pẹ̀lú ọwọ́.** Fi àwọn variable náà kún búlọ́ọ̀kù `env` ti ìtẹ̀sí `fontes` nínú ètò MCP áàpù rẹ:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Tún áàpù náà bẹ̀rẹ̀ lẹ́yìn ìyípadà èyíkéyìí.

## France: PISTE (ọ̀fẹ́)

1. Ṣẹ̀dá àkọọ́lẹ̀ kan lórí [piste.gouv.fr](https://piste.gouv.fr). Èyí túmọ̀ sí gbígbà àwọn òfin ìlò PISTE
   (CGU).
2. Lọ sí API > **Consentement CGU API**. Gba àwọn òfin ìlò fún **JUDILIBRE** àti **Légifrance**
   (production).
3. Ṣẹ̀dá **production application** kan. `APP_SANDBOX` tí a ṣẹ̀dá fún ọ kò lè dé production. Lábẹ́
   "Modifier l'application", sàmì sí **JUDILIBRE (production)** àti **Légifrance (production)**, lẹ́yìn náà lò
   ó (apply).
4. Ṣí táàbù **Authentification** ti áàpù náà. Ṣe ẹ̀dà `client_id` àti `client_secret`.
5. Ṣe ìfilọ́lẹ̀ **Add or change keys** kí o sì lẹ̀ wọ́n.

Àwọn òfin ìlò, ní kúkúrú:

- Dátà: Licence Ouverte / Etalab 2.0. A gba àtúnlò láàyè, pẹ̀lú àtúnlò fún òwò, pẹ̀lú ìdárúkọ orísun.
- Má ṣe tẹ àwọn ẹ̀rí ìwọlé rẹ (credentials) jáde tàbí pín wọn. Sọ fún PISTE bí wọ́n bá jò síta.
- API Légifrance jẹ́ iṣẹ́ beta. A lè dá a dúró, ó sì ní àwọn quota (fún ìṣẹ́jú-àáyá, ìṣẹ́jú àti ọjọ́).
- Àwọn ọ̀rọ̀ Légifrance kì í ṣe ẹ̀dà ojúlówó. PDF Journal officiel tí a fọwọ́ sí nìkan ni ojúlówó.
- Judilibre: má ṣe lo orúkọ àwọn adájọ́ tàbí akọ̀wé ilé-ẹjọ́ láti ṣe àgbéyẹ̀wò, fi wé ara wọn tàbí sọ
  àsọtẹ́lẹ̀ nípa iṣẹ́ wọn (Code de l'organisation judiciaire art. L111-13; ẹ̀ṣẹ̀ ọ̀daràn).
- Judilibre: tẹ̀lé GDPR. Má ṣe gbìyànjú láti tún dá àwọn ẹgbẹ́ ẹjọ́ mọ̀.

Àwọn quota rẹ wà nínú PISTE lábẹ́ API Sélectionnées > Actions > Consulter les quotas.

## United States: api.data.gov (ọ̀fẹ́)

1. Lọ sí [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (kọ́kọ́rọ́ náà ń hàn lórí ojú-ìbòjú)
   tàbí [api.data.gov/signup](https://api.data.gov/signup/) (a ń fi kọ́kọ́rọ́ náà ránṣẹ́ sí ọ nípasẹ̀ ímeèlì).
2. Tẹ orúkọ àti ímeèlì rẹ. Àyè "how will you use it" kò pọn dandan.
3. Ṣe ẹ̀dà kọ́kọ́rọ́ oní-lẹ́tà 40 náà.
4. Ṣe ìfilọ́lẹ̀ **Add or change keys** kí o sì lẹ̀ ẹ́ gẹ́gẹ́ bí kọ́kọ́rọ́ US.

Àwọn òfin ìlò, ní kúkúrú:

- Pẹ̀lú kọ́kọ́rọ́ tìrẹ, govinfo gba ìbéèrè tó 36,000 láàyè ní wákàtí kan.
- A kò rí òfin ìlò pàtó fún API náà (api.data.gov/terms/ kò sí). A kò tíì jẹ́rìí sí i. Wo
  [àwọn ìlànà govinfo](https://www.govinfo.gov/about/policies) àti
  [ìlànà ìpamọ́ àṣírí data.gov](https://data.gov/privacy-policy/).
- Pa kọ́kọ́rọ́ náà mọ́ fún ara rẹ.

## Àwọn ilé-ẹjọ́ ìpínlẹ̀ US: CourtListener (ọ̀fẹ́)

[Free Law Project](https://free.law) ló ń darí CourtListener; àjọ aláìlérè (non-profit) ni, tí ó ti ń kó àwọn ìdájọ́ ilé-ẹjọ́ US jọ láti ọdún 2010, tí ó sì ń fi wọ́n sílẹ̀ fún gbogbo ènìyàn lọ́fẹ̀ẹ́. Gẹ́gẹ́ bí ìkà rẹ̀ ṣe fi hàn, ó ní ìdájọ́ tí ó ju mílíọ̀nù mẹ́sàn-án lọ. Kì í ṣe orísun àṣẹ: àwọn ilé-ẹjọ́ ló ń tẹ àwọn ìdájọ́ tiwọn jáde, CourtListener sì ń kó wọn jọ láti inú ojú-ìwé ayélujára àwọn ilé-ẹjọ́ àti àwọn ìwé ìròyìn òfin tí a ṣàyẹ̀wò (scan). Gbogbo ìdáhùn Fontes láti ibẹ̀ ń sọ èyí. Fontes kò ní ìbáṣepọ̀ kankan pẹ̀lú Free Law Project.

1. Ṣẹ̀dá àkọọ́lẹ̀ ọ̀fẹ́ kan lórí [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Ṣí profile rẹ kí o sì ṣe ẹ̀dà API token rẹ.
3. Ṣe ìfilọ́lẹ̀ **Add or change keys** kí o sì lẹ̀ ẹ́ gẹ́gẹ́ bí kọ́kọ́rọ́ CourtListener.

Àwọn òfin ìlò, ní kúkúrú ([àwọn òfin kíkún](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Token náà jẹ́ tìrẹ nìkan: má ṣe pín in, má ṣe dà á pọ̀ mọ́ ti àwọn ẹlòmíì tàbí tà á, má sì lo àkọọ́lẹ̀ púpọ̀.
- Ìwọ ni o ní ẹrù ohun tí áàpù AI bá ṣe pẹ̀lú token rẹ.
- Má ṣe fi ìtúpalẹ̀ AI lórí dátà wọn hàn bí ohun tí Free Law Project ṣe, fọwọ́ sí tàbí ṣàyẹ̀wò.
- Àkọọ́lẹ̀ ọ̀fẹ́ kan gba ìbéèrè 5 ní ìṣẹ́jú kan, 50 ní wákàtí kan àti 125 lójoojúmọ́. Ìwádìí kan jẹ́ ìbéèrè kan; ṣíṣí ìdájọ́ kan jẹ́ ìbéèrè méjì. Ọmọ ẹgbẹ́ Free Law Project ń gbé àwọn ààlà náà sókè.
- CourtListener kò ṣèlérí pé ó péye. Ṣe àfiwé ìdájọ́ kan pẹ̀lú ẹ̀dà ilé-ẹjọ́ kí o tó gbẹ́kẹ̀lé e.

## New Zealand: Parliamentary Counsel Office (ọ̀fẹ́)

Pẹ̀lú kọ́kọ́rọ́ yìí, òfin New Zealand (Acts àti regulations) ni a ń kà láti ọ̀dọ̀ oníṣẹ́ ìtẹ̀jáde ìjọba legislation.govt.nz. Láìsí i, New Zealand ṣì ń dáhùn láti àkọsílẹ̀ Lexifina.

1. Kọ ímeèlì sí contact@pco.govt.nz pẹ̀lú orúkọ rẹ àti ìdí tí o fi nílò kọ́kọ́rọ́ (fún àpẹẹrẹ, "ìwádìí òfin pẹ̀lú olùrànlọ́wọ́ AI").
2. Kọ́kọ́rọ́ náà ń wá nípasẹ̀ ímeèlì. Ti maintainer dé ní ọjọ́ méjì; ìyẹn kì í ṣe ìlérí.
3. Nípa lílò ú, o gbà sí [API terms of use](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) ti PCO.
4. Sáré **Add or change keys** kí o sì lẹ̀ ẹ́ mọ́ gẹ́gẹ́ bí kọ́kọ́rọ́ New Zealand.

Ní kúkúrú nípa àwọn ìpínlẹ̀:

- Kọ́kọ́rọ́ náà jẹ́ ti ara ẹni: má ṣe pín in, má sì so ó mọ́ sọ́fítíwia fún àwọn ẹlòmíràn.
- Ààlà ni 10,000 ìbéèrè lójoojúmọ́ fún kọ́kọ́rọ́ kọ̀ọ̀kan (ó tún bẹ̀rẹ̀ ní ọ̀gànjọ́ ní àkókò New Zealand), àti 2,000 ìbéèrè fún àdírẹ́sì IP kọ̀ọ̀kan ní ìṣẹ́jú 5.
- Òfin àkọ́kọ́ tí ilé-iṣẹ́ kan tẹ̀ jáde (kì í ṣe PCO) wá láti iṣẹ́ àdánwò, ó sì lè jẹ́ àìpéye tàbí àìpé (clause 8). Fontes ń fi irú àwọn wọ̀nyí hàn pẹ̀lú àwọn ìsopọ̀ wọn. Ó ń kà wọ́n nìkan nígbà tí ọ̀rọ̀ wọn bá wà lórí legislation.govt.nz, ó sì ń sọ ọ́ pẹ̀lú ìkìlọ̀; nígbà tí ọ̀rọ̀ bá wà lórí ojú-òpó ilé-iṣẹ́ náà, ó ń fi ìsopọ̀ hàn nìkan, kì í kà á.
- Pẹ̀lú kọ́kọ́rọ́ náà, Fontes tún ń ka àwọn ẹ̀dà àtijọ́ láti ojú-ìwé ìjọba: fi `date` ránṣẹ́ sí `get_legislation_provision`, `get_legislation_text` tàbí `get_legislation_toc`. `get_law_on_date` àti `get_law_history` ṣì ń lo àkọsílẹ̀ Lexifina.
- Kọ́kọ́rọ́ náà ni a ń fi ránṣẹ́ sí `api.legislation.govt.nz` àti `www.legislation.govt.nz` nìkan, nínú header, lórí https. A kì í fi ránṣẹ́ sí àdírẹ́sì mìíràn, kódà lẹ́yìn redirect.

## New York: Open Legislation (ọ̀fẹ́)

New York nílò kọ́kọ́rọ́ ọ̀fẹ́ tirẹ̀. Pẹ̀lú rẹ̀, àwọn òfin New York (NYS Laws) ni a ń kà láti ojúlé NY Senate Open Legislation, legislation.nysenate.gov. Láìsí rẹ̀, New York ṣì ń dáhùn láti inú àkọsílẹ̀ Lexifina.

1. Gba kọ́kọ́rọ́ ọ̀fẹ́ tirẹ̀ láti ojúlé NY Senate Open Legislation (legislation.nysenate.gov).
2. Ṣiṣẹ́ **Fi kọ́kọ́rọ́ kún tàbí yí i padà** kí o sì lẹ̀ ẹ́ mọ́ bí kọ́kọ́rọ́ New York.

Ohun tí o gbọ́dọ̀ mọ̀:

- A fi kọ́kọ́rọ́ náà ránṣẹ́ nínú àdírẹ́sì wẹ́ẹ̀bù (ìbéèrè URL) sí legislation.nysenate.gov, ọ̀nà kan ṣoṣo tí API ti ṣàlàyé. Kò lọ sí àdírẹ́sì mìíràn kankan, àní lẹ́yìn àtúnṣe ọ̀nà (redirect).
- Olùtọ́jú Fontes ka ojú ìwé ìpèsè New York ní 2026-12-02, kò sì rí ohunkóhun tó ń dí lílo yìí lọ́wọ́.

## Ibi tí a ń tọ́jú àwọn kọ́kọ́rọ́ sí

- **Ẹ̀rọ ìfisílẹ̀ tàbí pẹ̀lú ọwọ́:** gẹ́gẹ́ bí ọ̀rọ̀ lásán nínú fáìlì ètò MCP ti áàpù kọ̀ọ̀kan, nínú búlọ́ọ̀kù
  `env` ti ìtẹ̀sí `fontes`. Ẹnikẹ́ni tí ó lè ka àwọn fáìlì olùlò rẹ lè ka àwọn kọ́kọ́rọ́ náà.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` tàbí `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Àfikún Claude Desktop (.mcpb):** Claude ń tọ́jú àwọn àyè wọ̀nyí sínú ètò rẹ̀, ó sì ń dáàbò bò wọ́n pẹ̀lú
  ibi ìpamọ́ aláàbò ti ètò rẹ (Keychain lórí Mac, Credential Manager lórí Windows).

Ṣáájú ìyípadà kọ̀ọ̀kan, ẹ̀rọ ìfisílẹ̀ ń fi ẹ̀dà fáìlì ètò náà pamọ́ sí ẹ̀gbẹ́ rẹ̀
(`<file>.fontes-backup-<time>`). Àwọn ẹ̀dà tí a ṣe lẹ́yìn tí o fi kọ́kọ́rọ́ kún un ní àwọn kọ́kọ́rọ́ náà nínú
pẹ̀lú. Pa àwọn ẹ̀dà àtijọ́ tí o kò nílò rẹ́.

## Yíyí tàbí yíyọ kọ́kọ́rọ́ kúrò

- Ṣe ìfilọ́lẹ̀ **Add or change keys**. Lẹ kọ́kọ́rọ́ tuntun láti rọ́pò rẹ̀, tàbí tẹ `-` láti yọ ọ́ kúrò.
- Tàbí ṣàtúnṣe búlọ́ọ̀kù `env` pẹ̀lú ọwọ́ kí o sì tún áàpù náà bẹ̀rẹ̀.
- Yíyọ Fontes kúrò ń yọ gbogbo ìtẹ̀sí rẹ̀ kúrò, pẹ̀lú àwọn kọ́kọ́rọ́. Kò pa àwọn ẹ̀dà ìpamọ́ rẹ́.
- Bí kọ́kọ́rọ́ kan bá jò síta, rọ́pò rẹ̀ ní orísun náà pẹ̀lú: nínú PISTE, ṣẹ̀dá ẹ̀rí ìwọlé tuntun fún áàpù rẹ;
  fún api.data.gov, forúkọ sílẹ̀ fún kọ́kọ́rọ́ tuntun.

## Àwọn ọ̀rọ̀ tí o lè rí

| Ọ̀rọ̀ | Ìtumọ̀ |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Kò sí kọ́kọ́rọ́ fún France. Fi ọ̀kan kún un. |
| `Inactive: needs a free PISTE account. ...` (nínú `list_jurisdictions`) | Bákan náà. |
| `PISTE refused the client credentials ...` | ID tàbí secret kò tọ́ tàbí kò wúlò mọ́. Ṣe ẹ̀dà méjèèjì lẹ́ẹ̀kan sí i láti táàbù Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Áàpù rẹ kò forúkọ sílẹ̀ fún API yẹn, tàbí o kò tíì gba àwọn òfin ìlò rẹ̀. Wo ìgbésẹ̀ 2 àti 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | Kò sí kọ́kọ́rọ́ US. Ìwádìí ń ṣiṣẹ́ fún ìpè díẹ̀ lójoojúmọ́. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Kọ́kọ́rọ́ demo ti tán. Fi kọ́kọ́rọ́ tìrẹ kún un. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Kọ́kọ́rọ́ náà kò tọ́, tàbí a kò tíì jẹ́rìí sí i láti inú ímeèlì. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Kọ́kọ́rọ́ náà kò sí, kò tọ́, tàbí a ti fagilee rẹ̀. Tún dà á kọ, tàbí béèrè lọ́wọ́ contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Kọ́kọ́rọ́ náà ní àyè òfo tàbí àmì mìíràn tí kọ́kọ́rọ́ kì í ní. Lẹ̀ ẹ́ mọ́ lẹ́ẹ̀kan sí i láìsí ọ̀rọ̀ àfikún. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Ojú-òpó náà kọ ìbéèrè náà. Fontes kì í yí èyí ká; ṣí ojú-ìwé náà nínú ẹ̀rọ aṣàwákiri. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Dúró di ọ̀gànjọ́ ní àkókò New Zealand. |

Ìye òfo ni a kà sí àìsí kọ́kọ́rọ́.

## Àwọn àṣẹ (WLM_PERMITTED)

Èyí kì í ṣe kọ́kọ́rọ́ API, ẹ̀rọ ìfisílẹ̀ kò sì ṣètò rẹ̀. **Ṣètò rẹ̀ kìkì bí ìwọ fúnra rẹ bá ní àṣẹ yẹn.**

Àwọn orísun kan wà ní pípa ní àìyípadà nítorí pé òfin ìlò kíkọ wọn kà ìlò aládàáṣe léèwọ̀
láìsí àṣẹ. Bí o bá ní àṣẹ láti ọ̀dọ̀ olùtẹ̀jáde, tan orísun kan nípa fífi kóòdù rẹ̀ kún `WLM_PERMITTED`, tí a
fi àmì ìdánudúró (comma) yà sọ́tọ̀, nínú búlọ́ọ̀kù `env`: `"WLM_PERMITTED": "in,de"`.

| Kóòdù | Orísun |
|---|---|
| `az` | Azerbaijan: e-qanun.az (Ministry of Justice) |
| `bh` | Bahrain: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Colombia: Función Pública, Gestor Normativo (òfin tí a ti ṣàkópọ̀) |
| `de` | Germany: NeuRIS (ẹnu-ọ̀nà ìwífún òfin àpapọ̀, iṣẹ́ ìdánwò) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Greece: National Printing Office, ìwádìí Government Gazette (search.et.gr) |
| `mu` | Mauritius: Supreme Court (supremecourt.govmu.org) |
| `sg` | Singapore: àwọn ìdájọ́ ilé-ẹjọ́ (elitigation.sg) |

Láìsí àṣẹ, Fontes sọ pé: `Off by default (<code>): the written terms of ... forbid automated use
without the operator's permission.`
