> Din hija traduzzjoni magħmula bl-għajnuna tal-magna. Il-verżjoni Ingliża hija dik awtorevoli.

# Ċwievet tal-API

Kważi kull sors f'Fontes jaħdem mingħajr ċavetta. Erba' jeħtieġu waħda b'xejn:

| Ċavetta | X'tiftaħ | Mingħajrha |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | Franza: Judilibre (deċiżjonijiet tal-qorti) u Légifrance (leġiżlazzjoni) | Franza hija mitfija. `list_jurisdictions` jurih bħala inattiv. |
| `WLM_US_GOVINFO_KEY` | Stati Uniti: tfittxija ta' govinfo (opinjonijiet tal-qrati federali, Statutes at Large, public laws) | Fontes juża ċ-ċavetta komuni `DEMO_KEY`: madwar 10 tfittxijiet kuljum għal kull indirizz IP. Il-ftuħ ta' deċiżjoni magħrufa u l-US Code ma jeħtiġux ċavetta. |
| `WLM_US_COURTLISTENER_KEY` | Il-qrati statali tal-Istati Uniti (`us-states`): opinjonijiet tal-qrati supremi u tal-appell tal-50 stat kollha u tad-DC, minn CourtListener | Is-sentenzi ta' CourtListener huma mitfija (`list_jurisdictions` juriha bħala inattivi). Il-qrati ta' Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, Distrett ta' Columbia, Colorado, Connecticut, Ohio, Wyoming u Delaware u d-deċiżjonijiet l-aktar qodma mir-rekord ta' Lexifina għadhom iwieġbu. |
| `WLM_NZ_LEGISLATION_KEY` | New Zealand: leġiżlazzjoni mill-Parliamentary Counsel Office (legislation.govt.nz), il-pubblikatur uffiċjali | New Zealand għadha twieġeb mir-rekord ta' Lexifina, kif kien qabel (mhux il-pubblikatur uffiċjali, u jista' jdum aktar biex jaġġorna). |
| `WLM_NZ_OPENLAW_KEY` | Deċiżjonijiet tal-qorti ta' New Zealand minn OpenLaw NZ (mhux uffiċjali; japplikaw it-termini ta' OpenLaw; użu mhux kummerċjali). Il-kopja tispiċċa f'Jannar 2024 (appelli ACC fil-Qorti tad-Distrett: Awwissu 2019) | Id-deċiżjonijiet tal-qorti ta' New Zealand huma mitfija. |
| `WLM_US_NY_KEY` | Leġiżlazzjoni ta' New York (NYS Laws) mis-sit NY Senate Open Legislation, legislation.nysenate.gov | L-istatuti ta' New York għadhom iweġbu mir-rekord ta' Lexifina (mhux il-pubblikatur uffiċjali, u jista' jdum aktar biex jaġġorna). |

Iċ-ċwievet mhumiex obbligatorji. Tista' żżidhom aktar tard.

## Kif iżżid ċavetta

**Bl-installer.** Ladarba Fontes ikun issettjat, l-installer joffri li jżid iċ-ċwievet. Fuq Mac, agħfas
**Żid iċ-ċwievet**, jew **Lest** biex taqbeż; fuq Windows, wieġeb il-mistoqsija (agħfas Enter biex
taqbeż). Biex iżżid jew tibdel iċ-ċwievet aktar tard, ħaddem **Żid jew ibdel iċ-ċwievet**:

- Mac: erġa' iftaħ l-app Fontes Installer u agħżel **Żid jew ibdel iċ-ċwievet**.
- Windows: iftaħ il-menu Start, imbagħad **Fontes** → **Żid jew ibdel iċ-ċwievet**.

It-tajpjar huwa moħbi. Għal kull ċavetta: waħħalha, agħfas Enter biex iżżomm dik li hemm, jew
ikteb `-` biex tneħħiha. Iċ-ċwievet imorru f'kull app li diġà għandha Fontes.

**Bl-estensjoni ta' Claude Desktop (.mcpb).** Iftaħ Claude > Settings > Extensions > Fontes u
imla l-oqsma. Kollha mhumiex obbligatorji.

**Bl-idejn.** Żid il-varjabbli mal-blokk `env` tal-entrata `fontes` fil-konfigurazzjoni MCP
tal-app tiegħek:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Erġa' ibda l-app wara kull bidla.

