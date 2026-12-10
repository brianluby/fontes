> He whakamaoritanga ā-mīhini tēnei. Ko te tuhinga Ingarihi te mea whakamana.

# Kī API

Ko te nuinga o ngā puna i Fontes ka mahi tonu kāore he kī. E whā ngā mea e hiahia ana i tētahi kī
kore utu:

| Kī | Ka whakatuwhera | Ki te kore |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | France: Judilibre (whakataunga kōti) me Légifrance (ture) | Kua kati a France. Ka whakaatu te `list_jurisdictions` i a ia hei kore mahi. |
| `WLM_US_GOVINFO_KEY` | United States: rapu govinfo (whakataunga kōti matua, Statutes at Large, ngā ture tūmatanui) | Ka whakamahi a Fontes i te `DEMO_KEY` tiritahi: tata ki te 10 rapu i ia rā mō ia wāhitau IP. Kāore he kī e hiahiatia mō te whakatuwhera i tētahi whakataunga kua mōhiotia, ā, mō te US Code. |
| `WLM_US_COURTLISTENER_KEY` | Ngā kōti a te kāwanatanga o US (`us-states`): ngā whakataunga a ngā kōti matua me ngā kōti pīra o ngā kāwanatanga katoa 50 me DC, mai i CourtListener | Kua kati ngā whakataunga CourtListener (ka whakaatu te `list_jurisdictions` i a rātou hei kore mahi). Ka whakautu tonu ngā kōti o Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, te District of Columbia, Colorado, Connecticut, Ohio, Wyoming me Delaware, me ngā whakataunga tawhito mai i te rekoata a Lexifina. |
| `WLM_NZ_LEGISLATION_KEY` | Aotearoa: ngā ture mai i te Tari Kaitā Ture (legislation.govt.nz), te kaiwhakaputa whaimana | Ka whakautu tonu a Aotearoa mai i te rekoata a Lexifina, pērā i mua (ehara i te kaiwhakaputa whaimana, ā, ka taea te hoki mui i a ia). |
| `WLM_NZ_OPENLAW_KEY` | Whakataunga kōti o Aotearoa mai i OpenLaw NZ (ehara i te whaimana; ka whai ngā tikanga o OpenLaw; mō te whakamahinga kore hokohoko). Ka mutu te kape i te Hanuere 2024 (ngā piira ACC a te Kōti Takiwā: Akuhata 2019) | Kua kati ngā whakataunga kōti o Aotearoa. |
| `WLM_US_NY_KEY` | Ngā ture o Niu Ioka (NYS Laws) mai i te whārangi Open Legislation a te Senate o Niu Ioka, legislation.nysenate.gov | Ka whakautu tonu ngā ture o Niu Ioka mai i te rekoata a Lexifina (ehara i te kaiwhakaputa whaimana, ā, ka taea te hoki mui i a ia). |

`WLM_LEXIFINA` ehara he kī. Ko te tūmau utu kore a Lexifina (ngā putanga o mua me ētahi atu 86 whenua)
kāore e hiahia ana i tētahi kī, i tētahi pūkete rānei. Kua whakaoho i te taunoa; whakaritea te
`WLM_LEXIFINA=0` hei whakakore i a ia. Tirohia [PRIVACY.md](PRIVACY.md).

He kōwhiringa ngā kī. Ka taea e koe te tāpiri ā muri ake.

## Te tāpiri kī

**Me te kaiwhakauru.** Ina kua whakaritea a Fontes, ka tuku te kaiwhakauru i te kōwhiringa ki te
tāpiri kī. I Mac, pāwhiri **Add keys**, **Done** rānei hei peke; i Windows, whakautu te pātai
(pēhi Enter hei peke). Hei tāpiri, hei whakarerekē rānei i ngā kī ā muri ake, whakahaerea **Add or
change keys**:

- Mac: whakatuwhera anō te taupānga Fontes Installer, ka kōwhiri i **Add or change keys**.
- Windows: whakatuwhera te whārangi Start, katahi ko **Fontes** → **Add or change keys**.

Kua huna te tuhi. Mō ia kī: pātetehia, pēhi Enter hei mau tonu i tērā kei reira, tuhia `-` hei
tango. Ka tomo ngā kī ki ia taupānga kua whai i a Fontes.

**Me te taupānga Claude Desktop (.mcpb).** Whakatuwhera a Claude > Settings > Extensions > Fontes, ka
whakakī i ngā kōpaki. He kōwhiringa katoa ēnei.

