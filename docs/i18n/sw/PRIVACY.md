> Hii ni tafsiri iliyosaidiwa na mashine. Toleo la Kiingereza ndilo lenye mamlaka.

# Notisi ya faragha ya Fontes

Fontes inaendeshwa kwenye kompyuta yako. Utafutaji wako na hati unazofungua zinabaki kati ya kompyuta yako, vyanzo unavyotafuta (rasmi, pamoja na CourtListener na Lexifina pale unapozitumia, angalia hapa chini), na programu ya AI unayotumia (chini ya masharti ya programu hiyo). Fontes yenyewe haituma wasanidi wa Fontes **chochote kwa chaguo-msingi**.

## Kinachoweza kutoka kwenye kompyuta yako, na lini

**1. Ukaguzi wa masasisho (umewashwa kwa chaguo-msingi).** Mara moja kwa siku Fontes inauliza PyPI, faharasa ya umma ya pakiti za Python, ni toleo lipi jipya zaidi. Ombi hilo halibebi chochote kukuhusu au kuhusu kazi yako; PyPI inaona anwani yako ya IP, kama ilivyo kwa upakuaji wowote. Ili kuuzima, weka `FONTES_NO_UPDATE_CHECK=1` (notisi ndani ya programu) na `FONTES_NO_AUTO_UPDATE=1` (masasisho ya kiotomatiki ya kisakinishi).

**2. Idadi ya matumizi (imezimwa isipokuwa uiwashe).** Ukichagua kuiwasha, mara moja kwa siku Fontes inatuma:

- toleo la Fontes na familia ya mfumo wako wa uendeshaji (macOS, Windows, Linux);
- kwa kila siku, mara ngapi kila zana ilitumika kwa kila msimbo wa mamlaka, kwa mfano
  "2026-11-10, nl, search_caselaw, 12".

Hiyo ndiyo ujumbe mzima. Haujumuishi kamwe utafutaji wako, vitambulisho vya hati au kesi, maandishi ya hati, jina lako, akaunti yoyote, wala kitambulisho chochote chako au cha kompyuta yako. Idadi husubiri kwenye kompyuta yako (kwenye folda ya cache ya Fontes, `stats.json`) hadi zitumwe; kutuma kukishindikana husubiri hadi siku inayofuata.

- **Kuwasha**: jibu "y" kisakinishi kinapokuuliza, au weka `FONTES_STATS=1` kwa seva ya Fontes.
- **Kuzima**: endesha kisakinishi tena kisha bonyeza Enter kwenye swali hilo, au ondoa `FONTES_STATS`. Kufuta `stats.json` kunatupa kila kilichobaki bila kutumwa.

**3. Ripoti za hitilafu (tu unapoituma).** Unapoomba ripoti (`fontes report-bug`, au kumwambia programu yako ya AI iripoti hitilafu ya Fontes), Fontes inakuonyesha ripoti nzima kwanza na inaituma tu ukithibitisha. Ina toleo la Fontes, familia ya mfumo wako wa uendeshaji, msimbo wa mamlaka, jina la zana na ujumbe wa hitilafu wa wito wa mwisho ulioshindikana (maneno yako ya utafutaji na vitambulisho vimeondolewa), na dokezo ukiandika moja. Usiweke maelezo ya wateja kwenye dokezo. Ili kuwezesha hili, Fontes inahifadhi hitilafu ya mwisho kwenye kompyuta yako (`last-error.json` kwenye folda yake ya cache, inabadilishwa kila mara); haitumwi yenyewe kamwe.

