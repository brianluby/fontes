> Bu terjime maşynyň kömegi bilen taýýarlandy. Iňlis dilindäki görnüşi esasy hasaplanýar.

# API açarlary

Fontes-daky çeşmeleriň hemmesi diýen ýaly açarsyz işleýär. Dördüsine mugt açar gerek:

| Açar | Näme açýar | Açarsyz |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | Fransiýa: Judilibre (kazyýet çözgütleri) we Légifrance (kanunçylyk) | Fransiýa öçük. `list_jurisdictions` ony işjeň däl diýip görkezýär. |
| `WLM_US_GOVINFO_KEY` | Amerikanyň Birleşen Ştatlary: govinfo gözlegi (federal kazyýet çözgütleri, Statutes at Large, public laws) | Fontes umumy `DEMO_KEY` ulanýar: bir IP salgy üçin günde takmynan 10 gözleg. Belli bir çözgüdi açmak we US Code üçin açar gerek däl. |
| `WLM_US_COURTLISTENER_KEY` | ABŞ-nyň ştat kazyýetleri (`us-states`): CourtListener-den ähli 50 ştatyň we DC-niň ýokary we apellýasiýa kazyýetleriniň çözgütleri | Onsuz CourtListener çözgütleri öçük (`list_jurisdictions` olary işjeň däl hökmünde görkezýär). Illinoýs, Günorta Dakota, Washington, West Virginia, Virginia, Montana, Men, Aýowa, Nýu-Meksiko, Rod-Aýlend, Kolumbiýa okrugy, Kolorado, Konnektikut, Ohaýo, Wayoming we Delaware kazyýetleri we Lexifina-nyň ýazgysyndan gelýän köne çözgütler entek jogap berýär. |
| `WLM_NZ_LEGISLATION_KEY` | Täze Zelandiýa: Parliamentary Counsel Office-iň kanunlary (legislation.govt.nz), resmi neşirýat | Täze Zelandiýa öňki ýaly entek Lexifina-nyň ýazgysyndan jogap berýär (resmi neşirýat däl we yza galyp biler). |
| `WLM_NZ_OPENLAW_KEY` | Täze Zelandiýa kazyýet kararlary: OpenLaw NZ (resmi däl; OpenLaw-yň şertleri ulanylýar; kommersiýa däl ulanylyş). Nusga 2024-nji ýylyň ýanwarynda gutarýar (District Court-da ACC şikaýatlary: 2019-njy ýylyň awgusty) | Täze Zelandiýanyň kazyýet kararlary öçürilen. |
| `WLM_US_NY_KEY` | Nýu-Yorkuň kanunçylygy (NYS Laws) NY Senate Open Legislation sahypasyndan, legislation.nysenate.gov | Nýu-Yorkuň kanunlary entek Lexifina ýazgysyndan jogap berýär (resmi neşirçi däl we gijikdirilip biler). |

Açarlar islege bagly. Olary soňra goşup bilersiňiz.

## Açar goşmak

**Gurnaýjy arkaly.** Fontes sazlanandan soň, gurnaýjy açar goşmagy teklip edýär. Mac-da
**Açarlary goş** basyň ýa-da geçmek üçin **Taýýar** basyň; Windows-da soraga jogap beriň (geçmek
üçin Enter basyň). Açarlary soňra goşmak ýa-da üýtgetmek üçin **Add or change keys** işlediň:

- Mac: Fontes Installer programmasyny täzeden açyň we **Açarlary goş ýa-da üýtget** saýlaň.
- Windows: Start menu-ni açyň, soňra **Fontes** → **Açarlary goş ýa-da üýtget**.

Ýazylýan tekst gizlin bolýar. Her açar üçin: ony goýuň, bar bolany saklamak üçin Enter
düwmesine basyň ýa-da aýyrmak üçin `-` ýazyň. Açarlar Fontes eýýäm bar bolan her programma
girizilýär.

**Claude Desktop giňeltmesi (.mcpb) arkaly.** Claude > Settings > Extensions > Fontes açyň we
meýdanlary dolduryň. Olaryň hemmesi islege bagly.

**El bilen.** Üýtgeýänleri programmaňyzyň MCP sazlamasyndaky `fontes` ýazgysynyň `env`
blokuna goşuň:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Islendik üýtgetmeden soň programmany täzeden açyň.

