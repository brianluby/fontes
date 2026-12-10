> Bu mashina yordamida qilingan tarjima. Ingliz tilidagi matn asosiy hisoblanadi.

# API kalitlari

Fontes’ning deyarli har bir manbasi kalitsiz ishlaydi. Toʻrtasiga bepul kalit kerak:

| Kalit | Nimani ochadi | Usiz |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | Fransiya: Judilibre (sud qarorlari) va Légifrance (qonunchilik) | Fransiya oʻchiq. `list_jurisdictions` uni nofaol deb koʻrsatadi. |
| `WLM_US_GOVINFO_KEY` | Amerika Qoʻshma Shtatlari: govinfo qidiruvi (federal sud qarorlari, Statutes at Large, public laws) | Fontes umumiy `DEMO_KEY` dan foydalanadi: har bir IP manzil uchun kuniga taxminan 10 ta qidiruv. Maʼlum qarorni ochish va US Code uchun kalit kerak emas. |
| `WLM_US_COURTLISTENER_KEY` | AQSh shtatlari sudlari (`us-states`): CourtListener’dan barcha 50 shtat va DC ning oliy va apellyatsiya sudlari qarorlari | Usiz CourtListener qarorlari oʻchiq (`list_jurisdictions` ularni nofaol deb koʻrsatadi). Illinoys, Janubiy Dakota, Washington, West Virginia, Virginia, Montana, Men, Ayova, Nyu-Meksiko, Rod-Aylend, Kolumbiya okrugi, Kolorado, Konnektikut, Ogayo, Vayoming va Delaver sudlari hamda Lexifina yozuvidagi eski qarorlar hali ham javob beradi. |
| `WLM_NZ_LEGISLATION_KEY` | Yangi Zelandiya: qonunchilik Parliamentary Counsel Office dan (legislation.govt.nz), rasmiy nashriyotdan | Yangi Zelandiya hali ham Lexifina yozuvidan javob beradi, oldingidek (rasmiy nashriyot emas, va u kechikishi mumkin). |
| `WLM_NZ_OPENLAW_KEY` | Yangi Zelandiya sud qarorlari OpenLaw NZ dan (rasmiy emas; OpenLaw shartlari qoʻllaniladi; tijorat maqsadida boʻlmagan foydalanish). Nusxa 2024-yil yanvarida tugaydi (District Court dagi ACC apellyatsiyalari: 2019-yil avgust) | Yangi Zelandiya sud qarorlari oʻchiq emas. |
| `WLM_US_NY_KEY` | Nyu-York qonunchiligi (NYS Laws) NY Senate Open Legislation saytidan, legislation.nysenate.gov | Nyu-York qonunlari hali ham Lexifina yozuvidan javob beradi (rasmiy nashr etuvchi emas va kechikishi mumkin). |

Kalitlar ixtiyoriy. Ularni keyinroq qoʻshishingiz mumkin.

## Kalit qoʻshish

**Oʻrnatuvchi bilan.** Fontes sozlangach, oʻrnatuvchi kalitlar qoʻshishni taklif qiladi. Mac’da
**Kalitlarni qoʻshish** ni yoki oʻtkazib yuborish uchun **Tayyor** ni bosing; Windows’da savolga
javob bering (oʻtkazib yuborish uchun Enter tugmasini bosing). Kalitlarni
keyinroq qoʻshish yoki oʻzgartirish uchun **Add or change keys** ni ishga tushiring:

- Mac: Fontes Installer ilovasini qayta oching va **Kalitlarni qoʻshish yoki oʻzgartirish** ni
  tanlang.
- Windows: Start menu ni oching, keyin **Fontes** → **Kalitlarni qoʻshish yoki oʻzgartirish**.

Yozilgan matn yashirin. Har bir kalit uchun: uni joylashtiring, mavjudini saqlab qolish uchun
Enter tugmasini bosing yoki olib tashlash uchun `-` yozing. Kalitlar Fontes allaqachon oʻrnatilgan
har bir ilovaga yoziladi.

**Claude Desktop kengaytmasi (.mcpb) bilan.** Claude > Settings > Extensions > Fontes ni oching va
maydonlarni toʻldiring. Ularning hammasi ixtiyoriy.

**Qoʻlda.** Oʻzgaruvchilarni ilovangiz MCP sozlamasidagi `fontes` yozuvining `env` blokiga
qoʻshing:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Har qanday oʻzgarishdan keyin ilovani qayta ishga tushiring.

