> Aka jaqukipäwix mäkina yanapt'ampiw luratawa. Inglés arun qillqatawa chiqapax (autoritativo).

# Fontes: jiskt'äwinaka, jaysäwinaka

## Kunas Fontes?

Mä inaki, código abierto MCP servidorawa (Apache 2.0). Model Context Protocol arsuri kuna
aplicacionarus (Claude, Codex, Cursor, VS Code, Gemini CLI, yaqhanakasa) taripañ utanakan
taripäwinakap, kamachinaksa taripañ uta, gobierno web sitionakan jichhpach thaqañapatak
yanapt'i, 130 jurisdiccionat ukat markanak taypin taripañ utanakansa, ukat Lexifina ukan
qillqatat 86 yaqha markanakan (qhipaxa uñjam). Sapa jaysäwix jalsupan sutip siwa, originalaruw
mayachata.

## Qillqatanakax oficialati?

Jilpachax jïsa, ukampis janiw sapakutikiti.

- Jilpach jalsunakax mä taripañ uta, mä ministerio jan ukax mä oficial gaceta ukaw
  irnaqayi.
- Yaqhip consolidado qillqatanakax mä gobiernow uñt'ayi, ukampis qhanpach jan oficialawa:
  oficial gacetakiw auténtico.
- Mä qhawqha jalsunakax janiw gobierno sitiokiti (amtañataki LexiVox, LawPhil, Maqam,
  Wikisource).

Fontes ukax aka jalsunakat juti uka taqi jaysäwinakaruw "Jan oficial jalsu" yatiyäw uchi.
Kuns citkasa, oficial uñt'ayäw uñakipam. [README](README.md#purinipa) ukan purinipa tabla,
`list_jurisdictions` ukanakaw sapa jurisdiccionan jalsup siwa.

## Kawkïr jurisdiccionanakarus puri, kunjamas?

130 adaptador: ONU ukan 113 markanakapa, Hong Kong, Kosovo, Palestina, Taiwán, DIFC Courts, Estados Unidos ukan estadonakapan taripañ utanakapa, ukat 11 markanak taypin taripañ utanaka, organonaka (amtañataki Tribunal Europeo de
Derechos Humanos, Unión Europea, CIJ, OMC).

Purinipax wali mayj mayjawa. Mä ch'ama kamachimpi (jach'a general taripañ utan
precedentenakapa, jan ukax constitución, nayrïr leyenakasa, taqpach purita), 130 taypit 72
ukakiw purita sasin jakhthapisi. [COVERAGE.md](COVERAGE.md) ukax sapa jurisdiccionataki
Fontes kunaru puri, kunar jan puri, kunatsa uk siqichi.

## Mä API llaveti wakisitu?

Niya taqi jurisdiccionanakatakix janiwa. Yaqhip jalsunakax inaki llaveniw wakisi:
[KEYS.md](KEYS.md) uñjam.

- **Francia:** jïsa. Francia ukax jiwt'atawa `WLM_FR_PISTE_CLIENT_ID`,
  `WLM_FR_PISTE_CLIENT_SECRET` uchañamkama. Ukanakax mä inaki PISTE cuenta (piste.gouv.fr)
  ukat jutapxi, Judilibre, Légifrance ukanakar suscribita mä aplicacionani.
- **Estados Unidos:** ajlliñataki. Jurisprudencia thaqañax jan llavempiw irnaqi, ukampis
  chikat apnaqat demo llavex sapa uru sapa IP direccionatak niya 10 thaqäwinakak jaytayi.
  `WLM_US_GOVINFO_KEY` ukan mä inaki api.data.gov llavex juk'amptayi.