## Fransiýa: PISTE (mugt)

1. [piste.gouv.fr](https://piste.gouv.fr) saýtynda hasap dörediň. Bu PISTE şertlerini (CGU)
   kabul etmegi aňladýar.
2. API > **Consentement CGU API** bölümine geçiň. **JUDILIBRE** we **Légifrance** (production)
   şertlerini kabul ediň.
3. **Production application** dörediň. Siziň üçin döredilen `APP_SANDBOX` production-a
   girip bilmeýär. “Modifier l'application” astynda **JUDILIBRE (production)** we
   **Légifrance (production)** belläň, soňra ulanyň.
4. Programmanyň **Authentification** goýmasyny açyň. `client_id` we `client_secret` göçüriň.
5. **Add or change keys** işlediň we olary goýuň.

Şertler, gysgaça:

- Maglumatlar: Licence Ouverte / Etalab 2.0. Gaýtadan ulanmak, şol sanda täjirçilik maksatly
  gaýtadan ulanmak, awtorlygy görkezmek şerti bilen rugsat berilýär.
- Hasap maglumatlaryňyzy çap etmäň we başgalara bermäň. Olar daşyna çyksa, PISTE-ä habar beriň.
- Légifrance API beta hyzmaty. Ol togtadylyp bilner we onuň kwotalary bar (sekunt, minut we
  gün boýunça).
- Légifrance tekstleri hakyky görnüş däl. Diňe gol çekilen Journal officiel PDF-i hakyky.
- Judilibre: kazylaryň ýa-da kazyýet kätipleriniň atlaryny olaryň işine baha bermek, olary
  deňeşdirmek ýa-da çaklamak üçin ulanmaň (Code de l'organisation judiciaire, L111-13 madda;
  jenaýat).
- Judilibre: GDPR talaplaryny berjaý ediň. Taraplary gaýtadan kesgitlemäge synanyşmaň.

Kwotalaryňyz PISTE-de API Sélectionnées > Actions > Consulter les quotas astynda.

## Amerikanyň Birleşen Ştatlary: api.data.gov (mugt)

1. [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (açar ekranda görkezilýär)
   ýa-da [api.data.gov/signup](https://api.data.gov/signup/) (açar e-poçtaňyza iberilýär)
   salgysyna geçiň.
2. Adyňyzy we e-poçtaňyzy giriziň. “How will you use it” meýdany islege bagly.
3. 40 nyşanly açary göçüriň.
4. **Add or change keys** işlediň we ony ABŞ açary hökmünde goýuň.

Şertler, gysgaça:

- Öz açaryňyz bilen govinfo sagatda 36 000 haýyşa çenli rugsat berýär.
- Biz API-e mahsus ulanyş şertlerini tapmadyk (api.data.gov/terms/ ýok). Barlanmadyk.
  Serediň: [govinfo syýasatlary](https://www.govinfo.gov/about/policies) we
  [data.gov gizlinlik syýasaty](https://data.gov/privacy-policy/).
- Açary özüňizde saklaň.

## ABŞ-nyň ştat kazyýetleri: CourtListener (mugt)

CourtListener-i 2010-njy ýyldan bäri ABŞ kazyýetleriniň çözgütlerini ýygnap, olary hemmelere mugt elýeterli edýän girdejisiz gurama [Free Law Project](https://free.law) dolandyrýar. Öz hasabyna görä, onda dokuz milliondan gowrak çözgüt bar. Ol resmi çeşme däl: kazyýetler öz çözgütlerini özleri çap edýär, CourtListener bolsa olary kazyýetleriň web sahypalaryndan we skanerlenen hukuk ýygyndylaryndan ýygnaýar. Ondan gelen her Fontes jogaby muny aýdýar. Fontes Free Law Project bilen baglanyşykly däl.

1. [courtlistener.com](https://www.courtlistener.com/sign-in/) saýtynda mugt hasap dörediň.
2. Profiliňizi açyň we API tokeniňizi göçüriň.
3. **Add or change keys** işlediň we ony CourtListener açary hökmünde goýuň.

Şertler, gysgaça ([doly şertler](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Token diňe siziňki: ony paýlaşmaň, başgalaryňky bilen birleşdirmäň we gaýtadan satmaň, birnäçe hasap ulanmaň.
- AI programmasynyň tokeniňiz bilen näme edýändigi üçin siz jogapkär.
- Olaryň maglumatlarynyň AI tarapyndan edilen derňewini Free Law Project tarapyndan taýýarlanyldy, makullanyldy ýa-da barlanyldy diýip görkezmäň.
- Mugt hasap minutda 5, sagatda 50 we günde 125 haýyşa rugsat berýär. Bir gözleg bir haýyş; çözgüdi açmak iki haýyş. Free Law Project agzalygy çäkleri ýokarlandyrýar.
- CourtListener takyklyga kepillik bermeýär. Çözgüde daýanmazyňyzdan öň ony kazyýetiň nusgasy bilen deňeşdiriň.

## Täze Zelandiýa: Parliamentary Counsel Office (mugt)

Bu açar bilen Täze Zelandiýanyň kanunçylygy (kanunlar we düzgünler) resmi neşirýatdan, legislation.govt.nz-dan okalýar. Onsuz Täze Zelandiýa Lexifina-nyň ýazgysyndan jogap bermegini dowam etdirýär.

1. Adyňyzy we açar isläniňiziň sebäbini (mysal üçin, „AI kömekçisi bilen hukuk gözlegi“) ýazyp, contact@pco.govt.nz-a hat iberiň.
2. Açar e-poçta bilen gelýär. Bakyjynyň açary iki günüň içinde geldi; bu wada däl.
3. Ulanmak bilen PCO-nyň [API-nyň ulanyş şertleri](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) bilen ylalaşýarsyňyz.
4. **Açarlary goş ýa-da üýtget** ýoluny açyp, Täze Zelandiýanyň açary hökmünde ýelimläň.

Şertler gysgaça:

- Açar size degişlidir: hiç wagt paýlaşmaň we başgalar üçin programma bilen birleşdirmäň.
- Çäk her açar üçin günde 10,000 haýyş (Täze Zelandiýa wagty bilen gijäniň ýarymynda täzelenýär), 5 minutda her IP salgysy üçin 2,000 haýyş.
- Bir edara tarapyndan (PCO däl) neşir edilýän ikinji derejeli kanunçylyk synag hyzmatyndan gelýär we nädogry ýa-da doly däl bolup biler (8-nji bent). Fontes şeýle gurallary baglanyşyklary bilen görkezýär. Diňe teksti legislation.govt.nz-da bolanda okaýar we muny duýduryş bilen aýdýar; teksti edaranyň öz sahypasynda bolanda baglanyşyklary görkezýär we okamaýar.
- Açar bilen Fontes geçmiş wersiýalary hem resmi saýtdan okaýar: `get_legislation_provision`, `get_legislation_text` ýa-da `get_legislation_toc` gurallaryna `date` iberiň. `get_law_on_date` we `get_law_history` entek Lexifina-nyň ýazgysyny ulanýar.
- Açar diňe `api.legislation.govt.nz` we `www.legislation.govt.nz`-a, sähelçede, https arkaly iberilýär. Gaýtadan ugradylandan soň-da başga salgylara iberilmeýär.

## Nýu-York: Open Legislation (mugt)

Nýu-Yorka öz mugt açaryňyz gerek. Onuň bilen Nýu-Yorkuň kanunlary (NYS Laws) NY Senate Open Legislation sahypasyndan, legislation.nysenate.gov okalýar. Onsuz Nýu-York entek Lexifina ýazgysyndan jogap berýär.

1. NY Senate Open Legislation sahypasyndan (legislation.nysenate.gov) öz mugt açaryňyzy alyň.
2. **Açarlary goş ýa-da üýtget** işlediň we ony Nýu-Yorkuň açary hökmünde giriziň.

Bilmeli zatlar:

- Açar web salgysynda (URL-iň query bölegi) legislation.nysenate.gov-a iberilýär, bu API-niň ýeke resminama görnüşli usuly. Başga hiç bir salgya, hatda gaýtadan ugrukdyrmadan soňam iberilmeýär.
- Fontes-iň saklaýjysy 2026-12-02-de Nýu-Yorkuň şertleri sahypasyny okady we bu ulanylyşy çäklendirýän hiç zat tapmady.

## Açarlar nirede saklanýar

- **Gurnaýjy arkaly ýa-da el bilen:** her programmanyň MCP sazlama faýlynda, `fontes`
  ýazgysynyň `env` blokunda ýönekeý tekst hökmünde. Ulanyjy faýllaryňyzy okap bilýän her bir
  adam açarlary okap bilýär.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` ýa-da `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Claude Desktop giňeltmesi (.mcpb):** Claude bu meýdanlary öz sazlamalarynda saklaýar we
  olary ulgamyňyzyň howpsuz ammary (Mac-da Keychain, Windows-da Credential Manager) bilen
  goraýar.

Her üýtgetmeden öň gurnaýjy sazlama faýlynyň nusgasyny onuň ýanynda saklaýar
(`<file>.fontes-backup-<time>`). Açarlary goşanyňyzdan soň döredilen nusgalarda açarlar hem
bolýar. Gerek bolmadyk köne nusgalary pozuň.

## Açary üýtgetmek ýa-da aýyrmak

- **Add or change keys** işlediň. Çalyşmak üçin täze açary goýuň ýa-da aýyrmak üçin `-`
  ýazyň.
- Ýa-da `env` bloguny el bilen redaktirläň we programmany täzeden açyň.
- Fontes-i aýyrmak onuň tutuş ýazgysyny, açarlar bilen bilelikde, aýyrýar. Ol ätiýaçlyk
  nusgalary pozmaýar.
- Eger açar daşyna çykan bolsa, ony çeşmede hem çalşyň: PISTE-de programmaňyz üçin täze hasap
  maglumatlaryny dörediň; api.data.gov üçin täze açara ýazylyň.

## Görüp biljek habarlaryňyz

| Habar | Manysy |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Fransiýa açary ýok. Ony goşuň. |
| `Inactive: needs a free PISTE account. ...` (`list_jurisdictions` içinde) | Şol bir zat. |
| `PISTE refused the client credentials ...` | ID ýa-da secret nädogry ýa-da indi hereket etmeýär. Ikisini hem Authentification goýmasyndan täzeden göçüriň. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Programmaňyz şol API-e ýazylmadyk ýa-da siz onuň şertlerini kabul etmediňiz. 2-nji we 3-nji ädimlere serediň. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | ABŞ açary ýok. Gözleg günde birnäçe gezek işleýär. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Demo açaryň çägi gutardy. Öz açaryňyzy goşuň. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Açar nädogry ýa-da e-poçtadaky hat arkaly entek tassyklanmadyk. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Açar ýok, nädogry ýa-da yzyna alyndy. Ony täzeden göçürip alyň ýa-da contact@pco.govt.nz-dan soraň. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Açarda boşluk ýa-da açarda bolmaly däl başga nyşan bar. Goşmaça tekst goşman täzeden ýelimläň. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Sahypa haýyşy ret etdi. Fontes muny aýlanyp geçmeýär; sahypany brauzerde açyň. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Täze Zelandiýa wagty bilen gijäniň ýarymyna çenli garaşyň. |

Boş baha açar ýok hasaplanýar.

## Rugsatlar (WLM_PERMITTED)

Bu API açary däl we gurnaýjy ony sazlamaýar. **Ony diňe özüňizde şol rugsat bar bolsa goýuň.**

Käbir çeşmeler adaty ýagdaýda öçük, sebäbi olaryň ýazyljak şertleri rugsatsyz awtomatik ulanmagy gadagan edýär. Neşirçiden rugsadyňyz bar bolsa, çeşmäni açmak üçin onuň kodyny `env` blokundaky `WLM_PERMITTED` içine otur bilen bölüp goşuň: `"WLM_PERMITTED": "in,de"`.

| Kod | Çeşme |
|---|---|
| `az` | Azerbaýjan: e-qanun.az (Adalat ministrligi) |
| `bh` | Bahreýn: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Kolumbiýa: Función Pública, Gestor Normativo (ähli üýtgetmeler girizilen kanunçylyk) |
| `de` | Germaniýa: NeuRIS (federal hukuk maglumat portaly, synag hyzmaty) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Gresiýa: Milli metbugat, Hökümet býulleteni gözlegi (search.et.gr) |
| `mu` | Mawrikiý: Ýokary kazyýet (supremecourt.govmu.org) |
| `sg` | Singapur: kazyýet çözgütleri (elitigation.sg) |

Rugsatsyz Fontes şeýle diýýär: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
