> Aistriúchán é seo a rinneadh le cúnamh ó mheaisín. Is é an leagan Béarla an leagan údarásach.

# Fontes: ceisteanna agus freagraí

## Cad é Fontes?

Freastalaí MCP saor in aisce, foinse oscailte (Apache 2.0). Ligeann sé d'aon aip a labhraíonn an
Model Context Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI agus aipeanna eile) breithiúnais
chúirte agus reachtaíocht a chuardach beo ar shuíomhanna gréasáin cúirteanna agus rialtais in 130
dlínse agus cúirt idirnáisiúnta, móide 86 tír eile trí thaifead Lexifina (féach thíos). Ainmníonn
gach toradh a fhoinse agus tá nasc chuig an mbunleagan ann.

## An bhfuil na téacsanna oifigiúil?

Den chuid is mó, ach ní i gcónaí.

- Ritheann cúirt, aireacht nó iris oifigiúil formhór na bhfoinsí.
- Foilsíonn rialtas roinnt téacsanna comhdhlúite ach tá siad neamhoifigiúil go sainráite: níl ach
  an iris oifigiúil barántúil.
- Ní suíomhanna rialtais ar chor ar bith iad roinnt bheag foinsí (mar shampla LexiVox, LawPhil,
  Maqam, Wikisource).

