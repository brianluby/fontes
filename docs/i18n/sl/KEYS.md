> To je strojno podprt prevod. Merodajna je angleška različica.

# Ključi API

Skoraj vsak vir v orodju Fontes deluje brez ključa. Štirje viri potrebujejo brezplačen ključ:

| Ključ | Odklene | Brez njega |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | Francija: Judilibre (sodne odločbe) in Légifrance (predpisi) | Francija je izklopljena. `list_jurisdictions` jo prikaže kot neaktivno. |
| `WLM_US_GOVINFO_KEY` | Združene države Amerike: iskanje govinfo (mnenja zveznih sodišč, Statutes at Large, public laws) | Fontes uporablja skupni `DEMO_KEY`: približno 10 iskanj na dan na naslov IP. Za odpiranje znane odločbe in za US Code ključ ni potreben. |
| `WLM_US_COURTLISTENER_KEY` | Sodišča zveznih držav ZDA (`us-states`): odločbe vrhovnih in pritožbenih sodišč vseh 50 zveznih držav in DC iz CourtListener | Brez njega so mnenja CourtListerja izklopljena (`list_jurisdictions` jih prikaže kot neaktivna). Sodišča Illinois, Južne Dakote, Washington, West Virginia, Virginia, Montana, Maine, Iowa, Nova Mehika, Rhode Island, Distrikt Kolumbija, Kolorado, Connecticut, Ohio, Vajoming in Delaver ter starejše odločbe iz zbirke Lexifina še vedno odgovarjajo. |
| `WLM_NZ_LEGISLATION_KEY` | Nova Zelandija: zakonodaja Parliamentary Counsel Office (legislation.govt.nz), uradni vir | Nova Zelandija še vedno odgovarja iz zapisa Lexifine, kot prej (ni uradni vir in lahko zaostaja). |
| `WLM_NZ_OPENLAW_KEY` | Nova Zelandija: sodne odločbe pri OpenLaw NZ (neuradno; veljajo pogoji OpenLaw; nekomercialna uporaba). Kopija se konča januarja 2024 (pritožbe ACC na District Court: avgust 2019) | Sodne odločbe Nove Zelandije so izklopljene. |
| `WLM_US_NY_KEY` | Zakonodaja države New York (NYS Laws) s spletnega mesta NY Senate Open Legislation, legislation.nysenate.gov | Zakoni države New York še vedno odgovarjajo iz zbirke Lexifina (to ni uradni izdajatelj in lahko zamuja). |

Ključi niso obvezni. Dodate jih lahko tudi pozneje.

## Dodajanje ključa

**Z namestitvenim programom.** Ko je Fontes nastavljen, namestitveni program ponudi, da dodate ključe.
Na Macu kliknite **Dodaj ključe** ali **Končano**, da to preskočite; v sistemu Windows odgovorite na
vprašanje (pritisnite Enter, da preskočite). Če želite ključe dodati ali spremeniti pozneje, zaženite
**Dodaj ali spremeni ključe**:

- Mac: znova odprite aplikacijo Fontes Installer in izberite **Dodaj ali spremeni ključe**.
- Windows: odprite meni Start, nato **Fontes** → **Dodaj ali spremeni ključe**.

Vnos se ne prikazuje. Za vsak ključ: prilepite ga, pritisnite Enter, da obdržite obstoječega,
ali vpišite `-`, da ga odstranite. Ključi se zapišejo v vsako aplikacijo, ki že ima Fontes.

**Z razširitvijo za Claude Desktop (.mcpb).** Odprite Claude > Settings > Extensions > Fontes
in izpolnite polja. Nobeno ni obvezno.

**Ročno.** Dodajte spremenljivke v blok `env` vnosa `fontes` v konfiguraciji MCP svoje aplikacije:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Po vsaki spremembi znova zaženite aplikacijo.

## Francija: PISTE (brezplačno)

