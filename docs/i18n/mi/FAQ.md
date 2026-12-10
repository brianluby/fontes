> He whakamaoritanga ā-mīhini tēnei. Ko te tuhinga Ingarihi te mea whakamana.

# Fontes: ngā pātai me ngā whakautu

## He aha a Fontes?

He tūmau MCP utu kore, waehere tuwhera (Apache 2.0). Ka taea e ngā taupānga katoa e kōrero ana i te Model Context
Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI me ētahi atu) te rapu whakataunga kōti me ngā ture i runga
tōtika i ngā pae ipurangi a te kōti me te kāwanatanga, i ngā mafai ture 130 me ngā kōti whakawhiti whenua
(130 adapters), tae atu ki ngā whenua e 86 atu mā te rekoata a Lexifina (tirohia raro nei). Ka whakahua ia
puna o ia otinga, ā, ka hono atu ki te taketake.

## He whaimana ngā tuhinga?

Te nuinga, engari ehara i ngā katoa.

- Ko te nuinga o ngā puna he kōti, he tari kāwanatanga, he Gazette taketake rānei.
- Ko ētahi tuhinga kua whakakotahitia e te kāwanatanga, engari he kōrero whakaatu kē tā rātou kāore he
  taketake: ko te Gazette taketake anake te pono.
- He tokoiti ngā puna ehara i te puna kāwanatanga (hei tauira LexiVox, LawPhil, Maqam, Wikisource).

