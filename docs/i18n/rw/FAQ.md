> Iyi ni inyandiko yahinduwe hifashishijwe imashini. Inyandiko y'Icyongereza ni yo ifite agaciro.

# Fontes: ibibazo n'ibisubizo

## Fontes ni iki?

Ni seriveri MCP y'ubuntu ifite kode ifunguye (Apache 2.0). Ituma porogaramu iyo ari yo yose ivuga Model
Context Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI n'izindi) ishakisha ibyemezo by'inkiko
n'amategeko ako kanya ku mbuga z'inkiko n'iza Leta, mu mafasi y'ubutabera 130 no mu nkiko
mpuzamahanga, kandi mu bihugu 86 by'inyongera binyuze mu ibaruramakuru rya Lexifina (reba hepfo). Buri gisubizo kivuga inkomoko yacyo kandi gifite ihuza rijya ku nyandiko
y'umwimerere.

## Inyandiko ni iza Leta?

Akenshi yego, ariko si buri gihe.

- Inkomoko nyinshi zicungwa n'urukiko, minisiteri cyangwa igazeti ya Leta.
- Inyandiko zimwe zivuguruye zitangazwa na Leta, ariko zivuga ku mugaragaro ko atari iza Leta zemewe:
  igazeti ya Leta ni yo yonyine yemewe.
- Inkomoko zimwe si imbuga za Leta na gato (urugero LexiVox, LawPhil, Maqam, Wikisource).

Fontes yongera itangazo "Inkomoko itari iya Leta" kuri buri gisubizo kivuye kuri imwe muri izo nkomoko.
Mbere yo kuvuga (cite) ikintu icyo ari cyo cyose, genzura inyandiko yatangajwe na Leta. Imbonerahamwe
y'ibyo igeraho iri muri [README](README.md#ibyo-igeraho) na `list_jurisdictions` bivuga inkomoko ya buri
fasi y'ubutabera.

## Igera ku yahe mafasi y'ubutabera, kandi ku rugero rungana iki?

Adapter 130: ibihugu 113 binyamuryango bya Loni, Hong Kong, Kosovo, Palesitina, Taiwan, Inkiko za DIFC, inkiko za Leta zigize Leta Zunze Ubumwe za Amerika n'inkiko n'inzego mpuzamahanga 11 (nk'Urukiko rw'u Burayi rw'Uburenganzira bwa Muntu, Umuryango w'u
Burayi, ICJ na WTO).

Ibyo igeraho biratandukanye cyane. Hakurikijwe igipimo gikomeye (imanza zibanziriza z'urukiko rukuru
rusanzwe, cyangwa Itegeko Nshinga n'amategeko y'ibanze, bigerwaho byuzuye), 72 muri 130 zibarwa ko
zigerwaho. [COVERAGE.md](../../COVERAGE.md) (mu Cyongereza) ivuga, kuri buri fasi y'ubutabera, ibyo Fontes
igeraho, ibyo itageraho, n'impamvu.

## Nkeneye urufunguzo rwa API?

Ku mafasi y'ubutabera hafi ya yose, oya. Inkomoko zimwe zikenera urufunguzo rw'ubuntu: reba
[KEYS.md](KEYS.md).

- **U Bufaransa:** yego. U Bufaransa burafunze kugeza ushyizeho `WLM_FR_PISTE_CLIENT_ID` na
  `WLM_FR_PISTE_CLIENT_SECRET`. Biva kuri konti ya PISTE y'ubuntu (piste.gouv.fr) na porogaramu
  yiyandikishije kuri Judilibre na Légifrance.
- **Leta Zunze Ubumwe za Amerika:** si itegeko. Gushakisha imanza bikora nta rufunguzo, ariko urufunguzo
  rwa demo rusangiwe rwemera gusa ishakisha rigera ku 10 ku munsi kuri buri aderesi IP. Urufunguzo
  rw'ubuntu rwa api.data.gov muri `WLM_US_GOVINFO_KEY` ruzamura uwo mubare ntarengwa.
