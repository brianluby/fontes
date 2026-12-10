> Bu çeviri makine desteğiyle hazırlanmıştır. Esas olan İngilizce sürümdür.

# Fontes: sorular ve yanıtlar

## Fontes nedir?

Ücretsiz, açık kaynaklı bir MCP sunucusudur (Apache 2.0). Model Context Protocol'ü konuşan her uygulamanın (Claude, Codex, Cursor, VS Code, Gemini CLI ve diğerleri) 130 yargı alanında ve uluslararası mahkemede mahkeme kararlarını ve mevzuatı mahkeme ve devlet internet sitelerinde canlı olarak aramasını sağlar; buna ek olarak Lexifina'nın kaydı üzerinden 86 ülke daha (aşağıya bakın). Her sonuç kaynağını belirtir ve asıl metne bağlantı verir.

## Metinler resmî mi?

Çoğunlukla evet, ama her zaman değil.

- Kaynakların çoğu bir mahkeme, bir bakanlık veya bir resmî gazete tarafından işletilir.
- Bazı konsolide metinler bir devlet tarafından yayımlanır, ancak açıkça resmî değildir: yalnızca
  resmî gazete asıl metindir.
- Birkaç kaynak hiç devlet sitesi değildir (örneğin LexiVox, LawPhil, Maqam, Wikisource).