Cuireann Fontes fógra "Unofficial source" le gach freagra a thagann ó cheann díobh seo. Sula
ndéanann tú lua ar aon rud, seiceáil an foilseachán oifigiúil. Ainmníonn an tábla clúdaigh sa
[README](README.md#clúdach) agus `list_jurisdictions` an fhoinse do gach dlínse.

## Cé na dlínsí a chlúdaíonn sé, agus cé chomh maith?

130 oiriúnaitheoir: 113 ballstát de chuid na NA, Hong Cong, an Chosaiv, an Phalaistín, an Téaváin,
Cúirteanna DIFC, cúirteanna stáit na SA agus 11 chúirt agus chomhlacht idirnáisiúnta (amhail an Chúirt Eorpach um Chearta
an Duine, an AE, an ICJ agus an EDT).

Tá difríocht mhór sa chlúdach. Faoi riail dhian (fasaigh na príomhchúirte ginearálta, nó an
bunreacht agus na príomhachtanna, sroichte go hiomlán), áirítear 72 as an 130 mar chlúdaithe.
Liostaíonn [COVERAGE.md](COVERAGE.md), do gach dlínse, an méid a shroicheann Fontes, an méid nach
sroicheann sé, agus cén fáth.

## An dteastaíonn eochair API uaim?

Do bheagnach gach dlínse, ní theastaíonn. Teastaíonn eochair saor in aisce ó roinnt foinsí: féach
[KEYS.md](KEYS.md).

- **An Fhrainc:** teastaíonn. Tá an Fhrainc múchta go dtí go socraíonn tú
  `WLM_FR_PISTE_CLIENT_ID` agus `WLM_FR_PISTE_CLIENT_SECRET`. Tagann siad seo ó chuntas PISTE saor
  in aisce (piste.gouv.fr) le haip atá liostáilte le Judilibre agus Légifrance.
- **Na Stáit Aontaithe:** roghnach. Oibríonn cuardach cásdlí gan eochair, ach ní cheadaíonn an
  eochair taispeána chomhroinnte ach thart ar 10 gcuardach sa lá in aghaidh an tseolta IP. Ardaíonn
  eochair api.data.gov saor in aisce in `WLM_US_GOVINFO_KEY` é.
- **Cúirteanna stáit na SA:** go páirteach. Tuairimí ó chúirteanna uachtaracha agus achomhairc na stát (`us-states`) tagann ó CourtListener nuair a shocraíonn tú `WLM_US_COURTLISTENER_KEY` do chomhartha API saor in aisce féin. Léitear Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, Nua-Mheicsiceo, Rhode Island, Ceantar Columbia, Colorado, Connecticut, Ohio, Wyoming agus Delaware beo ó shuíomhanna na gcúirteanna, agus tagann cinntí níos sine ó thaifead Lexifina, gan eochair. Reáchtálann an eagraíocht neamhbhrabúis Free Law Project CourtListener; ní foinse oifigiúil é, agus deir gach freagra amhlaidh.
- **An Nua-Shéalainn:** roghnach. Gan eochair, freagraíonn reachtaíocht na Nua-Shéalainne fós as taifead Lexifina, mar a rinne sí roimhe seo. Le `WLM_NZ_LEGISLATION_KEY` (d'eochair saor in aisce féin ó Oifig an Chomhairleora Parlaiminte, trí ríomhphost chuig contact@pco.govt.nz), léann Fontes é ó legislation.govt.nz. Is pearsanta an eochair agus ní sheoltar ach chuig an suíomh sin agus chuig a API.
- **Cinntí cúirte na Nua-Shéalainne:** roghnach. Leis an `WLM_NZ_OPENLAW_KEY` (do eochair saor in aisce féin ó https://www.openlaw.nz/api-key), is féidir le Fontes cinntí cúirte na Nua-Shéalainne a chuardach agus a léamh ó OpenLaw NZ. Baineann téarmaí OpenLaw leis, tá an úsáid neamhthráchtála, agus níl an foinse oifigiúil. Críochnaíonn an chóip i mí Eanáir 2024 (achomhairc ACC sa Chúirt Dúiche: Lúnasa 2019). Ní sheoltar an eochair ach chuig api.openlaw.nz.
- **Reachtaíocht Nua-Eabhrac:** roghnach. Teastaíonn d'eochair saor in aisce féin ó Nua-Eabhrac ó shuíomh NY Senate Open Legislation (legislation.nysenate.gov). Socraigh í mar `WLM_US_NY_KEY` agus léann Fontes reachtanna Nua-Eabhrac ón suíomh sin; gan í, freagraíonn siad as taifead Lexifina fós. Seoltar an eochair sa seoladh gréasáin chuig legislation.nysenate.gov, an t-aon mhodh atá doiciméadaithe ag an API, agus ní chuig áit ar bith eile. Léigh riarthóir Fontes leathanach téarmaí Nua-Eabhrac an 2026-12-02 agus ní raibh aon srian ann ar an úsáid seo.

Socraigh iad seo mar athróga timpeallachta don fhreastalaí Fontes i socruithe MCP d'aipe. Iarrann na suiteálaithe iad tar éis na suiteála, agus athraíonn a dtosaitheoir
**Add or change keys** iad níos déanaí.

Ar leith uaidh sin, deir roinnt bheag foinsí ina dtéarmaí go dteastaíonn cead an fhoilsitheora le
haghaidh rochtana uathoibrithe. Tá siad marcáilte OFF agus fanann siad múchta. Ní athraíonn eochair
é sin; ní athraíonn ach cead an fhoilsitheora é (ansin socraigh `WLM_PERMITTED=<codes>`).

## Cá as a dtagann na seanleaganacha agus na tíortha breise?

I 13 tír, tagann na seanleaganacha ón bhfoilsitheoir oifigiúil: an Astráil, an Ostair, an Spáinn, an tSeapáin,
an Fhrainc, an Ísiltír, an tSlóvaic, an Bhrasaíl, an Ríocht Aontaithe, an Nua-Shéalainn, Cósta Ríce, an Albáin
agus Oileán na Tríonóide agus Tobága. Cuir `date` chuig `get_legislation_provision`, `get_legislation_text`
nó `get_legislation_toc`; ainmníonn an freagra an leagan agus na dátaí a raibh sé i bhfeidhm. Teastaíonn d'eochair shaor in aisce féin ón Nua-Shéalainn (féach KEYS.md). Coinníonn an
Albáin agus Oileán na Tríonóide agus Tobága íomhánna pointe-in-am, mar sin d'fhéadfadh leasú níos déanaí
a bheith ar iarraidh. I ngach áit eile, tagann na seanleaganacha ó Lexifina.

Ó [Lexifina](https://github.com/lexifina/global-law), a choinníonn dlí thart ar 200 tír mar stair
git: bíonn gach athrú ina thiomantas (commit) dátaithe don lá a tháinig sé i bhfeidhm. Léann Fontes
é trí fhreastalaí saor in aisce óstáilte Lexifina. Úsáideann dhá uirlis é: `get_law_on_date` (foráil
mar a bhí i bhfeidhm ar dháta, ar dháta san am atá caite freisin, leis an dlí a d'athraigh í go
deireanach) agus `get_law_history` (gach dlí a d'athraigh foráil, nó an t-athrú focal ar fhocal idir
dhá dháta). Léann Fontes 86 tír agus críoch eile sa tslí chéanna freisin, le haghaidh reachtaíochta
amháin (mar shampla Gána, an Chéinia, Srí Lanca, an Chasacstáin, an Rúis, an Chóiré
Theas, an Bheilg, an Liotuáin, an Úcráin, an Mhalaeisia, an Téalainn agus an Araib Shádach). Tá siad
ar leith ó na 130 oiriúnaitheoir a bhfuil clúdach beo oifigiúil acu, agus bíonn an clúdach difriúil
go mór ó thír go tír (tá 9 acht ag taifead náisiúnta na Céinia). Tagann Achtanna na hIndia ó thaifead
Lexifina freisin, mar go mbacann téarmaí India Code rochtain uathoibrithe; tá breithiúnais a
Chúirte Uachtaraí beo.

Ní hé Lexifina an foilsitheoir oifigiúil, agus níl a thaifead beo: seiceálann Lexifina gach tír i gcoinne a foinse oifigiúla ó am
go ham. Luann gach freagra Lexifina mar an fhoinse, nascann sé
leathanach an fhoilsitheora oifigiúil, agus deir sé cé chomh fada is a shíneann an taifead.

Glacann Lexifina leis nach bhfuil téacsanna dlí oifigiúla faoi chosaint cóipchirt, agus mar sin i
roinnt tíortha cóipeálann sé suíomhanna a bhfuil a dtéarmaí ag cosc ar Fontes iad a úsáid.
Urramaíonn Fontes téarmaí scríofa gach foinse agus teorainneacha ráta i gcás gach rud a fhaigheann sé é féin; leanann an méid a thagann trí Lexifina breithiúnas dlí Lexifina féin, arna thaifeadadh do gach tír ina stóir. Cuireann cuid acu
srian ar úsáid (foilsitheoir na Céinia: CC BY-NC). Téann d'fhocail chuardaigh, do chuid tagairtí
agus do dhátaí chuig freastalaí Lexifina don dá uirlis agus na tíortha seo. Socraigh `WLM_LEXIFINA=0`
chun é a mhúchadh. Ceadaíonn an freastalaí saor in aisce 60 glaoch sa nóiméad agus 10,000 sa lá in
aghaidh seoladh idirlín; gan eochair ná cuntas. Níl Fontes comhlachaithe le Lexifina.

## Cad a fhágann mo ríomhaire?

Ní théann do chuardaigh ach chuig an bhfoinse atá á cuardach (maidir leis na huirlisí agus na tíortha
Lexifina, is é freastalaí Lexifina atá ann). Ní choinníonn Fontes bunachar sonraí agus ní theastaíonn
cuntas uaidh.

Seachas na foinsí, fiafraíonn Fontes de PyPI uair sa lá an bhfuil leagan níos nuaí ann (múch é le
`FONTES_NO_UPDATE_CHECK=1`). Tá comhairimh úsáide múchta mura gcasann tú air iad, agus ní sheoltar
tuairisc ar fhabht ach tar éis duit í a fheiceáil agus a dheimhniú. Feiceann d'aip IS do chomhrá
faoina téarmaí féin.

Sonraí iomlána: [PRIVACY.md](PRIVACY.md).

## An comhairle dlí é seo?

Ní hea. Uirlis taighde é Fontes. Aimsíonn sé téacsanna; ní insíonn sé duit cad is brí leo do do
chás, agus ní chruthaíonn a úsáid caidreamh dlíodóra agus cliaint le duine ar bith. Is féidir leis
an aip IS téacs a mhíléamh, mar sin léigh an breithiúnas nó an fhoráil iomlán sula mbraitheann tú
air. Le haghaidh comhairle, téigh chuig dlíodóir atá cáilithe san áit a n-eascraíonn do cheist.

## Cé a choinníonn é? An leanfaidh sé ag obair?

Duine amháin: Yüce Karapazar. Níl aon chomhlacht taobh thiar de Fontes, níl aon chonradh tacaíochta
ná gealltanas leibhéal seirbhíse. Ní thairgtear aon seirbhísí dlí.

Seiceáiltear na foinsí uair sa lá agus foilsítear na torthaí ar an
[leathanach stádais](https://ykarapazar.github.io/fontes/status/?lang=ga). Athraíonn suíomhanna
gréasáin cúirteanna agus rialtais gan fógra, mar sin is féidir le foinse briseadh am ar bith. Níl aon
ráthaíocht go leanfaidh aon fhoinse, ná Fontes féin, ag obair. Soláthraítear Fontes "mar atá", gan
bharántas (ailt 7 agus 8 den [LICENSE](../../../LICENSE)).

## Tá téacs mícheart nó as dáta, nó tá foinse briste. Conas a thuairiscím é?

- Oscail ceist (issue) leis an bhfoirm "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Abair cén dlínse, cad a d'fhiafraigh
  tú, cad a fuair tú, agus an leathanach oifigiúil a thaispeánann an téacs ceart.
- Nó iarr ar d'aip IS "fabht in Fontes a thuairisciú" (nó rith `fontes report-bug`). Feiceann tú an
  tuairisc sula seoltar aon rud.
- Nó seol ríomhphost chuig fontesmcp@proton.me.

Ná cuir sonraí cliant ná fíricí rúnda i dtuairisc.

**Má ritheann tú ceann de na foinsí** agus go bhfuil rud éigin mícheart (do théarmaí, do
robots.txt, do theorainneacha ráta), seol ríomhphost chuig fontesmcp@proton.me. Ceartófar an
fhoinse nó múchfar í.

## Cén difríocht atá idir Fontes agus uirlisí taighde dlí óstáilte?

- **Ritheann sé ar do ríomhaire.** Níl aon fhreastalaí Fontes ná cuntas ann. Ciallaíonn sé sin
  freisin nach n-oibríonn sé ach in aipeanna ar féidir leo freastalaí MCP áitiúil a thosú (Claude
  Desktop, aip deisce ChatGPT, Codex, Cursor, VS Code agus a leithéid), ní in aipeanna gréasáin amháin nach nglacann
  ach le nascóirí óstáilte.
- **Níl bunachar sonraí aige.** Téann gach cuardach beo chuig suíomh gréasáin nó API an
  fhoilsitheora féin, mar sin tá na torthaí chomh reatha leis an bhfoinse, agus is é cáilíocht
  cuardaigh na foinse féin cáilíocht an chuardaigh. Níl aon chuardach séimeantach thar innéacs
  coimeádta ann.
- **Ní shocraíonn sé aon teorainn úsáide.** Níl aon uasteorainn mhíosúil glaonna ag Fontes. Spásálann
  sé a chuid iarratas chuig gach suíomh gréasáin, agus cuireann roinnt foinsí teorainn le cé chomh
  tapa nó cé chomh minic is féidir iad a cheistiú.
- **Is foinse oscailte é.** Is féidir leat gach oiriúnaitheoir a léamh agus a fheiceáil go díreach
  cá as a dtagann gach téacs.
- **Níl aon díoltóir taobh thiar de.** Gan chonradh, deasc tacaíochta ná gealltanas aga fónaimh
  (féach "Cé a choinníonn é?").

## Cé na haipeanna agus na córais a n-oibríonn sé leo?

Aon aip MCP ar féidir léi freastalaí áitiúil (stdio) a rith, mar shampla Claude Desktop, Claude
Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio agus Cline.
Ritheann Fontes ar macOS, Windows agus Linux, áit ar bith a ritheann uv (Python 3.13+). Ar Mac nó PC Windows,
socraíonn suiteálaí aon chliceáil Claude Desktop, Codex (agus an aip deisce ChatGPT), Claude Code, Cursor, VS Code, Windsurf,
Gemini CLI, Zed, LM Studio agus Cline in aon iarraidh amháin.
Céimeanna do gach aip: [INSTALL.md](INSTALL.md).

## An féidir liom cód a chur leis?

Ní féidir faoi láthair. Fáiltítear roimh cheisteanna (issues), tuairiscí ar fhoinsí agus iarratais
ar dhlínsí. Féach [CONTRIBUTING.md](../../../CONTRIBUTING.md).
