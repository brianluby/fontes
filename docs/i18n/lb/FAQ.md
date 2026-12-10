> Dëst ass eng maschinnegestëtzt Iwwersetzung. Déi englesch Versioun ass moossgeblech.

# Fontes: Froen an Äntwerten

## Wat ass Fontes?

E gratis Open-Source-MCP-Server (Apache 2.0). Mat him kann all App, déi d'Model Context Protocol
schwätzt (Claude, Codex, Cursor, VS Code, Gemini CLI an anerer), Geriichtsentscheedungen a
Gesetzgebung live op de Websäite vu Geriichter a Regierungen duerchsichen, an 130 Rechtsuerdnungen
an internationale Geriichter, plus 86 aner Länner aus dem Record vu Lexifina (kuckt ënnen). All
Resultat nennt seng Quell a verlinkt op d'Original.

## Sinn d'Texter offiziell?

Meeschtens, mä net ëmmer.

- Déi meescht Quelle ginn vun engem Geriicht, engem Ministère oder engem offiziellen Amtsblat
  bedriwwen.
- E puer konsolidéiert Texter ginn vun enger Regierung publizéiert, sinn awer ausdrécklech
  inoffiziell: just den offiziellen Amtsblat ass authentesch.
- E puer Quelle sinn guer keng Websäite vun enger Regierung (zum Beispill LexiVox, LawPhil, Maqam,
  Wikisource).

