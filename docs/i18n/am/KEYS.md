> ይህ በማሽን የታገዘ ትርጉም ነው። የእንግሊዝኛው ቅጂ ገዢ ነው።

# የ API ቁልፎች

በ Fontes ውስጥ ያሉ ሁሉም ምንጮች ማለት ይቻላል ያለ ቁልፍ ይሠራሉ። አራቱ ነፃ ቁልፍ ያስፈልጋቸዋል:

| ቁልፍ | የሚከፍተው | ያለ እሱ |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | ፈረንሳይ፦ Judilibre (የፍርድ ቤት ውሳኔዎች) እና Légifrance (ሕጎች) | ፈረንሳይ ጠፍቷል። `list_jurisdictions` እንደ ንቁ ያልሆነ (inactive) ያሳየዋል። |
| `WLM_US_GOVINFO_KEY` | አሜሪካ፦ የ govinfo ፍለጋ (የፌዴራል ፍርድ ቤት ውሳኔዎች (opinions)፣ Statutes at Large፣ public laws) | Fontes የጋራውን `DEMO_KEY` ይጠቀማል፦ በአንድ የ IP አድራሻ በቀን ወደ 10 ፍለጋዎች። የታወቀ ውሳኔን መክፈትና US Code ቁልፍ አያስፈልጋቸውም። |
| `WLM_US_COURTLISTENER_KEY` | የአሜሪካ ግዛት ፍርድ ቤቶች (`us-states`)፦ የሁሉም 50 ግዛቶችና የ DC ጠቅላይና ይግባኝ ፍርድ ቤቶች ውሳኔዎች (opinions)፣ ከ CourtListener | CourtListener ውሳኔዎች (opinions) ጠፍተዋል (`list_jurisdictions` እንደ ንቁ ያልሆነ ያሳየዋል)። Illinois፣ South Dakota፣ Washington፣ West Virginia፣ Virginia፣ ሞንታና፣ ሜይን፣ አዮዋ፣ ኒው ሜክሲኮ፣ ሮድ አይላንድ፣ ዲስትሪክት ኦፍ ኮሎምቢያ፣ ኮሎራዶ፣ ኮነቲከት፣ ኦሃዮ፣ ዋዮሚንግ እና ዴላዌር ፍርድ ቤቶች፣ እንዲሁም ያለፉ ውሳኔዎች ከ Lexifina መዝገብ፣ አሁንም ይመልሳሉ። |
| `WLM_NZ_LEGISLATION_KEY` | ኒውዚላንድ፦ ሕጎች ከ Parliamentary Counsel Office (legislation.govt.nz)፣ ይፋዊው አሳታሚ | ኒውዚላንድ እንደ ቀድሞው አሁንም ከ Lexifina መዝገብ ይመልሳል (ይፋዊ አሳታሚ አይደለም፣ ሊዘገይም ይችላል)። |
| `WLM_NZ_OPENLAW_KEY` | የኒውዚላንድ የፍርድ ቤት ውሳኔዎች ከ OpenLaw NZ (ይፋዊ ያልሆነ፤ የ OpenLaw ውሎች ተፈጻሚ ናቸው፤ ለንግድ ያልሆነ አጠቃቀም)። ቅጂው በጃንዋሪ 2024 ያበቃል (የወረዳ ፍርድ ቤት የ ACC ይግባኞች: ነሐሴ 2019) | የኒውዚላንድ የፍርድ ቤት ውሳኔዎች ጠፍተዋል። |
| `WLM_US_NY_KEY` | የኒውዮርክ ሕጎች (NYS Laws) ከ NY Senate Open Legislation ድረ ገጽ፣ legislation.nysenate.gov | የኒውዮርክ ሕጎች አሁንም ከ Lexifina መዝገብ ምላሽ ይሰጣሉ (ይፋዊ አሳታሚ አይደለም፤ ሊዘገይም ይችላል)። |

