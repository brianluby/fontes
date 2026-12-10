> Ko ñembohasa ojejapo máquina pytyvõ reheve. Pe inglés ñe'ẽme oĩva ha'e pe autoritativo.

# Fontes: porandu ha mbohovái

## Mba'épa Fontes?

Peteĩ servidor MCP reigua ha código abierto (Apache 2.0). Oheja oimeraẽ aplicación oñe'ẽva
Model Context Protocol-pe (Claude, Codex, Cursor, VS Code, Gemini CLI ha ambue) oheka
tribunalkuéra sentencia ha léikuéra ko'ag̃aite tribunal ha gobierno sitio web-pe, 130
jurisdicción ha tribunal internacional-pe, ha 86 ambue tetã Lexifina rehegua registro rupive (ehecha upéi). Opaite mbohovái he'i
hypykue ha ojoaju pe original rehe.

## Umi jehaipy ha'épa oficial?

Hetavévape, ha katu ndaha'éi akóinte.

- Hetavéva ypykue omboguata peteĩ tribunal, peteĩ ministerio térã peteĩ diario oficial.
- Oĩ jehaipy consolidado peteĩ gobierno omosarambíva ha katu he'i hesakã porã ndaha'eiha
  oficial: diario oficial añoite ha'e auténtico.
- Mbovymi ypykue ndaha'éi mba'eveichagua gobierno sitio (techapyrãramo LexiVox, LawPhil,
  Maqam, Wikisource).

