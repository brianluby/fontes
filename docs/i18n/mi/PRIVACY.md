> He whakamaoritanga ā-mīhini tēnei. Ko te tuhinga Ingarihi te mea whakamana.

# Pānui tūmataiti a Fontes

Ka whakahaerehia a Fontes i tō rorohiko. Ō rapu me ngā tuhinga ka tuwhera koe, ka noho i waenga
i tō rorohiko, i ngā puna ka rapua e koe (ngā puna ā-kāwanatanga, me CourtListener me Lexifina ina
whakamahia e koe, tirohia raro), me te taupānga AI ka whakamahia e koe (i raro i āna ake tikanga). Ko Fontes ake **kāore he mea e tukuna e ia ki ngā kaiwhakawhanake o Fontes i te
taunoa**.

## Ka wehe atu pea i tō rorohiko, ā, he aha te wā

**1. Tirotiro putanga (kua whakaoho i te taunoa).** Ia rā ka pātai a Fontes ki te PyPI, te
rārangi pūkete Python o te iwi whānui, ko tēhea putanga te hou rawa. Kāore he mea mō koe, mō
tāu mahi, i roto i taua tono; ka kite te PyPI i tō wāhitau IP, pērā i tā tētahi tiki tukutuku
katoa. Hei whakakore i tēnei, whakaritea te `FONTES_NO_UPDATE_CHECK=1` (te pānui i roto i te
taupānga) me te `FONTES_NO_AUTO_UPDATE=1` (ngā whakahou aunoa a te kaiwhakauru).

**2. Tatau whakamahinga (kāore i whakaoho, mēnā kāore koe e whakaae).** Mēnā ka whakaae koe, ia
rā ka tukuna e Fontes:

- te putanga o Fontes me te whānau o tō pūnaha mahi (macOS, Windows, Linux);
- mō ia rā, te maha o ngā wā i whakamahia ai ia taputapu mō ia waehere rohe, hei tauira
  "2026-11-10, nl, search_caselaw, 12".

Ko tērā anake te karere katoa. Kāore rawa e whai ā roto ō rapu, ngā ID tuhinga me ngā ID kēhi, te
kōrero o te tuhinga, tō ingoa, he pūkete, he ID mō koe, mō tō rorohiko rānei. Ka noho ngā tatau ki tō
rorohiko (i te kōpaki cache o Fontes, `stats.json`) kia tukuna; ki te rahua te tuku, ka tatari ki
te rā i muri mai.

- **Whakaae**: tuhia "y" ina pātai te kaiwhakauru, ā, whakaritea rānei te `FONTES_STATS=1` mō te
  tūmau o Fontes.
- **Kāore e whakaae**: whakahaerea anō te kaiwhakauru, pēhi Enter ki tērā pātai, ā, tangohia rānei te
  `FONTES_STATS`. Mā te muku i te `stats.json` ka mukua ngā mea kāore anō kia tukuna.

**3. Pūrongo hapa (ka tukuna anake ina tukuna e koe tētahi).** Ina tono koe mō tētahi (`fontes
report-bug`, ka tono rānei ki tō taupānga AI kia pūrongo i tētahi hapa a Fontes), ka whakaatu a
Fontes i te pūrongo katoa i mua, ka tukuna anake ina whakaū koe. Kei roto te putanga o Fontes, te
whānau o tō pūnaha mahi, te waehere rohe o te karanga mahi whakamutunga i rahua, tana ingoa mahi, me
te karere hapa (kua tangohia ō kupu rapu me ngā ID), me tētahi tuhipoka mēnā ka tuhia e koe tētahi.
Hei tautoko i tēnei, ka pupuria e Fontes te hapa whakamutunga ki tō rorohiko (`last-error.json` i tōna
kōpaki cache, ka whakakapihia ia wā); kāore rawa ia e tukuna takitahi. Kaua e whakauru ngā
taipitopito kiritaki ki te tuhipoka.

