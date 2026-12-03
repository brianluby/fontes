> Bu çeviri makine desteğiyle hazırlanmıştır. Esas olan İngilizce sürümdür.

# Fontes gizlilik bildirimi

Fontes bilgisayarınızda çalışır. Aramalarınız ve açtığınız belgeler bilgisayarınız, aradığınız
kaynaklar (resmî olanlar ile kullandığınızda CourtListener ve Lexifina, aşağıya bakın) ve kullandığınız yapay zekâ uygulaması (o uygulamanın kendi koşulları çerçevesinde)
arasında kalır. Fontes'in kendisi Fontes geliştiricilerine **varsayılan olarak hiçbir şey
göndermez**.

## Bilgisayarınızdan ne çıkabilir ve ne zaman

**1. Güncelleme kontrolü (varsayılan olarak açık).** Fontes günde bir kez, kamuya açık Python paket
dizini olan PyPI'a en yeni sürümün hangisi olduğunu sorar. İstek sizinle veya çalışmanızla ilgili
hiçbir şey taşımaz; her indirmede olduğu gibi PyPI IP adresinizi görür. Kapatmak için
`FONTES_NO_UPDATE_CHECK=1` (uygulama içi bildirim) ve `FONTES_NO_AUTO_UPDATE=1` (kurulum programının
otomatik güncellemeleri) ayarlayın.

**2. Kullanım sayıları (siz açmadıkça kapalı).** Katılmayı seçerseniz (opt-in), Fontes günde bir kez
şunları gönderir:

- Fontes sürümü ve işletim sistemi aileniz (macOS, Windows, Linux);
- gün başına, her aracın her yargı alanı kodu için kaç kez kullanıldığı, örneğin
  "2026-11-10, nl, search_caselaw, 12".

