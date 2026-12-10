> Hii ni tafsiri iliyosaidiwa na mashine. Toleo la Kiingereza ndilo lenye mamlaka.

# Fontes: maswali na majibu

## Fontes ni nini?

Ni seva ya MCP ya bure, yenye chanzo wazi (Apache 2.0). Inaruhusu programu yoyote inayozungumza Model Context Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI na nyingine) kutafuta maamuzi ya mahakama na sheria moja kwa moja kwenye tovuti za mahakama na serikali katika mamlaka 130 na mahakama za kimataifa (adapter 130), pamoja na nchi 86 zaidi kupitia rekodi ya Lexifina (angalia hapa chini). Kila matokeo yanataja chanzo chake na kuunganisha kwenye asili.

## Je, maandishi ni rasmi?

Mengi ni rasmi, lakini si yote.

- Vyanzo vingi vinaendeshwa na mahakama, wizara au gazeti rasmi.
- Baadhi ya maandishi yaliyounganishwa yanachapishwa na serikali lakini yanasemwa wazi kuwa si rasmi: gazeti rasmi pekee ndilo halisi.
- Vyanzo vichache si tovuti za serikali kabisa (kwa mfano LexiVox, LawPhil, Maqam, Wikisource).

Fontes huongeza notisi ya "Unofficial source" kwa kila jibu linalotoka kwenye chanzo kama hicho. Kabla ya kutaja chochote, angalia chapisho rasmi. [Jedwali la ufikiaji](README.md#ufikiaji) kwenye README na `list_jurisdictions` vinataja chanzo kwa kila mamlaka.

## Inafikia mamlaka zipi, na kwa kiasi gani?

Adapter 130: nchi 113 wanachama wa UN, Hong Kong, Kosovo, Palestina, Taiwan, DIFC Courts, mahakama za majimbo ya Marekani na mahakama na vyombo 11 vya kimataifa (kama Mahakama ya Ulaya ya Haki za Binadamu, EU, ICJ na WTO).

Ufikiaji unatofautiana sana. Kwa kanuni kali (maamuzi ya mahakama kuu ya jumla, au katiba na sheria kuu, zikifikiwa kikamilifu), mamlaka 72 kati ya 130 zinahesabiwa kuwa zimefikiwa. [COVERAGE.md](../../COVERAGE.md) inaorodhesha, kwa kila mamlaka, kile Fontes inachofikia, kisichofikia, na kwa nini.

## Je, nahitaji ufunguo wa API?

Kwa karibu kila mamlaka, hapana. Baadhi ya vyanzo vinahitaji ufunguo wa bure: angalia [KEYS.md](KEYS.md).

- **Ufaransa:** ndiyo. Ufaransa imezimwa hadi uweke `WLM_FR_PISTE_CLIENT_ID` na `WLM_FR_PISTE_CLIENT_SECRET`. Hizi zinatoka kwenye akaunti ya bure ya PISTE (piste.gouv.fr) yenye programu iliyojiandikisha kwa Judilibre na Légifrance.
- **Marekani:** si lazima. Utafutaji wa maamuzi unafanya kazi bila ufunguo, lakini ufunguo wa onyesho wa pamoja unaruhusu takriban utafutaji 10 tu kwa siku kwa kila anwani ya IP. Ufunguo wa bure wa api.data.gov katika `WLM_US_GOVINFO_KEY` unaiongeza.
- **Mahakama za majimbo ya Marekani:** kwa sehemu. Maoni ya mahakama kuu na za rufaa za majimbo (`us-states`) yanatoka CourtListener baada ya kuweka `WLM_US_COURTLISTENER_KEY` kwa tokeni yako ya bure ya API. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, District of Columbia, Colorado, Connecticut, Ohio, Wyoming na Delaware vinasomwa moja kwa moja kutoka tovuti za mahakama, na maamuzi ya zamani yanatoka rekodi ya Lexifina, bila ufunguo. CourtListener inaendeshwa na shirika lisilo la faida Free Law Project; si chanzo rasmi, na kila jibu linasema hivyo.
- **New Zealand:** si lazima. Bila ufunguo, sheria za New Zealand bado zinajibu kutoka rekodi ya Lexifina, kama hapo awali. Kwa `WLM_NZ_LEGISLATION_KEY` (ufunguo wako wa bure kutoka Ofisi ya Mshauri wa Sheria wa Bunge, kwa barua pepe kwa contact@pco.govt.nz), Fontes inazisoma kutoka legislation.govt.nz. Ufunguo ni wako binafsi na unatumwa kwa tovuti hiyo na API yake pekee.
- **Maamuzi ya mahakama ya New Zealand:** si lazima. Kwa `WLM_NZ_OPENLAW_KEY` (ufunguo wako wa bure kutoka https://www.openlaw.nz/api-key), Fontes inaweza kutafuta na kusoma maamuzi ya mahakama ya New Zealand kutoka OpenLaw NZ. Masharti ya OpenLaw yanatumika, matumizi ni yasiyo ya kibiashara, na chanzo si rasmi. Nakala inaishia Januari 2024 (rufaa za ACC za District Court: Agosti 2019). Ufunguo unatumwa kwa api.openlaw.nz pekee.
- **Sheria za New York:** si lazima. New York inahitaji ufunguo wako mwenyewe wa bure kutoka tovuti ya Open Legislation ya Seneti ya NY (legislation.nysenate.gov). Ukiuweka kama `WLM_US_NY_KEY`, Fontes inasoma sheria za New York kutoka tovuti hiyo; bila huo bado zinajibu kutoka rekodi ya Lexifina. Ufunguo unatumwa kwenye anwani ya wavuti kwa legislation.nysenate.gov, njia pekee ya API iliyoandikwa, na hakuna mahali pengine. Msimamizi wa Fontes alisoma ukurasa wa masharti wa New York tarehe 2026-12-02 na hakupata kizuizi cha matumizi haya.

Weka hizi kama vigeu vya mazingira kwa seva ya Fontes kwenye mipangilio ya MCP ya programu yako. Visakinishi vinakuuliza baada ya kusakinisha, na kizindua chao cha **Add or change keys** kinavibadilisha baadaye.

Kwa kando, vyanzo vichache vinasema kwenye masharti yao kwamba ufikiaji wa kiotomatiki unahitaji ruhusa ya mchapishaji. Vimealamishwa OFF na vinabaki hivyo. Ufunguo haubadilishi hilo; ruhusa ya mchapishaji pekee ndiyo (kisha weka `WLM_PERMITTED=<codes>`).

## Matoleo ya zamani na nchi za ziada zinatoka wapi?

Katika nchi 13, matoleo ya zamani yanatoka kwa mchapishaji rasmi: Australia, Austria, Uhispania, Japani, Ufaransa, Uholanzi, Slovakia, Brazili, Uingereza, New Zealand, Costa Rica, Albania na Trinidad na Tobago. Weka `date` kwenye `get_legislation_provision`, `get_legislation_text` au `get_legislation_toc`; jibu linataja toleo na tarehe lilipokuwa linatumika. New Zealand inahitaji ufunguo wako wa bure (tazama KEYS.md). Albania na Trinidad na Tobago zinahifadhi nakala za hali ya wakati fulani, kwa hiyo marekebisho ya baadaye yanaweza kukosekana. Kwingineko, matoleo ya zamani yanatoka Lexifina.

Kutoka [Lexifina](https://github.com/lexifina/global-law), inayohifadhi sheria za nchi takriban 200 kama historia ya git: kila mabadiliko ni commit yenye tarehe ya siku yalipoanza kutumika. Fontes inaisoma kupitia seva ya bure inayoendeshwa na Lexifina. Zana mbili zinaitumia: `get_law_on_date` (kifungu kama kilivyokuwa kinatumika kwa tarehe, pia zamani, pamoja na sheria iliyokibadilisha mara ya mwisho) na `get_law_history` (kila sheria iliyobadilisha kifungu, au mabadiliko neno kwa neno kati ya tarehe mbili). Fontes pia inasoma nchi na maeneo 86 zaidi kwa njia hii, kwa sheria pekee (kwa mfano Ghana, Kenya, Sri Lanka, Kazakistani, Urusi, Korea Kusini, Ubelgiji, Lithuania, Ukraine, Malaysia, Thailand na Saudi Arabia). Hizi ziko tofauti na adapter 130 zenye ufikiaji rasmi wa moja kwa moja, na ufikiaji wa kila nchi unatofautiana sana (rekodi ya kitaifa ya Kenya ina sheria 9). Sheria za India nazo zinatoka rekodi ya Lexifina, kwa sababu masharti ya India Code yanazuia ufikiaji wa kiotomatiki; maamuzi ya Mahakama yake ya Juu yanasomwa moja kwa moja.

Lexifina si mchapishaji rasmi, na rekodi yake si ya moja kwa moja: Lexifina inakagua kila nchi mara kwa mara, kwa hiyo rekodi inaweza kuwa nyuma kwa siku au wiki. Kila jibu linataja Lexifina kama chanzo, linaunganisha ukurasa wa mchapishaji rasmi, na linasema rekodi inafikia wapi.

Lexifina inaona kwamba maandishi rasmi ya kisheria hayalindwi na hakimiliki, kwa hiyo katika baadhi ya nchi hunakili tovuti ambazo masharti yake yanamzuia Fontes kuzitumia. Fontes hufuata masharti ya maandishi na viwango vya kikomo cha maombi vya kila chanzo kwa kila kitu inachokipata yenyewe; kinachokuja kupitia Lexifina hufuata uamuzi wa Lexifina mwenyewe, uliorekodiwa kwa kila nchi katika hazina zake. Baadhi yanazuia matumizi (mchapishaji wa Kenya: CC BY-NC). Maneno yako ya utafutaji, manukuu na tarehe huenda kwa seva ya Lexifina kwa haya. Weka `WLM_LEXIFINA=0` ili kuzima. Seva ya bure inaruhusu simu 60 kwa dakika na 10,000 kwa siku kwa kila anwani ya intaneti; bila ufunguo wala akaunti. Fontes haihusiani na Lexifina.

## Nini kinatoka kwenye kompyuta yangu?

Utafutaji wako unaenda tu kwenye chanzo kinachotafutwa (kwa zana na nchi za Lexifina, ni seva ya Lexifina). Fontes haihifadhi hifadhidata na haihitaji akaunti.

Mbali na vyanzo, Fontes inauliza PyPI mara moja kwa siku kama kuna toleo jipya (izime kwa `FONTES_NO_UPDATE_CHECK=1`). Idadi za matumizi zimezimwa isipokuwa uziwashe, na ripoti ya hitilafu inatumwa tu baada ya kuiona na kuithibitisha. Programu yako ya AI inaona mazungumzo yako chini ya masharti yake yenyewe.

Maelezo kamili: [PRIVACY.md](PRIVACY.md).

## Je, hii ni ushauri wa kisheria?

Hapana. Fontes ni zana ya utafiti. Inatafuta maandishi; haikuambii yanamaanisha nini kwa kesi yako, na kutumia Fontes hakuanzishi uhusiano wa wakili na mteja na mtu yeyote. Programu ya AI inaweza kusoma maandishi vibaya, kwa hiyo soma uamuzi au kifungu kizima kabla ya kukitegemea. Kwa ushauri, muulize wakili aliyehitimu mahali swali lako linapotokea.

## Nani anaiendesha? Itaendelea kufanya kazi?

Mtu mmoja: Yüce Karapazar. Hakuna kampuni nyuma ya Fontes, hakuna mkataba wa msaada wala ahadi ya kiwango cha huduma. Hakutolewi huduma za kisheria.

Vyanzo vinakaguliwa mara moja kwa siku, na matokeo yanachapishwa kwenye [ukurasa wa hali](https://ykarapazar.github.io/fontes/status/). Tovuti za mahakama na serikali hubadilika bila taarifa, kwa hiyo chanzo kinaweza kuvunjika wakati wowote. Hakuna dhamana kwamba chanzo chochote, au Fontes yenyewe, itaendelea kufanya kazi. Fontes inatolewa "kama ilivyo", bila dhamana (vifungu 7 na 8 vya [LICENSE](../../../LICENSE)).

## Maandishi ni mabaya, yamepitwa na wakati au chanzo kimevunjika. Nifanyeje kuripoti?

- Fungua suala kwa fomu ya "Broken or wrong source": <https://github.com/ykarapazar/fontes/issues/new/choose>. Sema ni mamlaka gani, ulichouliza, ulichopata, na ukurasa rasmi unaoonyesha maandishi sahihi.
- Au muulize programu yako ya AI "report a Fontes bug" (au endesha `fontes report-bug`). Unaona ripoti kabla ya kutumwa chochote.
- Au tuma barua pepe kwa fontesmcp@proton.me.

Usijumuishe maelezo ya wateja au mambo ya siri kwenye ripoti.

**Ikiwa unaendesha mojawapo ya vyanzo** na kuna kitu kibaya (masharti yako, robots.txt yako, mipaka yako ya maombi), tuma barua pepe kwa fontesmcp@proton.me. Chanzo kitarekebishwa au kuzimwa.

## Fontes inatofautianaje na zana za utafiti wa sheria zinazohudumiwa?

- **Inaendeshwa kwenye kompyuta yako.** Hakuna seva ya Fontes wala akaunti. Hilo pia linamaanisha inafanya kazi tu katika programu zinazoweza kuanzisha seva ya MCP ya ndani (Claude Desktop, programu ya eneo-kazi ya ChatGPT, Codex, Cursor, VS Code na zinazofanana), si katika programu za mtandaoni pekee zinazokubali viunganishi vilivyohudumiwa tu.
- **Haina hifadhidata.** Kila utafutaji unaenda moja kwa moja kwenye tovuti au API ya mchapishaji, kwa hiyo matokeo ni ya sasa kama chanzo chenyewe, na ubora wa utafutaji ni wa chanzo. Hakuna utafutaji wa kimaana kwenye faharasa iliyochaguliwa.
- **Haiweki kikomo cha matumizi.** Fontes haina kikomo cha simu kwa mwezi. Inapanga maombi yake kwa kila tovuti, na baadhi ya vyanzo vinaweka kikomo cha kasi au mara ngapi vinaweza kuulizwa.
- **Ni chanzo wazi.** Unaweza kusoma kila adapter na kuona hasa kila maandishi yanatoka wapi.
- **Hakuna muuzaji nyuma yake.** Hakuna mkataba, dawati la msaada wala ahadi ya muda wa kufanya kazi (angalia "Nani anaiendesha?").

## Inafanya kazi na programu na mifumo gani?

Programu yoyote ya MCP inayoweza kuendesha seva ya ndani (stdio), kwa mfano Claude Desktop, Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio na Cline. Fontes inafanya kazi kwenye macOS, Windows na Linux, popote uv inapofanya kazi (Python 3.13+). Programu nyingi zinahitaji amri moja au ingizo moja la mipangilio, na Claude Desktop inakubali faili la `.mcpb` linalobofya mara mbili. Kwenye Mac au Windows PC, kisakinishi cha kubofya mara moja kinasanidi Claude Desktop, Codex (na programu ya eneo-kazi ya ChatGPT), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio na Cline kwa mara moja. Hatua za kila programu: [INSTALL.md](INSTALL.md).

## Naweza kuchangia msimbo?

Si kwa sasa. Masuala, ripoti za vyanzo na maombi ya mamlaka yanakaribishwa. Angalia [CONTRIBUTING.md](../../../CONTRIBUTING.md).