- **Estados Unidos ukan estadonakapan taripañ utanakapa:** Mayjt'ata. Estadonakan taripañ utanakan opinionanakapax (`us-states`) CourtListener ukat utjaraki, `WLM_US_COURTLISTENER_KEY` ukar pachpa inaki CourtListener API token ukamp uchañkama. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, Nuevo México, Rhode Island, Distrito de Columbia, Colorado, Connecticut, Ohio, Wyoming ukat Delaware ukanakax tribunalan web ukanakat sapa uru lurasi; nayrïr taripañanakax Lexifina ukan qillqatapat utjaraki, janiw llavena. CourtListener ukax jan lucro apthapir Free Law Project ukan apnaqatawa; janiw oficial yatiyiri ukhamäkiti, sapa jaysäwix ukham siwa.
- **Nueva Zelanda:** aynacha. Llave janiw utjkchixa, Nueva Zelanda kamachinakax nayrjama Lexifina ukan qillqatapat jawsatarakiwa. `WLM_NZ_LEGISLATION_KEY` pachpa inaki llavemampi (Parliamentary Counsel Office ukat, correo contact@pco.govt.nz ukar), Fontes legislation.govt.nz ukat lluqtarakiwa. Llavex pachpakiwa, ukat uka web ukar ukat API ukar sapakiw khithant'atarakiwa.
- **Nueva Zelanda ukan qillqatanakapa:** aynacha. `WLM_NZ_OPENLAW_KEY` (https://www.openlaw.nz/api-key ukat juma pachpa jan qullqini llave) ukampi, Fontes OpenLaw NZ ukat Nueva Zelanda ukan qillqatanak thaqhañ ukat amuyañ atipasiwa. OpenLaw ukan kamachinakax lurasiwa, lurañax janiw comercial lurañakiti, ukat uka utjawix janiw oficial utjkiti. Uka qillqatax 2024 maran Enero phajsinakan tukuyi (District Court ukan ACC apelacionanaka: 2019 maran Agosto phajsinakan). Llave ukax api.openlaw.nz ukar sapakiw khithatarakiwa.
- **Nueva York ukan kamachinakapa:** aynacha. Nueva York ukax pachpa inaki llave munaraki, NY Senate Open Legislation qhana (legislation.nysenate.gov). `WLM_US_NY_KEY` ukham churasaxa Fontes ukat qhanat Nueva York kamachinakap lluqatarakiwa; janiw ukhamaxa Lexifina qillqatat jawsatarakiwa. Llavex web jach'an legislation.nysenate.gov ukaru apaqatarakiwa, ukax API ukan sapa yatiyata thakiwa, ukat masa jani. Fontes ukan uñjiri 2026-12-02 uruna New York ukan kamachinakapa uñt'aña qillqat uñjäna, ukat janiw ukan kuna jan uñjkiti ukax ukham luraña jarkaqkiti.

Aka variables de entorno ukham aplicacionaman MCP configuracionapan Fontes servidoratak
uchañam. Instaladoranakax instalasaxa ukanak mayipxi, **Add or change keys**
qalltayirix qhipat mayjt'ayi.

Yaqha tuqitxa, mä qhawqha jalsunakax condicionanakapan automatizado mantañax uñt'ayirin
permisop munasi sapxi. OFF ukham uñacht'ayatawa, jiwt'atakiw qhiparapxi. Mä llavex janiw
uk mayjt'aykiti; uñt'ayirin permisopakiw mayjt'ayi (ukat `WLM_PERMITTED=<codes>` uchañam).

## Nayra kamachinakax, yaqha markanakax kawkirutsa jutapxi?

13 markanakanx nayra versionanakax oficial editorat juti: Australia, Austria, España, Japón,
Francia, Países Bajos, Eslovaquia, Brasil, Reino Unido, Nueva Zelanda, Costa Rica, Albania ukat
Trinidad y Tobago. `date` ukax `get_legislation_provision`, `get_legislation_text` jan ukax
`get_legislation_toc` ukar churam; jaysäwix versión ukat kuna urunakanits sayt'asïna ukanak sutichi. Nueva Zelanda ukax juma pachpa inaki llave munaraki (KEYS.md uñjam).
Albania ukat Trinidad y Tobago ukax snapshots imapxi, ukhamasti jutir mayjt'äwix jan utjkaspawa.
Yaqha taqpach chiqanakanx nayra versionanakax Lexifina ukat juti.

[Lexifina](https://github.com/lexifina/global-law) ukat, markan kamachinakap aproximadamente 200 markan git history
ukhama imi: sapa mayjt'äwi, uruw chiqapar sarakiwa, commit ukhamawa. Fontes ukax Lexifina ukan jan
pagani hosted servidor ukat liyt'i. Pä tools ukanakax akham irnaqapxi: `get_law_on_date` (mä provisión nayra
uru ukhama sayt'aski, nayra urunakas, kuna kamachis mayjt'ayi ukampi) ukat `get_law_history` (provisión
mayjt'ayiri kamachinak taqpach, jan ukax pä uru taypi palabra palabra mayjt'äwi). Fontes ukax 86 yaqha
markanaka ukat territorionakas akham liyt'i, soloraki kamachinak (amtañataki Ghana, Kenya, Sri Lanka,
Kazajistán, Rusia, Corea del Sur, Bélgica, Lituania, Ucrania, Malasia, Tailandia ukat Arabia Saudí).
Ukanakax 130 adaptadornakat sapaki, jichhpach oficial cobertura utjki ukanakat; markan cobertura
ch'iyanakawa (Kenya ukan nacional qillqatax 9 kamachinaka utjaraki). India ukan kamachinakapas Lexifina
ukan qillqatat liyt'atawa, India Code ukan términos automático thaqañ jan yäkkiwa; Corte Suprema ukan
taripäwinakapax jichhpachawa.