Mesajın tamamı budur. Aramalarınızı, belge veya dava kimliklerini (id), belge metnini, adınızı, bir
hesabı ya da sizin veya bilgisayarınız için herhangi bir kimliği asla içermez. Sayılar gönderilene
kadar bilgisayarınızda bekler (Fontes'in önbellek klasöründe, `stats.json`); gönderim başarısız
olursa bir sonraki günü beklerler.

- **Katılmak (opt in)**: kurulum programı sorduğunda "e" yanıtını verin ya da Fontes sunucusu için
  `FONTES_STATS=1` ayarlayın.
- **Çıkmak (opt out)**: kurulum programını yeniden çalıştırıp o soruda Enter'a basın ya da
  `FONTES_STATS`'ı kaldırın. `stats.json` dosyasını silmek henüz gönderilmemiş her şeyi atar.

**3. Hata bildirimleri (yalnızca siz gönderdiğinizde).** Bir bildirim istediğinizde
(`fontes report-bug` veya yapay zekâ uygulamanızdan bir Fontes hatasını bildirmesini istediğinizde),
Fontes size önce bildirimin tamamını gösterir ve yalnızca siz onaylarsanız gönderir. Bildirim Fontes
sürümünü, işletim sistemi ailenizi, son başarısız araç çağrısının yargı alanı kodunu, araç adını ve
hata mesajını (arama sözcükleriniz ve kimlikler çıkarılmış olarak) ve bir not yazarsanız o notu
içerir. Nota müvekkil bilgilerini yazmayın. Bunu desteklemek için Fontes son hatayı bilgisayarınızda
tutar (önbellek klasöründe `last-error.json`, her seferinde değiştirilir); bu dosya asla tek başına
gönderilmez.

**4. Lexifina (varsayılan olarak açık).** `get_law_on_date`, `get_law_history`, Lexifina'nın hukuk kaydı üzerinden okunan 86 ülke ve Hindistan yasaları resmî siteye ek olarak ya da onun yerine Lexifina'ya da gider. Arama sözcükleriniz, atıflarınız ve tarihleriniz, Fontes geliştiricileri tarafından değil Lexifina tarafından işletilen ücretsiz sunucu `global-law.lexifina.com`'a gider. Lexifina, sunucusunun hangi aracın çağrıldığını ve ne kadar sürdüğünü kaydettiğini, ne sorulduğunu ise asla kaydetmediğini belgeler; Fontes bunu denetleyemez ve Lexifina'nın kendi koşulları geçerlidir. Lexifina, her web sunucusu gibi IP adresinizi görür. Bu iki aracı ve ülkeleri tamamen kapatmak için `WLM_LEXIFINA=0` ayarlayın; bu durumda o iki araç ve ülkeler çalışmaz ve oraya hiçbir şey gönderilmez.

**5. Yeni Zelanda anahtarı (yalnızca siz bir anahtar ayarlarsanız).** `WLM_NZ_LEGISLATION_KEY` yalnızca `api.legislation.govt.nz` ve `www.legislation.govt.nz` adreslerine, bir istek başlığında gönderilir, asla bir web adresinde değil. Fontes anahtarla birlikte bir yönlendirmeyi takip etmez ve kendi hata mesajları anahtarı tekrar etmez.

**6. OpenLaw anahtarı (yalnızca siz bir anahtar ayarlarsanız).** `WLM_NZ_OPENLAW_KEY`, https://www.openlaw.nz/api-key adresinden aldığınız kendi ücretsiz anahtarınızdır. Yalnızca `api.openlaw.nz` adresine gönderilir, başka hiçbir sunucuya asla. Yeni Zelanda mahkeme kararlarına ilişkin aramalarınız ve alıntılarınız da oraya gider. OpenLaw NZ, Fontes geliştiricileri tarafından değil, bir hayır kuruluşu tarafından işletilir ve onun şartları geçerlidir.

**7. New York anahtarı (yalnızca bir anahtar ayarlarsanız).** `WLM_US_NY_KEY`, NY Senate Open Legislation sitesinden aldığınız kendi ücretsiz anahtarınızdır. Yalnızca `legislation.nysenate.gov`'a gönderilir. Web adresinde (URL sorgusu) iletilir, çünkü API'nin belgelenmiş tek yöntemi budur. Fontes bununla bir yönlendirmeyi izlemez ve kendi hata mesajları anahtarı tekrar etmez. Fontes sürdürücüsü, New York'un kullanım koşulları sayfasını 2026-12-02 tarihinde okudu ve bu kullanımı kısıtlayan hiçbir şey bulmadı.

## Nereye gider ve ne kadar süre saklanır

Kullanım sayıları ve hata bildirimleri, Fontes geliştiricisinin işlettiği küçük bir sunucuya gider
(`relay.kinetra.fit`). Bu sunucu hiçbir IP adresi saklamaz: IP adresleri yalnızca bellekte, kısa
süreliğine, istek yağmurlarını durdurmak için kullanılır ve web sunucusu bunun için hiçbir erişim
kaydı tutmaz. Sayılar günlük toplamlara eklenir; tek tek gönderimler saklanmaz. Toplamlar en fazla
2 yıl, hata bildirimleri en fazla 1 yıl saklanır, ardından silinir. Hiçbir şey satılmaz veya
paylaşılmaz.

O sunucuya ulaşılamazsa hiçbir şey gönderilmez: sayılar bilgisayarınızda kalır ve hata bildirimleri
sizi bunun yerine sorun takip sistemine (issue tracker) yönlendirir.

## Kim sorumludur ve hangi hukuki sebebe dayanarak

Kullanım sayıları ve hata bildirimleri için veri sorumlusu, Fontes'in geliştiricisi Yüce
Karapazar'dır. İletişim: fontesmcp@proton.me.

Hukuki sebep açık rızanızdır (UK GDPR ve EU GDPR madde 6(1)(a)). Kullanım sayıları yalnızca
katılmayı seçerseniz, bir hata bildirimi ise yalnızca siz onayladıktan sonra gönderilir. Yukarıda
açıklandığı şekilde çıkarak rızanızı istediğiniz zaman geri çekebilirsiniz; bu, daha önce
gönderilmiş olanı etkilemez.

## İletişim

Sorular veya talepler: fontesmcp@proton.me adresine e-posta gönderin ya da
<https://github.com/ykarapazar/fontes/issues> adresinde bir issue açın.