1. Odprite račun na [piste.gouv.fr](https://piste.gouv.fr). To pomeni, da sprejmete pogoje PISTE (CGU).
2. Pojdite na API > **Consentement CGU API**. Sprejmite pogoje za **JUDILIBRE** in **Légifrance** (production).
3. Ustvarite **production application**. `APP_SANDBOX`, ki je bil ustvarjen za vas, ne more dostopati do produkcije.
   Pod "Modifier l'application" označite **JUDILIBRE (production)** in **Légifrance (production)**, nato uveljavite spremembe.
4. Odprite zavihek **Authentification** aplikacije. Kopirajte `client_id` in `client_secret`.
5. Zaženite **Add or change keys** in ju prilepite.

Pogoji na kratko:

- Podatki: Licence Ouverte / Etalab 2.0. Ponovna uporaba, tudi komercialna, je dovoljena z navedbo vira.
- Svojih poverilnic ne objavljajte in ne delite. Če uidejo v javnost, obvestite PISTE.
- API Légifrance je storitev beta. Lahko je prekinjena in ima kvote (na sekundo, minuto in dan).
- Besedila na Légifrance niso verodostojna različica. Verodostojen je le podpisani PDF Journal officiel.
- Judilibre: imen sodnikov ali sodnega osebja ne uporabljajte za ocenjevanje, primerjanje ali
  napovedovanje njihovega dela (Code de l'organisation judiciaire, člen L111-13; kaznivo dejanje).
- Judilibre: spoštujte GDPR. Ne poskušajte ponovno identificirati strank.

Svoje kvote vidite na PISTE pod API Sélectionnées > Actions > Consulter les quotas.

## Združene države Amerike: api.data.gov (brezplačno)

1. Pojdite na [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (ključ se prikaže na zaslonu)
   ali [api.data.gov/signup](https://api.data.gov/signup/) (ključ prejmete po e-pošti).
2. Vpišite svoje ime in e-poštni naslov. Polje "how will you use it" ni obvezno.
3. Kopirajte 40-mestni ključ.
4. Zaženite **Add or change keys** in ga prilepite kot ključ za ZDA.

Pogoji na kratko:

- Z lastnim ključem govinfo dovoli do 36.000 zahtev na uro.
- Pogojev uporabe, specifičnih za API, nismo našli (api.data.gov/terms/ ne obstaja). Nepreverjeno.
  Glejte [pravila govinfo](https://www.govinfo.gov/about/policies) in
  [politiko zasebnosti data.gov](https://data.gov/privacy-policy/).
- Ključ obdržite zase.

## Sodišča zveznih držav ZDA: CourtListener (brezplačno)

CourtListener upravlja [Free Law Project](https://free.law), neprofitna organizacija, ki od leta 2010 zbira odločbe ameriških sodišč in jih brezplačno omogoča vsem. Po lastnih navedbah vsebuje več kot devet milijonov odločb. Ni uradni vir: sodišča objavljajo lastne odločbe, CourtListener pa jih zbira s spletnih strani sodišč in iz skeniranih zbirk sodne prakse. Vsak odgovor orodja Fontes iz tega vira to navede. Fontes ni povezan s Free Law Project.

1. Odprite brezplačen račun na [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Odprite svoj profil in kopirajte svoj žeton API.
3. Zaženite **Add or change keys** in ga prilepite kot ključ CourtListener.

Pogoji na kratko ([celotni pogoji](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Žeton je samo vaš: ne delite ga, ne združujte in ne prodajajte ter ne uporabljajte več računov.
- Odgovorni ste za to, kaj aplikacija z umetno inteligenco počne z vašim žetonom.
- Analize njihovih podatkov, ki jo je pripravila umetna inteligenca, ne predstavljajte kot pripravljene, potrjene ali preverjene s strani Free Law Project.
- Brezplačen račun dovoli 5 zahtev na minuto, 50 na uro in 125 na dan. Iskanje je ena zahteva; odpiranje odločbe sta dve. Članstvo v Free Law Project omejitve zviša.
- CourtListener ne jamči za točnost. Preden se zanesete na odločbo, jo preverite v kopiji sodišča.

## Nova Zelandija: Parliamentary Counsel Office (brezplačno)

S tem ključem se zakonodaja Nove Zelandije (zakoni in predpisi) bere iz uradnega vira legislation.govt.nz. Brez njega Nova Zelandija še naprej odgovarja iz zapisa Lexifine.

1. Pišite na contact@pco.govt.nz z vašim imenom in razlogom, zakaj želite ključ (na primer „pravne raziskave z AI asistentom“).
2. Ključ pride po e-pošti. Vzdrževalcu je prišel v dveh dneh; to ni obljuba.
3. Z uporabo se strinjate s [pogoji uporabe API-ja](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) PCO.
4. Zaženite **Dodaj ali spremeni ključe** in ga vnesite kot ključ za Novo Zelandijo.

Pogoji na kratko:

- Ključ je osebni: nikoli ga ne delite in ga ne vključujte v programsko opremo za druge.
- Omejitev je 10.000 zahtevkov na dan na ključ (ponastavi se ob polnoči po novozelandskem času) in 2.000 zahtevkov na IP naslov v 5 minutah.
- Sekundarno zakonodajo, ki jo objavi agencija (ne PCO), zagotavlja pilotna storitev in je lahko netočna ali nepopolna (točka 8). Fontes takšne akte prikaže s povezavami. Preberejo se le, če je njihovo besedilo na legislation.govt.nz, in to z opozorilom; če je besedilo na spletišču agencije, prikaže povezave in ga ne bere.
- S ključem Fontes bere tudi pretekle različice z uradnega spletišča: podajte `date` orodju `get_legislation_provision`, `get_legislation_text` ali `get_legislation_toc`. `get_law_on_date` in `get_law_history` še vedno uporabljata zapis Lexifine.
- Ključ se pošlje samo na `api.legislation.govt.nz` in `www.legislation.govt.nz`, v glavi zahtevka, prek https. Ne pošlje se na noben drug naslov, tudi ne po preusmeritvi.

## New York: Open Legislation (brezplačno)

New York potrebuje lasten brezplačen ključ. Z njim se zakoni države New York (NYS Laws) berejo s spletnega mesta NY Senate Open Legislation, legislation.nysenate.gov. Brez njega New York še naprej odgovarja iz zbirke Lexifina.

1. Pridobite lasten brezplačen ključ na spletnem mestu NY Senate Open Legislation (legislation.nysenate.gov).
2. Zaženite **Dodaj ali spremeni ključe** in ga prilepite kot ključ za New York.

Kaj je treba vedeti:

- Ključ se v spletnem naslovu (poizvedbeni niz URL) pošlje na legislation.nysenate.gov, edini dokumentirani način API-ja. Na noben drug naslov se ne pošlje, tudi ne po preusmeritvi.
- Vzdrževalec Fontes je 2026-12-02 prebral strani s pogoji za New York in ni našel ničesar, kar bi to uporabo omejevalo.

## Kje so ključi shranjeni

- **Namestitveni program ali ročno:** kot navadno besedilo v konfiguracijski datoteki MCP vsake
  aplikacije, v bloku `env` vnosa `fontes`. Kdor lahko bere vaše uporabniške datoteke, lahko
  prebere tudi ključe.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` ali `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Razširitev za Claude Desktop (.mcpb):** Claude ta polja hrani v svojih nastavitvah in jih
  ščiti z varno shrambo vašega sistema (Keychain na Macu, Credential Manager v sistemu Windows).

Pred vsako spremembo namestitveni program shrani kopijo konfiguracijske datoteke poleg nje
(`<file>.fontes-backup-<time>`). Kopije, ustvarjene potem, ko ste dodali ključe, prav tako
vsebujejo ključe. Izbrišite stare kopije, ki jih ne potrebujete.

## Spreminjanje ali odstranjevanje ključa

- Zaženite **Add or change keys**. Prilepite nov ključ, da zamenjate obstoječega, ali vpišite
  `-`, da ga odstranite.
- Ali ročno uredite blok `env` in znova zaženite aplikacijo.
- Odstranitev orodja Fontes odstrani celoten njegov vnos, skupaj s ključi. Varnostnih kopij ne
  izbriše.
- Če je ključ ušel v javnost, ga zamenjajte tudi pri viru: na PISTE ustvarite nove poverilnice
  za svojo aplikacijo; pri api.data.gov se prijavite za nov ključ.

## Sporočila, ki jih lahko vidite

| Sporočilo | Pomen |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Ni ključa za Francijo. Dodajte ga. |
| `Inactive: needs a free PISTE account. ...` (v `list_jurisdictions`) | Enako. |
| `PISTE refused the client credentials ...` | ID ali secret je napačen ali ne velja več. Znova kopirajte oba z zavihka Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Vaša aplikacija ni naročena na ta API ali niste sprejeli njegovih pogojev. Glejte koraka 2 in 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | Ni ključa za ZDA. Iskanje deluje za nekaj klicev na dan. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Demo ključ je porabljen. Dodajte lasten ključ. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Ključ je napačen ali še ni potrjen po e-pošti. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Ključa ni, je napačen ali preklican. Ga znova skopirajte ali vprašajte na contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Ključ vsebuje presledek ali drug znak, ki ga ključ nima. Ga znova prilepite brez dodatnega besedila. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Spletišče je zahtevo zavrnilo. Fontes tega ne zaobide; stran odprite v brskalniku. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Počakajte do polnoči po novozelandskem času. |

Prazna vrednost šteje, kot da ključa ni.

## Dovoljenja (WLM_PERMITTED)

To ni ključ API in namestitveni program ga ne nastavi. **Nastavite ga le, če to dovoljenje
imate vi osebno.**

Nekateri viri so privzeto izklopljeni, ker njihovi pisni pogoji prepovedujejo
avtomatizirano uporabo brez dovoljenja. Če imate dovoljenje izdajatelja, vir vklopite tako, da
njegovo kodo dodate v `WLM_PERMITTED`, ločeno z vejicami, v bloku `env`: `"WLM_PERMITTED": "in,de"`.

| Koda | Vir |
|---|---|
| `az` | Azerbajdžan: e-qanun.az (Ministrstvo za pravosodje) |
| `bh` | Bahrajn: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Kolumbija: Función Pública, Gestor Normativo (prečiščeni predpisi) |
| `de` | Nemčija: NeuRIS (zvezni portal pravnih informacij, poskusna storitev) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Grčija: National Printing Office, iskanje Government Gazette (search.et.gr) |
| `mu` | Mavricij: Supreme Court (supremecourt.govmu.org) |
| `sg` | Singapur: sodne sodbe (elitigation.sg) |

Brez dovoljenja Fontes sporoči: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
