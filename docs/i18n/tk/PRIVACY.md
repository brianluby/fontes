> Bu terjime maşynyň kömegi bilen taýýarlandy. Iňlis dilindäki görnüşi esasy hasaplanýar.

# Fontes gizlinlik barada bildiriş

Fontes siziň kompýuteriňizde işleýär. Gözlegleriňiz we açýan resminamalaryňyz
kompýuteriňiz, gözleýän çeşmeleriňiz (resmi çeşmeler, hem-de ulanan ýeriňizde CourtListener we Lexifina; aşakda serediň) we ulanýan AI programmaňyz (şol programmanyň öz
şertlerine laýyklykda) arasynda galýar. Fontes programmasynyň özi adaty ýagdaýda Fontes işläp
düzüjilerine **hiç zat ibermeýär**.

## Kompýuteriňizden näme we haçan çykyp biler

**1. Täzelenmäni barlamak (adaty ýagdaýda açyk).** Günde bir gezek Fontes açyk Python bukjalar
indeksi bolan PyPI saýtyndan iň täze wersiýanyň haýsydygyny soraýar. Haýyşda siz ýa-da işiňiz
barada hiç zat ýok; islendik ýüklemedäki ýaly, PyPI IP salgyňyzy görýär. Ony öçürmek üçin
`FONTES_NO_UPDATE_CHECK=1` (programmanyň içindäki duýduryş) we `FONTES_NO_AUTO_UPDATE=1`
(gurnaýjy programmanyň awtomatik täzelenmeleri) goýuň.

**2. Ulanyş sanlary (siz açmasaňyz öçük).** Eger razylyk berseňiz, Fontes günde bir gezek
şulary iberýär:

- Fontes wersiýasy we operasion ulgamyňyzyň maşgalasy (macOS, Windows, Linux);
- her gün üçin her guralyň her ýurisdiksiýa kody boýunça näçe gezek ulanylandygy, meselem,
  “2026-11-10, nl, search_caselaw, 12”.

Habar şundan ybarat. Onda hiç haçan gözlegleriňiz, resminama ýa-da iş identifikatorlary,
resminamanyň teksti, adyňyz, hasap ýazgysy ýa-da siziň ýa-da kompýuteriňiziň hiç hili
identifikatory bolmaýar. Sanlar iberilýänçä kompýuteriňizde (Fontes keş bukjasyndaky
`stats.json` faýlynda) garaşýar; iberip bolmasa, indiki güne garaşýar.

- **Razylyk bermek**: gurnaýjy programma soranda “y” diýip jogap beriň ýa-da Fontes serweri
  üçin `FONTES_STATS=1` goýuň.
- **Ret etmek**: gurnaýjy programmany täzeden işe giriziň we şol soragda Enter düwmesine basyň
  ýa-da `FONTES_STATS` aýyryň. `stats.json` pozmak entek iberilmedik ähli zady ýatyrýar.

**3. Ýalňyşlyk hasabatlary (diňe siz iberseňiz).** Siz ony soranyňyzda (`fontes report-bug`
ýa-da AI programmaňyzdan Fontes ýalňyşlygy barada habar bermegi haýyş etseňiz), Fontes ilki
size doly hasabaty görkezýär we ony diňe siz tassyklasaňyz iberýär. Onda Fontes wersiýasy,
operasion ulgamyňyzyň maşgalasy, soňky şowsuz gural çagyryşynyň ýurisdiksiýa kody, guralyň ady
we ýalňyşlyk habary (gözleg sözleriňiz we identifikatorlar aýrylan görnüşde), hem-de ýazan
bolsaňyz, bellik bolýar. Bellige müşderileriňiz barada maglumat ýazmaň. Muny üpjün etmek
üçin Fontes soňky ýalňyşlygy kompýuteriňizde saklaýar (keş bukjasyndaky `last-error.json`, her
gezek çalşylýar); ol hiç haçan özbaşdak iberilmeýär.

