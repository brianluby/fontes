> این ترجمه با کمک ماشین انجام شده است. نسخه انگلیسی معتبر است.

# کلیدهای API

تقریباً همه منابع Fontes بدون کلید کار می‌کنند. چهار منبع به یک کلید رایگان نیاز دارند:

| کلید | چه چیزی را فعال می‌کند | بدون آن |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | فرانسه: Judilibre (آرای دادگاه‌ها) و Légifrance (قوانین و مقررات) | فرانسه خاموش است. `list_jurisdictions` آن را غیرفعال نشان می‌دهد. |
| `WLM_US_GOVINFO_KEY` | ایالات متحده: جست‌وجوی govinfo (آرای دادگاه‌های فدرال، Statutes at Large، قوانین عمومی) | Fontes از `DEMO_KEY` مشترک استفاده می‌کند: حدود ۱۰ جست‌وجو در روز برای هر نشانی IP. باز کردن یک رأی مشخص و US Code به کلید نیاز ندارند. |
| `WLM_US_COURTLISTENER_KEY` | دادگاه‌های ایالتی ایالات متحده (`us-states`): آرای دادگاه‌های عالی و تجدیدنظر هر ۵۰ ایالت و DC، از CourtListener | آرای CourtListener غیرفعال‌اند (`list_jurisdictions` آن‌ها را غیرفعال نشان می‌دهد). دادگاه‌های Illinois، South Dakota، Washington، West Virginia، Virginia، مونتانا، مین، آیووا، نیومکزیکو، رود آیلند، ناحیه کلمبیا، کلرادو، کانکتیکت، اوهایو، وایومینگ و دلاور و آرای قدیمی‌تر از ثبت Lexifina همچنان پاسخ می‌دهند. |
| `WLM_NZ_LEGISLATION_KEY` | نیوزیلند: قانون‌گذاری Parliamentary Counsel Office (legislation.govt.nz)، ناشر رسمی | نیوزیلند همچنان مانند قبل از ثبت Lexifina پاسخ داده می‌شود (ناشر رسمی نیست و ممکن است عقب باشد). |
| `WLM_NZ_OPENLAW_KEY` | آرای دادگاه‌های نیوزیلند از OpenLaw NZ (غیررسمی؛ شرایط OpenLaw اعمال می‌شود؛ استفاده غیرتجاری). نسخه در ژانویه ۲۰۲۴ تمام می‌شود (تجدیدنظرخواهی‌های ACC در دادگاه ناحیه: اوت ۲۰۱۹) | آرای دادگاه‌های نیوزیلند خاموش است. |
| `WLM_US_NY_KEY` | قوانین نیویورک (NYS Laws) از سایت NY Senate Open Legislation، legislation.nysenate.gov | قوانین نیویورک همچنان از ثبت Lexifina پاسخ داده می‌شوند (ناشر رسمی نیست و ممکن است عقب باشد). |

کلیدها اختیاری هستند. می‌توانید آن‌ها را بعداً اضافه کنید.

## افزودن کلید

**با نصب‌کننده.** پس از راه‌اندازی Fontes، نصب‌کننده پیشنهاد می‌دهد کلید اضافه کنید. روی Mac، روی
**افزودن کلیدها** کلیک کنید، یا برای رد شدن روی **انجام شد**؛ روی Windows، به پرسش پاسخ دهید (برای رد شدن
Enter را بزنید). برای افزودن یا تغییر کلیدها در آینده، **Add or change keys** را اجرا کنید:

- Mac: برنامه Fontes Installer را دوباره باز کنید و **افزودن یا تغییر کلیدها** را انتخاب کنید.
- Windows: منوی Start را باز کنید، سپس **Fontes** و بعد **افزودن یا تغییر کلیدها**.

آنچه تایپ می‌کنید نمایش داده نمی‌شود. برای هر کلید: آن را paste کنید، برای نگه داشتن مقدار فعلی Enter را بزنید، یا برای
حذف آن `-` را تایپ کنید. کلیدها به هر برنامه‌ای که از قبل Fontes را دارد اضافه می‌شوند.

**با افزونه Claude Desktop (.mcpb).** Claude > Settings > Extensions > Fontes را باز کنید و
فیلدها را پر کنید. همه آن‌ها اختیاری هستند.

**به‌صورت دستی.** متغیرها را به بلوک `env` در مدخل `fontes` در پیکربندی MCP برنامه خود اضافه کنید:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

پس از هر تغییر، برنامه را دوباره راه‌اندازی کنید.

## فرانسه: PISTE (رایگان)