Fontes setzt bei all Äntwert, déi aus enger vun dëse Quelle kënnt, en Hiwäis „Inoffiziell Quell“
derbäi. Ier Dir eppes zitéiert, kontrolléiert déi offiziell Publikatioun. D'Ofdeckungstabell an der
[README](README.md#ofdeckung) an `list_jurisdictions` nennen d'Quell fir all Rechtsuerdnung.

## Wéi eng Rechtsuerdnungen deckt et of, a wéi gutt?

130 Adapteren: 113 UNO-Memberstaaten, Hong Kong, de Kosovo, Palestina, Taiwan, d'DIFC Courts, d'US-Staatsgeriichter an 11
international Geriichter an Organer (wéi den Europäesche Geriichtshaff fir Mënscherechter, d'EU,
den ICJ an d'WTO).

D'Ofdeckung ass ganz ënnerschiddlech. No enger strenger Reegel (d'Präjudizer vum iewechsten
allgemenge Geriicht, oder d'Verfassung an d'Haaptgesetzer, komplett erreecht) gëllen 72 vun de 130
als ofgedeckt. [COVERAGE.md](COVERAGE.md) gëtt fir all Rechtsuerdnung un, wat Fontes erreecht, wat
net, a firwat.

## Brauch ech en API-Schlëssel?

Fir bal all Rechtsuerdnung net. E puer Quelle brauchen e gratis Schlëssel: kuckt
[KEYS.md](KEYS.md).

- **Frankräich:** jo. Frankräich ass aus, bis Dir `WLM_FR_PISTE_CLIENT_ID` an
  `WLM_FR_PISTE_CLIENT_SECRET` setzt. Dës kritt Dir mat engem gratis PISTE-Kont (piste.gouv.fr) mat
  enger App, déi op Judilibre a Légifrance abonnéiert ass.
- **Vereenegt Staaten:** fakultativ. D'Sich an der Rechtsprechung funktionéiert ouni Schlëssel, mä
  de gedeelten Demo-Schlëssel erlaabt just ongeféier 10 Sichen den Dag pro IP-Adress. E gratis
  api.data.gov-Schlëssel an `WLM_US_GOVINFO_KEY` hieft dat un.
- **US-Staatsgeriichter:** deelweis. Uerteeler vun den ieweschte an Appellgeriichter vun de Staaten (`us-states`) kommen vun CourtListener, wann Dir `WLM_US_COURTLISTENER_KEY` op Ären eegene gratis API-Token setzt. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, District of Columbia, Colorado, Connecticut, Ohio, Wyoming a Delaware ginn direkt vun de Geriichtssäiten gelies, an eeler Entscheedungen kommen ouni Schlëssel aus dem Lexifina-Rekord. CourtListener gëtt vun der Organisatioun ouni Gewënnzil Free Law Project bedriwwen; et ass keng offiziell Quell, an all Äntwert seet dat.
- **Neiseeland:** fakultativ. Ouni Schlëssel äntwert d'Gesetzgebung vun Neiseeland wéi virdrun aus dem Lexifina-Rekord. Mat `WLM_NZ_LEGISLATION_KEY` (Ären eegenen, gratis Schlëssel vum Parliamentary Counsel Office, per E-Mail un contact@pco.govt.nz) liest Fontes et vu legislation.govt.nz. De Schlëssel ass perséinlech an gëtt nëmmen un dës Säit an hir API geschéckt.
- **Neiseeland-Geriichtsentscheedungen:** fakultativ. Mat `WLM_NZ_OPENLAW_KEY` (Äre perséinleche gratis Schlëssel vun https://www.openlaw.nz/api-key) kann Fontes Geriichtsentscheedungen aus Neiseeland bei OpenLaw NZ sichen a liesen. D'Konditioune vun OpenLaw gëllen, d'Notzung ass net kommerziell, an d'Quell ass net offiziell. D'Kopie endt am Januar 2024 (ACC-Rekursen beim District Court: August 2019). De Schlëssel gëtt nëmmen un api.openlaw.nz geschéckt.
- **New-York-Gesetzgebung:** fakultativ. New York brauch Ären eegenen gratis Schlëssel vun der NY Senate Open Legislation-Säit (legislation.nysenate.gov). Setzt en als `WLM_US_NY_KEY` a Fontes liest d'Gesetzer vun New York vun där Säit; ouni en äntwere si weider aus dem Lexifina-Rekord. De Schlëssel gëtt an der Webadress un legislation.nysenate.gov geschéckt (déi eenzeg dokumentéiert Method vun der API) a soss néierens hin. De Fontes-Ënnerhalter huet d'Konditiounssäit vun New York den 2026-12-02 gelies a keng Saach fonnt, déi dës Benotzung aschränkt.

Setzt dës als Ëmfeldvariabele fir de Fontes-Server an den MCP-Astellunge vun Ärer App. D'Installatiounsprogrammer froen no der Installatioun dono, a mat hirem Starter
**Add or change keys** ännert Dir se méi spéit.

Doriwwer eraus soen e puer Quellen an hire Konditiounen, datt den automatiséierten Zougang
d'Erlaabnes vum Editeur brauch. Si sinn als OFF markéiert a bleiwen aus. E Schlëssel ännert dorun
näischt; just d'Erlaabnes vum Editeur mécht dat (setzt dann `WLM_PERMITTED=<codes>`).

## Vu wou kommen déi vergaangen Versiounen an déi extra Länner?

A 13 Länner kommen déi vergaangen Versiounen vum offiziellen Editeur: Australien, Éisträich, Spuenien, Japan, Frankräich, Nidderlanden, Slowakei, Brasilien, Vereenegt Kinnekräich, Neiseeland, Costa Rica, Albanien an Trinidad an Tobago. Gitt `date` un `get_legislation_provision`, `get_legislation_text` oder `get_legislation_toc`; d'Äntwert nennt d'Versioun an d'Datumer, un deenen se a Kraaft war. Neiseeland brauch Äre eegene gratis Schlëssel (kuckt KEYS.md). Albanien an Trinidad an Tobago halen Schnappschëss, dofir kann eng méi spéit Ännerung feelen. Anzwousch anescht kommen déi vergaangen Versiounen vu Lexifina.

Vun [Lexifina](https://github.com/lexifina/global-law), deen d'Gesetzgebung vu ronn 200 Länner als
Git-Versiounsgeschicht hält: all Ännerung ass en Commit, datéiert op de Dag, un deem se a Kraaft
getrueden ass. Fontes liest se iwwer de gratis gehuustene Server vu Lexifina. Zwee Tools benotzen
dat: `get_law_on_date` (eng Bestëmmung, wéi se op engem Datum a Kraaft war, och a vergaangenen
Zäiten, mat dem Gesetz, dat hir zuletzt geännert huet) an `get_law_history` (all Gesetz, dat eng
Bestëmmung geännert huet, oder d'Wuert-fir-Wuert-Ännerung tëscht zwee Datumer). Fontes liest och 86
aner Länner a Territoiren op dës Aart, nëmmen fir Gesetzgebung (zum Beispill Ghana, Kenia,
Sri Lanka, Kasachstan, Russland, Südkorea, Belsch, Litauen, Ukrainn, Malaysia, Thailand an
Saudi-Arabien). Si sinn getrennt vun de 130 Rechtsuerdnungen mat offizieller Live-Ofdeckung, an
d'Ofdeckung pro Land ass ganz ënnerschiddlech (Kenias nationale Record hält 9 Akten). Indien seng
Akten kommen och aus dem Record vu Lexifina, well d'Konditioune vum India Code automatiséierten
Zougang verbidden; hir Entscheedunge vum Oberste Geriicht sinn live.

Lexifina ass net de offiziellen Editeur, an de Record ass net live: Lexifina iwwerpréift all Land
vun Zäit zu Zäit. All Äntwert nennt Lexifina als
Quell, verlinkt d'Säit vum offizielle Editeur a seet, wéi wäit de Record geet.

Lexifina ass der Meenung, datt offiziell Gesetzestexter net vum Copyright geschützt sinn, dofir kopéiert se a verschiddene Länner Websäiten, deenen hir Konditiounen Fontes d'Notzung verbidden. Fontes respektéiert fir alles, wat et selwer hëlt, weiderhin déi schrëftlech Konditiounen an d'Rate-Limiten vun all Quell; wat iwwer Lexifina kënnt, follegt dem eegenen Urteel vu Lexifina, dat fir all Land a sengen Repositories festgehalen ass. E puer schränken d'Notzung an (de Editeur vu Kenia: CC BY-NC). Är Sichbegrëffer, Zitater a Datume ginn fir dës Fäll op de Lexifina-Server geschéckt. Setzt `WLM_LEXIFINA=0` fir et auszeschalten. Kee Schlëssel a kee Kont néideg; den gratis Server erlaabt 60 Opruffe pro Minutt an 10.000 de Dag pro Internetadress. Fontes ass net mat Lexifina verbonnen.

## Wat verléisst mäi Computer?

Är Sichen ginn just un d'Quell, an där gesicht gëtt (bei den Tools an Länner vu Lexifina ass dat de Server vu Lexifina). Fontes féiert keng Datebank a brauch kee Kont.

Nieft de Quelle freet Fontes eemol am Dag bei PyPI, ob et eng méi nei Versioun gëtt (auszeschalte
mat `FONTES_NO_UPDATE_CHECK=1`). Notzungszuele sinn aus, ausser Dir schalt se an, an e
Feelerbericht gëtt just geschéckt, nodeems Dir en gesinn a bestätegt hutt. Är KI-App gesäit Äre
Gespréich ënnert hiren eegene Konditiounen.

All Detailer: [PRIVACY.md](PRIVACY.md).

## Ass dat Rechtsberodung?

Nee. Fontes ass e Recherche-Tool. Et fënnt Texter; et seet Iech net, wat se fir Äre Fall bedeiten,
a seng Notzung schaaft mat kengem eng Bezéiung tëscht Affekot a Client. D'KI-App kann en Text
falsch liesen, also liest déi ganz Entscheedung oder Bestëmmung, ier Dir Iech drop verloosst. Fir
eng Berodung frot en Affekot, deen do zougelooss ass, wou Är Fro sech stellt.

## Wien entwéckelt et weider? Funktionéiert et och weiderhin?

Eng Persoun: Yüce Karapazar. Hannert Fontes steet keng Firma, et gëtt kee Support-Kontrakt a kee
Verspriechen iwwer de Serviceniveau. Et ginn keng juristesch Déngschtleeschtungen ugebueden.

D'Quelle ginn eemol am Dag kontrolléiert, an d'Resultater ginn op der
[Statussäit](https://ykarapazar.github.io/fontes/status/?lang=lb) publizéiert. Websäite vu
Geriichter a Regierungen änneren sech ouni Ukënnegung, also kann eng Quell zu all Moment
ausfalen. Et gëtt keng Garantie, datt eng Quell, oder Fontes selwer, weider funktionéiert. Fontes
gëtt „sou wéi et ass“ zur Verfügung gestallt, ouni Garantie (Sektiounen 7 an 8 vun der
[LICENSE](../../../LICENSE)).

## En Text ass falsch oder veralt, oder eng Quell funktionéiert net. Wéi mellen ech dat?

- Maacht en Issue mam Formulaire "Broken or wrong source" op:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Sot, wéi eng Rechtsuerdnung, wat Dir
  gefrot hutt, wat Dir kritt hutt, an déi offiziell Säit, op där de richtegen Text steet.
- Oder frot Är KI-App, „e Feeler vu Fontes ze mellen“ (oder lafe loosst `fontes report-bug`). Dir
  gesitt de Bericht, ier eppes geschéckt gëtt.
- Oder schreift un fontesmcp@proton.me.

Schreift keng Donnéeë vu Clienten a keng vertraulech Fakten an e Bericht.

**Wann Dir eng vun de Quelle bedreift** an eppes ass net richteg (Är Konditiounen, Är robots.txt,
Är Rate-Limiten), schreift un fontesmcp@proton.me. D'Quell gëtt verbessert oder ausgeschalt.

## Wat ënnerscheet Fontes vu gehoste Tools fir juristesch Recherche?

- **Et leeft op Ärem Computer.** Et gëtt kee Fontes-Server a kee Kont. Dat heescht och, datt et
  just an Apps funktionéiert, déi e lokale MCP-Server starte kënnen (Claude Desktop, d'ChatGPT-Desktop-App, Codex, Cursor,
  VS Code an ähnlech), net an Apps, déi just am Web lafen an just gehost Connectoren akzeptéieren.
- **Et huet keng Datebank.** All Sich geet live op déi eege Websäit oder API vum Editeur, also sinn
  d'Resultater esou aktuell wéi d'Quell, an d'Qualitéit vun der Sich ass déi vun der Quell selwer.
  Et gëtt keng semantesch Sich an engem kuratéierten Index.
- **Et setzt keng Notzungslimitt.** Fontes huet keng monatlech Maximalzuel vun Opriff. Et verdeelt
  seng Ufroen un all Websäit, an e puer Quelle limitéieren, wéi séier oder wéi dacks se ofgefrot
  kënne ginn.
- **Et ass Open Source.** Dir kënnt all Adapter liesen a genee gesinn, wouhier all Text kënnt.
- **Et steet kee Fournisseur dohannert.** Kee Kontrakt, kee Support-Desk a kee Verspriechen iwwer
  d'Disponibilitéit (kuckt „Wien entwéckelt et weider?“).

## Mat wéi engen Apps a Systemer funktionéiert et?

Mat all MCP-App, déi e lokale (stdio-)Server lafe loosse kann, zum Beispill Claude Desktop, Claude
Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio a Cline. Fontes
leeft op macOS, Windows a Linux, iwwerall do, wou uv leeft (Python 3.13+). Op engem Mac oder PC mat Windows riicht en
Installatiounsprogramm mat engem Klick Claude Desktop, Codex (an d'ChatGPT-Desktop-App), Claude Code, Cursor, VS Code, Windsurf,
Gemini CLI, Zed, LM Studio a Cline an engem Gang an. Schrëtt fir all App: [INSTALL.md](INSTALL.md).

## Kann ech Code bäidroen?

Am Moment net. Issues, Mellungen iwwer Quellen an Ufroe fir Rechtsuerdnunge sinn wëllkomm. Kuckt
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
