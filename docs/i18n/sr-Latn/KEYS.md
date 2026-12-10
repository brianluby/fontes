> Ovo je mašinski potpomognut prevod. Merodavna je verzija na engleskom.

# API ključevi

Skoro svaki izvor u programu Fontes radi bez ključa. Četvorima je potreban besplatan ključ:

| Ključ | Šta otključava | Bez njega |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | Francuska: Judilibre (sudske odluke) i Légifrance (propisi) | Francuska je isključena. `list_jurisdictions` je prikazuje kao neaktivnu. |
| `WLM_US_GOVINFO_KEY` | Sjedinjene Države: govinfo pretraga (odluke saveznih sudova, Statutes at Large, javni zakoni) | Fontes koristi zajednički `DEMO_KEY`: oko 10 pretraga dnevno po IP adresi. Za otvaranje poznate odluke i US Code ključ nije potreban. |
| `WLM_US_COURTLISTENER_KEY` | Sudovi američkih saveznih država (`us-states`): odluke najviših i apelacionih sudova svih 50 država i DC, iz CourtListener | Bez njega su mišljenja CourtListener isključena (`list_jurisdictions` ih prikazuje kao neaktivna). Sudovi Ilinoisa, Južne Dakote, Washington, West Virginia, Virginia, Montana, Mejn, Ajova, Novi Meksiko, Rod Ajlend, okrug Kolumbija, Kolorado, Konektikat, Ohajo, Vajoming i Delaver i starije odluke iz evidencije Lexifina i dalje odgovaraju. |
| `WLM_NZ_LEGISLATION_KEY` | Novi Zeland: zakonodavstvo Kancelarije za parlamentarne pravne poslove (legislation.govt.nz), zvanični izdavač | Novi Zeland i dalje odgovara iz zapisa Lexifine, kao ranije (nije zvanični izdavač i može kasniti). |
| `WLM_NZ_OPENLAW_KEY` | Novi Zeland: sudske odluke iz OpenLaw NZ (nezvanično; važe uslovi OpenLaw-a; nekomercijalno korišćenje). Kopija se završava u januaru 2024 (žalbe ACC u District Court: avgust 2019) | Sudske odluke Novog Zelanda su isključene. |
| `WLM_US_NY_KEY` | Zakonodavstvo Njujorka (NYS Laws) sa sajta NY Senate Open Legislation, legislation.nysenate.gov | Zakoni Njujorka i dalje se preuzimaju iz evidencije Lexifina (nije zvanični izdavač i može kasniti). |

Ključevi su opcioni. Možete ih dodati kasnije.

## Dodavanje ključa

**Pomoću instalacionog programa.** Kada je Fontes podešen, instalacioni program nudi da doda
ključeve. Na Mac-u kliknite na **Dodaj ključeve**, ili na **Gotovo** da biste preskočili; na
Windows-u odgovorite na pitanje (pritisnite Enter da biste preskočili). Da biste kasnije dodali ili
promenili ključeve, pokrenite **Add or change keys**:

- Mac: ponovo otvorite aplikaciju Fontes Installer i izaberite **Dodaj ili promeni ključeve**.
- Windows: otvorite meni Start, pa **Fontes** → **Dodaj ili promeni ključeve**.

Unos je skriven. Za svaki ključ: nalepite ga, pritisnite Enter da zadržite postojeći, ili
ukucajte `-` da ga uklonite. Ključevi se upisuju u svaku aplikaciju koja već ima Fontes.

**Pomoću Claude Desktop proširenja (.mcpb).** Otvorite Claude > Settings > Extensions > Fontes i
popunite polja. Sva su opciona.

**Ručno.** Dodajte promenljive u blok `env` unosa `fontes` u MCP konfiguraciji svoje aplikacije:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Nakon svake izmene ponovo pokrenite aplikaciju.

## Francuska: PISTE (besplatno)