1. در [piste.gouv.fr](https://piste.gouv.fr) یک حساب بسازید. این یعنی پذیرفتن شرایط PISTE (CGU).
2. به API > **Consentement CGU API** بروید. شرایط **JUDILIBRE** و **Légifrance** (production) را بپذیرید.
3. یک **production application** بسازید. `APP_SANDBOX` که برای شما ساخته شده نمی‌تواند به production دسترسی پیدا کند.
   زیر "Modifier l'application"، گزینه‌های **JUDILIBRE (production)** و **Légifrance (production)** را تیک بزنید، سپس اعمال کنید.
4. زبانه **Authentification** برنامه را باز کنید. `client_id` و `client_secret` را کپی کنید.
5. **Add or change keys** را اجرا کنید و آن‌ها را paste کنید.

شرایط، به‌طور خلاصه:

- داده‌ها: Licence Ouverte / Etalab 2.0. استفاده مجدد، از جمله استفاده مجدد تجاری، با ذکر منبع مجاز است.
- اطلاعات ورود (credentials) خود را منتشر نکنید یا با دیگران به اشتراک نگذارید. اگر فاش شدند به PISTE اطلاع دهید.
- API مربوط به Légifrance یک سرویس بتا است. ممکن است تعلیق شود، و سهمیه (در ثانیه، دقیقه و روز) دارد.
- متن‌های Légifrance نسخه معتبر نیستند. فقط PDF امضاشده Journal officiel معتبر است.
- Judilibre: از نام قضات یا منشیان دادگاه برای ارزیابی، مقایسه یا پیش‌بینی کار آن‌ها استفاده نکنید
  (Code de l'organisation judiciaire ماده L111-13؛ یک جرم کیفری).
- Judilibre: از GDPR پیروی کنید. برای شناسایی دوباره طرفین تلاش نکنید.

سهمیه‌های شما در PISTE زیر API Sélectionnées > Actions > Consulter les quotas هستند.

## ایالات متحده: api.data.gov (رایگان)

1. به [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) بروید (کلید روی صفحه نمایش داده می‌شود)
   یا به [api.data.gov/signup](https://api.data.gov/signup/) (کلید برای شما ایمیل می‌شود).
2. نام و ایمیل خود را وارد کنید. فیلد "how will you use it" اختیاری است.
3. کلید ۴۰ نویسه‌ای را کپی کنید.
4. **Add or change keys** را اجرا کنید و آن را به‌عنوان کلید ایالات متحده paste کنید.

شرایط، به‌طور خلاصه:

- با کلید خودتان، govinfo تا ۳۶٬۰۰۰ درخواست در ساعت اجازه می‌دهد.
- هیچ شرایط خدمات مختص API پیدا نکردیم (api.data.gov/terms/ وجود ندارد). تأییدنشده.
  [سیاست‌های govinfo](https://www.govinfo.gov/about/policies) و
  [سیاست حریم خصوصی data.gov](https://data.gov/privacy-policy/) را ببینید.
- کلید را برای خودتان نگه دارید.

## دادگاه‌های ایالتی ایالات متحده: CourtListener (رایگان)

CourtListener را [Free Law Project](https://free.law) اداره می‌کند؛ سازمانی غیرانتفاعی که از سال ۲۰۱۰ آرای دادگاه‌های آمریکا را گردآوری کرده و آن‌ها را رایگان در دسترس همگان گذاشته است. بنا بر شمارش خودش، بیش از نه میلیون رأی دارد. منبع رسمی نیست: دادگاه‌ها آرای خود را خودشان منتشر می‌کنند و CourtListener آن‌ها را از وب‌سایت دادگاه‌ها و مجموعه‌های اسکن‌شدهٔ رویهٔ قضایی گردآوری می‌کند. هر پاسخ Fontes که از آن آمده باشد، این را ذکر می‌کند. Fontes به Free Law Project وابسته نیست.

1. در [courtlistener.com](https://www.courtlistener.com/sign-in/) یک حساب رایگان بسازید.
2. نمایه‌تان را باز کنید و توکن API خود را کپی کنید.
3. **Add or change keys** را اجرا کنید و آن را به‌عنوان کلید CourtListener جای‌گذاری کنید.

شرایط، به‌اختصار ([شرایط کامل](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- توکن فقط مال شماست: آن را به اشتراک نگذارید، با توکن دیگران یکی نکنید و دوباره نفروشید و از چند حساب استفاده نکنید.
- شما مسئول کاری هستید که یک برنامهٔ هوش مصنوعی با توکن شما انجام می‌دهد.
- تحلیل هوش مصنوعی از داده‌های آن‌ها را به‌عنوان چیزی که Free Law Project تولید، تأیید یا بررسی کرده است ارائه نکنید.
- یک حساب رایگان ۵ درخواست در دقیقه، ۵۰ درخواست در ساعت و ۱۲۵ درخواست در روز مجاز می‌کند. یک جست‌وجو یک درخواست است؛ باز کردن یک رأی دو درخواست. عضویت در Free Law Project محدودیت‌ها را بالا می‌برد.
- CourtListener صحت را تضمین نمی‌کند. پیش از تکیه بر یک رأی، آن را با نسخهٔ دادگاه مطابقت دهید.

## نیوزیلند: Parliamentary Counsel Office (رایگان)

با این کلید، قانون‌گذاری نیوزیلند (قوانین و مقررات) از ناشر رسمی، legislation.govt.nz، خوانده می‌شود. بدون آن، نیوزیلند همچنان از ثبت Lexifina پاسخ داده می‌شود.

1. به contact@pco.govt.nz ایمیل بزنید، نام خود و دلیل درخواست کلید را بنویسید (برای مثال «پژوهش حقوقی با دستیار هوش مصنوعی»).
2. کلید از طریق ایمیل می‌رسد. کلید نگه‌دارنده در عرض دو روز رسید؛ این یک وعده نیست.
3. با استفاده از آن، با [شرایط استفاده از API](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) متعلق به PCO موافقت می‌کنید.
4. **Add or change keys** را اجرا کنید و آن را به عنوان کلید نیوزیلند جای‌گذاری کنید.

شرایط به‌طور خلاصه:

- کلید شخصی است: هرگز آن را به اشتراک نگذارید و آن را با نرم‌افزار برای دیگران بسته‌بندی نکنید.
- محدودیت ۱۰٬۰۰۰ درخواست در روز برای هر کلید است (در نیمه‌شب به وقت نیوزیلند بازنشانی می‌شود) و ۲٬۰۰۰ درخواست برای هر نشانی IP در ۵ دقیقه.
- قانون‌گذاری فرعی که توسط یک سازمان (نه PCO) منتشر شده از یک سرویس آزمایشی می‌آید و ممکن است نادرست یا ناقص باشد (بند ۸). Fontes چنین ابزارهایی را همراه با پیوندهایشان فهرست می‌کند. فقط زمانی یکی از آن‌ها را می‌خواند که متنش در legislation.govt.nz باشد، و این را همراه با هشدار می‌گوید؛ وقتی متن در وب‌سایت خود سازمان است، پیوندها را نشان می‌دهد و آن را نمی‌خواند.
- با کلید، Fontes نسخه‌های پیشین را هم از وب‌سایت رسمی می‌خواند: `date` را به `get_legislation_provision`، `get_legislation_text` یا `get_legislation_toc` بدهید. `get_law_on_date` و `get_law_history` همچنان از ثبت Lexifina استفاده می‌کنند.
- کلید فقط در یک هدر و از طریق https به `api.legislation.govt.nz` و `www.legislation.govt.nz` فرستاده می‌شود. به هیچ نشانی دیگری فرستاده نمی‌شود، حتی پس از تغییر مسیر.

## نیویورک: Open Legislation (رایگان)

نیویورک به کلید رایگان شخصی شما نیاز دارد. با آن، قوانین نیویورک (NYS Laws) از سایت NY Senate Open Legislation، legislation.nysenate.gov خوانده می‌شوند. بدون آن، نیویورک همچنان از ثبت Lexifina پاسخ می‌دهد.

1. کلید رایگان شخصی خود را از سایت NY Senate Open Legislation (legislation.nysenate.gov) بگیرید.
2. **Add or change keys** را اجرا کنید و آن را به‌عنوان کلید نیویورک paste کنید.

نکات زیر را بدانید:

- کلید در نشانی وب (پرس‌وجوی URL) به legislation.nysenate.gov فرستاده می‌شود، که تنها روش مستندشده API است. به هیچ نشانی دیگری فرستاده نمی‌شود، حتی پس از تغییر مسیر (redirect).
- نگه‌دارندهٔ Fontes صفحه شرایط نیویورک را در 2026-12-02 خواند و چیزی که این استفاده را محدود کند پیدا نکرد.

## کلیدها کجا ذخیره می‌شوند

- **نصب‌کننده یا به‌صورت دستی:** به‌صورت متن ساده در فایل پیکربندی MCP هر برنامه، در بلوک `env` مدخل
  `fontes`. هر کسی که بتواند فایل‌های کاربری شما را بخواند می‌تواند کلیدها را بخواند.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac)،
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` یا `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **افزونه Claude Desktop (.mcpb):** Claude این فیلدها را در تنظیمات خود نگه می‌دارد و با
  فضای ذخیره‌سازی امن سیستم شما (Keychain در Mac، Credential Manager در Windows) از آن‌ها محافظت می‌کند.

پیش از هر تغییر، نصب‌کننده یک نسخه از فایل پیکربندی را در کنار آن ذخیره می‌کند
(`<file>.fontes-backup-<time>`). نسخه‌هایی که پس از افزودن کلیدها ساخته شده‌اند کلیدها را هم دارند. نسخه‌های
قدیمی را که لازم ندارید حذف کنید.

## تغییر یا حذف کلید

- **Add or change keys** را اجرا کنید. برای جایگزینی یک کلید جدید paste کنید، یا برای حذف آن `-` را تایپ کنید.
- یا بلوک `env` را به‌صورت دستی ویرایش کنید و برنامه را دوباره راه‌اندازی کنید.
- حذف Fontes کل مدخل آن را، همراه با کلیدها، حذف می‌کند. نسخه‌های پشتیبان را حذف نمی‌کند.
- اگر کلیدی فاش شد، آن را در منبع هم جایگزین کنید: در PISTE، برای برنامه خود اطلاعات ورود جدید بسازید؛
  برای api.data.gov، برای یک کلید جدید ثبت‌نام کنید.

## پیام‌هایی که ممکن است ببینید

| پیام | معنا |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | کلید فرانسه وجود ندارد. یکی اضافه کنید. |
| `Inactive: needs a free PISTE account. ...` (در `list_jurisdictions`) | همان. |
| `PISTE refused the client credentials ...` | شناسه یا secret اشتباه است یا دیگر معتبر نیست. هر دو را دوباره از زبانه Authentification کپی کنید. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | برنامه شما در آن API مشترک نیست، یا شرایط آن را نپذیرفته‌اید. مراحل ۲ و ۳ را ببینید. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | کلید ایالات متحده وجود ندارد. جست‌وجو برای چند فراخوانی در روز کار می‌کند. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | کلید نمایشی تمام شده است. کلید خودتان را اضافه کنید. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | کلید اشتباه است، یا هنوز از طریق ایمیل تأیید نشده است. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | کلید نیست، اشتباه است یا باطل شده است. دوباره کپی‌اش کنید یا به contact@pco.govt.nz بنویسید. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | کلید فاصله یا نویسه‌ای دارد که یک کلید ندارد. دوباره و بدون متن اضافه جای‌گذاری‌اش کنید. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | وب‌سایت درخواست را رد کرد. Fontes آن را دور نمی‌زند؛ صفحه را در مرورگر باز کنید. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | تا نیمه‌شب به وقت نیوزیلند صبر کنید. |

مقدار خالی به معنای نداشتن کلید است.

## مجوزها (WLM_PERMITTED)

این یک کلید API نیست و نصب‌کننده آن را تنظیم نمی‌کند. **فقط در صورتی آن را تنظیم کنید که خودتان آن
اجازه را داشته باشید.**

برخی منابع به‌طور پیش‌فرض خاموش هستند، زیرا شرایط نوشته‌ی آن‌ها استفاده خودکار بدون
اجازه را ممنوع می‌کند. اگر از ناشر اجازه دارید، یک منبع را با افزودن کد آن به
`WLM_PERMITTED`، جداشده با ویرگول، در بلوک `env` روشن کنید: `"WLM_PERMITTED": "in,de"`.

| کد | منبع |
|---|---|
| `az` | آذربایجان: e-qanun.az (وزارت دادگستری) |
| `bh` | بحرین: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | کلمبیا: Función Pública، Gestor Normativo (قوانین و مقررات تنقیح‌شده) |
| `de` | آلمان: NeuRIS (درگاه اطلاعات حقوقی فدرال، سرویس آزمایشی) |
| `difc` | دادگاه‌های مرکز مالی بین‌المللی دبی (difccourts.ae) |
| `gr` | یونان: چاپخانه ملی، جست‌وجوی روزنامه رسمی (search.et.gr) |
| `mu` | موریس: دیوان عالی (supremecourt.govmu.org) |
| `sg` | سنگاپور: احکام دادگاه‌ها (elitigation.sg) |

بدون اجازه، Fontes می‌گوید: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