## Franza: PISTE (b'xejn)

1. Oħloq kont fuq [piste.gouv.fr](https://piste.gouv.fr). Dan ifisser li taċċetta t-termini ta'
   PISTE (CGU).
2. Mur API > **Consentement CGU API**. Aċċetta t-termini għal **JUDILIBRE** u **Légifrance**
   (production).
3. Oħloq **production application**. L-`APP_SANDBOX` maħluqa għalik ma tistax tilħaq
   il-production. Taħt "Modifier l'application", immarka **JUDILIBRE (production)** u
   **Légifrance (production)**, imbagħad applika.
4. Iftaħ it-tab **Authentification** tal-app. Ikkopja l-`client_id` u l-`client_secret`.
5. Ħaddem **Add or change keys** u waħħalhom.

It-termini, fil-qosor:

- Data: Licence Ouverte / Etalab 2.0. L-użu mill-ġdid, inkluż l-użu mill-ġdid kummerċjali, huwa
  permess b'attribuzzjoni.
- Tippubblikax u taqsamx il-kredenzjali tiegħek. Għid lil PISTE jekk joħorġu.
- L-API ta' Légifrance hija servizz beta. Tista' tiġi sospiża, u għandha kwoti (kull sekonda,
  minuta u jum).
- It-testi ta' Légifrance mhumiex il-verżjoni awtentika. Huwa biss il-PDF iffirmat tal-Journal
  officiel.
- Judilibre: tużax l-ismijiet tal-imħallfin jew tar-reġistraturi biex tevalwa, tqabbel jew tbassar
  ix-xogħol tagħhom (Code de l'organisation judiciaire art. L111-13; reat kriminali).
- Judilibre: segwi l-GDPR. Tippruvax terġa' tidentifika l-partijiet.

Il-kwoti tiegħek jinsabu fuq PISTE taħt API Sélectionnées > Actions > Consulter les quotas.

## Stati Uniti: api.data.gov (b'xejn)

1. Mur fuq [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (iċ-ċavetta tidher
   fuq l-iskrin) jew [api.data.gov/signup](https://api.data.gov/signup/) (iċ-ċavetta tintbagħatlek
   b'email).
2. Daħħal ismek u l-email tiegħek. Il-qasam "how will you use it" mhuwiex obbligatorju.
3. Ikkopja ċ-ċavetta ta' 40 karattru.
4. Ħaddem **Add or change keys** u waħħalha bħala ċ-ċavetta tal-Istati Uniti.

It-termini, fil-qosor:

- Biċ-ċavetta tiegħek stess, govinfo jippermetti sa 36,000 talba fis-siegħa.
- Ma sibna l-ebda termini tas-servizz speċifiċi għall-API (api.data.gov/terms/ ma teżistix).
  Mhux ivverifikat. Ara [il-politiki ta' govinfo](https://www.govinfo.gov/about/policies) u
  [il-politika tal-privatezza ta' data.gov](https://data.gov/privacy-policy/).
- Żomm iċ-ċavetta għalik.

## Il-qrati statali tal-Istati Uniti: CourtListener (b'xejn)

CourtListener huwa mmexxi minn [Free Law Project](https://free.law), organizzazzjoni mingħajr skop ta' qligħ li ilha tiġbor opinjonijiet tal-qrati tal-Istati Uniti mill-2010 u tagħmilhom disponibbli b'xejn għal kulħadd. Skont l-għadd tagħha stess, hija żżomm iktar minn disa' miljun deċiżjoni. Mhuwiex sors uffiċjali: il-qrati jippubblikaw l-opinjonijiet tagħhom stess, u CourtListener jiġbru mis-siti web tal-qrati u minn rapporti legali skennjati. Kull tweġiba ta' Fontes minnu tgħid hekk. Fontes mhuwiex affiljat ma' Free Law Project.

1. Oħloq kont b'xejn fuq [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Iftaħ il-profil tiegħek u kkopja t-token tal-API tiegħek.
3. Ħaddem **Add or change keys** u waħħlu bħala ċ-ċavetta ta' CourtListener.

It-termini, fil-qosor ([it-termini sħaħ](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- It-token huwa tiegħek biss: ma taqsmux, ma tgħaqqdux ma' oħrajn u ma terġax tbiegħu, u tużax diversi kontijiet.
- Int responsabbli minn dak li app tal-IA tagħmel bit-token tiegħek.
- Tippreżentax l-analiżi ta' IA tad-data tagħhom bħallikieku ġiet prodotta, approvata jew ivverifikata minn Free Law Project.
- Kont b'xejn jippermetti 5 talbiet fil-minuta, 50 fis-siegħa u 125 kuljum. Tfittxija hija talba waħda; il-ftuħ ta' deċiżjoni huwa tnejn. Sħubija ma' Free Law Project tgħolli l-limiti.
- CourtListener ma jiggarantixxix l-eżattezza. Iċċekkja opinjoni mal-kopja tal-qorti qabel ma tistrieħ fuqha.

## New Zealand: Parliamentary Counsel Office (b'xejn)

B'din iċ-ċavetta, il-leġiżlazzjoni ta' New Zealand (Atti u regolamenti) tinqara mill-pubblikatur uffiċjali legislation.govt.nz. Mingħajrha, New Zealand għadha twieġeb mir-rekord ta' Lexifina.

1. Ibgħat email lil contact@pco.govt.nz b'ismek u għaliex trid iċ-ċavetta (per eżempju, "riċerka legali ma' assistent tal-AI").
2. Iċ-ċavetta tasal permezz ta' email. Dik tal-manutentur waslet fi żmien jumejn; dan mhuwiex wegħda.
3. Billi tużaha taqbel mat-[termini tal-użu tal-API](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) tal-PCO.
4. Ħaddem **Add or change keys** u ħawwel iċ-ċavetta bħala ċavetta ta' New Zealand.

It-termini, b'mod qasir:

- Iċ-ċavetta hija personali għalik: qatt tikkondividiha, u tgħaqqadhiex ma' softwer għal oħrajn.
- Il-limitu huwa 10,000 talba kuljum għal kull ċavetta (titterġa' tibda f'nofsillejl ħin New Zealand), u 2,000 talba għal kull indirizz IP f'5 minuti.
- Leġiżlazzjoni sekondarja ppubblikata minn aġenzija (mhux mill-PCO) ġejja minn servizz pilota u tista' tkun inkorretta jew mhux kompleta (klawsola 8). Fontes jelenka tali strumenti bil-links tagħhom. Taqrahom biss meta t-test tagħhom ikun fuq legislation.govt.nz, u jgħid dan bil-avviż; meta t-test ikun fuq is-sit tal-aġenzija stess, juri l-links u ma jaqrahx.
- Bil-kjavi, Fontes jaqra wkoll verżjonijiet preċedenti mis-sit uffiċjali: għaddi `date` lil `get_legislation_provision`, `get_legislation_text` jew `get_legislation_toc`. `get_law_on_date` u `get_law_history` għadhom jużaw ir-rekord ta' Lexifina.
- Iċ-ċavetta tintbagħat biss lil `api.legislation.govt.nz` u `www.legislation.govt.nz`, f'header, permezz ta' https. Ma tintbagħatx lil indirizz ieħor, anqas wara redirect.

## New York: Open Legislation (b'xejn)

New York teħtieġ iċ-ċavetta b'xejn tiegħek stess. B'din iċ-ċavetta, l-istatuti ta' New York (NYS Laws) jinqraw mis-sit NY Senate Open Legislation, legislation.nysenate.gov. Mingħajrha, New York għadha twieġeb mir-rekord ta' Lexifina.

1. Ikseb iċ-ċavetta b'xejn tiegħek stess mis-sit NY Senate Open Legislation (legislation.nysenate.gov).
2. Ħaddem **Add or change keys** u ħawwel iċ-ċavetta bħala ċavetta ta' New York.

Dak li jixraq tkun taf:

- Iċ-ċavetta tintbagħat fl-indirizz tal-web (il-URL query) lil legislation.nysenate.gov, l-uniku metodu dokumentat tal-API. Ma tintbagħatx lil indirizz ieħor, anqas wara redirect.
- Il-manutentur ta' Fontes qara l-paġna tat-termini ta' New York fit-2026-12-02 u ma sab xejn li jillimita dan l-użu.

## Fejn jinħażnu ċ-ċwievet

- **Installer jew bl-idejn:** bħala test sempliċi fil-fajl tal-konfigurazzjoni MCP ta' kull app,
  fil-blokk `env` tal-entrata `fontes`. Kull min jista' jaqra l-fajls tal-utent tiegħek jista'
  jaqra ċ-ċwievet.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` jew `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Estensjoni ta' Claude Desktop (.mcpb):** Claude iżomm dawn l-oqsma fis-settings tiegħu u
  jipproteġihom bil-ħażna sigura tas-sistema tiegħek (Keychain fuq Mac, Credential Manager fuq
  Windows).

Qabel kull bidla, l-installer jissejvja kopja tal-fajl tal-konfigurazzjoni ħdejh
(`<file>.fontes-backup-<time>`). Il-kopji magħmula wara li żidt iċ-ċwievet fihom iċ-ċwievet
ukoll. Ħassar il-kopji qodma li m'għandekx bżonn.

## Kif tibdel jew tneħħi ċavetta

- Ħaddem **Add or change keys**. Waħħal ċavetta ġdida biex tissostitwiha, jew ikteb `-` biex
  tneħħiha.
- Jew editja l-blokk `env` bl-idejn u erġa' ibda l-app.
- Id-diżinstallazzjoni ta' Fontes tneħħi l-entrata kollha tiegħu, iċ-ċwievet inklużi. Ma tħassarx
  il-kopji ta' riżerva.
- Jekk ċavetta ħarġet, issostitwiha wkoll fis-sors: fuq PISTE, oħloq kredenzjali ġodda għall-app
  tiegħek; għal api.data.gov, irreġistra għal ċavetta ġdida.

## Messaġġi li tista' tara

| Messaġġ | Tifsira |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | M'hemmx ċavetta għal Franza. Żid waħda. |
| `Inactive: needs a free PISTE account. ...` (f'`list_jurisdictions`) | L-istess. |
| `PISTE refused the client credentials ...` | L-ID jew is-secret huma ħżiena jew m'għadhomx validi. Erġa' kkopja t-tnejn mit-tab Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | L-app tiegħek mhijiex abbonata għal dik l-API, jew ma aċċettajtx it-termini tagħha. Ara l-passi 2 u 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | M'hemmx ċavetta għall-Istati Uniti. It-tfittxija taħdem għal ftit sejħiet kuljum. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Iċ-ċavetta demo spiċċat. Żid iċ-ċavetta tiegħek stess. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Iċ-ċavetta hija ħażina, jew għadha mhix ikkonfermata mill-email. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Iċ-ċavetta hija nieqsa, ħażina, jew irtirata. Ikopjaha mill-ġdid, jew ikteb lil contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Iċ-ċavetta fiha spazju jew karattru ieħor li ċavetta ma għandhiex ikollha. Iwaħħalha mill-ġdid mingħajr test addizzjonali. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Il-firewall tas-sit New Zealand Legislation (AWS WAF) wieġeb b'sfida jew blokk. Fontes ma jaġġirax dan; iftaħ il-paġna f'browser. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Stenna sa nofsillejl ħin New Zealand. |

Valur vojt jitqies bħala l-ebda ċavetta.

## Permessi (WLM_PERMITTED)

Din mhijiex ċavetta tal-API, u l-installer ma jissettjahiex. **Issettjaha biss jekk int stess
għandek dak il-permess.**

Xi sorsi huma mitfija b'mod awtomatiku għax it-termini tagħhom bil-miktub jipprojbixxu l-użu awtomatizzat mingħajr permess. Jekk għandek il-permess mill-pubblikatur, ixgħel sors billi żżid il-kodiċi tiegħu ma' `WLM_PERMITTED`, separati b'virgola, fil-blokk `env`: `"WLM_PERMITTED": "in,de"`.

| Kodiċi | Sors |
|---|---|
| `az` | Ażerbajġan: e-qanun.az (Ministeru tal-Ġustizzja) |
| `bh` | Baħrejn: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Kolombja: Función Pública, Gestor Normativo (leġiżlazzjoni konsolidata) |
| `de` | Ġermanja: NeuRIS (portal federali tal-informazzjoni legali, servizz ta' prova) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Greċja: National Printing Office, tfittxija fil-Gazzetta tal-Gvern (search.et.gr) |
| `mu` | Mawrizju: Qorti Suprema (supremecourt.govmu.org) |
| `sg` | Singapor: sentenzi tal-qrati (elitigation.sg) |

Mingħajr permess, Fontes jgħid: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
