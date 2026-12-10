> Tämä on konekäännöksen avulla tehty käännös. Englanninkielinen versio on määräävä.

# API-avaimet

Lähes kaikki Fontesin lähteet toimivat ilman avainta. Neljä tarvitsee maksuttoman avaimen:

| Avain | Avaa | Ilman sitä |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | Ranska: Judilibre (tuomioistuinten ratkaisut) ja Légifrance (lainsäädäntö) | Ranska on pois päältä. `list_jurisdictions` näyttää sen ei-aktiivisena. |
| `WLM_US_GOVINFO_KEY` | Yhdysvallat: govinfo-haku (liittovaltion tuomioistuinten ratkaisut, Statutes at Large, public laws) | Fontes käyttää jaettua `DEMO_KEY`-avainta: noin 10 hakua päivässä IP-osoitetta kohden. Tunnetun ratkaisun avaaminen ja US Code eivät tarvitse avainta. |
| `WLM_US_COURTLISTENER_KEY` | Yhdysvaltojen osavaltioiden tuomioistuimet (`us-states`): kaikkien 50 osavaltion ja DC:n ylimpien ja muutoksenhakutuomioistuinten ratkaisut, CourtListenerista | CourtListenerin ratkaisut ovat pois päältä (`list_jurisdictions` näyttää ne ei-aktiivisina). Illinoisin, South Dakotan, Washingtonin, West Virginian, Virginian, Montana, Maine, Iowa, New Mexico, Rhode Island, Columbian piiri, Colorado, Connecticut, Ohio, Wyoming ja Delaware tuomioistuimet sekä vanhemmat ratkaisut Lexifinan tietueesta vastaavat yhä. |
| `WLM_NZ_LEGISLATION_KEY` | Uusi-Seelanti: Parliamentary Counsel Officen lainsäädäntö (legislation.govt.nz), virallinen julkaisija | Uuteen-Seelantiin vastataan edelleen Lexifinan tietueesta kuten ennen (ei virallinen julkaisija, ja se voi jäädä jälkeen). |
| `WLM_NZ_OPENLAW_KEY` | Uuden-Seelannin oikeuspäätökset OpenLaw NZ:stä (ei virallinen; OpenLawn ehdot pätevät; ei-kaupallinen käyttö). Kopio päättyy tammikuussa 2024 (ACC-valitukset käräjäoikeudessa: elokuu 2019) | Uuden-Seelannin oikeuspäätökset ovat pois päältä. |
| `WLM_US_NY_KEY` | New Yorkin lainsäädäntö (NYS Laws) NY Senate Open Legislation -sivustolta, legislation.nysenate.gov | New Yorkin lait vastaavat edelleen Lexifinan tietueesta (se ei ole virallinen julkaisija, ja se voi olla jäljessä). |

Avaimet ovat valinnaisia. Voit lisätä ne myöhemmin.

## Avaimen lisääminen

**Asennusohjelmalla.** Kun Fontes on otettu käyttöön, asennusohjelma tarjoutuu lisäämään avaimet.
Macilla napsauta **Lisää avaimet** tai ohita napsauttamalla **Valmis**; Windowsissa vastaa
kysymykseen (ohita painamalla Enter). Lisää tai muuta avaimia myöhemmin ajamalla **Add or change
keys**:

- Mac: avaa Fontes Installer -sovellus uudelleen ja valitse **Lisää tai vaihda avaimia**.
- Windows: avaa Käynnistä-valikko ja valitse **Fontes** → **Lisää tai vaihda avaimia**.

Kirjoittamasi teksti on piilotettu. Kunkin avaimen kohdalla: liitä se, paina Enter säilyttääksesi nykyisen arvon tai kirjoita `-`
poistaaksesi sen. Avaimet lisätään jokaiseen sovellukseen, jossa Fontes jo on.

**Claude Desktop -laajennuksella (.mcpb).** Avaa Claude > Settings > Extensions > Fontes ja
täytä kentät. Ne ovat kaikki valinnaisia.

**Käsin.** Lisää muuttujat sovelluksesi MCP-asetusten `fontes`-merkinnän `env`-lohkoon:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Käynnistä sovellus uudelleen jokaisen muutoksen jälkeen.

