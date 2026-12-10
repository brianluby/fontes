> یہ مشین کی مدد سے کیا گیا ترجمہ ہے۔ انگریزی ورژن ہی مستند ہے۔

# API کیز

Fontes کا تقریباً ہر ماخذ کی (key) کے بغیر کام کرتا ہے۔ چار کو ایک مفت کی درکار ہے:

| کی | کیا کھولتی ہے | اس کے بغیر |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | فرانس: Judilibre (عدالتی فیصلے) اور Légifrance (قانون سازی) | فرانس بند ہے۔ `list_jurisdictions` اسے غیر فعال دکھاتا ہے۔ |
| `WLM_US_GOVINFO_KEY` | امریکہ: govinfo تلاش (وفاقی عدالتوں کی آراء، Statutes at Large، عوامی قوانین) | Fontes مشترکہ `DEMO_KEY` استعمال کرتا ہے: ہر IP ایڈریس کے لیے دن میں تقریباً 10 تلاشیں۔ کسی معلوم فیصلے کو کھولنے اور US Code کے لیے کی درکار نہیں۔ |
| `WLM_US_COURTLISTENER_KEY` | امریکی ریاستی عدالتیں (`us-states`): CourtListener سے، تمام 50 ریاستوں اور DC کی اعلیٰ اور اپیلی عدالتوں کے فیصلے | اس کے بغیر CourtListener کے فیصلے بند ہیں (`list_jurisdictions` انہیں غیر فعال دکھاتا ہے)۔ Illinois، South Dakota، Washington، West Virginia، Virginia، مونٹانا، مین، آئیوا، نیو میکسیکو، روڈ آئی لینڈ، ضلع کولمبیا، کولوراڈو، کنیکٹیکٹ، اوہائیو، وائیومنگ اور ڈیلاویئر کی عدالتیں، اور Lexifina کے ریکارڈ کے پرانے فیصلے اب بھی جواب دیتے ہیں۔ |
| `WLM_NZ_LEGISLATION_KEY` | نیوزی لینڈ: قانون سازی Parliamentary Counsel Office (legislation.govt.nz) سے، سرکاری ناشر | نیوزی لینڈ اب بھی Lexifina کے ریکارڈ سے جواب دیتا ہے، پہلے کی طرح (سرکاری ناشر نہیں، اور یہ اس سے پیچھے رہ سکتا ہے)۔ |
| `WLM_NZ_OPENLAW_KEY` | نیوزی لینڈ عدالتی فیصلے OpenLaw NZ سے (غیر سرکاری؛ OpenLaw کی شرائط لاگو؛ غیر تجارتی استعمال)۔ نقل جنوری 2024 میں ختم ہوتی ہے (District Court میں ACC اپیلیں: اگست 2019) | نیوزی لینڈ کے عدالتی فیصلے بند ہیں |
| `WLM_US_NY_KEY` | نیویارک کی قانون سازی (NYS Laws) NY Senate Open Legislation سائٹ سے، legislation.nysenate.gov | نیویارک کے قوانین اب بھی Lexifina کے ریکارڈ سے جواب دیتے ہیں (یہ سرکاری ناشر نہیں، اور تاخیر کا شکار ہو سکتا ہے)۔ |

کیز اختیاری ہیں۔ آپ انہیں بعد میں شامل کر سکتے ہیں۔

## کی شامل کرنا

**انسٹالر کے ساتھ۔** Fontes سیٹ اپ ہونے کے بعد، انسٹالر کیز شامل کرنے کی پیشکش کرتا ہے۔ Mac پر
**کیز شامل کریں** پر کلک کریں، یا چھوڑنے کے لیے **مکمل** پر؛ Windows پر سوال کا جواب دیں (چھوڑنے کے لیے Enter دبائیں)۔
بعد میں کیز شامل یا تبدیل کرنے کے لیے، **Add or change keys** چلائیں:

- Mac: Fontes Installer ایپ دوبارہ کھولیں اور **کیز شامل کریں یا بدلیں** منتخب کریں۔
- Windows: Start menu کھولیں، پھر **Fontes** → **کیز شامل کریں یا بدلیں**۔

