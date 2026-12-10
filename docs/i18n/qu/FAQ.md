> Kayqa makinap yanapasqan t'ikrasqam. Inglés simipi qillqasqam chaninchasqa kaq (autoritativo).

# Fontes: tapukuykuna, kutichiykunapas

## Imataq Fontes?

Mana qullqiyuq, kichasqa pukyuyuq (open source) MCP servidormi (Apache 2.0). Model Context
Protocol nisqata rimaq mayqin aplicacióntapas (Claude, Codex, Cursor, VS Code, Gemini CLI,
hukkunatapas) taripana wasikunap taripayninkunata, kamachiykunatapas gobiernop, taripana wasikunap
web sitionkunapi kawsaqta maskachin, 130 jurisdicciónkunapi, suyukuna pura taripana
wasikunapipas, chaymanta 86 aswan suyukunap kamachiykunata Lexifinap recordninmanta (qhipaman
qhaway). Sapa kutichiymi pukyunta sutinchan, originalmantaq t'inkin.

## Qillqakunaqa oficialchu?

Astawanqa ari, ichaqa manam sapa kutichu.

- Achka pukyukunataqa huk taripana wasi, huk ministerio utaq huk oficial gacetam purichin.
- Wakin consolidado qillqakunataqa huk gobiernom uyarichin, ichaqa sut'inta mana oficialmi:
  oficial gacetallam chiqap (auténtica).
- Wakin pisi pukyukunaqa manapunim gobiernop sitionkunachu (kayhina: LexiVox, LawPhil, Maqam,
  Wikisource).