## Fransiya: PISTE (bepul)

1. [piste.gouv.fr](https://piste.gouv.fr) da hisob yarating. Bu PISTE shartlarini (CGU) qabul qilishni anglatadi.
2. API > **Consentement CGU API** ga oʻting. **JUDILIBRE** va **Légifrance** (production) shartlarini qabul qiling.
3. **Ishlab chiqarish ilovasini** (production application) yarating. Siz uchun yaratilgan
   `APP_SANDBOX` ishlab chiqarish muhitiga kira olmaydi. “Modifier l'application” da
   **JUDILIBRE (production)** va **Légifrance (production)** ni belgilang, soʻng qoʻllang.
4. Ilovaning **Authentification** yorligʻini oching. `client_id` va `client_secret` ni nusxalang.
5. **Add or change keys** ni ishga tushiring va ularni joylashtiring.

Shartlar qisqacha:

- Maʼlumotlar: Licence Ouverte / Etalab 2.0. Qayta foydalanish, shu jumladan tijoriy, manba koʻrsatilgan holda ruxsat etiladi.
- Kirish maʼlumotlaringizni eʼlon qilmang va boshqalarga bermang. Agar ular oshkor boʻlsa, PISTE’ga xabar bering.
- Légifrance API beta xizmat. U toʻxtatilishi mumkin va kvotalari bor (soniyada, daqiqada va kunda).
- Légifrance matnlari haqiqiy (autentik) versiya emas. Faqat imzolangan Journal officiel PDF haqiqiy hisoblanadi.
- Judilibre: sudyalar yoki sud xodimlarining ismlaridan ularning faoliyatini baholash, solishtirish
  yoki bashorat qilish uchun foydalanmang (Code de l'organisation judiciaire, L111-13-modda;
  jinoyat).
- Judilibre: GDPR’ga rioya qiling. Taraflarni qayta identifikatsiya qilishga urinmang.

Kvotalaringiz PISTE’da: API Sélectionnées > Actions > Consulter les quotas.

## Amerika Qoʻshma Shtatlari: api.data.gov (bepul)

1. [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) ga (kalit ekranda koʻrsatiladi)
   yoki [api.data.gov/signup](https://api.data.gov/signup/) ga (kalit sizga elektron pochta orqali
   yuboriladi) oʻting.
2. Ismingiz va elektron pochtangizni kiriting. “how will you use it” maydoni ixtiyoriy.
3. 40 belgili kalitni nusxalang.
4. **Add or change keys** ni ishga tushiring va uni AQSh kaliti sifatida joylashtiring.

Shartlar qisqacha:

- Oʻz kalitingiz bilan govinfo soatiga 36 000 tagacha soʻrovga ruxsat beradi.
- API’ga xos foydalanish shartlarini topa olmadik (api.data.gov/terms/ mavjud emas).
  Tasdiqlanmagan. [govinfo siyosatlari](https://www.govinfo.gov/about/policies) va
  [data.gov maxfiylik siyosati](https://data.gov/privacy-policy/) ga qarang.
- Kalitni oʻzingizda saqlang.

## AQSh shtatlari sudlari: CourtListener (bepul)

CourtListener’ni [Free Law Project](https://free.law) yuritadi. Bu notijorat tashkilot 2010-yildan beri AQSh sudlarining qarorlarini yigʻib, ularni hamma uchun bepul qilib kelmoqda. Oʻz hisobiga koʻra, unda toʻqqiz milliondan ortiq qaror bor. Bu rasmiy manba emas: sudlar oʻz qarorlarini oʻzlari eʼlon qiladi, CourtListener esa ularni sudlarning veb-saytlaridan va skanerlangan qonun hisobotlaridan yigʻadi. Fontes’ning undan olingan har bir javobi buni bildiradi. Fontes Free Law Project bilan bogʻliq emas.

1. [courtlistener.com](https://www.courtlistener.com/sign-in/) da bepul hisob yarating.
2. Profilingizni oching va API tokeningizni nusxalang.
3. **Add or change keys** ni ishga tushiring va uni CourtListener kaliti sifatida joylashtiring.

Shartlar qisqacha ([toʻliq shartlar](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Token faqat sizniki: uni boshqalarga bermang, boshqalarning tokeni bilan birlashtirmang va qayta sotmang, bir nechta hisobdan foydalanmang.
- Sun’iy intellekt ilovasi tokeningiz bilan nima qilishi uchun siz javobgarsiz.
- Sun’iy intellektning ularning maʼlumotlari tahlilini Free Law Project tomonidan tayyorlangan, maʼqullangan yoki tekshirilgan deb koʻrsatmang.
- Bepul hisob daqiqasiga 5 ta, soatiga 50 ta va kuniga 125 ta soʻrovga ruxsat beradi. Bitta qidiruv bitta soʻrov; qarorni ochish ikkita soʻrov. Free Law Project aʼzoligi cheklovlarni oshiradi.
- CourtListener aniqlikka kafolat bermaydi. Qarorga tayanishdan oldin uni sudning nusxasi bilan solishtiring.

## Yangi Zelandiya: Parliamentary Counsel Office (bepul)

Shu kalit bilan Yangi Zelandiya qonunchiligi (Acts va regulations) rasmiy nashriyot legislation.govt.nz dan oʻqiladi. Usiz, Yangi Zelandiya Lexifina yozuvidan javob berishda davom etadi.

1. contact@pco.govt.nz ga ismingiz va kalit nima uchun kerakligi bilan xat yozing (masalan, "AI yordamchisi bilan huquqiy tadqiqot").
2. Kalit elektron pochta orqali keladi. Muallif (maintainer) kaliti ikki kun ichida keldi; bu va’da emas.
3. Uni ishlatish orqali siz PCO ning [API terms of use](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) shartlariga rozilik bildirasiz.
4. **Add or change keys** ni ishga tushiring va uni Yangi Zelandiya kaliti sifatida joylashtiring.

Qisqacha shartlar:

- Kalit sizga shaxsiy: uni hech qachon ulashmang va boshqalar uchun dasturiy taʼminot bilan birga joylashtirmang.
- Limit har bir kalit uchun kuniga 10 000 so’rov (Yangi Zelandiya vaqti bilan yarim tunda yangilanadi) va 5 daqiqada har bir IP manzil uchun 2 000 so’rov.
- Agentlik tomonidan nashr etilgan ikkilamchi qonunchilik (PCO tomonidan emas) pilot xizmatdan keladi va noto’g’ri yoki to’liq bo’lmasligi mumkin (clause 8). Fontes bunday hujjatlarni ularning havolalari bilan ko’rsatadi. U faqat matni legislation.govt.nz da bo’lganda o’qiydi va buni ogohlantirish bilan aytadi; matn agentlikning o’z saytida bo’lsa, faqat havolalarni ko’rsatadi va uni o’qimaydi.
- Kalit bilan Fontes oʻtgan versiyalarni ham rasmiy saytdan oʻqiydi: `get_legislation_provision`, `get_legislation_text` yoki `get_legislation_toc` ga `date` bering. `get_law_on_date` va `get_law_history` hali ham Lexifina yozuvidan foydalanadi.
- Kalit faqat `api.legislation.govt.nz` va `www.legislation.govt.nz` ga, sarlavhada, https orqali yuboriladi. U boshqa manzilga, hatto qayta yo’naltirishdan keyin ham yuborilmaydi.

## Nyu-York: Open Legislation (bepul)

Nyu-York uchun oʻzingizning bepul kalitingiz kerak. U bilan Nyu-York qonunlari (NYS Laws) NY Senate Open Legislation saytidan, legislation.nysenate.gov dan oʻqiladi. Kalitsiz Nyu-York hali ham Lexifina yozuvidan javob beradi.

1. NY Senate Open Legislation saytidan (legislation.nysenate.gov) oʻzingizning bepul kalitingizni oling.
2. **Kalitlarni qoʻshish yoki oʻzgartirish** ni ishga tushiring va uni Nyu-York kaliti sifatida joylashtiring.

Bilib olish kerak:

- Kalit veb-manzilda (URL soʻrovi) legislation.nysenate.gov ga yuboriladi; API ning yagona hujjatlashtirilgan usuli shu. Hatto yoʻnaltirishdan keyin ham boshqa hech qanday manzilga yuborilmaydi.
- Fontes mas'ul shaxsi 2026-12-02 kuni Nyu-Yorkning shartlar sahifasini oʻqidi va bu foydalanishni cheklaydigan hech narsa topmadi.

## Kalitlar qayerda saqlanadi

- **Oʻrnatuvchi bilan yoki qoʻlda:** oddiy matn sifatida har bir ilovaning MCP sozlamalar faylida,
  `fontes` yozuvining `env` blokida. Foydalanuvchi fayllaringizni oʻqiy oladigan har kim
  kalitlarni ham oʻqiy oladi.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` yoki `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Claude Desktop kengaytmasi (.mcpb):** Claude bu maydonlarni oʻz sozlamalarida saqlaydi va
  ularni tizimingizning xavfsiz saqlash joyi bilan himoya qiladi (Mac’da Keychain, Windows’da
  Credential Manager).

Har bir oʻzgarishdan oldin oʻrnatuvchi sozlamalar faylining nusxasini uning yonida saqlaydi
(`<file>.fontes-backup-<time>`). Kalitlar qoʻshilgandan keyin yaratilgan nusxalarda ham kalitlar
boʻladi. Kerak boʻlmagan eski nusxalarni oʻchiring.

## Kalitni oʻzgartirish yoki olib tashlash

- **Add or change keys** ni ishga tushiring. Almashtirish uchun yangi kalitni joylashtiring yoki olib tashlash uchun `-` yozing.
- Yoki `env` blokini qoʻlda tahrirlang va ilovani qayta ishga tushiring.
- Fontes’ni oʻchirish uning butun yozuvini, kalitlar bilan birga, olib tashlaydi. Zaxira nusxalarni oʻchirmaydi.
- Agar kalit oshkor boʻlgan boʻlsa, uni manbada ham almashtiring: PISTE’da ilovangiz uchun yangi
  kirish maʼlumotlarini yarating, api.data.gov uchun esa yangi kalitga roʻyxatdan oʻting.

## Koʻrishingiz mumkin boʻlgan xabarlar

| Xabar | Maʼnosi |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Fransiya kaliti yoʻq. Uni qoʻshing. |
| `Inactive: needs a free PISTE account. ...` (`list_jurisdictions` da) | Xuddi shu. |
| `PISTE refused the client credentials ...` | ID yoki secret notoʻgʻri yoki endi amal qilmaydi. Ikkalasini Authentification yorligʻidan qayta nusxalang. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Ilovangiz bu API’ga obuna boʻlmagan yoki uning shartlarini qabul qilmagansiz. 2- va 3-qadamlarga qarang. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | AQSh kaliti yoʻq. Qidiruv kuniga bir necha chaqiruv uchun ishlaydi. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Namoyish kaliti tugadi. Oʻz kalitingizni qoʻshing. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Kalit notoʻgʻri yoki hali elektron xatdan faollashtirilmagan. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Kalit yoʻq, notoʻgʻri yoki bekor qilingan. Uni qayta nusxalang yoki contact@pco.govt.nz dan soʻrang. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Kalitda boʻsh joy yoki kalitda boʻlmaydigan boshqa belgi bor. Qoʻshimcha matnsiz qayta joylang. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Sayt soʻrovni rad etdi. Fontes buni aylanib oʻtmaydi; sahifani brauzerda oching. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Yangi Zelandiya vaqti bilan yarim tungacha kuting. |

Boʻsh qiymat kalit yoʻqligi bilan bir xil.

## Ruxsatlar (WLM_PERMITTED)

Bu API kaliti emas va oʻrnatuvchi uni oʻrnatmaydi. **Uni faqat oʻzingizda shu ruxsat boʻlsa
oʻrnating.**

Baʼzi manbalar sukut boʻyicha oʻchiq, chunki ularning yozma shartlari ruxsatsiz
avtomatlashtirilgan foydalanishni taqiqlaydi. Agar nashriyotchining ruxsati boʻlsa, manbani uning
kodini `env` blokidagi `WLM_PERMITTED` ga vergul bilan ajratib qoʻshish orqali yoqing:
`"WLM_PERMITTED": "in,de"`.

| Kod | Manba |
|---|---|
| `az` | Ozarbayjon: e-qanun.az (Adliya vazirligi) |
| `bh` | Bahrayn: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Kolumbiya: Función Pública, Gestor Normativo (konsolidatsiyalangan qonunchilik) |
| `de` | Germaniya: NeuRIS (federal huquqiy axborot portali, sinov xizmati) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Gretsiya: Milliy bosmaxona, Hukumat axborotnomasi qidiruvi (search.et.gr) |
| `mu` | Mavrikiy: Oliy sud (supremecourt.govmu.org) |
| `sg` | Singapur: sud qarorlari (elitigation.sg) |

Ruxsatsiz Fontes shunday xabar beradi: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