Ka tāpiri a Fontes i te pānui "Unofficial source" ki ia whakautu e ahu mai ana i tētahi o ēnei. I mua i tō
whakahua i tētahi mea, tirohia te whakaputanga taketake. Ka whakahua te [README](README.md#te-whānuitanga) me
`list_jurisdictions` i te puna mō ia mafai.

## He aha ngā mafai e uhi ana, me pēhea te pai?

130 adapters: 113 mema o te UN, Hong Kong, Kosovo, Palestine, Taiwan, te DIFC Courts, ngā kōti kāwanatanga o US me
11 kōti me ngā whakahaere whakawhiti whenua (pēnei i te Kōti Mana Tangata o Uropi, te EU, te ICJ me te WTO).

He rerekē rawa te whānuitanga. I raro i te ture pakari (ngā whakataunga a te kōti whānui matua, te ture matua me
ngā ture tino, kua tae katoa), ko 72 o te 130 e kīia ana kua uhi. Ka whakarārangi [COVERAGE.md](../../COVERAGE.md)
mō ia mafai, he aha tā Fontes e tae ai, he aha e kore ai, ā, he aha.

## Me whai ahau i tētahi kī API?

Mō te nuinga o ngā mafai, kāo. Ko ētahi puna e hiahia ana i tētahi kī utu kore: tirohia [KEYS.md](KEYS.md).

- **France:** āe. Kua kati a France kia tāpirihia e koe te `WLM_FR_PISTE_CLIENT_ID` me te
  `WLM_FR_PISTE_CLIENT_SECRET`. Ka puta ēnei i tētahi kaute PISTE kore utu (piste.gouv.fr) me tētahi taupānga
  kua whakaaetia ki Judilibre me Légifrance.
- **United States:** kōwhiringa. Ka mahi te rapu whakataunga kōti me te kore kī, engari ko te kī tāruatanga
  tohatoha he 10 noa ngā rapu ia rā mō ia wāhitau IP. Mā te kī api.data.gov kore utu ki te `WLM_US_GOVINFO_KEY`
  ka piki ake.
- **Ngā kōti kāwanatanga o US:** wāhanga. Ko ngā whakataunga a ngā kōti whakawā matua me ngā kōti pīra o ngā
  kāwanatanga (`us-states`) ka tae mai i CourtListener ina tautuhia e koe te `WLM_US_COURTLISTENER_KEY` ki tōu tohu
  API kore utu ake. Ka pānuitia tōtika mai i ngā pae o ngā kōti o Illinois, South Dakota, Washington, West Virginia,
  Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, te District of Columbia, Colorado, Connecticut, Ohio,
  Wyoming me Delaware, kāore he kī, ā, ko ngā whakataunga tawhito ka tae mai i te rekoata a Lexifina. Ko CourtListener
  he whakahaere kore utu nā te Free Law Project; ehara ia i te puna taketake, ā, ka kī ia whakautu.
- **Aotearoa:** kōwhiringa. Kāore he kī, ka whakautu tonu ngā ture o Aotearoa mai i te rekoata a Lexifina,
  pērā i mua. Mā te `WLM_NZ_LEGISLATION_KEY` (tōu kī utu kore ake nō te Parliamentary Counsel Office, mā te īmera ki
  contact@pco.govt.nz), ka pānuitia e Fontes mai i legislation.govt.nz. He mōu anake te kī, ā, ka tukuna anake ki taua
  pae me tōna API.
- **Whakataunga kōti o Aotearoa:** kōwhiringa. Mā te `WLM_NZ_OPENLAW_KEY` (tōu kī utu kore ake nō
  https://www.openlaw.nz/api-key), ka taea e Fontes te rapu, te pānui hoki i ngā whakataunga kōti o Aotearoa mai
  i OpenLaw NZ. Ka whai ngā tikanga o OpenLaw, he mea whakamahi kore hokohoko te whakamahi, he puna ehara i te
  taketake, ā, ka mutu te kape i te Hanuere 2024 (ngā piira ACC a te Kōti Takiwā: Akuhata 2019). Ka tukuna te kī ki
  api.openlaw.nz anake.
- **Ngā ture o Niu Ioka:** kōwhiringa. Me tōu kī utu kore ake nō te pae Open Legislation a te Senate o Niu Ioka
  (legislation.nysenate.gov). Whakaritea hei `WLM_US_NY_KEY` ka pānuitia e Fontes ngā ture o Niu Ioka mai i taua pae;
  kāore he kī, ka whakautu tonu mai i te rekoata a Lexifina. Ka tukuna te kī i te wāhitau ipurangi ki
  legislation.nysenate.gov, ā, ko taua huarahi anake te tikanga API kua tuhia, kāore i tētahi atu wāhi. I pānui te
  kaitiaki o Fontes i te whārangi tikanga o Niu Ioka i te 2026-12-02, ā, kāore ia i kite i tētahi mea e aukati ana i tēnei
  whakamahinga.

Whakaritea ēnei hei taurangi taiao mō te tūmau Fontes i tōu urunga MCP o te taupānga. Ka pātai ngā
kaiwhakauru mō ēnei i muri i te whakauru, ā, ko tā rātou karanga **Add or change keys** ka whakarerekē i a rātou.

Ahakoa tērā, he tokoiti ngā puna e kī ana i ō rātou tikanga kāore e whakamahia aunoa me te kore whakaaetanga
o te kaiwhakahaere. Kāore e whakarerekē te kī i tērā; ko te whakaaetanga o te kaiwhakahaere anake (ka
whakaritea te `WLM_PERMITTED=<codes>`).

## He aha te pūtake o ngā putanga o mua me ngā whenua atu anō?

I ngā whenua e 13, nā te kaiwhakaputa whaimana ngā putanga o mua: Ahitereiria, Ōtereiria, Peina, Hapani, Wīwī,
Hōrana, Horowākia, Parahi, Te Kīngitanga Kotahi, Aotearoa, Kōta Rika, Albania me Trinidad me Tobago. Tukuna te
`date` ki `get_legislation_provision`, `get_legislation_text` rānei `get_legislation_toc`; ka whakaingoatia e te
whakautu te putanga me ngā rā i whai mana ai. Me whai kī utu kore tāu ake a Aotearoa (tirohia KEYS.md). Ka pupuri a Albania me Trinidad me Tobago i ngā tīwhanga (snapshots),
nō reira tērā pea kāore he whakatika o muri mai. I ngā wāhi katoa atu, nā Lexifina ngā putanga o mua.

Nā [Lexifina](https://github.com/lexifina/global-law), ka pupuri ia i te ture o tata ki te 200 whenua hei hitori
git: he commit ia huringa, he rā tōna i tīmata ai te ture. Ka pānuitia e Fontes mā tana tūmau utu kore, tūmau
hosting. E rua ngā mahi e whakamahi ana: `get_law_on_date` (tētahi kupu e mana ana i tētahi rā, ngā rā o mua anō,
me te ture i whakarerekē i a ia) me `get_law_history` (ngā ture katoa i whakarerekē i tētahi kupu, ā, te
whakarerekētanga kupu ki kupu i waenga i ngā rā e rua). Ka pānui anō a Fontes i ngā whenua me ngā rohe e 86 atu
mā tēnei huarahi, mō ngā ture anake (hei tauira Kāna, Kenya, Hiri Rānaka, Katatānga, Ruhia, Kōrea ki te
Tonga, Pelhiama, Lithuania, Ukraine, Malaysia, Thailand me Saudi Arabia). He wehe ēnei i ngā 130 mafai e whai
ana i te whānuitanga ora ā-taketake, ā, he rerekē te whānuitanga ia whenua (e iwa noa ngā ture o te rekoata ā-motu o
Kenya). Ka pānuitia ngā ture o Inia mai i te rekoata a Lexifina anō, nā te mea kua tārua e te Tari Ture o Inia
te uru aunoa; ko ngā whakataunga a tōna Kōti Mana Nui ora tonu.

Ehara a Lexifina i te kaiwhakaputa taketake, ā, ehara te rekoata i te ora tonu. Ka tirohia e Lexifina ia whenua i
ētahi wā, nō reira ka roa pea te rekoata i ngā rā, i ngā wiki rānei. Ka whakahua ia rekoata i a Lexifina hei puna,
ka hono atu ki te whārangi o te kaiwhakaputa taketake, ā, ka kī mēnā kei hea te rekoata.

Ka whakaaro a Lexifina kaore ngā tuhinga ture whaimana e tiakina e te mana pupuri, no reira i ētahi whenua ka tārua e ia ngā pae ipurangi ka aukati ā rātou tikanga i a Fontes te whakamahi. Ka whakarite tonu a Fontes i ngā tikanga tuhi me ngā tepe tono a ia puna mō ngā mea katoa ka tīkiri ia anō; ko ngā mea e haere mai ana mā Lexifina ka whai i te whakaaro a Lexifina anō, ka tuhia mō ia whenua i ōna pūkete. He iti ngā mea e aukati ana i te whakamahi (hei tauira, te kaiwhakaputa o Kenya: CC BY-NC). Ko ō kupu rapu, ō tohutoro me ngā rā ka tukuna ki te tūmau a Lexifina mō ēnei. Whakaritea te `WLM_LEXIFINA=0` hei whakakore i tērā. Kāore he kī, he pūkete rānei e hiahiatia ana; ka whakaae te tūmau kore utu ki te 60 karanga i te meneti me te 10,000 i te rā mō ia wāhitau ipurangi; kāore i te hononga ki a Lexifina a Fontes.

## Ka haere ki hea ngā mea e mahia ana e au?

Ka haere ō rapu ki te puna e rapua ana anake (mō ngā mahi Lexifina me ngā whenua, ko te tūmau a Lexifina tērā).
Kāore he pūrongo a Fontes, kāore he kaute e hiahiatia.

Haunga ngā puna, ka pātai a Fontes ki te PyPI kotahi i ia rā mēnā he putanga hou (ka whakakorea me te
`FONTES_NO_UPDATE_CHECK=1`). Kāore ngā tatau whakamahinga e mahi ana ki te kore koe e whakaoho, ā, ka tukuna he pūrongo hapa
ina kitea e koe, ka whakaū. Ka kite tō taupānga AI i tō kōrero i raro i ōna ake tikanga.

Kōrero katoa: [PRIVACY.md](PRIVACY.md).

## He tohutohu ture tēnei?

Kāo. He taputapu rangahau a Fontes. Ka kimihia e ia ngā tuhinga, ehara i te whakamārama i tōna tikanga mō tōu
keehi, ā, kāore te whakamahi i a ia e hanga i tētahi hononga rōia-kiritaki ki tētahi tangata. Ka hē pea te
taupānga AI i te pānui i tētahi tuhinga, nō reira pānuitia te whakataunga katoa, te wāhanga katoa i mua i tō
whakawhirinaki ki a ia. Mō ngā tohutohu, pātaihia tētahi rōia whai tohu i te wāhi e ara ai tō pātai.

## Ko wai te kaitiaki, ka mahi tonu ia?

Kotahi tangata: a Yüce Karapazar. Kāore he kamupene i muri i a Fontes, kāore he kirimana tautoko, kāore he
oati o te taumata ratonga. Kāore he ratonga ture e tukuna ana.

Ka tirohia ngā puna kotahi i ia rā, ā, ka whakaputaina ngā hua ki te [whārangi āhuatanga](https://ykarapazar.github.io/fontes/status/).
Ka panoni aunoa ngā pae ipurangi a te kōti me te kāwanatanga, nō reira ka pakaru pea tētahi puna i ia wā. Kāore he
oati ka mahi tonu tētahi puna, kāore rānei a Fontes ake. Ka tukuna a Fontes "e pēnei tonu ana", kāore he whakaū
(ngā wāhanga 7 me 8 o te [LICENSE](../../../LICENSE)).

## He hē, he tawhito tētahi tuhinga, he pakaru tētahi puna. Me pēhea te pūrongo?

- Whakatuwhera he take mā te puka "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Kōrerohia he aha te mafai, he aha tāu i pātai ai, he aha tāu i
  whiwhi ai, me te whārangi taketake e whakaatu ana i te tuhinga tika.
- Rānei pātai ki tō taupānga AI kia "report a Fontes bug" (rānei whakahaerea te `fontes report-bug`). Ka kite koe i te
  pūrongo i mua i te tukunga o tētahi mea.
- Rānei īmera ki fontesmcp@proton.me.

Kaua e whakauru ngā taipitopito kiritaki, ngā kōrero muna rānei ki tētahi pūrongo.

**Mēnā kei a koe tētahi o ngā puna** ā, he hē tētahi mea (ō tikanga, tō robots.txt, ō tepe karanga), īmera ki
fontesmcp@proton.me. Ka whakatikaina, ka whakakorea rānei te puna.

## He aha te rerekētanga o Fontes i ngā taputapu rangahau ture kei te ipurangi?

- **Ka mahi ki tō rorohiko.** Kāore he tūmau Fontes, kāore he kaute. Ko te tikanga tēnei, ka mahi anake ia i ngā taupānga
  ka taea te whakahaere i tētahi tūmau MCP ā-rohe (Claude Desktop, taupānga ChatGPT mō te desktop, Codex, Cursor, VS Code
  me ērā atu), ehara i ngā taupānga ipurangi anake e whakaae ana ki ngā hononga ā-tūmau.
- **Kāore he pātengi raraunga.** Ka haere ia rapu ki te pūkaha taketake, ki te API taketake o te kaiwhakaputa, nō
  reira he hou ō hua i te puna, ā, ko te pai o te rapu ko te puna tōna ake. Kāore he rapu hiahia i tētahi kohinga
  kua whakarite.
- **Kāore he rohe whakamahinga.** Kāore he tepe karanga marama a Fontes. Ka tohatoha ia i ōna tono ki ia pae ipurangi,
  ā, he tepe karanga o ētahi puna mō te tere, te auau rānei o te pātai.
- **He puna tuwhera.** Ka taea e koe te pānui i ia adapter, ā, te kite i te wāhi e ahu mai ai ia tuhinga.
- **Kāore he kaiwhakarato.** Kāore he kirimana, kāore he tari tautoko, kāore he oati o te wā-whakamahi (tirohia "Ko wai te
  kaitiaki?").

## Ko ēhea ngā taupānga me ngā pūnaha e mahi ana ia?

Ko tētahi taupānga MCP ka taea te whakahaere i tētahi tūmau ā-rohe (stdio), hei tauira Claude Desktop, Claude Code,
Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio me Cline. Ka mahi a Fontes i macOS,
Windows me Linux, i ngā wāhi katoa e mahi ana a uv (Python 3.13+). Ko te nuinga o ngā taupānga ka hiahia i tētahi
whakahau, i tētahi urunga tautuhinga kotahi, ā, ka tango a Claude Desktop i te kōnae `.mcpb` ka pāwhiri ki runga rua.
I runga i te Mac, PC Windows rānei, ka whakarite tētahi kaiwhakauru kotahi-pāwhiri i a Fontes ki Claude Desktop, Codex (me
te taupānga ChatGPT mō te desktop), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio me Cline i te wā
kotahi. Ngā mahi mō ia taupānga: [INSTALL.md](INSTALL.md).

## Ka taea e ahau te whai takoha ki te waehere?

Kāore anō i tēnei wā. Ka tino pai ngā pūrongo puna, ngā tono mafai. Tirohia
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