ቁልፎች አማራጭ ናቸው። በኋላ ሊያክሏቸው ይችላሉ።

## ቁልፍ መጨመር

**በመጫኛው (installer)።** Fontes ከተዘጋጀ በኋላ፣ መጫኛው ቁልፎችን ለመጨመር ያቀርባል። በ Mac ላይ **ቁልፎችን አክል** ን፣
ወይም ለመዝለል **ተጠናቋል** ን ጠቅ ያድርጉ፤ በ Windows ላይ ጥያቄውን ይመልሱ (ለመዝለል Enter ን ይጫኑ)። በኋላ ቁልፎችን ለመጨመር ወይም ለመቀየር፣ **ቁልፎችን አክል ወይም ቀይር** ን ያስኪዱ:

- Mac: የ Fontes Installer መተግበሪያን እንደገና ከፍተው **ቁልፎችን አክል ወይም ቀይር** ን ይምረጡ።
- Windows: የ Start menu ን ይክፈቱ፣ ከዚያም **Fontes** → **ቁልፎችን አክል ወይም ቀይር**።

የሚተይቡት አይታይም። ለእያንዳንዱ ቁልፍ፦ ይለጥፉት፣ ያለውን ለማቆየት Enter ን ይጫኑ፣ ወይም ለማስወገድ `-` ብለው ይተይቡ። ቁልፎቹ
Fontes ቀድሞውኑ ወዳለባቸው መተግበሪያዎች ሁሉ ይገባሉ።

**በ Claude Desktop ቅጥያ (extension) (.mcpb)።** Claude > Settings > Extensions > Fontes ን ከፍተው መስኮቹን ይሙሉ።
ሁሉም አማራጭ ናቸው።

**በእጅ።** ተለዋዋጮቹን በመተግበሪያዎ የ MCP ቅንብር ውስጥ ባለው የ `fontes` ግቤት `env` ክፍል ውስጥ ያክሉ:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

ከማንኛውም ለውጥ በኋላ መተግበሪያውን እንደገና ያስጀምሩ።

## ፈረንሳይ፦ PISTE (ነፃ)

