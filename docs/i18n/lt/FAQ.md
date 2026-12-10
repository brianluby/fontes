> Tai vertimas, parengtas padedant mašininiam vertimui. Autentiška yra versija anglų kalba.

# Fontes: klausimai ir atsakymai

## Kas yra Fontes?

Nemokamas atvirojo kodo MCP serveris (Apache 2.0). Jis leidžia bet kuriai programai, palaikančiai
Model Context Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI ir kitoms), tiesiogiai ieškoti
teismų sprendimų ir teisės aktų teismų ir valstybės institucijų svetainėse 130 jurisdikcijų ir
tarptautinių teismų, o dar 86 šalies teisės aktus – per Lexifina duomenų rinkinį (žr. toliau).
Kiekvienas rezultatas nurodo savo šaltinį ir pateikia nuorodą į originalą.

## Ar tekstai oficialūs?

Dažniausiai taip, bet ne visada.

- Daugumą šaltinių administruoja teismas, ministerija arba oficialusis leidinys.
- Kai kuriuos suvestinės redakcijos tekstus skelbia vyriausybė, tačiau jie yra aiškiai
  neoficialūs: autentiškas tik oficialusis leidinys.
- Keli šaltiniai apskritai nėra valstybinės svetainės (pavyzdžiui, LexiVox, LawPhil, Maqam,
  Wikisource).