Fontes, bunlardan birinden gelen her yanıta "Resmî olmayan kaynak" uyarısı ekler. Herhangi bir şeye
atıf yapmadan önce resmî yayını kontrol edin. [README](README.md#kapsam) içindeki kapsam tablosu ve
`list_jurisdictions` her yargı alanının kaynağını belirtir.

## Hangi yargı alanlarını kapsıyor ve ne ölçüde?

130 adaptör: 113 BM üyesi devlet, Hong Kong, Kosova, Filistin, Tayvan, DIFC Mahkemeleri, ABD eyalet mahkemeleri ve 11 uluslararası mahkeme ve kuruluş (Avrupa İnsan Hakları Mahkemesi, AB, UAD ve DTÖ gibi).

Kapsam çok farklıdır. Katı bir kurala göre (en yüksek genel mahkemenin emsal kararlarına ya da
anayasa ve temel kanunlara eksiksiz ulaşılması), 130'ün 72'si kapsanmış sayılır.
[COVERAGE.md](../../COVERAGE.md) (İngilizce), her yargı alanı için Fontes'in neye ulaştığını, neye
ulaşmadığını ve nedenini listeler.

## API anahtarına ihtiyacım var mı?

Neredeyse her yargı alanı için hayır. Bazı kaynaklar ücretsiz bir anahtar gerektirir: bkz.
[KEYS.md](KEYS.md).

- **Fransa:** evet. `WLM_FR_PISTE_CLIENT_ID` ve `WLM_FR_PISTE_CLIENT_SECRET` ayarlanana kadar Fransa
  kapalıdır. Bunlar, Judilibre ve Légifrance'a abone edilmiş bir uygulamaya sahip ücretsiz bir PISTE
  hesabından (piste.gouv.fr) alınır.
- **Amerika Birleşik Devletleri:** isteğe bağlı. İçtihat araması anahtar olmadan çalışır, ancak
  ortak demo anahtarı IP adresi başına günde yalnızca yaklaşık 10 aramaya izin verir.
  `WLM_US_GOVINFO_KEY` içine konan ücretsiz bir api.data.gov anahtarı bu sınırı yükseltir.
- **ABD eyalet mahkemeleri:** kısmen. Eyaletlerin yüksek ve istinaf mahkemelerinin kararları (`us-states`), `WLM_US_COURTLISTENER_KEY` değerini kendi ücretsiz API token'ınıza ayarladığınızda CourtListener'dan gelir. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, Columbia Bölgesi, Colorado, Connecticut, Ohio, Wyoming ve Delaware mahkemeleri doğrudan mahkemelerin sitelerinden okunur; daha eski kararlar ise anahtar gerekmeden Lexifina'nın kaydından gelir. CourtListener, kâr amacı gütmeyen Free Law Project tarafından işletilir; resmî bir kaynak değildir ve her yanıt bunu belirtir.
- **Yeni Zelanda:** isteğe bağlı. Anahtar olmadan Yeni Zelanda mevzuatı önceki gibi Lexifina'nın kaydından yanıt vermeye devam eder. `WLM_NZ_LEGISLATION_KEY` (Parliamentary Counsel Office'ten kendi ücretsiz anahtarınız, contact@pco.govt.nz adresine e-posta ile) ile Fontes bunu legislation.govt.nz'den okur. Anahtar kişiseldir ve yalnızca o siteye ve API'sine gönderilir.
- **Yeni Zelanda mahkeme kararları:** isteğe bağlı. `WLM_NZ_OPENLAW_KEY` (https://www.openlaw.nz/api-key adresinden kendi ücretsiz anahtarınız) ile Fontes, Yeni Zelanda mahkeme kararlarını OpenLaw NZ'den arayabilir ve okuyabilir. OpenLaw'ın koşulları geçerlidir, kullanım ticari amaçlı değildir ve kaynak resmi değildir. Kopya Ocak 2024'te sona erer (District Court'taki ACC itirazları: Ağustos 2019). Anahtar yalnızca api.openlaw.nz'ye gönderilir.
- **New York mevzuatı:** isteğe bağlı. New York için NY Senate Open Legislation sitesinden (legislation.nysenate.gov) kendi ücretsiz anahtarınız gerekir. Bunu `WLM_US_NY_KEY` olarak ayarlayın; Fontes New York kanunlarını o siteden okur. Anahtar olmadan bunlar hâlâ Lexifina kaydından yanıtlanır. Anahtar web adresinde legislation.nysenate.gov'a gönderilir; bu API'nin belgelenmiş tek yöntemidir ve başka hiçbir yere gönderilmez. Fontes sürdürücüsü, New York'un kullanım koşulları sayfasını 2026-12-02 tarihinde okudu ve bu kullanımı kısıtlayan hiçbir şey bulmadı.

Bunları uygulamanızın MCP ayarlarında Fontes sunucusu için ortam değişkenleri olarak ayarlayın.
Kurulum programları kurulumdan sonra bunları sorar ve **Anahtar ekle veya değiştir**
başlatıcısı daha sonra bunları değiştirir.

Bundan ayrı olarak, birkaç kaynak kullanım koşullarında otomatik erişimin yayıncının iznini
gerektirdiğini belirtir. Bunlar OFF olarak işaretlidir ve kapalı kalır. Bir anahtar bunu
değiştirmez; yalnızca yayıncının izni değiştirir (o durumda `WLM_PERMITTED=<codes>` ayarlayın).

## Eski sürümler ve ek ülkeler nereden geliyor?

13 ülkede eski sürümler resmî yayıncıdan gelir: Avustralya, Avusturya, İspanya, Japonya, Fransa, Hollanda, Slovakya, Brezilya, Birleşik Krallık, Yeni Zelanda, Kosta Rika, Arnavutluk ile Trinidad ve Tobago. `get_legislation_provision`, `get_legislation_text` veya `get_legislation_toc` araçlarına `date` verin; yanıt sürümü ve yürürlükte olduğu tarihleri belirtir. Yeni Zelanda kendi ücretsiz anahtarınızı gerektirir (bkz. KEYS.md). Arnavutluk ile Trinidad ve Tobago anlık kopyalar tutar, bu yüzden daha sonraki bir değişiklik eksik olabilir. Başka her yerde eski sürümler Lexifina'dan gelir.

[Lexifina](https://github.com/lexifina/global-law) yaklaşık 200 ülkenin hukukunu git geçmişi olarak tutar: her değişiklik, yürürlüğe girdiği güne tarihlenmiş bir commit'tir. Fontes bunu Lexifina'nın ücretsiz barındırılan sunucusu üzerinden okur. İki araç bunu kullanır: `get_law_on_date` (bir hükmün bir tarihte, geçmişte de olsa, yürürlükteki hâli ve onu en son değiştiren kanun) ve `get_law_history` (bir hükmü değiştiren her kanun ya da iki tarih arasındaki kelime kelime değişiklik). Fontes ayrıca bu yolla 86 ülke ve bölge daha okur; yalnızca mevzuat için (örneğin Gana, Kenya, Sri Lanka, Kazakistan, Rusya, Güney Kore, Belçika, Litvanya, Ukrayna, Malezya, Tayland ve Suudi Arabistan). Bunlar, resmî olarak canlı kapsanan 130 adaptörden ayrıdır; ülkeye göre kapsam çok değişir (Kenya'nın ulusal kaydı 9 kanun içerir). Hindistan'ın kanunları da Lexifina'nın kaydından gelir, çünkü India Code'un koşulları otomatik erişimi yasaklar; Yüksek Mahkeme kararları canlıdır.

Lexifina resmî yayıncı değildir ve kaydı canlı değildir. Her yanıt Lexifina'yı kaynak olarak adlandırır, resmî yayıncının sayfasına bağlantı verir ve kaydın ne kadar ileri gittiğini belirtir.

Lexifina, resmî hukuk metinlerinin telif hakkıyla korunmadığı görüşündedir; bu yüzden bazı ülkelerde, koşulları Fontes'in kullanmasını engelleyen siteleri kopyalar. Fontes kendi getirdiği her şey için her kaynağın yazılı kullanım koşullarına ve istek sınırlarına uyar; Lexifina üzerinden gelenler, her ülke için depolarında kayıtlı olan Lexifina'nın kendi değerlendirmesini izler. Bazıları kullanımı kısıtlar (Kenya'nın yayıncısı: CC BY-NC).

## Bilgisayarımdan ne çıkıyor?

Aramalarınız yalnızca aranan kaynağa gider (Lexifina araçları ve ülkeleri için bu, Lexifina'nın sunucusudur). Fontes veritabanı tutmaz ve hesap gerektirmez.

Kaynakların dışında Fontes, günde bir kez PyPI'a daha yeni bir sürüm olup olmadığını sorar
(`FONTES_NO_UPDATE_CHECK=1` ile kapatın). Kullanım sayıları siz açmadıkça kapalıdır ve bir hata
bildirimi yalnızca siz onu görüp onayladıktan sonra gönderilir. Yapay zekâ uygulamanız, sohbetinizi
kendi koşulları çerçevesinde görür.

Tüm ayrıntılar: [PRIVACY.md](PRIVACY.md).

## Bu hukuki danışmanlık mı?

Hayır. Fontes bir araştırma aracıdır. Metinleri bulur; bunların sizin davanız için ne anlama
geldiğini söylemez ve kullanılması kimseyle avukat–müvekkil ilişkisi kurmaz. Yapay zekâ uygulaması
bir metni yanlış okuyabilir; bu yüzden bir karara veya hükme güvenmeden önce tamamını okuyun.
Danışmanlık için sorunuzun ortaya çıktığı yerde yetkili bir avukata başvurun.

## Kim sürdürüyor? Çalışmaya devam edecek mi?

Tek bir kişi: Yüce Karapazar. Fontes'in arkasında bir şirket, destek sözleşmesi veya hizmet düzeyi
taahhüdü yoktur. Hiçbir hukuki hizmet sunulmaz.

Kaynaklar günde bir kez kontrol edilir ve sonuçlar
[durum sayfasında](https://ykarapazar.github.io/fontes/status/?lang=tr) yayımlanır. Mahkeme ve devlet
internet siteleri haber vermeden değişir, bu yüzden bir kaynak her an bozulabilir. Herhangi bir
kaynağın ya da Fontes'in kendisinin çalışmaya devam edeceğinin garantisi yoktur. Fontes "olduğu gibi",
garanti olmaksızın sunulur ([LICENSE](../../../LICENSE) dosyasının 7. ve 8. bölümleri).

## Bir metin yanlış, güncel değil ya da bir kaynak bozuk. Nasıl bildiririm?

- "Broken or wrong source" formuyla bir issue açın:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Hangi yargı alanı olduğunu, ne
  sorduğunuzu, ne aldığınızı ve doğru metni gösteren resmî sayfayı belirtin.
- Ya da yapay zekâ uygulamanızdan "bir Fontes hatası bildirmesini" isteyin (veya `fontes report-bug`
  komutunu çalıştırın). Herhangi bir şey gönderilmeden önce bildirimi görürsünüz.
- Ya da fontesmcp@proton.me adresine e-posta gönderin.

Bir bildirime müvekkil bilgilerini veya gizli olguları yazmayın.

**Kaynaklardan birini işletiyorsanız** ve bir şey yanlışsa (kullanım koşullarınız, robots.txt'niz,
istek sınırlarınız), fontesmcp@proton.me adresine e-posta gönderin. Kaynak düzeltilecek veya
kapatılacaktır.

## Fontes, barındırılan (hosted) hukuki araştırma araçlarından nasıl farklı?

- **Bilgisayarınızda çalışır.** Fontes sunucusu ve hesap yoktur. Bu aynı zamanda yalnızca yerel bir
  MCP sunucusu başlatabilen uygulamalarda (Claude Desktop, ChatGPT masaüstü uygulaması, Codex, Cursor, VS Code ve benzerleri)
  çalıştığı, yalnızca barındırılan bağlayıcıları (connector) kabul eden salt web uygulamalarında
  çalışmadığı anlamına gelir.
- **Veritabanı yoktur.** Her arama canlı olarak yayıncının kendi internet sitesine veya API'sine
  gider; bu yüzden sonuçlar kaynak kadar günceldir ve arama kalitesi kaynağın kendisininkidir.
  Seçilmiş bir dizin üzerinde anlamsal (semantik) arama yoktur.
- **Kullanım sınırı koymaz.** Fontes'in aylık çağrı sınırı yoktur. Her internet sitesine yaptığı
  istekleri aralıklandırır ve bazı kaynaklar ne kadar hızlı veya ne sıklıkta sorgulanabileceklerini
  sınırlar.
- **Açık kaynaklıdır.** Her adaptörü okuyabilir ve her metnin tam olarak nereden geldiğini
  görebilirsiniz.
- **Arkasında bir satıcı yoktur.** Sözleşme, destek masası veya kesintisiz çalışma taahhüdü yoktur
  (bkz. "Kim sürdürüyor?").

## Hangi uygulama ve sistemlerle çalışır?

Yerel (stdio) bir sunucu çalıştırabilen her MCP uygulamasıyla, örneğin Claude Desktop, Claude Code,
Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio ve Cline. Fontes macOS,
Windows ve Linux'ta, uv'nin çalıştığı her yerde (Python 3.13+) çalışır. Mac'te veya Windows PC'de tek tıkla kurulum programı
Claude Desktop, Codex (ve ChatGPT masaüstü uygulaması), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio ve Cline'ı tek
seferde kurar. Her uygulama için adımlar: [INSTALL.md](INSTALL.md).

## Kod katkısında bulunabilir miyim?

Şu anda hayır. Issue'lar, kaynak bildirimleri ve yargı alanı talepleri memnuniyetle karşılanır. Bkz.
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