**4. Lexifina (adaty ýagdaýda açyk).** `get_law_on_date`, `get_law_history`, 91 ýurt we Hindistanyň kanunlary Lexifina-nyň kanun
ýazgysy arkaly okalýar, şonuň üçin olar resmi saýta goşmaça ýa-da onuň ýerine Lexifina-a gidýär. Gözleg sözleriňiz, sitatalaryňyz we senäleriňiz
Lexifina-nyň mugt serwerine, `global-law.lexifina.com`-a gidýär; ony Lexifina dolandyrýar, Fontes
işläp düzüjileri däl. Lexifina serwerinde haýsy guralyň çagyrylandygyny we näçe wagt alandygyny
ýazýandygyny, soralanyny bolsa hiç haçan ýazmaýandygyny resmi beýan edýär; Fontes muny barlap bilmeýär,
we Lexifina-nyň öz şertleri ulanylýar. Lexifina IP salgyňyzy görýär, islendik web serweriň edişi ýaly.
Lexifina-ny doly öçürmek üçin `WLM_LEXIFINA=0` goýuň; şol iki gural we ýurtlar işlemez, hiç zat ol ýere
iberilmeýär.

**5. Täze Zelandiýanyň açary (diňe siz düzseňiz).** `WLM_NZ_LEGISLATION_KEY` diňe `api.legislation.govt.nz` we `www.legislation.govt.nz`-a iberilýär, haýyşyň sähelçesinde, hiç wagt web salgysynda däl. Fontes onuň bilen gaýtadan ugrama yzarlamaýar we öz ýalňyşlyk habarlary ony gaýtalamaýar.

**6. OpenLaw açary (diňe siz düzseňiz).** `WLM_NZ_OPENLAW_KEY` https://www.openlaw.nz/api-key adresinden alan öz mugt açaryňyzdyr. Ol diňe `api.openlaw.nz`-a iberilýär, hiç wagt başga serwere däl. Täze Zelandiýanyň kazyýet kararlary boýunça gözlegleriňiz we salgylamalaryňyz hem şol ýere gidýär. OpenLaw NZ heriji guramasy tarapyndan dolandyrylýar, Fontes işläp düzüjileri tarapyndan däl, we onuň şertleri güýjünde.

**7. Nýu-Yorkuň açary (diňe bir açar goýsaňyz).** `WLM_US_NY_KEY` NY Senate Open Legislation sahypasyndan öz mugt açaryňyz. Ol diňe `legislation.nysenate.gov`-a iberilýär. Ol web salgysynda (URL-iň query bölegi) geçýär, sebäbi bu API-niň ýeke resminama görnüşli usuly. Fontes onuň bilen gaýtadan ugrukdyrmany yzarlamaýar, onuň öz ýalňyşlyk habarlary bolsa ony gaýtalamaýar. Fontes-iň saklaýjysy 2026-12-02-de Nýu-Yorkuň şertleri sahypasyny okady we bu ulanylyşy çäklendirýän hiç zat tapmady.

## Maglumatlar nirä gidýär we näçe wagt saklanýar

Ulanyş sanlary we ýalňyşlyk hasabatlary Fontes işläp düzüjisiniň dolandyrýan kiçi serwerine
(`relay.kinetra.fit`) gidýär. Ol IP salgylaryny saklamaýar: olar diňe ýatda, gysga wagtlap,
haýyş akymlaryny saklamak üçin ulanylýar we web serwer munuň üçin giriş ýazgylaryny saklamaýar.
Sanlar gündelik jemlere goşulýar; aýry-aýry iberilen maglumatlar saklanmaýar. Jemler 2 ýyla
çenli, ýalňyşlyk hasabatlary 1 ýyla çenli saklanýar, soňra pozulýar. Hiç zat satylmaýar we hiç
kime berilmeýär.

Eger bu serwere baryp bolmasa, hiç zat iberilmeýär: sanlar kompýuteriňizde galýar, ýalňyşlyk
hasabatlary bolsa sizi onuň ýerine meseleleri yzarlaýjy ulgama (issue tracker) gönükdirýär.

## Kim jogapkär we haýsy esasda

Ulanyş sanlary we ýalňyşlyk hasabatlary boýunça maglumatlara gözegçilik edýän tarap Fontes
programmasynyň işläp düzüjisi Yüce Karapazar. Habarlaşmak üçin: fontesmcp@proton.me.

Kanuny esas siziň razylygyňyzdyr (UK GDPR-iň we EU GDPR-iň 6(1)(a) maddasy). Ulanyş sanlary
diňe siz razylyk berseňiz, ýalňyşlyk hasabaty bolsa diňe siz ony tassyklanyňyzdan soň iberilýär.
Ýokarda beýan edilişi ýaly ret edip, razylygyňyzy islendik wagt yzyna alyp bilersiňiz; bu öň
iberilen zatlara täsir etmeýär.

## Habarlaşmak

Soraglar ýa-da haýyşlar: fontesmcp@proton.me salgysyna ýazyň ýa-da
<https://github.com/ykarapazar/fontes/issues> salgysynda issue açyň.