Fontes prie kiekvieno atsakymo, gauto iš vieno iš šių šaltinių, prideda pastabą „Unofficial
source“. Prieš ką nors cituodami, patikrinkite oficialųjį leidinį. Aprėpties lentelė
[README](README.md#aprėptis) ir `list_jurisdictions` nurodo kiekvienos jurisdikcijos šaltinį.

## Kurias jurisdikcijas aprėpia ir kaip gerai?

130 adapteriai: 113 JT valstybės narės, Honkongas, Kosovas, Palestina, Taivanas, DIFC Courts, JAV valstijų teismai ir 11 tarptautinių teismų ir institucijų (pavyzdžiui, Europos Žmogaus Teisių Teismas, ES,
Tarptautinis Teisingumo Teismas ir PPO).

Aprėptis labai skiriasi. Pagal griežtą taisyklę (aukščiausiojo bendrosios kompetencijos teismo
precedentai arba konstitucija ir pagrindiniai įstatymai, pasiekti visa apimtimi) aprėptomis
laikomos 72 iš 130. [COVERAGE.md](../../COVERAGE.md) kiekvienai jurisdikcijai nurodo, ką Fontes
pasiekia, ko nepasiekia ir kodėl.

## Ar man reikia API rakto?

Beveik visoms jurisdikcijoms – ne. Kai kuriems šaltiniams reikia nemokamo rakto: žr.
[KEYS.md](KEYS.md).

- **Prancūzija:** taip. Prancūzija išjungta, kol nenustatote `WLM_FR_PISTE_CLIENT_ID` ir
  `WLM_FR_PISTE_CLIENT_SECRET`. Juos gausite iš nemokamos PISTE paskyros (piste.gouv.fr) su
  programa, užsiprenumeravusia Judilibre ir Légifrance.
- **Jungtinės Valstijos:** neprivaloma. Teismų praktikos paieška veikia be rakto, tačiau bendras
  demonstracinis raktas leidžia tik apie 10 paieškų per dieną vienam IP adresui. Nemokamas
  api.data.gov raktas kintamajame `WLM_US_GOVINFO_KEY` šią ribą padidina.
- **JAV valstijų teismai:** iš dalies. Valstijų aukščiausiųjų ir apeliacinių teismų nutarimai (`us-states`) ateina iš CourtListener, kai nustatote `WLM_US_COURTLISTENER_KEY` su savo nemokamu API žetonu. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Ajova, Naujoji Meksika, Rodo Ailendas, Kolumbijos apygarda, Kolorado, Konektikutas, Ohajas, Vajomingas ir Delaveras skaitomi tiesiai iš teismų svetainių, o senesni sprendimai ateina iš Lexifina įrašo, be rakto. CourtListener valdo ne pelno siekianti organizacija Free Law Project; tai nėra oficialus šaltinis, ir kiekvienas atsakymas tai nurodo.
- **Naujoji Zelandija:** neprivaloma. Be rakto Naujosios Zelandijos teisės aktai ir toliau atsakomi pagal Lexifina duomenų rinkinį, kaip anksčiau. Su `WLM_NZ_LEGISLATION_KEY` (jūsų pačių nemokamas raktas iš Parliamentary Counsel Office, el. paštu contact@pco.govt.nz) Fontes skaito juos iš legislation.govt.nz. Raktas asmeninis ir siunčiamas tik tai svetainei ir jos API.
- **Naujosios Zelandijos teismų sprendimai:** neprivaloma. Su `WLM_NZ_OPENLAW_KEY` (jūsų asmeninis nemokamas raktas iš https://www.openlaw.nz/api-key) Fontes gali ieškoti ir skaityti Naujosios Zelandijos teismų sprendimus iš OpenLaw NZ. Taikomos OpenLaw sąlygos, naudojimas nekomercinis, o šaltinis nėra oficialus. Kopija baigiasi 2024 m. sausio mėn. (ACC apeliacijos apygardos teisme: 2019 m. rugpjūtis). Raktas siunčiamas tik į api.openlaw.nz.
- **Niujorko teisės aktai:** neprivaloma. Niujorkui reikia jūsų pačių nemokamo rakto iš NY Senate Open Legislation svetainės (legislation.nysenate.gov). Nustatykite jį kaip `WLM_US_NY_KEY`, ir Fontes skaitys Niujorko įstatymus iš tos svetainės; be jo jie ir toliau atsakomi pagal Lexifina duomenų rinkinį. Raktas siunčiamas žiniatinklio adrese į legislation.nysenate.gov (vienintelis API dokumentuotas būdas) ir niekur kitur. Fontes palaikytojas 2026-12-02 perskaitė Niujorko sąlygų puslapį ir nerado nieko, kas ribotų šį naudojimą.

Nustatykite juos kaip Fontes serverio aplinkos kintamuosius savo programos MCP nustatymuose. Diegimo programos jų paklausia po diegimo, o jų paleidiklis **Add or change keys**
leis juos pakeisti vėliau.

Atskirai: kelių šaltinių sąlygose nurodyta, kad automatizuotai prieigai reikia leidėjo leidimo.
Jie pažymėti OFF ir lieka išjungti. Raktas to nepakeičia; tai pakeičia tik leidėjo leidimas
(tada nustatykite `WLM_PERMITTED=<codes>`).

## Iš kur ankstesnės redakcijos ir papildomos šalys?

13 šalių ankstesnės redakcijos gaunamos iš oficialaus leidėjo: Australijos, Austrijos, Ispanijos,
Japonijos, Prancūzijos, Nyderlandų, Slovakijos, Brazilijos, Jungtinės Karalystės, Naujosios
Zelandijos, Kosta Rikos, Albanijos bei Trinidado ir Tobago. Perduokite `date` į
`get_legislation_provision`, `get_legislation_text` arba `get_legislation_toc`; atsakyme nurodoma
redakcija ir datos, kada ji galiojo. Naujajai Zelandijai reikia jūsų pačių nemokamo rakto (žr. KEYS.md). Albanija bei Trinidadas ir Tobagas saugo momentines kopijas,
todėl vėlesnio pakeitimo gali trūkti. Visur kitur ankstesnės redakcijos gaunamos iš Lexifina.

Iš [Lexifina](https://github.com/lexifina/global-law), kuri saugo maždaug 200 šalių teisę kaip git
istoriją: kiekvienas pakeitimas yra įrašas, datuotas diena, kai jis įsigaliojo. Fontes ją skaito per
nemokamą Lexifina serverį. Du įrankiai naudoja jį: `get_law_on_date` (nuostata, galiojusi nurodytą
dieną, taip pat praeityje, su įstatymu, kuris ją paskutinį kartą pakeitė) ir `get_law_history` (kiekvienas
įstatymas, pakeitęs nuostatą, arba žodis po žodžio pakeitimas tarp dviejų datų). Fontes taip pat skaito
dar 86 šalį ir teritoriją, tik teisės aktus (pavyzdžiui, Gana, Kenija, Šri Lanka, Kazachstanas,
Rusija, Pietų Korėja, Belgija, Lietuva, Ukraina, Malaizija, Tailandas ir Saudo Arabija). Jos atskirtos nuo
130 adapterių su gyva oficialia aprėptimi, o aprėptis kiekvienoje šalyje labai skiriasi (Kenijos nacionaliniame
įraše yra 9 aktai). Indijos aktai taip pat ateina iš Lexifina duomenų rinkinio, nes India Code sąlygos
draudžia automatizuotą prieigą; jos Aukščiausiojo Teismo sprendimai pasiekiami gyvai.

Lexifina nėra oficialus leidėjas, o jos duomenys nėra gyvi: Lexifina laikas nuo laiko patikrina kiekvieną
šalį. Kiekvienas atsakymas nurodo Lexifina kaip šaltinį, susieja oficialaus
leidėjo puslapį ir pasako, kiek įrašas apima.

Lexifina laikosi nuomonės, kad oficialūs teisės tekstai nėra saugomi autorių teisių, todėl kai kuriose šalyse kopijuoja svetaines, kurių sąlygos draudžia Fontes jas naudoti. Fontes visam, ką patys paima, vis dar paisko kiekvieno šaltinio rašytinių naudojimo sąlygų ir užklausų ribų; per Lexifina gaunamam turiniui taikomas pačios Lexifina vertinimas, fiksuojamas kiekvienai šaliai jos saugyklose. Kai kas riboja naudojimą (pvz., Kenijos leidėjas: CC BY-NC). Jūsų paieškos žodžiai, citatos ir datos šiems atvejams siunčiami į Lexifina serverį. Norėdami jį išjungti, nustatykite `WLM_LEXIFINA=0`. Raktas ar paskyra nereikalingi; nemokamas serveris leidžia 60 užklausų per minutę ir 10 000 per dieną vienam interneto adresui. Fontes nėra susijęs su Lexifina.

## Kas palieka mano kompiuterį?

Jūsų paieškos siunčiamos tik į ieškomą šaltinį (Lexifina įrašams – į Lexifina serverį). Fontes nesaugo
duomenų bazės ir jam nereikia paskyros.

Be šaltinių, Fontes kartą per dieną paklausia PyPI, ar yra naujesnė versija (išjungiama nustačius
`FONTES_NO_UPDATE_CHECK=1`). Naudojimo skaičiai išjungti, nebent juos įjungsite, o klaidos
ataskaita išsiunčiama tik jums ją pamačius ir patvirtinus. Jūsų DI programa mato jūsų pokalbį
pagal savo sąlygas.

Visa informacija: [PRIVACY.md](PRIVACY.md).

## Ar tai teisinė konsultacija?

Ne. Fontes yra tyrimų įrankis. Jis randa tekstus; jis nepasako, ką jie reiškia jūsų bylai, o jo
naudojimas nesukuria advokato ir kliento santykių su niekuo. DI programa gali klaidingai
perskaityti tekstą, todėl prieš remdamiesi perskaitykite visą sprendimą ar nuostatą. Dėl
konsultacijos kreipkitės į advokatą, turintį kvalifikaciją toje vietoje, kur kyla jūsų
klausimas.

## Kas jį prižiūri? Ar jis toliau veiks?

Vienas žmogus: Yüce Karapazar. Už Fontes nėra jokios įmonės, jokios palaikymo sutarties ir jokio
paslaugų lygio pažado. Teisinės paslaugos neteikiamos.

Šaltiniai tikrinami kartą per dieną, o rezultatai skelbiami
[būsenos puslapyje](https://ykarapazar.github.io/fontes/status/?lang=lt). Teismų ir valstybės
institucijų svetainės keičiasi be įspėjimo, todėl šaltinis gali sugesti bet kada. Nėra jokios
garantijos, kad kuris nors šaltinis ar pats Fontes toliau veiks. Fontes teikiamas „tokia, kokia
yra“ („as is“), be garantijų ([LICENSE](../../../LICENSE) 7 ir 8 skirsniai).

## Tekstas klaidingas, pasenęs arba šaltinis neveikia. Kaip apie tai pranešti?

- Atidarykite pranešimą (issue) su forma „Broken or wrong source“:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Nurodykite, kuri jurisdikcija, ko
  klausėte, ką gavote ir oficialų puslapį, kuriame matyti teisingas tekstas.
- Arba paprašykite savo DI programos „pranešti apie Fontes klaidą“ (arba paleiskite
  `fontes report-bug`). Ataskaitą pamatysite, prieš ką nors išsiunčiant.
- Arba rašykite fontesmcp@proton.me.

Neįtraukite į ataskaitą klientų duomenų ar konfidencialių faktų.

**Jei administruojate vieną iš šaltinių** ir kas nors negerai (jūsų sąlygos, robots.txt, užklausų
ribos), rašykite fontesmcp@proton.me. Šaltinis bus pataisytas arba išjungtas.

## Kuo Fontes skiriasi nuo debesyje veikiančių teisinių tyrimų įrankių?

- **Jis veikia jūsų kompiuteryje.** Nėra Fontes serverio ir paskyros. Tai taip pat reiškia, kad
  jis veikia tik programose, galinčiose paleisti vietinį MCP serverį (Claude Desktop, ChatGPT darbalaukio programa, Codex,
  Cursor, VS Code ir panašiose), o ne vien žiniatinklio programose, priimančiose tik debesyje
  veikiančias jungtis.
- **Jis neturi duomenų bazės.** Kiekviena paieška tiesiogiai siunčiama į paties leidėjo svetainę
  ar API, todėl rezultatai tokie pat aktualūs kaip šaltinis, o paieškos kokybė yra paties
  šaltinio. Nėra semantinės paieškos atrinktame indekse.
- **Jis nenustato naudojimo ribos.** Fontes neturi mėnesinės iškvietimų ribos. Jis išdėsto savo
  užklausas kiekvienai svetainei laike, o kai kurie šaltiniai riboja, kaip greitai ar kaip dažnai
  galima jų užklausti.
- **Jis atvirojo kodo.** Galite perskaityti kiekvieną adapterį ir tiksliai matyti, iš kur
  gaunamas kiekvienas tekstas.
- **Už jo nėra tiekėjo.** Nėra sutarties, pagalbos tarnybos ar veikimo laiko pažado (žr. „Kas jį
  prižiūri?“).

## Su kokiomis programomis ir sistemomis jis veikia?

Su bet kuria MCP programa, galinčia paleisti vietinį (stdio) serverį, pavyzdžiui, Claude Desktop,
Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio ir
Cline. Fontes veikia macOS, Windows ir Linux sistemose, visur, kur veikia uv (Python 3.13+). Mac ar Windows
kompiuteryje diegimo programa vienu spustelėjimu vienu kartu nustato Claude Desktop, Codex (ir ChatGPT darbalaukio programa), Claude
Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio ir Cline. Kiekvienos programos veiksmai: [INSTALL.md](INSTALL.md).

## Ar galiu prisidėti kodu?

Šiuo metu ne. Pranešimai (issues), pranešimai apie šaltinius ir jurisdikcijų prašymai laukiami.
Žr. [CONTRIBUTING.md](../../../CONTRIBUTING.md).