**4. Lexifina (umewashwa kwa chaguo-msingi).** `get_law_on_date`, `get_law_history`, nchi 86 na Sheria za India zinasomwa kupitia rekodi ya sheria ya Lexifina, kwa hiyo zinaenda kwa Lexifina pamoja na tovuti rasmi, au badala yake. Maneno yako ya utafutaji, manukuu na tarehe yanaenda kwenye seva ya bure ya Lexifina, `global-law.lexifina.com`, inayoendeshwa na Lexifina, si na wasanidi wa Fontes. Lexifina inaeleza kwamba seva yake inarekodi zana iliyoitwa na muda uliochukua, kamwe si kilichoulizwa; Fontes haiwezi kuthibitisha hilo, na masharti ya Lexifina yenyewe yanatumika. Lexifina inaona anwani yako ya IP, kama seva yoyote ya wavuti. Ili kuzima Lexifina kabisa, weka `WLM_LEXIFINA=0`; zana hizo mbili na nchi hizo zinasimama, na hakuna kinachotumwa huko.

**5. Ufunguo wa New Zealand (ukiuweka tu).** `WLM_NZ_LEGISLATION_KEY` inatumwa tu kwa `api.legislation.govt.nz` na `www.legislation.govt.nz`, kwenye kichwa cha ombi (header) na kamwe si kwenye anwani ya wavuti. Fontes haifuati uelekezaji mpya (redirect) nao, na ujumbe wake wa hitilafu haurudii.

**6. Ufunguo wa OpenLaw (ukiuweka tu).** `WLM_NZ_OPENLAW_KEY` ni ufunguo wako wa bure kutoka https://www.openlaw.nz/api-key. Unatumwa tu kwa `api.openlaw.nz`, kamwe kwa mwenyeji mwingine. Utafutaji wako na manukuu yako kwa maamuzi ya mahakama ya New Zealand nayo yanaenda huko. OpenLaw NZ inaendeshwa na shirika la kutoa msaada, si na wasanidi wa Fontes, na masharti yake yanatumika.

**7. Ufunguo wa New York (ukiuweka tu).** `WLM_US_NY_KEY` ni ufunguo wako wa bure kutoka tovuti ya Open Legislation ya Seneti ya New York. Unatumwa tu kwa `legislation.nysenate.gov`. Unasafiri kwenye anwani ya wavuti (URL query), kwa sababu hiyo ndiyo njia pekee ya API iliyoandikwa. Fontes haifuati uelekezaji mpya nao, na ujumbe wake wa hitilafu haurudii. Msimamizi wa Fontes alisoma ukurasa wa masharti wa New York tarehe 2026-12-02 na hakupata kizuizi cha matumizi haya.

## Zinakwenda wapi na zinahifadhiwa kwa muda gani

Idadi ya matumizi na ripoti za hitilafu zinaenda kwenye seva ndogo inayoendeshwa na msanidi wa Fontes (`relay.kinetra.fit`). Haihifadhi anwani za IP: zinatumika kwenye kumbukumbu tu, kwa muda mfupi, kuzuia mafuriko ya maombi, na seva ya wavuti haitunzi kumbukumbu ya ufikiaji kwa ajili yake. Idadi zinaongezwa kwenye jumla za kila siku; maombi ya kibinafsi hayahifadhiwi. Jumla zinahifadhiwa hadi miaka 2, ripoti za hitilafu hadi mwaka 1, kisha zinafutwa. Hakuna kinachouzwa wala kushirikiwa.

Seva hiyo isipofikiwa, hakuna kinachotumwa: idadi zinabaki kwenye kompyuta yako, na ripoti za hitilafu zinakuelekeza kwenye orodha ya masuala badala yake.

## Nani anawajibika, na kwa msingi gani

Mdhibiti wa data kwa idadi za matumizi na ripoti za hitilafu ni Yüce Karapazar, msanidi wa Fontes. Mawasiliano: fontesmcp@proton.me.

Msingi wa kisheria ni ridhaa yako (Kifungu 6(1)(a) cha UK GDPR na EU GDPR). Idadi za matumizi zinatumwa tu ukichagua kuziwasha, na ripoti ya hitilafu tu baada ya kuithibitisha. Unaweza kuondoa ridhaa wakati wowote kwa kuzima kama ilivyoelezwa hapo juu; hilo halibadilishi kilichotumwa awali.

## Mawasiliano

Maswali au maombi: tuma barua pepe kwa fontesmcp@proton.me, au fungua suala kwenye <https://github.com/ykarapazar/fontes/issues>.