- **Inkiko za Leta zigize Leta Zunze Ubumwe za Amerika:** igice gusa. Imanza z'inkiko nkuru n'iz'ubujurire z'Ibihugu (`us-states`) ziva kuri CourtListener nushyiraho `WLM_US_COURTLISTENER_KEY` ukoresheje API token yawe bwite y'ubuntu. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, Akarere ka Columbia, Colorado, Connecticut, Ohio, Wyoming na Delaware zisomwa mu buryo butaziguye ku mbuga z'inkiko, naho imanza za kera ziva mu ibaruramakuru rya Lexifina, nta rufunguzo. CourtListener iyoborwa n'umuryango udaharanira indonke Free Law Project; si inkomoko y'ubuyobozi, kandi buri gisubizo kibivuga.
- **Nyuzelande:** ni ihitamo. Nta rufunguzo, amategeko ya Nyuzelande asubiza nk'uko byari bisanzwe, mu ibaruramakuru rya Lexifina. Hamwe na `WLM_NZ_LEGISLATION_KEY` (urufunguzo rwawe rw'ubuntu ruva kuri New Zealand Parliamentary Counsel Office, binyuze kuri imeyili contact@pco.govt.nz), Fontes iyisoma kuri legislation.govt.nz. Urufunguzo ni urwawe bwite kandi rwoherezwa gusa kuri urwo rubuga na API yarwo.
- **Nyuzelande, imanza z'inkiko:** ni ihitamo. Hamwe na `WLM_NZ_OPENLAW_KEY` (urufunguzo rwawe rw'ubuntu ruva kuri https://www.openlaw.nz/api-key), Fontes ishobora gushakisha no gusoma imanza z'inkiko za Nyuzelande ziva kuri OpenLaw NZ. Amategeko ya OpenLaw arakurikizwa, gukoresha ntibigamije ubucuruzi, kandi isoko ntiyemewe n'ubutegetsi. Kopi irangira mu Mutarama 2024 (ubujurire bwa ACC mu Rukiko rw'Akarere: Kanama 2019). Urufunguzo ruhererekanywa gusa kuri api.openlaw.nz.
- **Amategeko ya New York:** ntabwo ari ngombwa. New York ikeneye urufunguzo rwawe rw'ubuntu ku rubuga rwa NY Senate Open Legislation (legislation.nysenate.gov). Rishyire nka `WLM_US_NY_KEY` maze Fontes isome amategeko ya New York kuri urwo rubuga; rutaboneka, akomeza gusubizwa n'inyandiko ya Lexifina. Urufunguzo rwoherezwa mu aderesi y'urubuga rujya kuri legislation.nysenate.gov, ari yo nzira yonyine API yanditse, kandi ntiruzoherezwa ahandi hose. Umubungabunga wa Fontes yasomye urupapuro rw'amabwiriza ya New York ku wa 2026-12-02 ntiyasanga hari ikibuza iyi koreshwa.

Zishyireho nk'environment variables za seriveri ya Fontes mu igenamiterere rya MCP rya porogaramu yawe.
Porogaramu zo gushyiraho zirazigusaba nyuma yo gushyiraho, kandi **Ongeraho cyangwa uhindure
imfunguzo** zazo zirazihindura nyuma.

Uretse ibyo, inkomoko zimwe zivuga mu mabwiriza yazo ko kwinjira mu buryo bwikora bisaba uruhushya
rw'uyitangaza. Zanditseho OFF kandi zikomeza gufunga. Urufunguzo ntiruhindura ibyo; uruhushya
rw'uyitangaza ni rwo rwonyine rubihindura (hanyuma ushyireho `WLM_PERMITTED=<codes>`).

## Amateka ya kera n'ibihugu by'inyongera biturutse he?

Mu bihugu 13, verisiyo za kera ziva ku utangaza wemewe: Ositaraliya, Otirishiya, Esipanye, Ubuyapani, Ubufaransa, Ubuholandi, Silovakiya, Burezile, Ubwongereza, Nyuzelande, Kosta Rika, Alubaniya na Tirinidadi na Tobago. Shyiramo `date` muri `get_legislation_provision`, `get_legislation_text` cyangwa `get_legislation_toc`; igisubizo kivuga verisiyo n'amatariki yari ikurikizwa. Nyuzelande ikeneye urufunguzo rwawe rw'ubuntu (reba KEYS.md). Alubaniya na Tirinidadi na Tobago bibika kopi z'inyandiko ku matariki amwe, bityo ivugurura rya nyuma rishobora kubura. Ahandi hose, verisiyo za kera ziva kuri Lexifina.