ٹائپنگ چھپی رہتی ہے۔ ہر کی کے لیے: اسے پیسٹ کریں، جو موجود ہے اسے رکھنے کے لیے Enter دبائیں، یا اسے
ہٹانے کے لیے `-` ٹائپ کریں۔ کیز ہر اس ایپ میں جاتی ہیں جس میں پہلے سے Fontes موجود ہو۔

**Claude Desktop ایکسٹینشن (.mcpb) کے ساتھ۔** Claude > Settings > Extensions > Fontes کھولیں اور
فیلڈز پُر کریں۔ یہ سب اختیاری ہیں۔

**ہاتھ سے۔** اپنی ایپ کی MCP config میں `fontes` اندراج کے `env` بلاک میں variables شامل کریں:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

کسی بھی تبدیلی کے بعد ایپ دوبارہ شروع کریں۔

## فرانس: PISTE (مفت)

1. [piste.gouv.fr](https://piste.gouv.fr) پر اکاؤنٹ بنائیں۔ اس کا مطلب PISTE کی شرائط (CGU) قبول کرنا ہے۔
2. API > **Consentement CGU API** پر جائیں۔ **JUDILIBRE** اور **Légifrance** (production) کی شرائط قبول کریں۔
3. ایک **production application** بنائیں۔ آپ کے لیے بنایا گیا `APP_SANDBOX` production تک نہیں پہنچ سکتا۔
   "Modifier l'application" کے تحت، **JUDILIBRE (production)** اور **Légifrance (production)** پر ٹک کریں، پھر لاگو کریں۔
4. ایپ کا **Authentification** ٹیب کھولیں۔ `client_id` اور `client_secret` کاپی کریں۔
5. **Add or change keys** چلائیں اور انہیں پیسٹ کریں۔

شرائط، مختصراً:

- ڈیٹا: Licence Ouverte / Etalab 2.0۔ دوبارہ استعمال، بشمول تجارتی دوبارہ استعمال، انتساب کے ساتھ جائز ہے۔
- اپنی اسناد (credentials) شائع یا شیئر نہ کریں۔ اگر وہ لیک ہو جائیں تو PISTE کو بتائیں۔
- Légifrance API ایک بیٹا سروس ہے۔ اسے معطل کیا جا سکتا ہے، اور اس کے کوٹے ہیں (فی سیکنڈ، منٹ اور دن)۔
- Légifrance کے متن مستند ورژن نہیں ہیں۔ صرف دستخط شدہ Journal officiel PDF مستند ہے۔
- Judilibre: ججوں یا کلرکوں کے نام ان کے کام کی جانچ، موازنہ یا پیش گوئی کے لیے استعمال نہ کریں
  (Code de l'organisation judiciaire art. L111-13؛ ایک فوجداری جرم)۔
- Judilibre: GDPR کی پابندی کریں۔ فریقین کی دوبارہ شناخت کی کوشش نہ کریں۔

آپ کے کوٹے PISTE پر API Sélectionnées > Actions > Consulter les quotas کے تحت ہیں۔

## امریکہ: api.data.gov (مفت)

1. [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) پر جائیں (کی اسکرین پر دکھائی جاتی ہے)
   یا [api.data.gov/signup](https://api.data.gov/signup/) پر (کی آپ کو ای میل کی جاتی ہے)۔
2. اپنا نام اور ای میل درج کریں۔ "how will you use it" والا فیلڈ اختیاری ہے۔
3. 40 حروف والی کی کاپی کریں۔
4. **Add or change keys** چلائیں اور اسے امریکی کی کے طور پر پیسٹ کریں۔

شرائط، مختصراً:

- اپنی کی کے ساتھ، govinfo ایک گھنٹے میں 36,000 تک درخواستوں کی اجازت دیتا ہے۔
- ہمیں API کے لیے مخصوص سروس کی کوئی شرائط نہیں ملیں (api.data.gov/terms/ موجود نہیں)۔ غیر تصدیق شدہ۔
  [govinfo کی پالیسیاں](https://www.govinfo.gov/about/policies) اور
  [data.gov کی پرائیویسی پالیسی](https://data.gov/privacy-policy/) دیکھیں۔
- کی اپنے پاس رکھیں۔

## امریکی ریاستی عدالتیں: CourtListener (مفت)

CourtListener کو [Free Law Project](https://free.law) چلاتا ہے، جو ایک غیر منافع بخش ادارہ ہے اور 2010 سے امریکی عدالتی فیصلے جمع کر رہا ہے اور انہیں سب کے لیے مفت فراہم کرتا ہے۔ اس کے اپنے شمار کے مطابق اس میں نو ملین سے زیادہ فیصلے ہیں۔ یہ سرکاری ماخذ نہیں ہے: عدالتیں اپنے فیصلے خود شائع کرتی ہیں، اور CourtListener انہیں عدالتوں کی ویب سائٹس اور اسکین شدہ قانونی رپورٹوں سے جمع کرتا ہے۔ اس سے آنے والا ہر Fontes جواب یہ بتاتا ہے۔ Fontes کا Free Law Project سے کوئی تعلق نہیں ہے۔

1. [courtlistener.com](https://www.courtlistener.com/sign-in/) پر مفت اکاؤنٹ بنائیں۔
2. اپنا پروفائل کھولیں اور اپنا API ٹوکن کاپی کریں۔
3. **Add or change keys** چلائیں اور اسے CourtListener کی کے طور پر پیسٹ کریں۔

شرائط، مختصراً ([مکمل شرائط](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- ٹوکن صرف آپ کا ہے: اسے شیئر نہ کریں، دوسروں کے ساتھ ملا کر استعمال نہ کریں اور آگے فروخت نہ کریں، اور ایک سے زیادہ اکاؤنٹ استعمال نہ کریں۔
- آپ کے ٹوکن کے ساتھ کوئی AI ایپ جو کچھ کرتی ہے، اس کی ذمہ داری آپ کی ہے۔
- کسی AI کے ان کے ڈیٹا کے تجزیے کو Free Law Project کا تیار کردہ، تصدیق شدہ یا جانچا ہوا ظاہر نہ کریں۔
- ایک مفت اکاؤنٹ فی منٹ 5، فی گھنٹہ 50 اور روزانہ 125 درخواستوں کی اجازت دیتا ہے۔ ایک تلاش ایک درخواست ہے؛ ایک فیصلہ کھولنا دو درخواستیں ہیں۔ Free Law Project کی رکنیت حدوں کو بڑھا دیتی ہے۔
- CourtListener درستی کی ضمانت نہیں دیتا۔ کسی فیصلے پر انحصار کرنے سے پہلے اسے عدالت کی نقل سے ملا کر دیکھیں۔

## نیوزی لینڈ: Parliamentary Counsel Office (مفت)

اس کی کے ساتھ، نیوزی لینڈ کی قانون سازی (Acts اور regulations) سرکاری ناشر legislation.govt.nz سے پڑھی جاتی ہے۔ اس کے بغیر، نیوزی لینڈ Lexifina کے ریکارڈ سے جواب دیتا رہتا ہے۔

1. contact@pco.govt.nz کو ای میل کریں، اپنے نام اور اس کی وجہ کے ساتھ (مثلاً "AI اسسٹنٹ کے ساتھ قانونی تحقیق")۔
2. کی ای میل کے ذریعے آتی ہے۔ مینٹینر کی دو دنوں میں آ گئی؛ یہ کوئی وعدہ نہیں ہے۔
3. اسے استعمال کر کے آپ PCO کی [API terms of use](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) سے اتفاق کرتے ہیں۔
4. **Add or change keys** چلائیں اور اسے نیوزی لینڈ کی کے طور پر پیسٹ کریں۔

مختصراً شرائط:

- کی آپ کی ذاتی ہے: اسے کبھی شیئر نہ کریں، اور دوسروں کے لیے سافٹ ویئر کے ساتھ اسے بنڈل نہ کریں۔
- حد 10,000 درخواستیں فی دن فی کی ہے (نیوزی لینڈ کے وقت کے مطابق آدھی رات کو ری سیٹ ہوتی ہے)، اور فی IP ایڈریس 5 منٹ میں 2,000 درخواستیں۔
- ایجنسی کی شائع کردہ ثانوی قانون سازی (PCO کی نہیں) ایک پائلٹ سروس سے آتی ہے اور غلط یا نامکمل ہو سکتی ہے (clause 8)۔ Fontes ایسے آلات ان کے لنکس کے ساتھ دکھاتا ہے۔ یہ اسے صرف تب پڑھتا ہے جب اس کا متن legislation.govt.nz پر ہو، اور انتباہ کے ساتھ بتاتا ہے؛ جب متن ایجنسی کی اپنی سائٹ پر ہو، تو یہ صرف لنکس دکھاتا ہے اور اسے نہیں پڑھتا۔
- کلید کے ساتھ Fontes پرانے ورژن بھی سرکاری سائٹ سے پڑھتا ہے: `get_legislation_provision`، `get_legislation_text` یا `get_legislation_toc` میں `date` دیں۔ `get_law_on_date` اور `get_law_history` اب بھی Lexifina کا ریکارڈ استعمال کرتے ہیں۔
- یہ کی صرف `api.legislation.govt.nz` اور `www.legislation.govt.nz` کو، ہیڈر میں، https پر بھیجی جاتی ہے۔ یہ کسی اور پتے پر نہیں بھیجی جاتی، ری ڈائریکٹ کے بعد بھی نہیں۔

## نیویارک: Open Legislation (مفت)

نیویارک کو آپ کی اپنی مفت کی درکار ہے۔ اس کے ساتھ، نیویارک کے قوانین (NYS Laws) NY Senate Open Legislation سائٹ، legislation.nysenate.gov سے پڑھے جاتے ہیں۔ اس کے بغیر، نیویارک اب بھی Lexifina کے ریکارڈ سے جواب دیتا ہے۔

1. NY Senate Open Legislation سائٹ (legislation.nysenate.gov) سے اپنی مفت کی حاصل کریں۔
2. **کیز شامل کریں یا بدلیں** چلائیں اور اسے نیویارک کی کے طور پر چسپاں کریں۔

جاننے کی باتیں:

- کی ویب ایڈریس (URL کی query) میں legislation.nysenate.gov کو بھیجی جاتی ہے، API کا واحد دستاویزی طریقہ یہی ہے۔ یہ کسی اور پتے کو نہیں بھیجی جاتی، یہاں تک کہ ری ڈائریکٹ کے بعد بھی نہیں۔
- Fontes کے مینٹینر نے نیویارک کے شرائط کا صفحہ 2026-12-02 کو پڑھا اور اس استعمال کو محدود کرنے والی کوئی چیز نہیں پائی۔

## کیز کہاں محفوظ ہوتی ہیں

- **انسٹالر یا ہاتھ سے:** ہر ایپ کی MCP config فائل میں سادہ متن کے طور پر، `fontes` اندراج کے
  `env` بلاک میں۔ جو کوئی بھی آپ کی یوزر فائلیں پڑھ سکتا ہے وہ کیز پڑھ سکتا ہے۔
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
- **Claude Desktop ایکسٹینشن (.mcpb):** Claude یہ فیلڈز اپنی سیٹنگز میں رکھتا ہے اور انہیں
  آپ کے سسٹم کی محفوظ اسٹوریج (Mac پر Keychain، Windows پر Credential Manager) سے محفوظ کرتا ہے۔

ہر تبدیلی سے پہلے، انسٹالر config فائل کی ایک کاپی اس کے ساتھ محفوظ کرتا ہے
(`<file>.fontes-backup-<time>`)۔ کیز شامل کرنے کے بعد بنی کاپیوں میں کیز بھی ہوتی ہیں۔ جن پرانی
کاپیوں کی آپ کو ضرورت نہیں انہیں حذف کر دیں۔

## کی تبدیل کرنا یا ہٹانا

- **Add or change keys** چلائیں۔ کی بدلنے کے لیے نئی کی پیسٹ کریں، یا اسے ہٹانے کے لیے `-` ٹائپ کریں۔
- یا `env` بلاک میں ہاتھ سے ترمیم کریں اور ایپ دوبارہ شروع کریں۔
- Fontes ان انسٹال کرنے سے اس کا پورا اندراج، کیز سمیت، ہٹ جاتا ہے۔ یہ بیک اپ کاپیاں حذف نہیں کرتا۔
- اگر کوئی کی لیک ہو گئی ہو، تو اسے ماخذ پر بھی بدلیں: PISTE پر، اپنی ایپ کے لیے نئی اسناد بنائیں؛
  api.data.gov کے لیے، نئی کی کے لیے سائن اپ کریں۔

## پیغامات جو آپ کو نظر آ سکتے ہیں

| پیغام | مطلب |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | فرانس کی کوئی کی نہیں۔ ایک شامل کریں۔ |
| `Inactive: needs a free PISTE account. ...` (`list_jurisdictions` میں) | وہی۔ |
| `PISTE refused the client credentials ...` | ID یا secret غلط ہے یا اب درست نہیں۔ دونوں کو Authentification ٹیب سے دوبارہ کاپی کریں۔ |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | آپ کی ایپ اس API کی سبسکرائبڈ نہیں، یا آپ نے اس کی شرائط قبول نہیں کیں۔ مراحل 2 اور 3 دیکھیں۔ |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | امریکہ کی کوئی کی نہیں۔ تلاش دن میں چند کالز کے لیے کام کرتی ہے۔ |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | demo key استعمال ہو چکی ہے۔ اپنی کی شامل کریں۔ |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | کی غلط ہے، یا ای میل سے ابھی تصدیق نہیں ہوئی۔ |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | کی غائب، غلط یا منسوخ ہے۔ دوبارہ کاپی کریں، یا contact@pco.govt.nz سے پوچھیں۔ |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | کی میں ایسا حرف یا جگہ ہے جو کی میں نہیں ہوتی۔ اضافی متن کے بغیر دوبارہ پیسٹ کریں۔ |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | سائٹ نے درخواست روک دی۔ Fontes اسے نظرانداز کرنے کا راستہ نہیں نکالتا؛ صفحہ براؤزر میں کھولیں۔ |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | نیوزی لینڈ کے وقت کے مطابق آدھی رات تک انتظار کریں۔ |

خالی قدر کو کی نہ ہونا شمار کیا جاتا ہے۔

## اجازتیں (WLM_PERMITTED)

یہ API کی نہیں ہے، اور انسٹالر اسے سیٹ نہیں کرتا۔ **اسے صرف اس صورت میں سیٹ کریں جب وہ
اجازت خود آپ کے پاس ہو۔**

کچھ ذرائع بطورِ ڈیفالٹ بند ہیں کیونکہ ان کی تحریری شرائط اجازت کے بغیر خودکار استعمال کی ممانعت
کرتی ہیں۔ اگر آپ کے پاس ناشر کی اجازت ہے، تو کسی ماخذ کو آن کرنے کے لیے اس کا کوڈ
`WLM_PERMITTED` میں، کوما سے الگ کر کے، `env` بلاک میں شامل کریں: `"WLM_PERMITTED": "in,de"`۔

| کوڈ | ماخذ |
|---|---|
| `az` | آذربائیجان: e-qanun.az (وزارتِ انصاف) |
| `bh` | بحرین: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | کولمبیا: Función Pública، Gestor Normativo (یکجا شدہ قانون سازی) |
| `de` | جرمنی: NeuRIS (وفاقی قانونی معلومات کا پورٹل، آزمائشی سروس) |
| `difc` | دبئی انٹرنیشنل فنانشل سینٹر کورٹس (difccourts.ae) |
| `gr` | یونان: قومی چھاپہ خانہ، سرکاری گزٹ کی تلاش (search.et.gr) |
| `mu` | ماریشس: سپریم کورٹ (supremecourt.govmu.org) |
| `sg` | سنگاپور: عدالتی فیصلے (elitigation.sg) |

اجازت کے بغیر، Fontes کہتا ہے: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