Lexifina janiw oficial editorakiti, qillqatapax janiw jichhpachkiti: Lexifina sapa markan oficial jalsup
uñakipasi. Sapa jaysäwi ukan Lexifina sasaw sutip siwa, oficial
editorax página mayachi, ukat qillqatax kunjamäki sayt'asi uk yatiyi.

Lexifina ukax oficial legal qillqatanakax copyright ukan janiw katuqatäkiti sasaw amuyi, ukatwa walja markanakan sitionak qillqatapxi, ukanakan términos Fontes jan apnaqañ munapxi. Fontes ukax taqi kunsa pachpa thaqkta ukanakan qillqat términos ukat rate limits ukanakar katuqaraki; Lexifina ukat mayachatanakax Lexifina ukan amuyuparuw sarapxi, sapa markatakix repositorionakan qillqatawa. Yaqhipanakax apnaqañ mayjt'ayapxi (Kenya ukan editorax CC BY-NC). Akanakatakix thaqañ arunakam, citas ukanakam ukat urunakam Lexifina ukan servidoraruw sarapxi. `WLM_LEXIFINA=0` uchañam jiwt'ayañataki. Jan pagani servidorax minutox 60 llamada, uruxa 10.000 internet direccion sapa ukaru katuqi; janiw llave ni cuenta. Fontes ukax Lexifina ukat janiw mayjt'iw.

## Kunas computadorajat mistu?

Thaqäwinakamax thaqkta uka jalsurukiw sari (Lexifina ukan tools ukat markanakatakix, Lexifina ukan servidoraruw). Fontes ukax janiw base de datos imkiti,
janirakiw cuenta munkiti.

Jalsunakat sipana, Fontes ukax sapa uru mä kuti PyPI ukar machaq versión utjiti sasaw
jiskt'i (`FONTES_NO_UPDATE_CHECK=1` ukamp jiwt'ayam). Apnaqat jakhunakax jiwt'atawa juma
naktaykäta ukhakama, mä pantjat yatiyäwisti uñjasin chiqapar sasma ukhakiw apayasi. IA
aplicacionamax aruskipäwim pachpa condicionanakaparjam uñji.

Taqpach yatiyäwi: [PRIVACY.md](PRIVACY.md).

## Akax asesoramiento jurídicoti?

Janiwa. Fontes ukax thaqañ irnaqañawa. Qillqatanak jikxati; janiw casomatak kuns sañ
munapxi uk siskiti, apnaqañasti janiw khitimpis abogado–cliente relación luratkiti. IA
aplicacionax mä qillqat pantjasaw liyt'aspa, ukatwa taqpach taripäwi jan ukax disposición
liyt'am janïr confiaskasa. Asesoramiento munasax jiskt'äwimax utjki uka chiqan
irnaqañatak yatiqat mä abogador jiskt'am.

## Khitis uñji? Irnaqaskakiniti?

Mä jaqi: Yüce Karapazar. Fontes qhipan janiw mä empresa utjkiti, janiw soporte contrato
ni nivel de servicio arsüwis utjkiti. Janiw servicios jurídicos churaskiti.

