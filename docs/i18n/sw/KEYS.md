> Hii ni tafsiri iliyosaidiwa na mashine. Toleo la Kiingereza ndilo lenye mamlaka.

# Funguo za API

Karibu kila chanzo cha Fontes kinafanya kazi bila ufunguo. Vinne vinahitaji ufunguo wa bure:

| Ufunguo | Unafungua | Bila huo |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | Ufaransa: Judilibre (maamuzi ya mahakama) na Légifrance (sheria) | Ufaransa imezimwa. `list_jurisdictions` inaionyesha kama isiyo hai. |
| `WLM_US_GOVINFO_KEY` | Marekani: utafutaji wa govinfo (maoni ya mahakama za shirikisho, Statutes at Large, sheria za umma) | Fontes inatumia `DEMO_KEY` ya pamoja: takriban utafutaji 10 kwa siku kwa kila anwani ya IP. Kufungua uamuzi unaojulikana na US Code hakuhitaji ufunguo. |
| `WLM_US_COURTLISTENER_KEY` | Mahakama za majimbo ya Marekani (`us-states`): maoni ya mahakama kuu na za rufaa za majimbo yote 50 na DC, kutoka CourtListener | Maoni ya CourtListener yamezimwa (`list_jurisdictions` inaonyesha kama isiyo hai). Mahakama za Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, District of Columbia, Colorado, Connecticut, Ohio, Wyoming na Delaware, pamoja na maamuzi ya zamani kutoka rekodi ya Lexifina, bado zinajibu. |
| `WLM_NZ_LEGISLATION_KEY` | New Zealand: sheria kutoka Ofisi ya Mshauri wa Sheria wa Bunge (legislation.govt.nz), mchapishaji rasmi | New Zealand bado inajibu kutoka rekodi ya Lexifina, kama hapo awali (si mchapishaji rasmi, na inaweza kuchelewa). |
| `WLM_NZ_OPENLAW_KEY` | Maamuzi ya mahakama ya New Zealand kutoka OpenLaw NZ (si rasmi; masharti ya OpenLaw yanatumika; matumizi yasiyo ya kibiashara). Nakala inaishia Januari 2024 (rufaa za ACC za District Court: Agosti 2019) | Maamuzi ya mahakama ya New Zealand yamezimwa. |
| `WLM_US_NY_KEY` | Sheria za New York (NYS Laws) kutoka tovuti ya Open Legislation ya Seneti ya NY, legislation.nysenate.gov | Sheria za New York bado zinajibu kutoka rekodi ya Lexifina (si mchapishaji rasmi, na inaweza kuchelewa). |

`WLM_LEXIFINA` si ufunguo. Seva ya bure ya Lexifina (matoleo ya zamani na nchi 86 zaidi) haihitaji ufunguo wala akaunti. Imewashwa kwa chaguo-msingi; weka `WLM_LEXIFINA=0` kuizima. Angalia [PRIVACY.md](PRIVACY.md).

Funguo ni za hiari. Unaweza kuziongeza baadaye.

## Kuongeza ufunguo

**Kwa kisakinishi.** Fontes ikishasakinishwa, kisakinishi kinatoa kuongeza funguo. Kwenye Mac, bonyeza **Add keys**, au **Done** kuruka; kwenye Windows, jibu swali (bonyeza Enter kuruka). Ili kuongeza au kubadilisha funguo baadaye, endesha **Add or change keys**:

- Mac: fungua tena programu ya Fontes Installer kisha uchague **Add or change keys**.
- Windows: fungua menyu ya Start, kisha **Fontes** → **Add or change keys**.

Uandishi umefichwa. Kwa kila ufunguo: bandika, bonyeza Enter kuubakisha ulivyo, au andika `-` kuuondoa. Funguo zinaingia kwenye kila programu ambayo tayari ina Fontes.

**Kwa kiendelezi cha Claude Desktop (.mcpb).** Fungua Claude > Settings > Extensions > Fontes kisha ujaze sehemu. Zote ni za hiari.