**Ā-ringa.** Tāpirihia ngā taurangi ki te poraka `env` o te whakaurunga `fontes` i tā tō taupānga
whirihora MCP:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Whakatuwhera anō te taupānga i ia whakarerekētanga.

## France: PISTE (kore utu)

1. Hangaia he pūkete i [piste.gouv.fr](https://piste.gouv.fr). Ka whai i tēnei te whakaae ki ngā
   tikanga PISTE (CGU).
2. Haere ki API > **Consentement CGU API**. Whakaaetia ngā tikanga mō **JUDILIBRE** me **Légifrance**
   (production).
3. Hangaia he **production application**. Ko te `APP_SANDBOX` i hangaia mō koe, e kore e taea te toro
   atu ki te production. I raro i "Modifier l'application", tohua **JUDILIBRE (production)** me
   **Légifrance (production)**, ka tono.
4. Whakatuwhera te taha **Authentification** o te taupānga. Tāruatia te `client_id` me te
   `client_secret`.
5. Whakahaerea **Add or change keys**, ka pātete i aua mea.

Ngā tikanga, poto noa:

- Raraunga: Licence Ouverte / Etalab 2.0. Ka whakaaetia te whakamahi anō, tae atu ki te whakamahi
  pakihi, me te whakamārama ki te puna.
- Kaua e tuku, e tohatoha rānei i ō tohu whakauru. Kōrerohia a PISTE mēnā kua rewa.
- He ratonga whakamātau te Légifrance API. Ka mutu pea, ā, he tepe tōna (ia hēkona, ia meneti, ia rā).
- Ehara ngā tuhinga Légifrance i te putanga tūturu. Ko te PDF Journal officiel kua hainatia anake te
  tūturu.
- Judilibre: kaua e whakamahia ngā ingoa o ngā kaiwhakawā, o ngā kaituhi rānei hei arotake, hei
  whakataurite, hei matapae rānei i ā rātou mahi (Code de l'organisation judiciaire art. L111-13; he
  hara ture tēnei).
- Judilibre: whai i te GDPR. Kaua e ngana ki te tautuhi anō i ngā kaiwhakapā.

Ko ō tepe kei PISTE i raro i API Sélectionnées > Actions > Consulter les quotas.

## United States: api.data.gov (kore utu)

1. Haere ki [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (ka whakaatuhia te kī i
   runga i te mata), ki [api.data.gov/signup](https://api.data.gov/signup/) rānei (ka tukuna mai te
   kī ki tō īmera).
2. Tuhia tō ingoa me tō īmera. Ko te pātai "me pēhea e whakamahia ana" he kōwhiringa.
3. Tāruatia te kī 40 ngā tohu.
4. Whakahaerea **Add or change keys**, ka pātete ki reira hei kī US.

Ngā tikanga, poto noa:

- Me tō kī ake, ka taea e govinfo te whakaae ki tae atu ki te 36,000 tono i te hāora.
- Kāore he tikanga ratonga API motuhake i kitea e mātou (kāore a api.data.gov/terms/). Kāore i
  whakaūngia. Tirohia [ngā kaupapa here a govinfo](https://www.govinfo.gov/about/policies) me te
  [kaupapa here tūmataiti data.gov](https://data.gov/privacy-policy/).
- Kia noho ngākau tonu ki tō kī.

## Ngā kōti a te kāwanatanga o US: CourtListener (kore utu)

Ka whakahaerehia a CourtListener e [Free Law Project](https://free.law), he whakahaere kore utu kua
kohikohi i ngā whakataunga kōti o US mai i te tau 2010, ā, ka waatea ki te katoa. E ai ki tā rātou
ake tatau, he neke atu i te iwa miriona ngā whakataunga kei a rātou. Ehara ia i te puna ā-ture: ko
ngā kōti tonu e whakaputa ana i ō rātou ake whakatau, ā, ka kohikohi a CourtListener mai i ngā
pūnaha tukutuku o ngā kōti me ngā pukapuka ture i matihia. Ka kī ia whakautu a Fontes mai i reira
pēnei. Kāore a Fontes e hono ana ki Free Law Project.

1. Hangaia he pūkete kore utu i [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Whakatuwhera tō kōpaki kōrero ā-tangata, tāruatia tō tohu API.
3. Whakahaerea **Add or change keys**, ka pātete hei kī CourtListener.

Ngā tikanga, poto noa ([ngā tikanga katoa](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Ko te tohu he mōu anake: kaua e tohaina, e tōpūtanga, e hoko rānei, ā, kaua e whakamahia he pūkete maha.
- Ko koe te haepapa mō te mea ka mahi tō taupānga AI ki tō tohu.
- Kaua e whakaatu i te arotake a tētahi AI mō ō rātou raraunga hei mea i hangaia, i whakaaetia, i
  tirotirohia rānei e Free Law Project.
- Ka whakaae te pūkete kore utu ki te 5 tono i te meneti, 50 i te hāora, me te 125 i te rā. Ko te
  rapu kotahi he tono kotahi; ko te whakatuwhera i tētahi whakataunga he rua. Mā te mema Free Law
  Project ka piki ake ngā tepe.
- Kāore a CourtListener e whakapūmau i te tika. Tirohia he whakataunga ki te kape a te kōti i mua i
  tō whakawhirinaki ki a ia.

## Aotearoa: Te Tari Kaitā Ture (kore utu)

Me tēnei kī, ka pānuitia ngā ture o Aotearoa (ngā Ture me ngā ture whakahaere) mai i te kaiwhakaputa
whaimana, legislation.govt.nz. Ki te kore, ka whakautu tonu a Aotearoa mai i te rekoata a Lexifina.

1. Īmera ki contact@pco.govt.nz me tō ingoa me te take e hiahia ana koe ki tētahi kī (hei tauira,
   "rangahau ture me tētahi kaiāwhina AI").
2. Ka tae mai te kī mā te īmera. I tae mai te kī a te kaitiaki i roto i ngā rā e rua; ehara tēnei
   i te oati.
3. Mā te whakamahi i tēnei ka whakaae koe ki ngā [tikanga whakamahi API a te PCO](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/).
4. Whakahaerea **Add or change keys**, ka pātete hei kī Aotearoa.

Ngā tikanga, poto noa:

- He mōu anake te kī: kaua rawa e tohaina, kaua e whakakotahi ki tētahi rorohiko mō ētahi atu.
- Ko te tepe he 10,000 tono i te rā mō ia kī (ka whakahou i te waenganui pō i te wā o Aotearoa), me
  2,000 tono mō ia wāhitau IP i ngā meneti 5.
- Ko ngā ture tuarua i whakaputaina e tētahi tari (ehara i te PCO) he ratonga whakamātau, ā, pea he
  hē, he kore rānei (wāhanga 8). Ka rārangitia e Fontes ēnei ture me ō rātou hononga. Ka pānuitia e
  ia tētahi mēnā kei legislation.govt.nz tōna kupu, ā, ka kī ia me te whakatūpato; ina kei te pae
  ipurangi a te tari tōna kupu, ka whakaatu ia i ngā hononga, ā, kāore e pānuitia.
- Me te kī, ka pānui hoki a Fontes i ngā putanga o mua mai i te pae ōkawa: tukuna te `date` ki `get_legislation_provision`, `get_legislation_text` rānei `get_legislation_toc`. Ko `get_law_on_date` me `get_law_history` ka whakamahi tonu i te rekoata a Lexifina.
- Ka tukuna te kī ki `api.legislation.govt.nz` me `www.legislation.govt.nz` anake, i roto i tētahi
  pane, mā te https. Kāore ia e tukuna ki tētahi atu wāhitau, ahakoa i muri i te tuku anō.

## Niu Ioka: Open Legislation (kore utu)

Me tōna ake kī kore utu te Niu Ioka. Me tēnei, ka pānuitia ngā ture o Niu Ioka (NYS Laws) mai i te
whārangi Open Legislation a te Senate o Niu Ioka, legislation.nysenate.gov. Ki te kore, ka whakautu
tonu te Niu Ioka mai i te rekoata a Lexifina.

1. Tangohia tō kī kore utu nōu mai i te whārangi Open Legislation a te Senate o Niu Ioka
   (legislation.nysenate.gov).
2. Whakahaerea **Add or change keys**, ka pātete hei kī Niu Ioka.

He mea hira:

- Ka tukuna te kī i te wāhitau ipurangi (te URL query) ki legislation.nysenate.gov, koia anake te
  tikanga kua tuhia o te API. Kāore ia e tukuna ki tētahi atu wāhitau, ahakoa i muri i te tuku anō.
- I pānui te kaitiaki o Fontes i te whārangi tikanga o Niu Ioka i te 2026-12-02, ā, kāore ia i kite
  i tētahi mea e aukati ana i tēnei whakamahinga.

## Ka pupuria ngā kī ki hea

- **Mā te kaiwhakauru, ā-ringa rānei:** he kuputuhi māmā kei ngā kōnae whirihora MCP o ia taupānga,
  i te poraka `env` o te whakaurunga `fontes`. Ko te tangata e āhei ana ki ō kōnae e pānui ana i ngā
  kī.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` me/ki `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Claude Desktop extension (.mcpb):** ka pupuria e Claude ēnei kōpaki i āna tautuhinga, ā, ka
  tiakina e te pūnaha haumaru o tō pūnaha (Keychain i Mac, Credential Manager i Windows).

I mua i ia whakarerekētanga, ka tiaki te kaiwhakauru i he kape o te kōnae whirihora ki tōna taha
(`<file>.fontes-backup-<time>`). Ko ngā kape i hangaia i muri i tō tāpiritanga kī kei roto ngā kī
hoki. Muku ngā kape tawhito e kore e hiahiatia ana e koe.

## Te whakarerekē, te tango kī

- Whakahaerea **Add or change keys**. Pātetehia he kī hou hei whakakapi, tuhia `-` hei tango rānei.
- Me whakarerekē ringa rānei te poraka `env`, ka whakatuwhera anō i te taupānga.
- Ka tangohia e te whakakore i Fontes tana urunga katoa, tae atu ki ngā kī. Kāore ia e muku i ngā
  kape tiaki.
- Mēnā kua tukuna te kī, whakakapihia hoki i te puna: i PISTE, hangaia he tohu hou mō tō taupānga;
  i api.data.gov, tono i tētahi kī hou.

## Ngā karere ka kitea pea

| Karere | Te tikanga |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Kāore he kī France. Tāpirihia tētahi. |
| `Inactive: needs a free PISTE account. ...` (i `list_jurisdictions`) | Ko tērā anō. |
| `PISTE refused the client credentials ...` | He hē, kua kore mana rānei te ID me te kī. Tārua anō ngā mea e rua mai i te taha Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Kāore tō taupānga i whakaae ki taua API, kāore rānei koe i whakaae ki āna tikanga. Tirohia ngā mahi 2 me 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | Kāore he kī US. Ka mahi te rapu mō ētahi karanga i te rā. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Kua pau te kī whakamātau. Tāpirihia tō kī ake. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | He hē te kī, kāore rānei anō kia whakaūngia mai i te īmera. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Kāore te kī, he hē, kua whakakorea rānei. Tārua anō, ā, tono rānei ki contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Kei te kī he mokowā, he tohu kāore e taea i te kī. Pātetehia anō kāore he kupu atu. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Kua whakakore te pūnaha i te tono. Kāore a Fontes e takahi i tērā; whakatuwhera i te whārangi i tētahi pūtirotiro. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Tatari tae noa ki te waenganui pō o te wā o Aotearoa. |

He kore kī te uara kore.

## Ngā whakaaetanga (WLM_PERMITTED)

Ehara tēnei i te kī API, ā, kāore te kaiwhakauru e whakarite ana. **Whakaritea anake mēnā kei a koe
taua whakaaetanga.**

Ko ētahi puna kua kati i te taunaki, nā te mea ka aukati ō rātou tikanga tuhi i te whakamahi aunoa kāore he whakaaetanga. Mēnā he whakaaetanga tōu i te kaiwhakaputa, whakaohoa te puna mā te tāpiri i tāna waehere ki te `WLM_PERMITTED`, he kōma te wehenga, i te pāka `env`: `"WLM_PERMITTED": "in,de"`.

| Waehere | Puna |
|---|---|
| `az` | Azerbaijan: e-qanun.az (Ministry of Justice) |
| `bh` | Bahrain: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Colombia: Función Pública, Gestor Normativo (ture kua whakakotahitia) |
| `de` | Germany: NeuRIS (tomokanga ture a te kāwanatanga, mahi whakamātau) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Greece: National Printing Office, Government Gazette search (search.et.gr) |
| `mu` | Mauritius: Supreme Court (supremecourt.govmu.org) |
| `sg` | Singapore: court judgments (elitigation.sg) |

Ki te kore whakaaetanga, ka kī a Fontes: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