Biturutse kuri [Lexifina](https://github.com/lexifina/global-law), ibika amategeko y'ibihugu hafi 200 nk'amateka ya git: buri mpinduka ni commit yanditswe ku itariki yatangiyeho gukurikizwa. Fontes iyasoma binyuze kuri seriveri y'ubuntu ya Lexifina. Ibikoresho bibiri bikoresha iyo serivisi: `get_law_on_date` (ingingo uko yari imeze ku itariki, no mu bihe byashize, n'itegeko riheruka kuyihindura) na `get_law_history` (amategeko yose yahinduye ingingo, cyangwa impinduka y'ijambo ku rindi hagati y'amatariki abiri). Fontes isoma kandi ibihugu 86 by'inyongera muri ubu buryo, ku mategeko gusa (urugero Ghana, Kenya, Sri Lanka, Kazakhstan, Russia, South Korea, Belgium, Lithuania, Ukraine, Malaysia, Thailand na Saudi Arabia). Byitandukanya n'amafasi 130 y'ubutabera afite ibyo akurikirana ku nkomoko za Leta zibaho, kandi ibyo buri gihugu gifite biratandukana cyane (ibaruramakuru ry'igihugu cya Kenya rifite amategeko 9). Amategeko y'u Buhinde nayo aturuka ku ibaruramakuru rya Lexifina, kuko amabwiriza ya India Code abuza ikoreshwa ryikora nta ruhushya; imanza z'Urukiko rw'Ikirenga rwarwo ziboneka ako kanya.

Lexifina ntiyo itangaza wemewe, kandi ibaruramakuru ryayo ntiribaho ako kanya: Lexifina isuzuma buri gihugu rimwe na rimwe. Buri gisubizo kivuga Lexifina nk'inkomoko, kigatanga ihuza ry'urubuga rw'utangaza wemewe, kandi kikavuga uko ibaruramakuru rigera kure.

Lexifina ifata ko inyandiko z'amategeko ya Leta zitarinzwe n'uburenganzira bw'umuhimbyi (copyright), bityo mu bihugu bimwe ikopera imbuga z'ibyo amabwiriza yanditse abuza Fontes kuzikoresha. Fontes yubahiriza amabwiriza yanditse n'imbibi z'ibisabwa za buri nkomoko ku byo yikurira yo ubwayo; ibinyura muri Lexifina bikurikiza ibyemezo bwite bya Lexifina, byanditswe igihugu ku kindi. Bimwe bigabanya ikoreshwa (utangaza w'u Kenya afite CC BY-NC). Amagambo yawe yo gushakisha, ivugwa ry'ingingo n'amatariki bijya kuri seriveri ya Lexifina kuri ibyo. Kubihagarika, shyiraho `WLM_LEXIFINA=0`. Seriveri y'ubuntu yemerera ihamagara 60 ku munota na 10,000 ku munsi kuri buri aderesi ya internet; nta rufunguzo cyangwa konti. Fontes nta sano ifitanye na Lexifina.

## Ni iki kiva kuri mudasobwa yanjye?

Ibyo ushakisha bijya gusa ku nkomoko irimo gushakishwamo (ku bikoresho n'ibihugu bya Lexifina, ni kuri seriveri ya Lexifina). Fontes ntibika ububiko bw'amakuru kandi
ntikenera konti.

Uretse inkomoko, Fontes ibaza PyPI rimwe ku munsi niba hari verisiyo nshya (bihagarike ukoresheje
`FONTES_NO_UPDATE_CHECK=1`). Imibare y'ikoreshwa irafunze keretse uyifunguye, kandi raporo y'ikosa
yoherezwa gusa umaze kuyibona no kuyemeza. Porogaramu yawe ya AI ibona ikiganiro cyawe hakurikijwe
amabwiriza yayo bwite.

Ibisobanuro byose: [PRIVACY.md](PRIVACY.md).

## Iyi ni inama mu by'amategeko?

Oya. Fontes ni igikoresho cy'ubushakashatsi. Izana inyandiko; ntikubwira icyo zisobanuye ku kibazo cyawe,
kandi kuyikoresha ntibitera umubano w'umunyamategeko n'umukiliya n'uwo ari we wese. Porogaramu ya AI
ishobora gusoma inyandiko nabi, bityo soma icyemezo cyose cyangwa ingingo yose mbere yo kuyishingiraho.
Ku nama, baza umunyamategeko wemewe aho ikibazo cyawe kiri.

## Ni nde uyicunga? Izakomeza gukora?

Umuntu umwe: Yüce Karapazar. Nta sosiyete iri inyuma ya Fontes, nta masezerano y'ubufasha, kandi nta
masezerano y'urwego rwa serivisi. Nta serivisi z'amategeko zitangwa.

Inkomoko zigenzurwa rimwe ku munsi, kandi ibisubizo bitangazwa ku
[rupapuro rw'uko inkomoko zihagaze](https://ykarapazar.github.io/fontes/status/?lang=rw). Imbuga z'inkiko
n'iza Leta zihinduka nta nteguza, bityo inkomoko ishobora gupfa igihe icyo ari cyo cyose. Nta garanti ko
inkomoko iyo ari yo yose, cyangwa Fontes ubwayo, izakomeza gukora. Fontes itangwa "uko iri" ("as is"),
nta garanti (ibice bya 7 n'8 bya [LICENSE](../../../LICENSE)).

## Inyandiko ni mbi, ntigezweho, cyangwa inkomoko yarapfuye. Nabimenyekanisha nte?

- Fungura issue ukoresheje ifishi "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Vuga ifasi y'ubutabera, icyo wabajije, icyo
  wabonye, n'urupapuro rwa Leta rugaragaza inyandiko nyayo.
- Cyangwa usabe porogaramu yawe ya AI "gutangaza ikosa rya Fontes" (cyangwa ukore `fontes report-bug`).
  Ubona raporo mbere y'uko hagira ikintu cyoherezwa.
- Cyangwa wandikire fontesmcp@proton.me.

Ntugashyire amakuru y'abakiliya cyangwa ibintu by'ibanga muri raporo.

**Niba ari wowe ucunga imwe mu nkomoko** kandi hari ikitari cyo (amabwiriza yawe, robots.txt yawe,
umubare ntarengwa w'ibisabwa), andikira fontesmcp@proton.me. Inkomoko izakosorwa cyangwa ifungwe.

## Fontes itandukaniye he n'ibikoresho by'ubushakashatsi mu mategeko biri kuri seriveri z'abandi?

- **Ikorera kuri mudasobwa yawe.** Nta seriveri ya Fontes kandi nta konti. Ibyo binasobanura ko ikora
  gusa muri porogaramu zishobora gutangiza seriveri MCP iri kuri mudasobwa (Claude Desktop, porogaramu ya ChatGPT ya desktop, Codex, Cursor,
  VS Code n'izisa na zo), si muri porogaramu ziri kuri internet gusa zemera connectors ziri kuri seriveri
  gusa.
- **Nta bubiko bw'amakuru igira.** Buri shakisha rijya ako kanya ku rubuga cyangwa API by'utangaza ubwe,
  bityo ibisubizo bigezweho nk'uko inkomoko igezweho, kandi ubwiza bw'ishakisha ni ubw'inkomoko. Nta
  shakisha rishingiye ku busobanuro (semantic search) mu ishakiro ryateguwe.
- **Ntishyiraho umubare ntarengwa w'ikoreshwa.** Fontes nta mubare ntarengwa w'ihamagara ku kwezi igira.
  Itandukanya ubusabe yohereza kuri buri rubuga, kandi inkomoko zimwe zigabanya umuvuduko cyangwa inshuro
  zishobora kubazwa.
- **Ifite kode ifunguye.** Ushobora gusoma buri adapter ukabona neza aho buri nyandiko ituruka.
- **Nta mucuruzi uri inyuma yayo.** Nta masezerano, nta biro by'ubufasha, nta sezerano ry'uko izahora
  iboneka (reba "Ni nde uyicunga?").

## Ikora na porogaramu na sisitemu izihe?

Porogaramu iyo ari yo yose ya MCP ishobora gukoresha seriveri iri kuri mudasobwa (stdio), urugero Claude
Desktop, Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio na
Cline. Fontes ikora kuri macOS, Windows na Linux, aho uv ikora hose (Python 3.13+). Kuri Mac cyangwa PC ya Windows, porogaramu yo gushyiraho ukanze rimwe ishyiraho Claude Desktop, Codex (na porogaramu ya ChatGPT ya desktop), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio na Cline icyarimwe. Intambwe kuri buri porogaramu:
[INSTALL.md](INSTALL.md).

## Nshobora gutanga umusanzu wa kode?

Ubu oya. Issues, raporo ku nkomoko n'ibyifuzo by'amafasi y'ubutabera mashya birakirwa neza. Reba
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