**Kwa mkono.** Ongeza vigeu kwenye kizuizi cha `env` cha ingizo la `fontes` kwenye mipangilio ya MCP ya programu yako:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Anzisha upya programu baada ya mabadiliko yoyote.

## Ufaransa: PISTE (bure)

1. Fungua akaunti kwenye [piste.gouv.fr](https://piste.gouv.fr). Hii inamaanisha kukubali masharti ya PISTE (CGU).
2. Nenda kwenye API > **Consentement CGU API**. Kubali masharti ya **JUDILIBRE** na **Légifrance** (production).
3. Tengeneza **production application**. `APP_SANDBOX` aliyotengenezewa haiwezi kufikia production.
   Chini ya "Modifier l'application", tiki **JUDILIBRE (production)** na **Légifrance (production)**, kisha weka.
4. Fungua kichupo cha **Authentification** cha programu. Nakili `client_id` na `client_secret`.
5. Endesha **Add or change keys** kisha ubandike.

Masharti, kwa ufupi:

- Data: Licence Ouverte / Etalab 2.0. Matumizi upya, pamoja na ya kibiashara, yanaruhusiwa kwa kutaja chanzo.
- Usichapishe wala kushiriki vitambulisho vyako. Mjulishe PISTE vikivuja.
- API ya Légifrance ni huduma ya beta. Inaweza kusimamishwa, na ina mipaka ya maombi (kwa sekunde, dakika na siku).
- Maandishi ya Légifrance si toleo halisi. Ni PDF ya Journal officiel iliyosainiwa pekee ndiyo halisi.
- Judilibre: usitumie majina ya majaji au makarani kutathmini, kulinganisha au kutabiri kazi zao (Code de l'organisation judiciaire art. L111-13; ni kosa la jinai).
- Judilibre: fuata GDPR. Usijaribu kutambua tena wahusika.

Mipaka yako ya maombi iko kwenye PISTE chini ya API Sélectionnées > Actions > Consulter les quotas.

## Marekani: api.data.gov (bure)

1. Nenda [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (ufunguo unaonyeshwa kwenye skrini) au [api.data.gov/signup](https://api.data.gov/signup/) (ufunguo unatumwa kwa barua pepe).
2. Weka jina lako na barua pepe. Sehemu ya "how will you use it" ni ya hiari.
3. Nakili ufunguo wa herufi 40.
4. Endesha **Add or change keys** kisha ubandike kama ufunguo wa Marekani.

Masharti, kwa ufupi:

- Kwa ufunguo wako mwenyewe, govinfo inaruhusu hadi maombi 36,000 kwa saa.
- Hatukupata masharti ya huduma ya API hii mahususi (api.data.gov/terms/ haipo). Hayajathibitishwa. Angalia [sera za govinfo](https://www.govinfo.gov/about/policies) na [sera ya faragha ya data.gov](https://data.gov/privacy-policy/).
- Weka ufunguo kwako mwenyewe.

## Mahakama za majimbo ya Marekani: CourtListener (bure)

CourtListener inaendeshwa na [Free Law Project](https://free.law), shirika lisilo la faida lililokusanya maoni ya mahakama za Marekani tangu 2010 na kuyafanya bure kwa kila mtu. Kwa hesabu yake, lina maamuzi zaidi ya milioni tisa. Si chanzo rasmi: mahakama zenyewe huchapisha maoni yao, na CourtListener huyakusanya kutoka tovuti za mahakama na ripoti za sheria zilizochanganuliwa. Kila jibu la Fontes kutoka hapo linasema hivyo. Fontes haihusiani na Free Law Project.

1. Fungua akaunti ya bure kwenye [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Fungua wasifu wako na unakili tokeni yako ya API.
3. Endesha **Add or change keys** kisha ubandike kama ufunguo wa CourtListener.

Masharti, kwa ufupi ([masharti kamili](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Tokeni ni yako peke yako: usiishiriki, usiiunganishe wala kuiuza, na usitumie akaunti kadhaa.
- Wewe ndiye unayewajibika kwa kile programu ya AI inachofanya na tokeni yako.
- Usiwasilishe uchambuzi wa AI kuhusu data yao kama kitu kilichozalishwa, kuidhinishwa au kukaguliwa na Free Law Project.
- Akaunti ya bure inaruhusu maombi 5 kwa dakika, 50 kwa saa na 125 kwa siku. Utafutaji ni ombi moja; kufungua uamuzi ni mawili. Uanachama wa Free Law Project unaongeza mipaka.
- CourtListener haihakikishi usahihi. Linganisha maoni na nakala ya mahakama kabla ya kuyategemea.

## New Zealand: Ofisi ya Mshauri wa Sheria wa Bunge (bure)

Kwa ufunguo huu, sheria za New Zealand (Acts na kanuni) zinasomwa kutoka kwa mchapishaji rasmi, legislation.govt.nz. Bila huo, New Zealand inaendelea kujibu kutoka rekodi ya Lexifina.

1. Tuma barua pepe kwa contact@pco.govt.nz ukieleza jina lako na kwa nini unataka ufunguo (kwa mfano, "utafiti wa kisheria kwa msaidizi wa AI").
2. Ufunguo unakuja kwa barua pepe. Wa msimamizi ulifika ndani ya siku mbili; hiyo si ahadi.
3. Kwa kuutumia, unakubali [masharti ya matumizi ya API ya PCO](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/).
4. Endesha **Add or change keys** kisha ubandike kama ufunguo wa New Zealand.

Masharti, kwa ufupi:

- Ufunguo ni wako binafsi: usiushiriki kamwe, na usiufunge pamoja na programu kwa ajili ya wengine.
- Kikomo ni maombi 10,000 kwa siku kwa kila ufunguo (huanza upya saa sita usiku kwa saa za New Zealand), na maombi 2,000 kwa kila anwani ya IP ndani ya dakika 5.
- Sheria ndogo zilizochapishwa na wakala (si na PCO) zinatoka kwenye huduma ya majaribio na huenda zikawa si sahihi au kamili (kifungu 8). Fontes inazionyesha na viungo vyake. Inazisoma tu pale maandishi yake yako kwenye legislation.govt.nz, na inasema hivyo pamoja na onyo; maandishi yakiwa kwenye tovuti ya wakala, inaonyesha viungo na haisomi.
- Kwa ufunguo, Fontes pia husoma matoleo ya zamani kutoka tovuti rasmi: weka `date` kwenye `get_legislation_provision`, `get_legislation_text` au `get_legislation_toc`. `get_law_on_date` na `get_law_history` bado hutumia rekodi ya Lexifina.
- Ufunguo unatumwa tu kwa `api.legislation.govt.nz` na `www.legislation.govt.nz`, kwenye kichwa cha ombi, kupitia https. Hautumwi kwa anwani nyingine yoyote, hata baada ya uelekezaji mpya.

## New York: Open Legislation (bure)

New York inahitaji ufunguo wako mwenyewe wa bure. Kwa huo, sheria za New York (NYS Laws) zinasomwa kutoka tovuti ya Open Legislation ya Seneti ya NY, legislation.nysenate.gov. Bila huo, New York inaendelea kujibu kutoka rekodi ya Lexifina.

1. Pata ufunguo wako wa bure kutoka tovuti ya Open Legislation ya Seneti ya NY (legislation.nysenate.gov).
2. Endesha **Add or change keys** kisha ubandike kama ufunguo wa New York.

Cha kujua:

- Ufunguo unatumwa kwenye anwani ya wavuti (URL query) kwa legislation.nysenate.gov, njia pekee ya API iliyoandikwa. Hautumwi kwa anwani nyingine yoyote, hata baada ya uelekezaji mpya.
- Msimamizi wa Fontes alisoma ukurasa wa masharti wa New York tarehe 2026-12-02 na hakupata kizuizi cha matumizi haya.

## Mahali funguo zinapohifadhiwa

- **Kwa kisakinishi au kwa mkono:** kama maandishi wazi kwenye faili la mipangilio ya MCP ya kila programu, kwenye kizuizi cha `env` cha ingizo la `fontes`. Yeyote anayeweza kusoma faili zako za mtumiaji anaweza kuzisoma.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac), `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` au `~/.codeium/windsurf/mcp_config.json` (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Kiendelezi cha Claude Desktop (.mcpb):** Claude inahifadhi sehemu hizi kwenye mipangilio yake na kuzilinda kwa hifadhi salama ya mfumo wako (Keychain kwenye Mac, Credential Manager kwenye Windows).

Kabla ya kila mabadiliko, kisakinishi kinahifadhi nakala ya faili la mipangilio karibu nalo (`<file>.fontes-backup-<time>`). Nakala zilizotengenezwa baada ya kuongeza funguo zina funguo pia. Futa nakala za zamani usizozihitaji.

## Kubadilisha au kuondoa ufunguo

- Endesha **Add or change keys**. Bandika ufunguo mpya kuubadilisha, au andika `-` kuuondoa.
- Au hariri kizuizi cha `env` kwa mkono kisha anzisha upya programu.
- Kuondoa Fontes kunaondoa ingizo lake lote, pamoja na funguo. Hakufuti nakala za akiba.
- Ufunguo ukivuja, pia ubadilishe kwenye chanzo chake: kwenye PISTE, tengeneza vitambulisho vipya kwa programu yako; kwa api.data.gov, jisajili upate ufunguo mpya.

## Ujumbe unaoweza kuuona

| Ujumbe | Maana yake |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Hakuna ufunguo wa Ufaransa. Ongeza moja. |
| `Inactive: needs a free PISTE account. ...` (katika `list_jurisdictions`) | Hilo hilo. |
| `PISTE refused the client credentials ...` | ID au siri si sahihi au haitumiki tena. Nakili zote mbili upya kutoka kichupo cha Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Programu yako haijajiandikisha kwenye API hiyo, au hujakubali masharti yake. Angalia hatua 2 na 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | Hakuna ufunguo wa Marekani. Utafutaji unafanya kazi kwa wito vichache kwa siku. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Ufunguo wa onyesho umemalizika. Ongeza ufunguo wako. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Ufunguo si sahihi, au haujathibitishwa bado kutoka kwenye barua pepe. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Ufunguo haupo, si sahihi au umefutwa. Nakili upya, au uliza contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Ufunguo una nafasi au herufi nyingine ambayo ufunguo hauna. Bandika tena bila maandishi ya ziada. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Tovuti imekataa ombi. Fontes haizunguki kizuizi hicho; fungua ukurasa kwenye kivinjari. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Subiri hadi saa sita usiku kwa saa za New Zealand. |

Thamani tupu inahesabiwa kama kutokuwa na ufunguo.

## Ruhusa (WLM_PERMITTED)

Hii si ufunguo wa API, na kisakinishi hakiiweki. **Iweke tu ikiwa wewe mwenyewe unashikilia ruhusa hiyo.**

Baadhi ya vyanzo vimezimwa kwa chaguo-msingi kwa sababu masharti yao ya maandishi yanakataza matumizi ya kiotomatiki bila ruhusa. Ukiwa na ruhusa kutoka kwa mchapishaji, washa chanzo kwa kuongeza msimbo wake kwenye `WLM_PERMITTED`, uliotenganishwa kwa koma, katika kizuizi cha `env`: `"WLM_PERMITTED": "in,de"`.

| Msimbo | Chanzo |
|---|---|
| `az` | Azerbaijan: e-qanun.az (Wizara ya Sheria) |
| `bh` | Bahrain: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Colombia: Función Pública, Gestor Normativo (sheria zilizounganishwa) |
| `de` | Ujerumani: NeuRIS (lango la taarifa za kisheria la shirikisho, huduma ya majaribio) |
| `difc` | Mahakama za Dubai International Financial Centre (difccourts.ae) |
| `gr` | Ugiriki: National Printing Office, utafutaji wa Government Gazette (search.et.gr) |
| `mu` | Mauritius: Mahakama Kuu (supremecourt.govmu.org) |
| `sg` | Singapore: maamuzi ya mahakama (elitigation.sg) |

Bila ruhusa, Fontes inasema: `Off by default (<code>): the written terms of ... forbid automated use without the operator's permission.`
