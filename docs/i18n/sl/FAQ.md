> To je strojno podprt prevod. Merodajna je angleška različica.

# Fontes: vprašanja in odgovori

## Kaj je Fontes?

Brezplačen odprtokodni strežnik MCP (Apache 2.0). Vsaki aplikaciji, ki uporablja Model Context
Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI in druge), omogoča, da v živo išče sodne
odločbe in predpise na spletnih straneh sodišč in državnih organov v 130 jurisdikcijah in
mednarodnih sodiščih, poleg 86 dodatnih držav iz zapisa Lexifine (glejte spodaj). Vsak rezultat
navaja svoj vir in vsebuje povezavo do izvirnika.

## Ali so besedila uradna?

Večinoma, vendar ne vedno.

- Večino virov upravlja sodišče, ministrstvo ali uradni list.
- Nekatera prečiščena besedila objavlja država, vendar so izrecno neuradna: verodostojen je samo
  uradni list.
- Nekaj virov sploh ni spletnih strani državnih organov (na primer LexiVox, LawPhil, Maqam,
  Wikisource).

Fontes vsakemu odgovoru, ki izvira iz enega od teh virov, doda opombo »Unofficial source«.
Preden kar koli navajate, preverite uradno objavo. Tabela pokritosti v
[README](README.md#pokritost) in `list_jurisdictions` navajata vir za vsako jurisdikcijo.

## Katere jurisdikcije pokriva in kako dobro?

130 adapterjev: 113 držav članic OZN, Hongkong, Kosovo, Palestina, Tajvan, sodišča DIFC, sodišča zveznih držav ZDA in 11
mednarodnih sodišč in organov (na primer Evropsko sodišče za človekove pravice, EU, Meddržavno
sodišče in WTO).

Pokritost se zelo razlikuje. Po strogem pravilu (precedenčne odločbe najvišjega splošnega
sodišča ali ustava in temeljni zakoni, dosegljivi v celoti) se 72 od 130 šteje za pokrite.
[COVERAGE.md](COVERAGE.md) za vsako jurisdikcijo navaja, kaj Fontes doseže, česa ne in zakaj.

## Ali potrebujem ključ API?

Za skoraj vsako jurisdikcijo ne. Nekateri viri potrebujejo brezplačen ključ: glejte
[KEYS.md](KEYS.md).

- **Francija:** da. Francija je izklopljena, dokler ne nastavite `WLM_FR_PISTE_CLIENT_ID` in
  `WLM_FR_PISTE_CLIENT_SECRET`. Dobite ju z brezplačnim računom PISTE (piste.gouv.fr) z
  aplikacijo, naročeno na Judilibre in Légifrance.
- **Združene države Amerike:** neobvezno. Iskanje sodne prakse deluje brez ključa, vendar
  skupni demo ključ dovoli le približno 10 iskanj na dan na naslov IP. Brezplačen ključ
  api.data.gov v `WLM_US_GOVINFO_KEY` to omejitev zviša.
- **Sodišča zveznih držav ZDA:** delno. Mnenja vrhovnih in pritožbenih sodišč zveznih držav (`us-states`) so na voljo prek CourtListerja, ko v `WLM_US_COURTLISTENER_KEY` nastavite svoj brezplačni žeton API. Sodišča Illinois, Južne Dakote, Washington, West Virginia, Virginia, Montana, Maine, Iowa, Nova Mehika, Rhode Island, Distrikt Kolumbija, Kolorado, Connecticut, Ohio, Vajoming in Delaver se berejo neposredno z uradnih spletnih strani sodišč, starejše odločbe pa so iz zbirke Lexifina, brez ključa. CourtListener upravlja neprofitna organizacija Free Law Project; ni uradni vir, vsak odgovor pa to navede.
- **Nova Zelandija:** izbirno. Brez ključa zakonodaja Nove Zelandije še vedno odgovarja iz zapisa Lexifine, kot prej. Z `WLM_NZ_LEGISLATION_KEY` (vaš lasten brezplačen ključ Parliamentary Counsel Office, po e-pošti na contact@pco.govt.nz) jo Fontes bere z legislation.govt.nz. Ključ je osebni in se pošilja samo temu spletišču in njegovemu API-ju.
- **Nova Zelandija, sodne odločbe:** izbirno. Z `WLM_NZ_OPENLAW_KEY` (vaš lasten brezplačen ključ s https://www.openlaw.nz/api-key) lahko Fontes išče in bere sodne odločbe Nove Zelandije pri OpenLaw NZ. Veljajo pogoji OpenLaw, uporaba je nekomercialna, vir pa ni uraden. Kopija se konča januarja 2024 (pritožbe ACC na District Court: avgust 2019). Ključ se pošlje samo na api.openlaw.nz.
- **Zakonodaja države New York:** neobvezno. New York potrebuje lasten brezplačen ključ s spletnega mesta NY Senate Open Legislation (legislation.nysenate.gov). Nastavite ga kot `WLM_US_NY_KEY`, Fontes pa bere zakone države New York s tega mesta; brez njega še vedno odgovarjajo iz zbirke Lexifina. Ključ se v spletnem naslovu pošlje na legislation.nysenate.gov, edini dokumentirani način API-ja, in nikamor drugam. Vzdrževalec Fontes je 2026-12-02 prebral strani s pogoji za New York in ni našel ničesar, kar bi to uporabo omejevalo.

Nastavite jih kot spremenljivke okolja za strežnik Fontes v nastavitvah MCP svoje aplikacije.
Namestitveni programi jih zahtevajo po namestitvi, njihov zaganjalnik
**Add or change keys** pa jih pozneje spremeni.

Ločeno od tega nekaj virov v svojih pogojih navaja, da avtomatiziran dostop zahteva dovoljenje
izdajatelja. Označeni so z OFF in ostanejo izklopljeni. Ključ tega ne spremeni; to spremeni le
dovoljenje izdajatelja (takrat nastavite `WLM_PERMITTED=<codes>`).

## Od kod prihajajo pretekle različice in dodatne države?

V 13 državah pretekle različice prihajajo od uradnega izdajatelja: Avstralija, Avstrija, Španija,
Japonska, Francija, Nizozemska, Slovaška, Brazilija, Združeno kraljestvo, Nova Zelandija, Kostarika,
Albanija ter Trinidad in Tobago. Podajte `date` orodjem `get_legislation_provision`,
`get_legislation_text` ali `get_legislation_toc`; odgovor navede različico in datume, ko je veljala. Nova Zelandija potrebuje vaš lasten brezplačen ključ (glejte KEYS.md).
Albanija ter Trinidad in Tobago hranita posnetke stanja, zato lahko poznejša sprememba manjka.
Povsod drugje pretekle različice prihajajo od Lexifine.

Od [Lexifine](https://github.com/lexifina/global-law), ki zakone približno 200 držav hrani kot
zgodovino git: vsaka sprememba je potrditev, datirana z dnem, ko je začela veljati. Fontes jo bere
prek brezplačnega gostovanega strežnika Lexifine. Dve orodji ju uporabljata: `get_law_on_date`
(določba, kakor je veljala na datum, tudi v preteklosti, s predpisom, ki jo je nazadnje spremenil)
in `get_law_history` (vsak predpis, ki je spremenil določbo, ali besedna sprememba med dvema
datumoma). Fontes na ta način bere tudi 86 dodatnih držav in ozemelj, samo za zakonodajo (na primer
Gano, Kenijo, Šrilanko, Kazahstan, Rusijo, Južno Korejo, Belgijo, Litvo, Ukrajino,
Malezijo, Tajsko in Savdsko Arabijo). Te so ločene od 130 adapterjev z živo uradno pokritostjo,
pokritost po državah pa se zelo razlikuje (nacionalni zapis Kenije vsebuje 9 zakonov). Zakoni Indije
prav tako prihajajo iz zapisa Lexifine, ker pogoji portala India Code prepovedujejo avtomatiziran
dostop; njene sodbe vrhovnega sodišča so žive.

Lexifina ni uradni izdajatelj, njen zapis pa ni živ: Lexifina občasno preveri vsako državo. Vsak odgovor navaja Lexifino kot vir, povezuje stran uradnega izdajatelja in pove,
kako daleč zapis sega.

Lexifina meni, da uradna pravna besedila niso zaščitena z avtorskimi pravicami, zato v nekaterih državah kopira spletna mesta, katerih pisni pogoji Fontesu prepovedujejo uporabo. Fontes spoštuje pisne pogoje in omejitve zahtevkov posameznega vira za vse, kar sam pridobi; kar pride prek Lexifine, sledi Lexifinovi lastni presoji, zabeleženi za vsako državo v njenih repozitorijih. Nekateri viri omejujejo uporabo (izdajatelj za Kenijo: CC BY-NC). Vaši iskalni izrazi, citati in datumi gredo za ta orodja in države na strežnik Lexifine. Za izklop nastavite `WLM_LEXIFINA=0`. Brezplačen strežnik dovoli 60 klicev na minuto in 10.000 na dan na internetni naslov; ključ ali račun nista potrebna. Fontes ni povezan z Lexifino.

## Kaj zapusti moj računalnik?

Vaša iskanja gredo samo viru, ki ga preiskujete (za orodja in države Lexifine je to strežnik
Lexifine). Fontes ne vodi zbirke podatkov in ne potrebuje
uporabniškega računa.

Poleg virov Fontes enkrat na dan vpraša PyPI, ali obstaja novejša različica (izklopite z
`FONTES_NO_UPDATE_CHECK=1`). Števci uporabe so izklopljeni, razen če jih vklopite, prijava
napake pa se pošlje šele, ko jo vidite in potrdite. Vaša aplikacija AI vidi vaš pogovor po
lastnih pogojih.

Vse podrobnosti: [PRIVACY.md](PRIVACY.md).

## Ali je to pravni nasvet?

Ne. Fontes je raziskovalno orodje. Najde besedila; ne pove vam, kaj pomenijo za vašo zadevo,
njegova uporaba pa z nikomer ne vzpostavi razmerja med odvetnikom in stranko. Aplikacija AI
lahko besedilo napačno prebere, zato preberite celotno odločbo ali določbo, preden se nanjo
zanesete. Za nasvet se obrnite na odvetnika, ki je usposobljen tam, kjer se vaše vprašanje
postavlja.

## Kdo ga vzdržuje? Bo še naprej deloval?

Ena oseba: Yüce Karapazar. Za orodjem Fontes ne stoji podjetje, ni pogodbe o podpori in ni
zaveze glede ravni storitev. Pravne storitve se ne zagotavljajo.

Viri se preverijo enkrat na dan, rezultati pa so objavljeni na
[strani stanja](https://ykarapazar.github.io/fontes/status/?lang=sl). Spletne strani sodišč in
državnih organov se spreminjajo brez obvestila, zato lahko vir kadar koli preneha delovati. Ni
zagotovila, da bo kateri koli vir ali sam Fontes še naprej deloval. Fontes se zagotavlja »tak,
kot je«, brez jamstva (razdelka 7 in 8 [LICENSE](../../../LICENSE)).

## Besedilo je napačno ali zastarelo ali pa vir ne deluje. Kako to prijavim?

- Odprite prijavo težave (issue) z obrazcem "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Navedite jurisdikcijo, kaj ste
  vprašali, kaj ste dobili in uradno stran, ki prikazuje pravilno besedilo.
- Ali pa svojo aplikacijo AI prosite, naj »prijavi napako v orodju Fontes« (ali zaženite
  `fontes report-bug`). Prijavo vidite, preden se kar koli pošlje.
- Ali pa pišite na fontesmcp@proton.me.

V prijavo ne vpisujte podatkov o strankah ali zaupnih dejstev.

**Če upravljate enega od virov** in je kaj narobe (vaši pogoji, vaš robots.txt, vaše omejitve
števila zahtev), pišite na fontesmcp@proton.me. Vir bo popravljen ali izklopljen.

## V čem se Fontes razlikuje od gostovanih orodij za pravno raziskovanje?

- **Deluje v vašem računalniku.** Ni strežnika Fontes in ni uporabniškega računa. To pomeni
  tudi, da deluje le v aplikacijah, ki lahko zaženejo lokalni strežnik MCP (Claude Desktop,
  namizna aplikacija ChatGPT, Codex, Cursor, VS Code in podobne), ne pa v izključno spletnih aplikacijah, ki sprejemajo le
  gostovane povezovalnike.
- **Nima zbirke podatkov.** Vsako iskanje gre v živo na spletno stran ali API izdajatelja, zato
  so rezultati tako ažurni kot vir, kakovost iskanja pa je kakovost samega vira. Ni semantičnega
  iskanja po urejenem indeksu.
- **Ne določa omejitve uporabe.** Fontes nima mesečne omejitve klicev. Svoje zahteve do vsake
  spletne strani razporeja, nekateri viri pa omejujejo, kako hitro ali kako pogosto jih je
  mogoče poizvedovati.
- **Je odprtokoden.** Preberete lahko vsak adapter in natančno vidite, od kod izvira vsako
  besedilo.
- **Za njim ne stoji ponudnik.** Ni pogodbe, službe za podporo ali zaveze glede razpoložljivosti
  (glejte »Kdo ga vzdržuje?«).

## S katerimi aplikacijami in sistemi deluje?

Z vsako aplikacijo MCP, ki lahko zažene lokalni (stdio) strežnik, na primer Claude Desktop,
Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio in
Cline. Fontes deluje v sistemih macOS, Windows in Linux, povsod, kjer deluje uv (Python 3.13+).
Na Macu ali Windows PC-ju namestitveni program z enim klikom naenkrat nastavi Claude Desktop, Codex (in namizna aplikacija ChatGPT), Claude Code,
Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio in Cline. Koraki za vsako aplikacijo: [INSTALL.md](INSTALL.md).

## Ali lahko prispevam kodo?

Trenutno ne. Prijave težav, prijave virov in zahteve za jurisdikcije so dobrodošle. Glejte
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