1. Napravite nalog na [piste.gouv.fr](https://piste.gouv.fr). To podrazumeva prihvatanje
   uslova PISTE (CGU).
2. Idite na API > **Consentement CGU API**. Prihvatite uslove za **JUDILIBRE** i
   **Légifrance** (production).
3. Napravite **production aplikaciju** (production application). `APP_SANDBOX` napravljen za
   vas ne može da pristupi production okruženju. Pod "Modifier l'application" označite
   **JUDILIBRE (production)** i **Légifrance (production)**, pa primenite.
4. Otvorite karticu **Authentification** aplikacije. Kopirajte `client_id` i `client_secret`.
5. Pokrenite **Add or change keys** i nalepite ih.

Uslovi, ukratko:

- Podaci: Licence Ouverte / Etalab 2.0. Ponovna upotreba, uključujući komercijalnu, dozvoljena je
  uz navođenje izvora.
- Ne objavljujte niti delite svoje akreditive. Obavestite PISTE ako procure.
- Légifrance API je beta usluga. Može biti obustavljena i ima kvote (po sekundi, minutu i danu).
- Tekstovi na Légifrance nisu autentična verzija. Autentičan je samo potpisani PDF Journal
  officiel.
- Judilibre: ne koristite imena sudija ili sudskih službenika da biste ocenjivali, upoređivali
  ili predviđali njihov rad (Code de l'organisation judiciaire, čl. L111-13; krivično delo).
- Judilibre: poštujte GDPR. Ne pokušavajte da ponovo identifikujete stranke.

Vaše kvote se nalaze na PISTE pod API Sélectionnées > Actions > Consulter les quotas.

## Sjedinjene Države: api.data.gov (besplatno)

1. Idite na [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (ključ se prikazuje na
   ekranu) ili [api.data.gov/signup](https://api.data.gov/signup/) (ključ vam se šalje imejlom).
2. Unesite svoje ime i imejl. Polje "how will you use it" je opciono.
3. Kopirajte ključ od 40 znakova.
4. Pokrenite **Add or change keys** i nalepite ga kao ključ za SAD.

Uslovi, ukratko:

- Sa sopstvenim ključem, govinfo dozvoljava do 36,000 zahteva na sat.
- Nismo pronašli uslove korišćenja specifične za API (api.data.gov/terms/ ne postoji).
  Neprovereno. Pogledajte [govinfo pravila](https://www.govinfo.gov/about/policies) i
  [data.gov politiku privatnosti](https://data.gov/privacy-policy/).
- Ključ zadržite za sebe.

## Sudovi američkih saveznih država: CourtListener (besplatno)

CourtListener vodi [Free Law Project](https://free.law), neprofitna organizacija koja od 2010. prikuplja odluke američkih sudova i čini ih besplatno dostupnim svima. Prema sopstvenim podacima, sadrži preko devet miliona odluka. Nije zvaničan izvor: sudovi sami objavljuju svoje odluke, a CourtListener ih prikuplja sa veb-sajtova sudova i iz skeniranih zbornika sudske prakse. Svaki odgovor programa Fontes iz ovog izvora to navodi. Fontes nije povezan sa Free Law Project.

1. Napravite besplatan nalog na [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Otvorite svoj profil i kopirajte svoj API token.
3. Pokrenite **Add or change keys** i nalepite ga kao CourtListener ključ.

Uslovi, ukratko ([celi uslovi](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Token je samo vaš: ne delite ga, ne združujte i ne preprodajte, i ne koristite više naloga.
- Odgovorni ste za to šta aplikacija sa veštačkom inteligencijom radi sa vašim tokenom.
- Ne predstavljajte analizu njihovih podataka koju je napravila veštačka inteligencija kao da su je napravili, odobrili ili proverili Free Law Project.
- Besplatan nalog dozvoljava 5 zahteva u minutu, 50 na sat i 125 dnevno. Pretraga je jedan zahtev; otvaranje odluke su dva. Članstvo u Free Law Project povećava ograničenja.
- CourtListener ne garantuje tačnost. Proverite odluku u primerku suda pre nego što se na nju oslonite.

## Novi Zeland: Kancelarija za parlamentarne pravne poslove (besplatno)

Uz ovaj ključ, zakonodavstvo Novog Zelanda (zakoni i propisi) čita se od zvaničnog izdavača, legislation.govt.nz. Bez njega, Novi Zeland i dalje odgovara iz zapisa Lexifine.

1. Pišite na contact@pco.govt.nz sa svojim imenom i razlogom zašto želite ključ (na primer, „pravno istraživanje uz AI asistenta“).
2. Ključ stiže imejlom. Ključ održavaocu stigao je za dva dana; to nije obećanje.
3. Korišćenjem ključa prihvatate [uslove korišćenja API-ja](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) PCO.
4. Pokrenite **Dodaj ili promeni ključeve** i unesite ga kao ključ za Novi Zeland.

Uslovi ukratko:

- Ključ je lični: nikad ga ne delite i ne spajajte ga sa softverom za druge.
- Ograničenje je 10.000 zahteva dnevno po ključu (resetuje se u ponoć po novozelandskom vremenu) i 2.000 zahteva po IP adresi u 5 minuta.
- Sekundarne propise koje objavljuje agencija (ne PCO) daje pilot usluga i mogu biti netačni ili nepotpuni (tačka 8). Fontes takve akte prikazuje sa linkovima. Čita ih samo kada je njihov tekst na legislation.govt.nz, i to kaže uz upozorenje; kada je tekst na sajtu agencije, prikazuje linkove i ne čita ga.
- Uz ključ, Fontes čita i prethodne verzije sa zvaničnog sajta: prosledite `date` u `get_legislation_provision`, `get_legislation_text` ili `get_legislation_toc`. `get_law_on_date` i `get_law_history` i dalje koriste zapis Lexifine.
- Ključ se šalje samo na `api.legislation.govt.nz` i `www.legislation.govt.nz`, u zaglavlju, preko https. Ne šalje se ni na jednu drugu adresu, ni posle preusmeravanja.

## Njujork: Open Legislation (besplatno)

Njujorku je potreban vaš besplatan ključ. Uz njega, zakoni Njujorka (NYS Laws) čitaju se sa sajta NY Senate Open Legislation, legislation.nysenate.gov. Bez njega, Njujork i dalje odgovara iz evidencije Lexifina.

1. Nabavite svoj besplatan ključ na sajtu NY Senate Open Legislation (legislation.nysenate.gov).
2. Pokrenite **Dodaj ili promeni ključeve** i nalepite ga kao ključ za Njujork.

Šta treba znati:

- Ključ se šalje u veb adresi (query deo URL-a) na legislation.nysenate.gov, što je jedini dokumentovani način API-ja. Ne šalje se ni na jednu drugu adresu, čak ni posle preusmerenja.
- Održavalac Fontes-a pročitao je stranicu sa uslovima za Njujork 2026-12-02 i nije našao ništa što ograničava ovu upotrebu.

## Gde se ključevi čuvaju

- **Instalacioni program ili ručno:** kao običan tekst u MCP konfiguracionoj datoteci svake
  aplikacije, u bloku `env` unosa `fontes`. Svako ko može da čita vaše korisničke datoteke može
  da pročita ključeve.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` ili `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Claude Desktop proširenje (.mcpb):** Claude čuva ova polja u svojim podešavanjima i štiti ih
  bezbednim skladištem vašeg sistema (Keychain na Mac-u, Credential Manager na Windows-u).

Pre svake izmene, instalacioni program čuva kopiju konfiguracione datoteke pored nje
(`<file>.fontes-backup-<time>`). Kopije napravljene nakon što ste dodali ključeve takođe sadrže
ključeve. Obrišite stare kopije koje vam nisu potrebne.

## Promena ili uklanjanje ključa

- Pokrenite **Add or change keys**. Nalepite novi ključ da biste zamenili stari, ili ukucajte
  `-` da biste ga uklonili.
- Ili ručno izmenite blok `env` i ponovo pokrenite aplikaciju.
- Deinstalacija programa Fontes uklanja ceo njegov unos, uključujući ključeve. Ne briše rezervne
  kopije.
- Ako je ključ procureo, zamenite ga i kod izvora: na PISTE napravite nove akreditive za svoju
  aplikaciju; za api.data.gov registrujte novi ključ.

## Poruke koje možete videti

| Poruka | Značenje |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Nema ključa za Francusku. Dodajte ga. |
| `Inactive: needs a free PISTE account. ...` (u `list_jurisdictions`) | Isto. |
| `PISTE refused the client credentials ...` | ID ili secret je pogrešan ili više ne važi. Ponovo kopirajte oba sa kartice Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Vaša aplikacija nije pretplaćena na taj API ili niste prihvatili njegove uslove. Pogledajte korake 2 i 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | Nema ključa za SAD. Pretraga radi za nekoliko poziva dnevno. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Demo ključ je potrošen. Dodajte sopstveni ključ. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Ključ je pogrešan ili još nije potvrđen preko imejla. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Ključ nedostaje, pogrešan je ili je opozvan. Kopirajte ga ponovo ili pitajte contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Ključ sadrži razmak ili drugi znak koji ključ ne sme imati. Zalepite ga ponovo bez dodatnog teksta. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Sajt je odbio zahtev. Fontes to ne zaobilazi; otvorite stranicu u pregledaču. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Sačekajte do ponoći po novozelandskom vremenu. |

Prazna vrednost se smatra kao da ključa nema.

## Dozvole (WLM_PERMITTED)

Ovo nije API ključ i instalacioni program ga ne podešava. **Podesite ga samo ako tu dozvolu
lično imate.**

Neki izvori su podrazumevano isključeni jer njihovi pisani uslovi zabranjuju automatizovanu upotrebu bez dozvole. Ako imate dozvolu od izdavača, uključite izvor tako što ćete dodati njegov kod u `WLM_PERMITTED`, odvojen zarezima, u bloku `env`: `"WLM_PERMITTED": "in,de"`.

| Kod | Izvor |
|---|---|
| `az` | Azerbejdžan: e-qanun.az (Ministarstvo pravde) |
| `bh` | Bahrein: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Kolumbija: Función Pública, Gestor Normativo (prečišćeni propisi) |
| `de` | Nemačka: NeuRIS (savezni portal pravnih informacija, probna usluga) |
| `difc` | Sudovi Međunarodnog finansijskog centra u Dubaiju (difccourts.ae) |
| `gr` | Grčka: Nacionalna štamparija, pretraga Službenog glasnika (search.et.gr) |
| `mu` | Mauricijus: Vrhovni sud (supremecourt.govmu.org) |
| `sg` | Singapur: sudske presude (elitigation.sg) |

Bez dozvole, Fontes kaže: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