Fontes omoĩ peteĩ marandu "Ypykue ndaha'éiva oficial" opaite mbohovái oúvape peteĩva ko'ãvagui.
Remombe'u mboyve mba'eve, ehecha publicación oficial. Ñemohupyty tabla
[README](README.md#ñemohupyty)-pe ha `list_jurisdictions` he'i ypykue peteĩteĩ
jurisdicción-pe g̃uarã.

## Mba'e jurisdicción-pepa ohupyty, ha mba'eichaitépa?

130 adaptador: 113 tetã ONU miembro, Hong Kong, Kosovo, Palestina, Taiwán, DIFC Courts, Estados Unidos estado-kuéra tribunal ha 11
tribunal ha órgano internacional (techapyrãramo Tribunal Europeo de Derechos Humanos, Unión
Europea, CIJ ha OMC).

Ñemohupyty iñambue heta. Peteĩ regla mbarete reheve (tribunal general yvatevéva
precedentekuéra, térã constitución ha léi primaria, ohupytýva opaite), 130-gui 72 oñemohupyty.
[COVERAGE.md](COVERAGE.md) he'i, peteĩteĩ jurisdicción-pe g̃uarã, mba'épa Fontes ohupyty,
mba'épa nahániri, ha mba'érepa.

## Aikotevẽpa peteĩ clave API?

Haimete opaite jurisdicción-pe g̃uarã, nahániri. Oĩ ypykue oikotevẽva peteĩ clave reigua:
ehecha [KEYS.md](KEYS.md).

- **Francia:** héẽ. Francia oĩ mbogue remoĩ peve `WLM_FR_PISTE_CLIENT_ID` ha
  `WLM_FR_PISTE_CLIENT_SECRET`. Ko'ãva ou peteĩ cuenta PISTE reiguágui (piste.gouv.fr) oguerekóva
  peteĩ aplicación oñesuscribíva Judilibre ha Légifrance-pe.
- **Estados Unidos:** reiporavo hag̃ua. Jurisprudencia jeheka oiko clave'ỹre, ha katu demo clave
  ojepurúva oñondive oheja 10 jeheka rupi añoite ára ha ára peteĩteĩ IP dirección-pe g̃uarã.
  Peteĩ clave api.data.gov reigua `WLM_US_GOVINFO_KEY`-pe omboheta.
- **Estados Unidos estado-kuéra tribunal:** parcial. Estado supremo ha apelación tribunal-kuéra opinión-kuéra (`us-states`) oúta CourtListener-gui, `WLM_US_COURTLISTENER_KEY` nde API token reigua ndive peve. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, Distrito Columbia, Colorado, Connecticut, Ohio, Wyoming ha Delaware oñeme'ẽ tribunal-kuéra sitio-gui, ha mboyve decisión-kuéra Lexifina registro-gui, clave'ỹre. CourtListener omotenondéva Free Law Project, organización ojehepyme'ẽ'ỹva; ndaha'éi fuente oficial, ha opaite mbohovái he'i upéva.
- **Nueva Zelanda:** reiporavo hag̃ua. Clave'ỹre, Nueva Zelanda léi oñeme'ẽ ainda Lexifina registro-gui, umi ára yma guare ichupe. `WLM_NZ_LEGISLATION_KEY`-pe (nde reigua clave Parliamentary Counsel Office-gui, correo-gui contact@pco.govt.nz-pe), Fontes omoañete legislation.govt.nz-gui. Clave ha'e nde rehegua, ha omondo añónte chupe site ha ipa API-pe.
- **Nueva Zelanda ñemboheko ñe'ẽ:** reiporavo hag̃ua. Ko `WLM_NZ_OPENLAW_KEY` ndive (nde clave hepyve'ỹ ha tee, ejuhu https://www.openlaw.nz/api-key ), Fontes oikuaa oñeheka ha omoñe'ẽ Nueva Zelanda ñemboheko OpenLaw NZ-gui. OpenLaw-pe ñe'ẽ ojapo, ojoguaʼỹ comercial ndaha'éi, ha mba'eporãite oficial ndaha'éi. Kopia oñemboty 2024 jasyo (ACC apelación Distrito Tribunal-pe: 2019 agosto). Clave oñemondo api.openlaw.nz-pe añónte.
- **New York legislation:** reiporavo hag̃ua. New York oipota nde clave hepy'ỹ ha tee NY Senate Open Legislation sitio-gui (legislation.nysenate.gov). Emoĩ `WLM_US_NY_KEY`-ramo ha Fontes omoñe'ẽ New York estatuto-kuéra upe sitio-gui; clave'ỹre oiko ainda Lexifina registro-gui. Clave oñemondo web dirección-pe legislation.nysenate.gov-pe, API ojeikuaauka añónte hague, ha ndaipóri ambue hendápe. Fontes ohenduhára ohecha New York términos página 2026-12-02-pe ha ndojuhúi ningo ojerrestrinjíva ko mba'apo rehe.

Emoĩ ko'ãva variable de entorno ramo Fontes servidor-pe g̃uarã nde aplicación configuración
MCP-pe. Instalador kuéra ojerure ko'ãva ñemohenda rire, ha iñepyrũha **Add or change keys**
omoambue upéi.

Ambue hendápe, mbovymi ypykue he'i hembiapoukapýpe acceso automático oikotevẽha ijára
permiso. Oñemarka OFF ha opyta mbogue. Peteĩ clave nomoambuéi upéva; ijára permiso añoite
omoambue (upéi emoĩ `WLM_PERMITTED=<codes>`).

## Ymaguare versiónkuéra ha ambue tetã, moõpa ojehupyty?

13 tetãme, ymaguare versiónkuéra oúva ypykue oficial-gui: Australia, Austria, España, Japón, Francia, Países Bajos, Eslovaquia, Brasil, Reino Unido, Nueva Zelanda, Costa Rica, Albania ha Trinidad y Tobago. Eme'ẽ `date` `get_legislation_provision`, `get_legislation_text` térã `get_legislation_toc`-pe; pe mbohovái he'i pe versión ha umi ára vigor-pe oĩ haguépe. Nueva Zelanda oikotevẽ nde clave reigua (ehecha KEYS.md). Albania ha Trinidad y Tobago ojagarra snapshot-kuéra, upévare ikatu ndaipóri peteĩ enmienda ipyahuvéva. Opa ambue hendápe, ymaguare versiónkuéra oúva Lexifina-gui.

Lexifina-gui ([Lexifina](https://github.com/lexifina/global-law)), ha'e oguereko 200 aproximadamente tetã léi git historia-pe: peteĩteĩ oñemoambue ha'e peteĩ commit, ha'e árape oiko vove. Fontes oheka chupe Lexifina ndaipórigui servidor-gui. Mokõi tembiporu oheka upe: `get_law_on_date` (peteĩ provisión oiko vove peteĩ árape, ymaguare-pe avei, ha upe léi oñemoambuevéva) ha `get_law_history` (opaite léi oñemoambuévagui peteĩ provisión, térã ñe'ẽ ñe'ẽ ñemoambue mokõi árape apytépe). Fontes oheka avei 86 ambue tetã ha teritorio upe rupive, léi añoite, jurisprudencia'ỹre (techapyrãramo Ghana, Kenya, Sri Lanka, Kazajistán, Rusia, Corea del Sur, Bélgica, Lituania, Ucrania, Malasia, Tailandia ha Arabia Saudita). Umi ojehai separado 130 adaptador-gui ko'ag̃aite ypykue oficial cobertura-gui, ha peteĩteĩ tetã cobertura heta iñambue (Kenya tetã registro-pe oguereko 9 acta). India léi Lexifina rehegua registro-gui avei ojehupyty, India Code términos ndojepuruvái acceso automatizado upévare; ijuicio Corte Suprema sentencia ha ko'ag̃aite.

Lexifina ndaha'éi ypykue oficial, ha iregistro ndaha'éi ko'ag̃aite: Lexifina peteĩteĩ tetã oñemoañete jeyhápe. Opaite mbohovái Lexifina-gui he'i Lexifina ypykue ramo, ojoaju ypykue oficial editor-pe ha he'i mba'éichapa registro oguerohóva.

Lexifina ohechauka ypykue oficial léi texto ndoguerekói derecho de autor, upévare peteĩ tetãme ojopia sitio-kuéra, umi terms Fontes chupe ojejokóva. Fontes respeta peteĩteĩ fuente-pe terms escritos ha rate limit opavave ojeheka rehe, ha Lexifina-gui oúva oiko Lexifina ijuicio legal-pe, ojehai peteĩteĩ tetã rehe repositorios-pe. Ypykue mbovy ombotove jeporu (Kenya editor: CC BY-NC). Ko tembiporu ha tetã-kuérape, nde porandu ñe'ẽ, citación ha árape ohendu Lexifina servidor-pe. Emoĩ `WLM_LEXIFINA=0` ema'ẽ hag̃ua. Servidor ndaipórigui oguereko 60 llamada peteĩ minuto-pe ha 10.000 peteĩ ára-pe peteĩteĩ internet dirección-pe; ndaipóri clave térã cuenta. Fontes ndoúi Lexifina-pe.

## Mba'épa osẽ che computadora-gui?

Nde jeheka oho reheka hápe añoite (Lexifina tembiporu ha tetã-kuéra-pe, upe ha'e Lexifina servidor). Fontes ndoñongatúi base de datos ha noikotevẽi cuenta.

Ypykue ndaha'éiva, Fontes oporandu PyPI-pe ára ha ára peteĩ jey oĩpa versión ipyahuvéva
(embogue `FONTES_NO_UPDATE_CHECK=1` reheve). Papapy jeporu rehegua oĩ mbogue nde remyandy
peve, ha jejavy marandu oñemondo rehecha ha remoneĩ rire añoite. Nde aplicación IA ohecha nde
ñemongeta hembiapoukapy ijeheguáicha.

Mba'emimi opaite: [PRIVACY.md](PRIVACY.md).

## Kóva ha'épa asesoramiento jurídico?

Nahániri. Fontes ha'e peteĩ tembiporu jeheka rehegua. Ojuhu jehaipy; nde'iri ndéve mba'épa
he'ise nde caso-pe g̃uarã, ha ojepuru ramo ndojapói avavéndie relación abogado–cliente.
Aplicación IA ikatu omoñe'ẽ vai peteĩ jehaipy, upévare emoñe'ẽ sentencia térã disposición
opaite rejerovia mboyve hese. Asesoramiento-pe g̃uarã, eporandu peteĩ abogado ikatúvape
omba'apo nde porandu oĩháme.

## Máva oñangareko hese? Oikótapa akóinte?

Peteĩ persona: Yüce Karapazar. Ndaipóri empresa Fontes rapykuéri, ndaipóri contrato soporte
rehegua ni promesa nivel de servicio rehegua. Noñeme'ẽi servicio jurídico.

Ypykuekuéra ojehecha ára ha ára peteĩ jey ha umi resultado osẽ
[ypykue rekotee kuatiarogue](https://ykarapazar.github.io/fontes/status/?lang=gn)-pe. Tribunal ha
gobierno sitio web oñemoambue marandu'ỹre, upévare peteĩ ypykue ikatu oñembyai oimeraẽ árape.
Ndaipóri garantía oimeraẽ ypykue, térã Fontes ijehegui, oikótaha akóinte. Fontes oñeme'ẽ
"oĩháicha" (as is), garantía'ỹre ([LICENSE](../../../LICENSE) sección 7 ha 8).

## Peteĩ jehaipy oĩ vai, ndaha'evéi ko'ag̃agua térã peteĩ ypykue oñembyai. Mba'éichapa amomarandu?

- Eipe'a peteĩ issue formulario "Broken or wrong source" reheve:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Ere mba'e jurisdicción, mba'épa
  reporandu, mba'épa rehupyty, ha kuatiarogue oficial ohechaukáva jehaipy hekopete.
- Térã ejerure nde aplicación IA-pe "report a Fontes bug" (térã emboguata `fontes report-bug`).
  Rehecha marandu oñemondo mboyve mba'eve.
- Térã emondo correo fontesmcp@proton.me-pe.

Ani emoĩ nde cliente rehegua marandu térã mba'e kañymby peteĩ marandúpe.

**Remboguatáramo peteĩ ko'ã ypykuégui** ha oĩ mba'e ndoikóiva (nde condicionkuéra, nde
robots.txt, nde límite de velocidad), emondo correo fontesmcp@proton.me-pe. Ypykue
oñemyatyrõta térã oñembogue.

## Mba'épe iñambue Fontes umi tembiporu jeheka jurídico alojado-gui?

- **Oiko nde computadora-pe.** Ndaipóri servidor Fontes ni cuenta. Upéva he'ise avei oiko
  aplicación ikatúva omoñepyrũ peteĩ servidor MCP local-pe añoite (Claude Desktop, ChatGPT aplicación de escritorio, Codex, Cursor,
  VS Code ha ambue ojoguáva), ndaha'éi aplicación web añoite oguerohorýva conector alojado
  añoite-pe.
- **Ndoguerekói base de datos.** Peteĩteĩ jeheka oho ko'ag̃aite ijára sitio web térã API
  ijeheguávape, upévare resultado ipyahu ypykue ipyahuháicha, ha jeheka iporã ypykue iporãháicha.
  Ndaipóri jeheka semántica peteĩ índice oñemopotĩva ári.
- **Nomoĩri límite jeporu rehegua.** Fontes ndoguerekói límite ñehenói jasyrupi. Omombyry
  ijerure peteĩteĩ sitio web-pe, ha oĩ ypykue omombytáva mba'eichaite pya'e térã mboy jey
  ikatu ojeporandu chupe.
- **Ha'e código abierto.** Ikatu remoñe'ẽ opaite adaptador ha rehecha moõguipa ou peteĩteĩ
  jehaipy.
- **Ndaipóri vendedor hapykuéri.** Ndaipóri contrato, mesa de soporte ni promesa oikótaha
  (ehecha "Máva oñangareko hese?").

## Mba'e aplicación ha sistema-ndivepa oiko?

Oimeraẽ aplicación MCP ikatúva omboguata peteĩ servidor local (stdio), techapyrãramo Claude
Desktop, Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM
Studio ha Cline. Fontes oiko macOS, Windows ha Linux-pe, oimeraẽ hendápe uv oikohápe (Python
3.13+). Mac térã Windows PC-pe, peteĩ instalador peteĩ click-pe omohenda Claude
Desktop, Codex (ha ChatGPT aplicación de escritorio), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio ha Cline
peteĩ jeýpe. Tembiapo peteĩteĩ aplicación-pe g̃uarã: [INSTALL.md](INSTALL.md).

## Ikatúpa ame'ẽ código?

Ko'ág̃a nahániri. Issue, ypykue marandu ha jurisdicción jerure ojeguerohory. Ehecha
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
