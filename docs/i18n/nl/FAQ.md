> Dit is een machinaal ondersteunde vertaling. De Engelse versie is leidend.

# Fontes: vragen en antwoorden

## Wat is Fontes?

Een gratis opensource-MCP-server (Apache 2.0). Hiermee kan elke app die het Model Context Protocol
spreekt (Claude, Codex, Cursor, VS Code, Gemini CLI en andere) rechterlijke uitspraken en
wetgeving live doorzoeken op websites van gerechten en overheden in 130 rechtsstelsels en bij
internationale gerechten (130 adapters), plus 86 meer landen via de verzameling van Lexifina (zie
hieronder). Elk resultaat noemt zijn bron en linkt naar het origineel.

## Zijn de teksten officieel?

Meestal, maar niet altijd.

- De meeste bronnen worden beheerd door een gerecht, een ministerie of een officieel publicatieblad.
- Sommige geconsolideerde teksten worden door een overheid gepubliceerd, maar zijn uitdrukkelijk
  niet-officieel: alleen het officiële publicatieblad is authentiek.
- Enkele bronnen zijn helemaal geen overheidswebsites (bijvoorbeeld LexiVox, LawPhil, Maqam,
  Wikisource).

Fontes voegt een melding "Niet-officiële bron" toe aan elk antwoord dat uit een van deze bronnen
komt. Controleer de officiële publicatie voordat u iets citeert. De dekkingstabel in de
[README](README.md#dekking) en `list_jurisdictions` noemen de bron voor elk rechtsstelsel.

## Welke rechtsstelsels bestrijkt het, en hoe goed?

130 adapters: 113 VN-lidstaten, Hongkong, Kosovo, Palestina, Taiwan, de DIFC Courts, de staatsgerechten van de VS en 11
internationale gerechten en organen (zoals het Europees Hof voor de Rechten van de Mens, de EU, het
ICJ en de WTO).

De dekking verschilt sterk. Volgens een strikte regel (de precedenten van het hoogste algemene
gerecht, of de grondwet en de primaire wetten, volledig bereikt) gelden 72 van de 130 als gedekt.
[COVERAGE.md](COVERAGE.md) vermeldt voor elk rechtsstelsel wat Fontes bereikt, wat niet, en waarom.

## Heb ik een API-sleutel nodig?

Voor bijna elk rechtsstelsel niet. Sommige bronnen hebben een gratis sleutel nodig: zie
[KEYS.md](KEYS.md).

- **Frankrijk:** ja. Frankrijk staat uit totdat u `WLM_FR_PISTE_CLIENT_ID` en
  `WLM_FR_PISTE_CLIENT_SECRET` instelt. Die krijgt u met een gratis PISTE-account (piste.gouv.fr)
  met een app die is geabonneerd op Judilibre en Légifrance.
- **Verenigde Staten:** optioneel. Zoeken in rechtspraak werkt zonder sleutel, maar de gedeelde
  demosleutel staat slechts ongeveer 10 zoekopdrachten per dag per IP-adres toe. Een gratis
  api.data.gov-sleutel in `WLM_US_GOVINFO_KEY` verhoogt dat.
- **Staatsgerechten in de VS:** gedeeltelijk. Uitspraken van de hoogste en hoven van beroep van de staten (`us-states`) komen van CourtListener zodra u `WLM_US_COURTLISTENER_KEY` instelt op uw eigen gratis API-token. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, District of Columbia, Colorado, Connecticut, Ohio, Wyoming en Delaware worden live van de sites van de rechtbanken gelezen, en oudere uitspraken komen uit de verzameling van Lexifina, zonder sleutel. CourtListener wordt beheerd door de non-profitorganisatie Free Law Project; het is geen officiële bron, en elk antwoord zegt dat.
- **Nieuw-Zeeland:** optioneel. Zonder sleutel antwoordt de wetgeving van Nieuw-Zeeland nog steeds op basis van de verzameling van Lexifina, zoals voorheen. Met `WLM_NZ_LEGISLATION_KEY` (uw eigen gratis sleutel van het Parliamentary Counsel Office, per e-mail aan contact@pco.govt.nz) leest Fontes de wetgeving van legislation.govt.nz. De sleutel is persoonlijk en wordt alleen naar die site en de API ervan gestuurd.
- **Uitspraken van Nieuw-Zeelandse rechters:** optioneel. Met `WLM_NZ_OPENLAW_KEY` (je eigen gratis sleutel van https://www.openlaw.nz/api-key) kan Fontes uitspraken van Nieuw-Zeelandse rechters zoeken en lezen bij OpenLaw NZ. De voorwaarden van OpenLaw gelden, het gebruik is niet-commercieel en de bron is niet officieel. De kopie eindigt in januari 2024 (ACC-beroepen bij de District Court: augustus 2019). De sleutel wordt alleen naar api.openlaw.nz gestuurd.
- **Wetgeving van New York:** optioneel. New York heeft je eigen gratis sleutel nodig van de site NY Senate Open Legislation (legislation.nysenate.gov). Stel die in als `WLM_US_NY_KEY` en Fontes leest de wetten van New York van die site; zonder de sleutel worden ze nog steeds beantwoord op basis van de verzameling van Lexifina. De sleutel wordt meegestuurd in het webadres naar legislation.nysenate.gov, de enige gedocumenteerde methode van de API, en nergens anders naartoe. De beheerder van Fontes heeft de voorwaardenpagina van New York op 2026-12-02 gelezen en niets gevonden dat dit gebruik beperkt.

Stel deze in als omgevingsvariabelen voor de Fontes-server in de MCP-instellingen van uw app. De installatieprogramma's vragen er na de installatie om, en met hun starter
**Add or change keys** wijzigt u ze later.

Daarnaast vermelden enkele bronnen in hun voorwaarden dat geautomatiseerde toegang toestemming van
de uitgever vereist. Die zijn gemarkeerd als UIT en blijven uit. Een sleutel verandert dat niet;
alleen de toestemming van de uitgever doet dat (stel dan `WLM_PERMITTED=<codes>` in).

## Waar komen de eerdere versies en de extra landen vandaan?

In 13 landen komen eerdere versies van de officiële uitgever: Australië, Oostenrijk, Spanje,
Japan, Frankrijk, Nederland, Slowakije, Brazilië, het Verenigd Koninkrijk, Nieuw-Zeeland, Costa
Rica, Albanië en Trinidad en Tobago. Geef `date` mee aan `get_legislation_provision`,
`get_legislation_text` of `get_legislation_toc`; het antwoord noemt de versie en de data waarop ze
van kracht was. Nieuw-Zeeland heeft uw eigen gratis sleutel nodig (zie KEYS.md). Albanië en Trinidad en Tobago bewaren momentopnamen, dus een latere wijziging kan
ontbreken. Overal elders komen eerdere versies van Lexifina.

Van [Lexifina](https://github.com/lexifina/global-law), dat de wetgeving van ongeveer 200 landen
bijhoudt als git-geschiedenis: elke wijziging is een commit met de datum waarop ze in werking trad.
Fontes leest die via de gratis gehoste server van Lexifina. Twee tools gebruiken die: `get_law_on_date`
(een bepaling zoals ze op een datum gold, ook in het verleden, met de wet die haar het laatst wijzigde)
en `get_law_history` (elke wet die een bepaling wijzigde, of de woord-voor-woord-wijziging tussen twee
datums). Fontes leest op die manier ook 86 meer landen en gebieden, alleen voor wetgeving (bijvoorbeeld
Ghana, Kenia, Sri Lanka, Kazachstan, Rusland, Zuid-Korea, België, Litouwen, Oekraïne, Maleisië,
Thailand en Saoedi-Arabië). Ze staan los van de 130 adapters met live officiële dekking, en de dekking
per land verschilt sterk (de nationale verzameling van Kenia bevat 9 wetten). De wetten van India komen
ook uit de verzameling van Lexifina, omdat de voorwaarden van India Code geautomatiseerde toegang
verbieden; de uitspraken van het Hooggerechtshof zijn live.

Lexifina is niet de officiële uitgever, en de verzameling is niet live: Lexifina controleert elk land
van tijd tot tijd opnieuw. Elk antwoord noemt Lexifina als
bron, linkt naar de pagina van de officiële uitgever en zegt hoe ver de verzameling reikt.

Lexifina vindt dat officiële wetteksten niet auteursrechtelijk beschermd zijn, en kopieert daarom in sommige landen sites waarvan de voorwaarden Fontes het gebruik verbieden. Fontes respecteert nog steeds de schriftelijke voorwaarden en rate limits van elke bron voor alles wat het zelf ophaalt; wat via Lexifina komt, volgt het eigen juridische oordeel van Lexifina, per land vastgelegd in zijn repositories. Enkele bronnen beperken het gebruik (de uitgever van Kenia: CC BY-NC). Uw zoektermen, citaten en data gaan voor deze landen en hulpmiddelen naar de server van Lexifina. Zet `WLM_LEXIFINA=0` om het uit te zetten. De gratis server staat 60 aanroepen per minuut en 10.000 per dag per internetadres toe; geen sleutel en geen account. Fontes is niet gelieerd aan Lexifina.

## Wat verlaat mijn computer?

Uw zoekopdrachten gaan alleen naar de bron die wordt doorzocht (voor de Lexifina-tools en -landen is
dat de server van Lexifina). Fontes houdt geen database bij en heeft geen account nodig.

Naast de bronnen vraagt Fontes eenmaal per dag aan PyPI of er een nieuwere versie is (uit te
zetten met `FONTES_NO_UPDATE_CHECK=1`). Gebruiksaantallen staan uit tenzij u ze aanzet, en een
foutrapport wordt pas verzonden nadat u het hebt gezien en bevestigd. Uw AI-app ziet uw gesprek
onder zijn eigen voorwaarden.

Alle details: [PRIVACY.md](PRIVACY.md).

## Is dit juridisch advies?

Nee. Fontes is een onderzoekstool. Het vindt teksten; het zegt u niet wat ze betekenen voor uw
zaak, en door het te gebruiken ontstaat met niemand een relatie tussen advocaat en cliënt. De
AI-app kan een tekst verkeerd lezen, dus lees de volledige uitspraak of bepaling voordat u erop
vertrouwt. Vraag voor advies een advocaat die bevoegd is waar uw vraag speelt.

## Wie onderhoudt het? Blijft het werken?

Eén persoon: Yüce Karapazar. Er staat geen bedrijf achter Fontes, er is geen supportcontract en
geen belofte over het serviceniveau. Er worden geen juridische diensten aangeboden.

De bronnen worden eenmaal per dag gecontroleerd en de resultaten worden gepubliceerd op de
[statuspagina](https://ykarapazar.github.io/fontes/status/?lang=nl). Websites van gerechten en
overheden veranderen zonder aankondiging, dus een bron kan op elk moment stukgaan. Er is geen
garantie dat een bron, of Fontes zelf, blijft werken. Fontes wordt geleverd "zoals het is", zonder
garantie (artikelen 7 en 8 van de [LICENSE](../../../LICENSE)).

## Een tekst is fout of verouderd, of een bron werkt niet. Hoe meld ik dat?

- Open een issue met het formulier "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Vermeld welk rechtsstelsel, wat u
  vroeg, wat u kreeg, en de officiële pagina die de juiste tekst toont.
- Of vraag uw AI-app om "een fout in Fontes te melden" (of voer `fontes report-bug` uit). U ziet het
  rapport voordat er iets wordt verzonden.
- Of mail naar fontesmcp@proton.me.

Zet geen cliëntgegevens of vertrouwelijke feiten in een melding.

**Als u een van de bronnen beheert** en er iets niet klopt (uw voorwaarden, uw robots.txt, uw
limieten voor het aantal verzoeken), mail dan naar fontesmcp@proton.me. De bron wordt gerepareerd
of uitgezet.

## Waarin verschilt Fontes van gehoste tools voor juridisch onderzoek?

- **Het draait op uw computer.** Er is geen Fontes-server en geen account. Dat betekent ook dat het
  alleen werkt in apps die een lokale MCP-server kunnen starten (Claude Desktop, ChatGPT-desktopapp, Codex, Cursor,
  VS Code en vergelijkbare), niet in apps die alleen op het web werken en alleen gehoste connectors
  accepteren.
- **Het heeft geen database.** Elke zoekopdracht gaat live naar de eigen website of API van de
  uitgever, dus de resultaten zijn even actueel als de bron, en de zoekkwaliteit is die van de bron
  zelf. Er is geen semantisch zoeken in een samengestelde index.
- **Het stelt geen gebruikslimiet.** Fontes heeft geen maandelijks maximum aan aanroepen. Het
  spreidt zijn verzoeken aan elke website, en sommige bronnen beperken hoe snel of hoe vaak ze
  kunnen worden bevraagd.
- **Het is opensource.** U kunt elke adapter lezen en precies zien waar elke tekst vandaan komt.
- **Er staat geen leverancier achter.** Geen contract, helpdesk of belofte over beschikbaarheid
  (zie "Wie onderhoudt het?").

## Met welke apps en systemen werkt het?

Elke MCP-app die een lokale (stdio-)server kan draaien, bijvoorbeeld Claude Desktop, Claude Code,
Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio en Cline. Fontes
draait op macOS, Windows en Linux, overal waar uv draait (Python 3.13+). Op een Mac of Windows-pc stelt een
installatieprogramma met één klik Claude Desktop, Codex (en de ChatGPT-desktopapp), Claude Code, Cursor, VS Code, Windsurf,
Gemini CLI, Zed, LM Studio en Cline in één keer in. Stappen voor elke app:
[INSTALL.md](INSTALL.md).

## Kan ik code bijdragen?

Op dit moment niet. Issues, meldingen over bronnen en verzoeken om rechtsstelsels zijn welkom. Zie
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