**4. Lexifina (kua whakaoho i te taunoa).** Ka pānuitia `get_law_on_date`, `get_law_history`, ngā
whenua 86 me ngā Ture o Inia mā te rekoata ture a Lexifina, nō reira ka haere ki a Lexifina, pērā ki
te pūnaha ā-kāwanatanga rānei, hei utu rānei mō tērā. Ka haere ō kupu rapu, ō kīanga me ō rā ki te
tūmau utu kore a Lexifina, `global-law.lexifina.com`, ā, nā Lexifina tērā e whakahaere, ehara nā ngā
kaiwhakawhanake o Fontes. E whakamārama ana a Lexifina, ka tuhi tā rātou tūmau i te taputapu i karangatia
me te roa o te mahi, kāore rawa i te pātai; kāore e taea e Fontes te tirotiro i tērā, ā, ka whai ngā
tikanga ake o Lexifina. Ka kite a Lexifina i tō wāhitau IP, pērā ana ki tētahi tūmau ipurangi katoa.
Hei whakakore katoa i a Lexifina, whakaritea te `WLM_LEXIFINA=0`; ka mutu te mahi o ēnei tohu e rua me
ngā whenua, ā, kāore he mea ka tukuna ki reira.

**5. Te kī o Aotearoa (ina whakaritea anake e koe).** Ka tukuna te `WLM_NZ_LEGISLATION_KEY` ki
`api.legislation.govt.nz` me `www.legislation.govt.nz` anake, i roto i tētahi pane tono, kāore
rawa i te wāhitau ipurangi. Kāore a Fontes e whai i te tuku anō me taua kī, ā, kāore ōna karere hapa
e whakahoki i te kī.

**6. Te kī OpenLaw (ina whakaritea anake e koe).** Ko te `WLM_NZ_OPENLAW_KEY` he kī kore utu nōu mai
i https://www.openlaw.nz/api-key. Ka tukuna anake ki `api.openlaw.nz`, kāore rawa ki tētahi atu
tūmau. Ka haere atu ō rapu me ō kīanga mō ngā whakataunga kōti o Aotearoa ki reira hoki. He kaupapa
atawhai a OpenLaw NZ e whakahaere ana, ehara nā ngā kaiwhakawhanake o Fontes, ā, ka whai ngā tikanga o
tērā.

**7. Te kī o Niu Ioka (ina whakaritea anake e koe).** Ko te `WLM_US_NY_KEY` he kī kore utu nōu mai i
te whārangi Open Legislation a te Senate o Niu Ioka. Ka tukuna anake ki `legislation.nysenate.gov`.
Ka haere mā te wāhitau ipurangi (te URL query), nā te mea koia anake te tikanga kua tuhia o te API.
Kāore a Fontes e whai i te tuku anō me taua kī, ā, kāore ōna karere hapa e whakahoki i te kī. I
pānui te kaitiaki o Fontes i te whārangi tikanga o Niu Ioka i te 2026-12-02, ā, kāore ia i kite i
tētahi mea e aukati ana i tēnei whakamahinga.

## Ka haere ki hea, me te roa o te pupuri

Ka haere ngā tatau whakamahinga me ngā pūrongo hapa ki tētahi tūmau iti e whakahaerehia ana e te
kaiwhakawhanake o Fontes (`relay.kinetra.fit`). Kāore ia e pupuri i ngā wāhitau IP: he whakamahinga
wā poto noa iho ki te mahara, hei aukati i ngā waipuke, ā, kāore te tūmau tukutuku e pupuri i tētahi
rekoata uru mōna. Ka tāpiria ngā tatau ki ngā tapeke o ia rā; kāore i te pupuria ngā tuku takitahi.
Ka pupuria ngā tapeke a tae noa ki te 2 tau, ngā pūrongo hapa a tae noa ki te 1 tau, ā, ka muku i
muri mai. Kāore he mea e hokona, e tohaina rānei.

Mēnā kāore e taea te toro atu ki taua tūmau, kāore he mea ka tukuna: ka noho ngā tatau ki tō rorohiko,
ā, ka tohu ngā pūrongo hapa ki te papa take hei utu.

## Ko wai te haepapa, ā, ki runga i te aha

Ko Yüce Karapazar, te kaiwhakawhanake o Fontes, te kaiwhakahaere raraunga mō ngā tatau whakamahinga me
ngā pūrongo hapa. Whakapā: fontesmcp@proton.me.

Ko te tūāpapa ture ko tō whakaaetanga (Tuhinga 6(1)(a) o te UK GDPR me te EU GDPR). Ka tukuna ngā tatau
whakamahinga anake mēnā ka whakaae koe, ā, ka tukuna he pūrongo hapa anake ina whakaū koe. Ka taea e
koe te tango i tō whakaaetanga i nā wā katoa mā te kore whakaae i takotoria i runga ake nei; kāore
tēnei e pā ki ngā mea kua tukuna i mua.

## Whakapā mai

Pātai, tono rānei: tuhia he īmera ki fontesmcp@proton.me, ā, tuwhera rānei he take ki
<https://github.com/ykarapazar/fontes/issues>.