1. በ [piste.gouv.fr](https://piste.gouv.fr) ላይ መለያ (account) ይፍጠሩ። ይህ የ PISTE ውሎችን (CGU) መቀበልን ይጠይቃል።
2. ወደ API > **Consentement CGU API** ይሂዱ። ለ **JUDILIBRE** እና ለ **Légifrance** (production) ውሎቹን ይቀበሉ።
3. **production application** ይፍጠሩ። ለእርስዎ የተፈጠረው `APP_SANDBOX` production ላይ መድረስ አይችልም።
   በ "Modifier l'application" ሥር **JUDILIBRE (production)** እና **Légifrance (production)** ን ምልክት ያድርጉ፣ ከዚያም ይተግብሩ።
4. የመተግበሪያውን **Authentification** ትር ይክፈቱ። `client_id` እና `client_secret` ን ይቅዱ።
5. **ቁልፎችን አክል ወይም ቀይር** ን አስኪደው ይለጥፏቸው።

ውሎቹ፣ በአጭሩ:

- መረጃው፦ Licence Ouverte / Etalab 2.0። የንግድ ዳግም አጠቃቀምን ጨምሮ ዳግም መጠቀም ምንጩን በመጥቀስ (attribution) ይፈቀዳል።
- የመግቢያ ማስረጃዎችዎን (credentials) አያትሙ ወይም ለሌላ አያጋሩ። ከወጡ (leak ካደረጉ) ለ PISTE ያሳውቁ።
- የ Légifrance API የሙከራ (beta) አገልግሎት ነው። ሊታገድ ይችላል፣ ኮታዎችም አሉት (በሰከንድ፣ በደቂቃና በቀን)።
- የ Légifrance ጽሑፎች ትክክለኛው (authentic) ቅጂ አይደሉም። ትክክለኛው የተፈረመው የ Journal officiel PDF ብቻ ነው።
- Judilibre፦ የዳኞችን ወይም የጸሐፊዎችን (clerks) ስም ሥራቸውን ለመገምገም፣ ለማወዳደር ወይም ለመተንበይ አይጠቀሙ
  (Code de l'organisation judiciaire art. L111-13፤ የወንጀል ጥፋት ነው)።
- Judilibre፦ GDPRን ይከተሉ። ተከራካሪ ወገኖችን እንደገና ለመለየት (re-identify) አይሞክሩ።

ኮታዎችዎ በ PISTE ላይ በ API Sélectionnées > Actions > Consulter les quotas ሥር ይገኛሉ።

## አሜሪካ፦ api.data.gov (ነፃ)

1. ወደ [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (ቁልፉ በማያ ገጹ ላይ ይታያል)
   ወይም ወደ [api.data.gov/signup](https://api.data.gov/signup/) (ቁልፉ በኢሜይል ይላክልዎታል) ይሂዱ።
2. ስምዎንና ኢሜይልዎን ያስገቡ። "how will you use it" የሚለው መስክ አማራጭ ነው።
3. ባለ 40 ቁምፊ (character) ቁልፉን ይቅዱ።
4. **ቁልፎችን አክል ወይም ቀይር** ን አስኪደው እንደ የአሜሪካ ቁልፍ ይለጥፉት።

ውሎቹ፣ በአጭሩ:

- በራስዎ ቁልፍ፣ govinfo በሰዓት እስከ 36,000 ጥያቄዎች (requests) ይፈቅዳል።
- ለ API የተለየ የአገልግሎት ውል አላገኘንም (api.data.gov/terms/ የለም)። ያልተረጋገጠ።
  [የ govinfo ፖሊሲዎችን](https://www.govinfo.gov/about/policies) እና
  [የ data.gov የግላዊነት ፖሊሲን](https://data.gov/privacy-policy/) ይመልከቱ።
- ቁልፉን ለራስዎ ብቻ ያቆዩ።

## የአሜሪካ ግዛት ፍርድ ቤቶች፦ CourtListener (ነፃ)

CourtListener የሚተዳደረው ከ2010 ጀምሮ የአሜሪካ ፍርድ ቤት ውሳኔዎችን (opinions) ሲሰበስብና ለሁሉም ነፃ ሲያደርግ በቆየ ትርፍ በማይፈልግ ድርጅት (non-profit) በ [Free Law Project](https://free.law) ነው። በራሱ ቆጠራ መሠረት ከዘጠኝ ሚሊዮን በላይ ውሳኔዎችን ይዟል። ይፋዊ ምንጭ አይደለም፦ ፍርድ ቤቶች የራሳቸውን ውሳኔዎች ያትማሉ፣ CourtListener ደግሞ ከፍርድ ቤት ድረ ገጾችና ከተቃኙ የሕግ ሪፖርቶች ይሰበስባቸዋል። ከእሱ የሚመጣ እያንዳንዱ የ Fontes መልስ ይህንኑ ይናገራል። Fontes ከ Free Law Project ጋር ግንኙነት የለውም።

1. በ [courtlistener.com](https://www.courtlistener.com/sign-in/) ላይ ነፃ መለያ (account) ይፍጠሩ።
2. መገለጫዎን (profile) ይክፈቱ እና የ API ቶከንዎን (token) ይቅዱ።
3. **ቁልፎችን አክል ወይም ቀይር** ን አስኪደው እንደ CourtListener ቁልፍ ይለጥፉት።

ውሎቹ፣ በአጭሩ ([ሙሉ ውሎች](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- ቶከኑ የእርስዎ ብቻ ነው፦ አያጋሩት፣ አያሰባስቡት ወይም እንደገና አይሽጡት፣ እና ብዙ መለያዎችን አይጠቀሙ።
- አንድ የ AI መተግበሪያ በቶከንዎ ለሚያደርገው ነገር ኃላፊነቱ የእርስዎ ነው።
- የ AI በመረጃቸው ላይ ያደረገውን ትንተና በ Free Law Project የተሠራ፣ የተደገፈ ወይም የተመረመረ አድርገው አያቅርቡ።
- ነፃ መለያ በደቂቃ 5፣ በሰዓት 50 እና በቀን 125 ጥያቄዎችን (requests) ይፈቅዳል። አንድ ፍለጋ አንድ ጥያቄ ነው፤ አንድን ውሳኔ መክፈት ሁለት ነው። የ Free Law Project አባልነት ገደቦቹን ያሳድጋል።
- CourtListener ትክክለኛነትን አያረጋግጥም። ውሳኔን ከመመካትዎ በፊት ከፍርድ ቤቱ ቅጂ ጋር ያመሳስሉት።

## ኒውዚላንድ፦ Parliamentary Counsel Office (ነፃ)

በዚህ ቁልፍ የኒውዚላንድ ሕጎች (Acts እና regulations) ከይፋዊው አሳታሚ legislation.govt.nz ይነበባሉ። ያለሱ ኒውዚላንድ አሁንም ከ Lexifina መዝገብ ምላሽ ይሰጣል።

1. በ contact@pco.govt.nz ኢሜይል ይላኩ፣ ስምዎንና ቁልፉን ለምን እንደሚፈልጉ (ለምሳሌ «ከ AI ረዳት ጋር የሕግ ምርምር») ይጻፉ።
2. ቁልፉ በኢሜይል ይመጣል። የአስተዳዳሪው ቁልፍ በሁለት ቀናት ውስጥ ደርሷል፤ ይህ ቃል ኪዳን አይደለም።
3. ይህን በመጠቀም የPCO [የኤፒአይ የአጠቃቀም ውሎች](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) ይስማማሉ።
4. **ቁልፎችን አክል ወይም ቀይር** ን ያሂዱ እና እንደ የኒውዚላንድ ቁልፍ ይለጥፉት።

ውሎች በአጭሩ፦

- ቁልፉ የእርስዎ ግላዊ ነው፦ በጭራሽ አያጋሩት፣ ለሌሎች ሶፍትዌሮችም አያካትቱት።
- ገደቡ በቁልፍ በቀን 10,000 ጥያቄዎች ነው (በኒውዚላንድ ሰዓት እኩለ ሌሊት ዳግም ይጀምራል)፣ እና በ IP አድራሻ በ5 ደቂቃ 2,000 ጥያቄዎች።
- በኤጀንሲ (በPCO ያልሆነ) የታተመ ሁለተኛ ደረጃ ሕግ ከሙከራ አገልግሎት የመጣ ነው፣ ትክክል ያልሆነ ወይም ያልተሟላ ሊሆን ይችላል (clause 8)። Fontes እንዲህ ያሉ ሰነዶችን ከሊንካቸው ጋር ይዘረዝራል። ጽሑፉ legislation.govt.nz ላይ ሲሆን ብቻ ያነባል፣ ይህንንም በማስጠንቀቂያው ይናገራል፤ ጽሑፉ የኤጀንሲው የራሱ ድረ ገጽ ላይ ከሆነ ሊንኮቹን ያሳያል እንጂ አያነብም።
- በቁልፉ፣ Fontes የቀድሞ ቅጆችንም ከይፋዊው ድረ ገጽ ያነባል፦ `date` ን ወደ `get_legislation_provision`፣ `get_legislation_text` ወይም `get_legislation_toc` ያስተላልፉ። `get_law_on_date` እና `get_law_history` አሁንም የ Lexifina መዝገብን ይጠቀማሉ።
- ቁልፉ የሚላከው ወደ `api.legislation.govt.nz` እና `www.legislation.govt.nz` ብቻ ነው፣ በጥያቄ ራስጌ (header)፣ በ https። ድጋሚ መምራት (redirect) ቢኖርም ወደ ሌላ አድራሻ አይላክም።

## ኒውዮርክ፦ Open Legislation (ነፃ)

ኒውዮርክ የራስዎን ነፃ ቁልፍ ይፈልጋል። በዚህ ቁልፍ የኒውዮርክ ሕጎች (NYS Laws) ከ NY Senate Open Legislation ድረ ገጽ፣ legislation.nysenate.gov ይነበባሉ። ያለሱ ኒውዮርክ አሁንም ከ Lexifina መዝገብ ምላሽ ይሰጣል።

1. ከ NY Senate Open Legislation ድረ ገጽ (legislation.nysenate.gov) የራስዎን ነፃ ቁልፍ ያግኙ።
2. **ቁልፎችን አክል ወይም ቀይር** ን ያሂዱ እና እንደ የኒውዮርክ ቁልፍ ይለጥፉት።

ውሎች በአጭሩ፦

- ቁልፉ በድረ ገጽ አድራሻ (URL query) ውስጥ ወደ legislation.nysenate.gov ይላካል፣ ይህም የኤፒአይ ብቸኛው የተመዘገበ ዘዴ ነው። ድጋሚ መምራት (redirect) ቢኖርም ወደ ሌላ አድራሻ አይላክም።
- የ Fontes ጠባቂ የኒውዮርክን የውሎች ገጽ በ2026-12-02 አንብቦ ይህንን አጠቃቀም የሚገድብ ምንም ነገር አላገኘም።

## ቁልፎች የት ይቀመጣሉ

- **በመጫኛው ወይም በእጅ:** በእያንዳንዱ መተግበሪያ የ MCP ቅንብር ፋይል ውስጥ፣ በ `fontes` ግቤቱ `env` ክፍል ውስጥ፣ እንደ ተራ
  ጽሑፍ (plain text)። የተጠቃሚ ፋይሎችዎን ማንበብ የሚችል ማንኛውም ሰው ቁልፎቹን ማንበብ ይችላል።
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac)፣
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` ወይም `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **የ Claude Desktop ቅጥያ (.mcpb):** Claude እነዚህን መስኮች በቅንብሮቹ ውስጥ ያስቀምጣቸዋል፣ በስርዓትዎ ደኅንነቱ የተጠበቀ
  ማከማቻ (በ Mac ላይ Keychain፣ በ Windows ላይ Credential Manager) ይጠብቃቸዋል።

ከእያንዳንዱ ለውጥ በፊት፣ መጫኛው የቅንብር ፋይሉን ቅጂ ከጎኑ ያስቀምጣል (`<file>.fontes-backup-<time>`)። ቁልፎችን ካከሉ በኋላ
የተሠሩ ቅጂዎች ቁልፎቹንም ይይዛሉ። የማያስፈልጉዎትን የቆዩ ቅጂዎች ይሰርዙ።

## ቁልፍ መቀየር ወይም ማስወገድ

- **ቁልፎችን አክል ወይም ቀይር** ን ያስኪዱ። ለመተካት አዲስ ቁልፍ ይለጥፉ፣ ወይም ለማስወገድ `-` ብለው ይተይቡ።
- ወይም የ `env` ክፍሉን በእጅ አርትዕ አድርገው መተግበሪያውን እንደገና ያስጀምሩ።
- Fontesን ማራገፍ (uninstall) ቁልፎቹን ጨምሮ ሙሉውን ግቤቱን ያስወግዳል። የምትኬ ቅጂዎቹን አይሰርዝም።
- አንድ ቁልፍ ከወጣ (leak ካደረገ)፣ ከምንጩም ይተኩት፦ በ PISTE ላይ ለመተግበሪያዎ አዲስ የመግቢያ ማስረጃዎችን ይፍጠሩ፤ ለ
  api.data.gov አዲስ ቁልፍ ለማግኘት ይመዝገቡ።

## ሊያዩዋቸው የሚችሉ መልእክቶች

| መልእክት | ትርጉሙ |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | የፈረንሳይ ቁልፍ የለም። አንድ ያክሉ። |
| `Inactive: needs a free PISTE account. ...` (በ `list_jurisdictions` ውስጥ) | ተመሳሳይ። |
| `PISTE refused the client credentials ...` | መለያው (ID) ወይም ሚስጥሩ (secret) የተሳሳተ ነው ወይም ከእንግዲህ የሚሠራ አይደለም። ሁለቱንም ከ Authentification ትር እንደገና ይቅዱ። |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | መተግበሪያዎ ለዚያ API አልተመዘገበም፣ ወይም ውሎቹን አልተቀበሉም። ደረጃ 2 እና 3 ን ይመልከቱ። |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | የአሜሪካ ቁልፍ የለም። ፍለጋ በቀን ለጥቂት ጥሪዎች ይሠራል። |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | የማሳያ ቁልፉ (demo key) አልቋል። የራስዎን ቁልፍ ያክሉ። |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | ቁልፉ የተሳሳተ ነው፣ ወይም ገና ከኢሜይሉ አልተረጋገጠም። |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | ቁልፉ የለም፣ የተሳሳተ ነው ወይም ተሽሯል። እንደገና ይቅዱት፣ ወይም contact@pco.govt.nz ይጠይቁ። |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | ቁልፉ ቁልፍ የማይይዘው ክፍተት ወይም ሌላ ቁምፊ አለው። ተጨማሪ ጽሑፍ ሳይኖር እንደገና ይለጥፉት። |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | ድረ ገጹ ጥያቄውን ውድቅ አድርጎታል። Fontes ይህንን አይዞርም፤ ገጹን በአሳሽ ይክፈቱ። |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | እስከ ኒውዚላንድ ሰዓት እኩለ ሌሊት ይጠብቁ። |

ባዶ እሴት (value) እንደ ቁልፍ አለመኖር ይቆጠራል።

## ፈቃዶች (WLM_PERMITTED)

ይህ የ API ቁልፍ አይደለም፣ መጫኛውም አያዘጋጀውም። **ያዘጋጁት ያ ፈቃድ ራስዎ ካለዎት ብቻ ነው።**

አንዳንድ ምንጮች የጽሑፍ ውሎቻቸው ያለፈቃድ በራስ-ሰር (automated) መጠቀምን ስለሚከለክሉ በነባሪ (default) ጠፍተዋል።
ከአሳታሚው ፈቃድ ካለዎት፣ የምንጩን ኮድ በ `env` ክፍል ውስጥ ወደ `WLM_PERMITTED`፣ በኮማ ተለያይቶ፣ በመጨመር ያብሩት፦
`"WLM_PERMITTED": "in,de"`።

| ኮድ | ምንጭ |
|---|---|
| `az` | አዘርባጃን፦ e-qanun.az (የፍትሕ ሚኒስቴር) |
| `bh` | ባሕሬን፦ Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | ኮሎምቢያ፦ Función Pública፣ Gestor Normativo (ማሻሻያዎች የተካተቱበት ሕግ) |
| `de` | ጀርመን፦ NeuRIS (የፌዴራል የሕግ መረጃ ፖርታል፣ የሙከራ አገልግሎት) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | ግሪክ፦ National Printing Office፣ Government Gazette ፍለጋ (search.et.gr) |
| `mu` | ሞሪሸስ፦ Supreme Court (supremecourt.govmu.org) |
| `sg` | ሲንጋፖር፦ የፍርድ ቤት ፍርዶች (elitigation.sg) |

ያለ ፈቃድ፣ Fontes እንዲህ ይላል፦ `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