Jalsunakax sapa uru mä kuti uñakipata, uñakipäwinakasti
[jalsunakan kunjamäkipa laphina](https://ykarapazar.github.io/fontes/status/?lang=ay)
uñt'ayata. Taripañ uta, gobierno web sitionakax jan yatiyasaw mayjt'apxi, ukatwa mä jalsux
kuna pachas p'akjasispa. Janiw garantía utjkiti kuna jalsus, ni Fontes pachpas
irnaqaskakiniwa sasa. Fontes ukax "kunjamäki ukhamaw" (as is) churata, jan garantíani
([LICENSE](../../../LICENSE) ukan 7, 8 seccionanakapa).

## Mä qillqatax pantjatawa, nayrawa jan ukax mä jalsux p'akjatawa. Kunjams yatiyä?

- "Broken or wrong source" formulariompi mä issue jist'aram:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Kawkïr jurisdicción, kuns
  jiskt'ta, kuns katuqta, chiqap qillqat uñacht'ayir oficial laphi sim.
- Jan ukax IA aplicacionamar "report a Fontes bug" mayim (jan ukax `fontes report-bug`
  irnaqayam). Janïr kunas apayaskipanx yatiyäw uñjtaxa.
- Jan ukax fontesmcp@proton.me ukar qillqt'am.

Mä yatiyäwin clientenakam tuqit yatiyäwinaka jan ukax confidencial kunanaks jan uchamti.

**Maya aka jalsunak irnaqaykäta** ukat kunas jan walïchi (condicionanakama, robots.txt
ukama, rate limit ukanakama), fontesmcp@proton.me ukar qillqt'am. Jalsux askichatäniwa jan
ukax jiwt'ayatäniwa.

## Fontes kunjamas alojado derecho thaqañ irnaqañanakat mayja?

- **Computadoramanw irnaqi.** Janiw Fontes servidor ni cuenta utjkiti. Ukax mä local MCP
  servidor qalltayañ puedki uka aplicacionanakankak irnaqi sañ muniraki (Claude Desktop, ChatGPT escritorio aplicación, Codex,
  Cursor, VS Code, ukham yaqhanakasa), janiw alojado conectoranakak katuqir web
  aplicacionanakankiti.
- **Janiw base de datos utjkiti.** Sapa thaqäwix uñt'ayirin pachpa web sitiopar jan ukax
  APIpar jichhpach sari, ukatwa jaysäwinakax jalsux jichhäki ukham jichhäpxi, thaqañan
  sumapasti jalsun pachpaw. Janiw mä ajllit índice patxan semántica thaqäwi utjkiti.
- **Janiw apnaqañ límite uchkiti.** Fontes ukax janiw phaxsin jawsañ límite utjkiti. Sapa
  web sitior mayiwinakap jayarst'ayi, yaqhip jalsunakasti qhawqa jank'akis jan ukax qhawqa
  kutis jiskt'asispa uk jark'apxi.
- **Código abiertowa.** Sapa adaptador liyt'asmawa, sapa qillqatax kawkits juti uk chiqapar
  uñjasma.
- **Janiw qhipan mä aljiri utjkiti.** Janiw contrato, soporte mesa ni irnaqaskakiniwa sasin
  arsüwi utjkiti ("Khitis uñji?" uñjam).

## Kawkïr aplicacionanakampi, sistemanakampis irnaqi?

Mä local (stdio) servidor irnaqayañ puedki uka kuna MCP aplicacionasa, amtañataki Claude
Desktop, Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM
Studio, Cline. Fontes ukax macOS, Windows, Linux ukanakan irnaqi, uv irnaqki uka kawkinsa
(Python 3.13+). Mac jan ukax Windows PC ukanxa, mä click instaladorax Claude Desktop, Codex (ChatGPT escritorio aplicación),
Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio, Cline ukanak mä kutik
wakicht'i. Sapa aplicacionatak lurawinaka: [INSTALL.md](INSTALL.md).

## Código churirista?

Jichhax janiwa. Issue, jalsu yatiyäwinaka, jurisdicción mayiwinakas katuqatawa.
[CONTRIBUTING.md](../../../CONTRIBUTING.md) uñjam.