## Ranska: PISTE (maksuton)

1. Luo tili osoitteessa [piste.gouv.fr](https://piste.gouv.fr). Tämä tarkoittaa PISTEn käyttöehtojen (CGU) hyväksymistä.
2. Siirry kohtaan API > **Consentement CGU API**. Hyväksy **JUDILIBREn** ja **Légifrancen** käyttöehdot (tuotanto).
3. Luo **tuotantosovellus** (production application). Sinulle luotu `APP_SANDBOX` ei pääse tuotantoympäristöön.
   Valitse kohdassa ”Modifier l'application” **JUDILIBRE (production)** ja **Légifrance (production)** ja tallenna.
4. Avaa sovelluksen **Authentification**-välilehti. Kopioi `client_id` ja `client_secret`.
5. Aja **Add or change keys** ja liitä ne.

Käyttöehdot lyhyesti:

- Aineisto: Licence Ouverte / Etalab 2.0. Uudelleenkäyttö, myös kaupallinen, on sallittu lähde mainiten.
- Älä julkaise tai jaa tunnuksiasi. Ilmoita PISTElle, jos ne vuotavat.
- Légifrancen API on beta-palvelu. Se voidaan keskeyttää, ja sillä on kiintiöt (sekunnissa, minuutissa ja päivässä).
- Légifrancen tekstit eivät ole todistusvoimainen versio. Vain allekirjoitettu Journal officiel -PDF on.
- Judilibre: älä käytä tuomareiden tai kirjaajien nimiä heidän työnsä arviointiin, vertailuun tai ennustamiseen
  (Code de l'organisation judiciaire art. L111-13; rikos).
- Judilibre: noudata GDPR:ää. Älä yritä tunnistaa asianosaisia uudelleen.

Kiintiösi näet PISTEssä kohdassa API Sélectionnées > Actions > Consulter les quotas.

## Yhdysvallat: api.data.gov (maksuton)

1. Siirry osoitteeseen [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (avain näytetään näytöllä)
   tai [api.data.gov/signup](https://api.data.gov/signup/) (avain lähetetään sinulle sähköpostitse).
2. Anna nimesi ja sähköpostiosoitteesi. Kenttä ”how will you use it” on valinnainen.
3. Kopioi 40-merkkinen avain.
4. Aja **Add or change keys** ja liitä se Yhdysvaltojen avaimeksi.

Käyttöehdot lyhyesti:

- Omalla avaimella govinfo sallii enintään 36 000 pyyntöä tunnissa.
- Emme löytäneet API:lle omia käyttöehtoja (api.data.gov/terms/ ei ole olemassa). Vahvistamaton.
  Katso [govinfon käytännöt](https://www.govinfo.gov/about/policies) ja
  [data.govin tietosuojakäytäntö](https://data.gov/privacy-policy/).
- Pidä avain omana tietonasi.

## Yhdysvaltojen osavaltioiden tuomioistuimet: CourtListener (ilmainen)

CourtListenerin ylläpitäjä on [Free Law Project](https://free.law), voittoa tavoittelematon organisaatio, joka on vuodesta 2010 kerännyt Yhdysvaltojen tuomioistuinten ratkaisuja ja tehnyt ne kaikille ilmaisiksi. Oman laskentansa mukaan se sisältää yli yhdeksän miljoonaa ratkaisua. Se ei ole virallinen lähde: tuomioistuimet julkaisevat ratkaisunsa itse, ja CourtListener kokoaa ne tuomioistuinten verkkosivuilta ja skannatuista oikeustapauskokoelmista. Jokainen Fontesin vastaus, joka tulee siitä, kertoo tämän. Fontes ei ole sidoksissa Free Law Projectiin.

1. Luo ilmainen tili osoitteessa [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Avaa profiilisi ja kopioi API-tunnuksesi (token).
3. Suorita **Add or change keys** ja liitä se CourtListenerin avaimeksi.

Ehdot lyhyesti ([täydet ehdot](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Tunnus on vain sinun: älä jaa sitä, älä yhdistä sitä muiden kanssa äläkä myy sitä edelleen, äläkä käytä useita tilejä.
- Vastaat siitä, mitä tekoälysovellus tekee tunnuksellasi.
- Älä esitä tekoälyn tekemää analyysiä heidän tiedoistaan Free Law Projectin tuottamana, hyväksymänä tai tarkistamana.
- Ilmainen tili sallii 5 pyyntöä minuutissa, 50 tunnissa ja 125 päivässä. Haku on yksi pyyntö; ratkaisun avaaminen on kaksi. Free Law Projectin jäsenyys nostaa rajoja.
- CourtListener ei takaa tarkkuutta. Tarkista ratkaisu tuomioistuimen kappaleesta, ennen kuin luotat siihen.

## Uusi-Seelanti: Parliamentary Counsel Office (maksuton)

Tällä avaimella Uuden-Seelannin lainsäädäntö (lait ja asetukset) luetaan virallisesta julkaisijasta, legislation.govt.nz:stä. Ilman sitä Uuteen-Seelantiin vastataan edelleen Lexifinan tietueesta.

1. Kirjoita osoitteeseen contact@pco.govt.nz, mainitse nimesi ja syy, miksi haluat avaimen (esimerkiksi «oikeudellinen tutkimus tekoälyavustajalla»).
2. Avain tulee sähköpostitse. Ylläpitäjän avain tuli kahdessa päivässä; se ei ole lupaus.
3. Käyttämällä sitä hyväksyt PCO:n [API:n käyttöehdot](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/).
4. Suorita **Add or change keys** ja liitä avain Uuden-Seelannin avaimeksi.

Ehdot lyhyesti:

- Avain on henkilökohtainen: älä koskaan jaa sitä äläkä liitä sitä ohjelmistoon, jonka jaat muille.
- Raja on 10 000 pyyntöä vuorokaudessa avainta kohden (nollautuu keskiyöllä Uuden-Seelannin aikaa) ja 2 000 pyyntöä IP-osoitetta kohden viidessä minuutissa.
- Viraston (ei PCO:n) julkaisema alemman asteen lainsäädäntö tulee pilottipalvelusta ja voi olla epätarkka tai puutteellinen (kohta 8). Fontes listaa tällaiset säädökset linkkeineen. Se lukee yhden vain, kun sen teksti on legislation.govt.nz:ssä, ja kertoo sen varoituksen kanssa; kun teksti on viraston omalla sivulla, se näyttää linkit eikä lue sitä.
- Avaimella Fontes lukee myös aiemmat versiot virallisesta sivustosta: anna `date` työkalulle `get_legislation_provision`, `get_legislation_text` tai `get_legislation_toc`. `get_law_on_date` ja `get_law_history` käyttävät edelleen Lexifinan tietuetta.
- Avain lähetetään vain osoitteisiin `api.legislation.govt.nz` ja `www.legislation.govt.nz`, otsakkeessa, https:n kautta. Sitä ei lähetetä mihinkään muuhun osoitteeseen, ei edes uudelleenohjauksen jälkeen.

## New York: Open Legislation (maksuton)

New York edellyttää omaa maksutonta avainta. Sen avulla New Yorkin lait (NYS Laws) luetaan NY Senate Open Legislation -sivustolta, legislation.nysenate.gov. Ilman sitä New Yorkiin vastataan edelleen Lexifinan tietueesta.

1. Hanki oma maksuton avaimesi NY Senate Open Legislation -sivustolta (legislation.nysenate.gov).
2. Suorita **Add or change keys** ja liitä se New Yorkin avaimeksi.

Hyvä tietää:

- Avain lähetetään verkko-osoitteessa (URL-kyselyssä) osoitteeseen legislation.nysenate.gov, joka on API:n ainoa dokumentoitu tapa. Sitä ei lähetetä mihinkään muuhun osoitteeseen, ei edes uudelleenohjauksen jälkeen.
- Fontesin ylläpitäjä luki New Yorkin käyttöehtosivun 2026-12-02 eikä löytänyt mitään, mikä rajoittaisi tätä käyttöä.

## Missä avaimet säilytetään

- **Asennusohjelma tai käsin:** pelkkänä tekstinä kunkin sovelluksen MCP-asetustiedostossa, `fontes`-merkinnän
  `env`-lohkossa. Kuka tahansa, joka voi lukea käyttäjätiedostojasi, voi lukea avaimet.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` tai `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Claude Desktop -laajennus (.mcpb):** Claude säilyttää nämä kentät asetuksissaan ja suojaa ne
  järjestelmäsi suojatulla tallennustilalla (Keychain Macissa, Credential Manager Windowsissa).

Ennen jokaista muutosta asennusohjelma tallentaa asetustiedostosta kopion sen viereen
(`<file>.fontes-backup-<time>`). Kopiot, jotka on tehty avainten lisäämisen jälkeen, sisältävät myös avaimet. Poista vanhat
kopiot, joita et tarvitse.

## Avaimen muuttaminen tai poistaminen

- Aja **Add or change keys**. Liitä uusi avain korvataksesi vanhan tai kirjoita `-` poistaaksesi sen.
- Tai muokkaa `env`-lohkoa käsin ja käynnistä sovellus uudelleen.
- Fontesin poistaminen poistaa sen koko merkinnän avaimineen. Varmuuskopioita se ei poista.
- Jos avain on vuotanut, vaihda se myös lähteessä: PISTEssä luo sovelluksellesi uudet tunnukset;
  api.data.govissa rekisteröidy uutta avainta varten.

## Ilmoitukset, joita saatat nähdä

| Ilmoitus | Merkitys |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Ranskan avainta ei ole. Lisää se. |
| `Inactive: needs a free PISTE account. ...` (`list_jurisdictions`-tuloksessa) | Sama. |
| `PISTE refused the client credentials ...` | Tunnus tai salaisuus on väärä tai ei enää voimassa. Kopioi molemmat uudelleen Authentification-välilehdeltä. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Sovelluksesi ei ole tilannut kyseistä API:a, tai et ole hyväksynyt sen käyttöehtoja. Katso vaiheet 2 ja 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | Yhdysvaltojen avainta ei ole. Haku toimii muutaman kutsun päivässä. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Demoavain on käytetty loppuun. Lisää oma avain. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Avain on väärä tai sitä ei ole vielä vahvistettu sähköpostista. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Avain puuttuu, on väärä tai se on peruutettu. Kopioi se uudelleen tai kirjoita osoitteeseen contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Avain sisältää välilyönnin tai muun merkin, jota avaimessa ei saa olla. Liitä se uudelleen ilman ylimääräistä tekstiä. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Sivusto hylkäsi pyynnön. Fontes ei kierrä sitä; avaa sivu selaimessa. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Odota keskiyöhön Uuden-Seelannin aikaa. |

Tyhjä arvo tarkoittaa, ettei avainta ole.

## Luvat (WLM_PERMITTED)

Tämä ei ole API-avain, eikä asennusohjelma aseta sitä. **Aseta se vain, jos sinulla itselläsi on
tämä lupa.**

Jotkin lähteet ovat oletuksena pois päältä, koska niiden kirjalliset käyttöehdot kieltävät automaattisen käytön ilman
lupaa. Jos sinulla on julkaisijan lupa, ota lähde käyttöön lisäämällä sen koodi
muuttujaan `WLM_PERMITTED` pilkuilla erotettuna `env`-lohkossa: `"WLM_PERMITTED": "in,de"`.

| Koodi | Lähde |
|---|---|
| `az` | Azerbaidžan: e-qanun.az (oikeusministeriö) |
| `bh` | Bahrain: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Kolumbia: Función Pública, Gestor Normativo (ajantasainen lainsäädäntö) |
| `de` | Saksa: NeuRIS (liittovaltion oikeudellisen tiedon portaali, kokeilupalvelu) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Kreikka: National Printing Office, Government Gazette -haku (search.et.gr) |
| `mu` | Mauritius: Supreme Court (supremecourt.govmu.org) |
| `sg` | Singapore: tuomioistuinten tuomiot (elitigation.sg) |

Ilman lupaa Fontes sanoo: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