Fontesqa kaykunamanta hamuq sapa kutichiymanmi "Unofficial source" willakuyta yapan. Manaraq
imatapas citachkaspa, oficial uyarichiyta qhaway. [README](README.md#chayasqan) nisqapi
chayasqan tabla, `list_jurisdictions` nisqapas sapa jurisdicciónpa pukyunta sutinchanku.

## Mayqin jurisdicciónkunatataq chayan, hayk'a allintataq?

130 adaptadorkuna: ONUp 113 suyu kamachiqninkuna, Hong Kong, Kosovo, Palestina, Taiwán, DIFC taripana wasikuna, Estados Unidospa estado taripana wasikuna, 11 suyukuna pura taripana wasikuna, entidadkunapas (kayhina: Derechos
Humanos Corte Europea, Unión Europea, ICJ, OMC).

Chayasqanqa ancham hukniray. Huk sinchi kamachiypi (aswan hatun general taripana wasip
precedentenkuna, utaq constitución, primario leykunapas, llapanta chayasqa), 130 kaqmanta 72
chayasqa hina yupakun. [COVERAGE.md](COVERAGE.md) nisqam sapa jurisdicciónpaq willan imata
Fontes chayan, imata mana chayanchu, imaraykutaq.

## API llavetachu necesitani?

Yaqa llapan jurisdicciónkunapaq, manam. Wakin pukyukunaqa mana qullqiyuq llavetam necesitan:
[KEYS.md](KEYS.md) qhaway.

- **Francia:** ari. Franciaqa wañusqam `WLM_FR_PISTE_CLIENT_ID`,
  `WLM_FR_PISTE_CLIENT_SECRET` nisqakunata churanaykikama. Kaykunaqa mana qullqiyuq PISTE
  cuentamantam hamun (piste.gouv.fr), Judilibre, Légifrance nisqakunaman suscribisqa
  aplicacionwan.
- **Estados Unidos:** akllanapaq. Jurisprudencia maskayqa mana llaveyuqpas llamk'anmi, ichaqa
  rakinakusqa demo llaveqa sapa IP direcciónpaq p'unchawpi 10 maskaykunallatam yaqa
  saqin. `WLM_US_GOVINFO_KEY` nisqapi mana qullqiyuq api.data.gov llavem chayta wichachin.
- **Estados Unidospa estado taripana wasikuna:** huk kaqllam. Estadokunap jurisprudencian (`us-states`) CourtListeñmanta hamun `WLM_US_COURTLISTENER_KEY` nisqata kikiyki mana qullqiyuq API token nisqawan churaspaykiqa. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, Nuevo México, Rhode Island, Columbia Distrito, Colorado, Connecticut, Ohio, Wyoming hinaspa Delaware tribunalkunap sitiokunamanta kikillanmi ñawinchakun, hinaspa qhipa kaq taripaykunaqa Lexifinap recordninmantam hamun, llaves mana munaspa. CourtListenerqa mana qhapaq kayta maskaq huñunakuy Free Law Project nisqap kamachisqanmi; manam oficial pukyuchu, sapa kutichiypas chayta willan.
- **Nueva Zelanda:** akllasqa. Llaveta mana churaspaqa, Nueva Zelandap kamachikuynin Lexifinap recordninmanta kutichishanqam, ñawpaqhina hina. `WLM_NZ_LEGISLATION_KEY` nisqawan (Parliamentary Counsel Office nisqamanta kikin qullqiyuq llave, correo electrónico nisqawan contact@pco.govt.nz) Fontesqa chaytaqa legislation.govt.nz nisqamanta ñawinchan. Chay llaveqa qamllapaqmi, chaymi chay páginallaman utaq API-nman kachasqa.
- **Nueva Zelanda, sentencias judiciales:** akllasqa. `WLM_NZ_OPENLAW_KEY` nisqawan (qampa kikiyki mana qullqiyuq llave, https://www.openlaw.nz/api-key nisqamanta), Fontes atinmi Nueva Zelandap tribunalninkunapa sentenciankunata maskhayta hinaspa ñawinchayta OpenLaw NZ nisqamanta. OpenLaw nisqap kamachikuyninkunan rantin, llamk'achiyqa mana qhatupaq, hinaspa kay pukyuqa mana oficial. Kopiyqa enero de 2024 tukukun (District Court ACC apelacionkuna: agosto de 2019). Llavéqa api.openlaw.nz nisqallaman apachinku.
- **Nueva York kamachikuykuna:** akllasqa. Nueva Yorkqa NY Senate Open Legislation p'anqamanta (legislation.nysenate.gov) kikiykip mana qullqiyuq llaventa munan. `WLM_US_NY_KEY` hina churay, hinaptinmi Fontesqa Nueva Yorkpa kamachikuyninkunata chay p'anqamanta ñawinchan; mana chayqa Lexifinap recordninmantaraqmi kutichin. Llaveqa web direccionpi legislation.nysenate.gov nisqaman apachikun, API-pa sapallan willasqa ñanninmi, manataq huk cheqasmanpas. Fontes-pa kamachiqninmi 2026-12-02 p'unchawpi Nueva Yorkpa condicion p'anqanta ñawinchaspa, manan ima ch'aqwichiq rurasqatapas tarirqanchu.

Kaykunataqa aplicacionniykip MCP configuracionninpi Fontes servidorpaq variables de entorno
hina churay. Instaladorkunaqa instalasqa qhipa chaykunata mañasunku, **Add or change
keys** qallarichiqninkutaq qhipaman tikranku.

Hukmanta, wakin pisi pukyukunaqa condicionninkunapi ninku automatizado yaykuyqa
uyarichiqpa permisonta necesitasqanta. OFF nisqawan qillqasqam kanku, wañusqataq qhipakunku.
Huk llaveqa manam chayta tikranchu; uyarichiqpa permisonllam tikran (chaymanta
`WLM_PERMITTED=<codes>` nisqata churay).

## Qhipa kaq kamachiykuna, astawan suyukunamantaq maymanta hamun?

13 suyukunapi, qhipa kaq versionkunaqa oficial publicadormanta hamun: Australia, Austria, España, Japón, Francia, Países Bajos, Eslovaquia, Brasil, Reino Unido, Nueva Zelanda, Costa Rica, Albania hinaspa Trinidad y Tobago. `get_legislation_provision`, `get_legislation_text` utaq `get_legislation_toc` nisqaman `date`-ta qoy; kutichiyqa versionta, kallpachasqa kasqan p'unchawkunatapas sutinchan. Nueva Zelandaqa kikiykip mana qullqiyuq llaveykita necesitan (KEYS.md qhaway). Albania hinaspa Trinidad y Tobagoqa snapshotkunata waqaychanku, chayrayku qhipaman tikrayqa mana kayninpas atikunmi. Astawan llapan hukkunapi, qhipa kaq versionkunaqa Lexifinamanta hamun.

[Lexifina](https://github.com/lexifina/global-law) 200 suyukunap kamachiyninta git historia hina waqaychan: sapa tikraymi chay p'unchawmanta qallarisqa kasqanman hina commit-pi qillqasqa. Fontes chaymanta ñawinchan Lexifinap mana qullqiyuq hosted servidorninwan. Iskay llamk'anamantam chaymanta llamk'achin: `get_law_on_date` (huk kamachiy pasaq p'unchawpi kasqanman hina, pasaq p'unchawpipas, chaywanmi tikrachisqa kamachiypas) hinaspa `get_law_history` (huk kamachiy tikrachisqa llapan leykuna, utaq iskay p'unchawkunap chawpinpi palabra palabralla tikrakuy). Fontesqa 86 aswan suyukunatapas kaymanta ñawinchan, kamachikuykunallam (kayhina: Ghana, Kenya, Sri Lanka, Kazakhstan, Russia, South Korea, Belgium, Lithuania, Ukraine, Malaysia, Thailand, Saudi Arabia). Kaykunaqa 130 kawsaq oficial chayasqa adaptadorkunamanta aparte, sapa suyupa chayasqanqa ancha hukniraqmi (Kenyap nacional recordninqa 9 kamachiyllam qawan). India Actinkunapas Lexifinap recordninmantam hamun, India Code-pa términosninqa automatizado yaykuyta mana chaskinchu; Corte Suprema taripayninkunaqa kawsaqmi.

Lexifinaqa manam oficial publicadorchu, recordninpas manam kawsaqchu: sapa kutilla suyukunata chiqnichin. Sapa kutichiypi fuententa sutichan, oficial publicadorpa páginanmanta linkinta qun, chaypas imatachus recordnin hayk'aq kasqanmanta willan.

Lexifina yuyaynin: oficial qillqakunaqa manam copyrightpichu kanku, chayrayku wakin suyukunapi sitionkunata copin, chaykunapa términosninkunaqa Fontesta mana llamk'achiyta atichinchu. Fontesqa kikin tapukusqankunapi sapa fuentepa qillqasqa términosninkunata rate limitkunatam respetan; Lexifinawan chayamuqkunaqa Lexifinap kikin yuyaynin, suyu suyumanta repositorionkunapi waqaychasqa. Wakin ch'usaqmi (Kenyap editorninqa: CC BY-NC). Tapukuykikunap simikunan, citacionkunan hinaspa p'unchawkunan kaykunapaq Lexifinap servidorninman chayan. Wañuchinaykipaq `WLM_LEXIFINA=0` churay. Mana qullqiyuq servidorqa huk minutupi 60 llamadata, huk p'unchawpi 10,000 llamadata chaskin, huk internet direccionpi; mana key nitaq cuenta. Fontesqa manam Lexifinawan tinkisqachu.

## Imataq computadoraymanta lluqsin?

Maskasqaykikunaqa maskasqa pukyullamanmi rinku (Lexifinap llamk'anakunapaq, suyukunapaqpas: Lexifinap servidorninmanmi). Fontesqa manam base de datosta waqaychanchu,
manataq cuentata necesitanchu.

Pukyukunamanta hawa, Fontesqa p'unchawpi huk kutita PyPI nisqata aswan musuq versión kasqanta
tapun (`FONTES_NO_UPDATE_CHECK=1` nisqawan wañuchiy). Llamk'achiy yupaykunaqa wañusqam qam
hap'ichinaykikama, pantay willakuytaq rikusqayki, ari nisqayki qhipallam kachakun. IA
aplicacionniykiqa rimanakuyniykitam rikun kikin condicionninkunaman hina.

Llapan sut'inchaykuna: [PRIVACY.md](PRIVACY.md).

## Kayqa asesoramiento jurídicochu?

Manam. Fontesqa maskana llamk'anam. Qillqakunatam tarin; manam willasunkichu casoykipaq ima
niyta munasqankuta, llamk'achiytaq manam pipas abogado–cliente kaqninta ruwanchu. IA
aplicacionqa huk qillqata pantaspa ñawinchanmanmi, chayrayku manaraq confiakuchkaspa llapan
taripayta utaq disposiciónta ñawinchay. Asesoramientopaqqa, tapukuyniyki paqarimusqan
cheqaspi calificado abogadota tapuy.

## Pitaq waqaychan? Llamk'achkanqachu?

Huk runalla: Yüce Karapazar. Fontespa qhipanpiqa manam empresa kanchu, manam yanapakuy
contrato kanchu, manataq servicio nivel prometekuy kanchu. Manam servicios jurídicos
qukunchu.

Pukyukunaqa p'unchawpi huk kutitam qhawasqa kanku, kutichiykunataq
[imayna kasqan raphipi](https://ykarapazar.github.io/fontes/status/?lang=qu) uyarichisqa.
Taripana wasikunap, gobiernop web sitionkunaqa mana willaspam tikrakunku, chayrayku huk
pukyuqa mayqin pachapipas p'akikunmanmi. Manam garantía kanchu mayqin pukyupas, nitaq Fontes
kikinpas, llamk'achkananpaq. Fontesqa "kasqanman hina" (as is) qusqam, mana garantíayuq
([LICENSE](../../../LICENSE) nisqap 7, 8 kaq seccionninkuna).

## Huk qillqa pantasqam, mana musuqchasqachu, utaq huk pukyu p'akisqam. Imaynatataq willayman?

- "Broken or wrong source" formulariowan huk issueta kichay:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Niy mayqin jurisdicción, imata
  tapurqanki, imata chaskirqanki, allin qillqata rikuchiq oficial raphitapas.
- Utaq IA aplicacionniykita "Fontesmanta huk pantayta willay" nispa mañay (utaq
  `fontes report-bug` nisqata purichiy). Manaraq imapas kachakuchkaptinmi willakuyta rikunki.
- Utaq fontesmcp@proton.me nisqaman qillqay.

Ama huk willakuypi clientekunap datonkunata utaq pakasqa (confidencial) hechokunata churaychu.

**Pukyukunamanta hukninta purichinki chayqa** imapas mana allin kaptin (condicionniyki,
robots.txt nisqayki, rate limit nisqayki), fontesmcp@proton.me nisqaman qillqay. Pukyuqa
allichasqam kanqa utaq wañuchisqam.

## Imapitaq Fontes huk alojado (hosted) derecho maskana llamk'anakunamanta hukniray?

- **Computadoraykipim purin.** Manam Fontes servidor kanchu, manataq cuenta. Chaymi niyta
  munan local MCP servidorta qallarichiyta atiq aplicacionkunallapim llamk'an (Claude Desktop,
  ChatGPT desktop app, Codex, Cursor, VS Code, chay hinakunapi), manam alojado conectorkunallata chaskiq web
  aplicacionkunallapichu.
- **Manam base de datosniyuqchu.** Sapa maskaymi uyarichiqpa kikin web sitionman utaq APInman
  kawsaqta rin, chayrayku kutichiykunaqa pukyu hina musuqmi, maskaypa allin kayninpas pukyup
  kikinmi. Manam akllasqa índice patapi semántico maskay kanchu.
- **Manam llamk'achiy limiteta churanchu.** Fontesqa manam killapi waqyay limiteyuqchu. Sapa
  web sitioman mañakuyninkunata t'aqan, wakin pukyukunataq hayk'a utqaylla utaq hayk'a kuti
  tapusqa kanankuta limitanku.
- **Open sourcem.** Sapa adaptadorta ñawinchayta atinki, sapa qillqa maymanta hamusqantapas
  sut'inta rikunki.
- **Manam vendedor qhipanpi kanchu.** Mana contrato, mana yanapakuy mesa, mana uptime
  prometekuy ("Pitaq waqaychan?" qhaway).

## Mayqin aplicacionkunawan, sistemakunawantaq llamk'an?

Local (stdio) servidorta purichiyta atiq mayqin MCP aplicacionpas, kayhina: Claude Desktop,
Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio,
Cline. Fontesqa macOS, Windows, Linux nisqakunapim purin, uv purisqan maypipas (Python 3.13+).
Macpi utaq Windows PCpi huk clickllawan instaladormi Claude Desktop, Codex (hinallataq ChatGPT desktop app), Claude Code, Cursor, VS Code,
Windsurf, Gemini CLI, Zed, LM Studio, Cline nisqakunata huk kutillapi churan. Sapa aplicacionpaq ruraykuna: [INSTALL.md](INSTALL.md).

## Codigota yapayta atiymanchu?

Kunanqa manam. Issuekuna, pukyukunamanta willakuykuna, jurisdicción mañakuykunapas allinmi
chaskisqa. [CONTRIBUTING.md](../../../CONTRIBUTING.md) qhaway.
