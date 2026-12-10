> 這係機器輔助个翻譯，以英文版本為準。

# API 金鑰

Fontes 肚項幾乎所有个來源無金鑰都做得用。有四个需要免費个金鑰：

| 金鑰 | 打開个內容 | 無金鑰个時節 |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | 法國：Judilibre（法院裁判）同 Légifrance（法規） | 法國係關忒个。`list_jurisdictions` 會顯示佢無啟用。 |
| `WLM_US_GOVINFO_KEY` | 美國：govinfo 檢索（聯邦法院判決意見、Statutes at Large、公法） | Fontes 用共用个 `DEMO_KEY`：每一个 IP 位址逐日大約 10 擺檢索。打開已知个裁判同 US Code 毋使金鑰。 |
| `WLM_US_COURTLISTENER_KEY` | 美國州法院（`us-states`）：全部 50 个州同 DC 个最高法院同上訴法院个判決意見，來自 CourtListener | CourtListener 判決意見係關忒个（`list_jurisdictions` 會顯示佢無啟用）。Illinois、South Dakota、Washington、West Virginia、Virginia、蒙大拿州、缅因州、爱荷华州、新墨西哥州、罗得岛州、哥伦比亚特区、科罗拉多州、康涅狄格州、俄亥俄州、怀俄明州 同 特拉华州 个法院，以及較舊个判決（來自 Lexifina 个記錄），仍然會回答。 |
| `WLM_NZ_LEGISLATION_KEY` | 紐西蘭：國會法律顧問辦公室个法律（legislation.govt.nz），官方出版者 | 無金鑰个時節，紐西蘭仍然係從 Lexifina 个法律記錄來答，同以前共樣（毋係官方出版者，而且可能會慢過佢）。 |
| `WLM_NZ_OPENLAW_KEY` | 紐西蘭法院判決，來自 OpenLaw NZ（非官方；適用 OpenLaw 个條款；唔可以商業用途）。副本到 2024 年 1 月為止（地區法院 ACC 上訴：2019 年 8 月） | 紐西蘭法院判決係關閉个。 |
| `WLM_US_NY_KEY` | 紐約州法律（NYS Laws），來自 NY Senate Open Legislation 網站 legislation.nysenate.gov | 紐約州法規仍然係從 Lexifina 个記錄來答（毋係官方出版者，也可能較慢更新）。 |

金鑰係選用个。你做得以後正加。

## 加金鑰

**用安裝程式。** Fontes 設定好以後，安裝程式會問你愛毋愛加金鑰。在 Mac 頂，撳 **加入金鑰**，或者撳 **完成**
略過；在 Windows 頂，回答問題（撳 Enter 略過）。以後愛加或者
改金鑰，請執行 **Add or change keys**：

- Mac：再打開 Fontes Installer 應用程式，揀 **加入或者修改金鑰**。
- Windows：開啟開始功能表，然後揀 **Fontes** → **加入或者修改金鑰**。

輸入个內容毋會顯示。對每一个金鑰：貼上金鑰、撳 Enter 保留現在个值，或者輸入 `-` 將佢移除。金鑰會寫入每一个
已經裝 Fontes 个應用程式。

**用 Claude Desktop 擴充功能（.mcpb）。** 打開 Claude > Settings > Extensions > Fontes，填欄位。所有个欄位
都係選填个。

**用手設定。** 將這兜變數加到你應用程式 MCP 設定肚項 `fontes` 項目个 `env` 區塊：

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

改過任何東西以後，請重新啟動應用程式。

## 法國：PISTE（免費）

1. 在 [piste.gouv.fr](https://piste.gouv.fr) 建立帳號。這表示你接受 PISTE 个條款（CGU）。
2. 去 API > **Consentement CGU API**。接受 **JUDILIBRE** 同 **Légifrance**（正式環境）个條款。
3. 建立一个**正式環境个應用程式**。系統為你建立个 `APP_SANDBOX` 無法度存取正式環境。
   在「Modifier l'application」下背，勾 **JUDILIBRE (production)** 同 **Légifrance (production)**，再套用。
4. 打開該應用程式个 **Authentification** 分頁。複製 `client_id` 同 `client_secret`。
5. 執行 **Add or change keys**，將佢兜貼上去。

條款摘要：

- 資料：Licence Ouverte / Etalab 2.0。允許再利用，包括商業再利用，毋過愛標示出處。
- 請毋好公開或者分享你个憑證。若係憑證洩漏，請通知 PISTE。
- Légifrance API 係測試版个服務。佢可能會暫停，而且有配額（每秒、每分鐘同逐日）。
- Légifrance 个文本毋係正本。單淨有簽署个 Journal officiel PDF 正係。
- Judilibre：請毋好用法官或者書記官个名來評估、比較或者預測佢兜个工作
  （Code de l'organisation judiciaire 第 L111-13 條；係刑事犯罪）。
- Judilibre：遵守 GDPR。請毋好試著重新識別當事人。

你个配額做得在 PISTE 个 API Sélectionnées > Actions > Consulter les quotas 下背看。

## 美國：api.data.gov（免費）

1. 去 [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup)（金鑰會顯示在畫面頂）
   或者 [api.data.gov/signup](https://api.data.gov/signup/)（金鑰會用電子郵件寄分你）。
2. 輸入你个名同電子郵件地址。「how will you use it」欄位係選填个。
3. 複製這个 40 个字元个金鑰。
4. 執行 **Add or change keys**，將佢貼上去做美國金鑰。

條款摘要：

- 用你自家个金鑰个時節，govinfo 每點鐘最多允許 36,000 擺請求。
- 𠊎兜無尋著專門針對這个 API 个服務條款（api.data.gov/terms/ 無存在）。無經過查證。
  請看 [govinfo 个政策](https://www.govinfo.gov/about/policies) 同
  [data.gov 隱私權政策](https://data.gov/privacy-policy/)。
- 請毋好將金鑰講分別人知。

## 美國州法院：CourtListener（免費）

CourtListener 係 [Free Law Project](https://free.law) 在營運个，這係一个非營利組織，自 2010 年起就蒐集美國法院个判決意見，並且分所有人免費使用。照佢自家个統計，佢有超過九百萬件裁判。佢毋係官方來源：法院自家會公布判決意見，CourtListener 係從法院網站同掃描个法律報告蒐集來个。Fontes 來自佢个每一个回答都會講明這點。Fontes 同 Free Law Project 無任何關係。

1. 去 [courtlistener.com](https://www.courtlistener.com/sign-in/) 申請一个免費帳號。
2. 開你个個人資料頁，複製你个 API token。
3. 執行 **Add or change keys**，將佢貼上去做 CourtListener 金鑰。

條款摘要（[完整條款](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)）：

- 這个 token 單淨屬於你：毋好分別人共用、合併使用或者轉賣，也毋好用幾若个帳號。
- AI 應用程式用你个 token 做麼个事，由你負責。
- 毋好將 AI 對 Free Law Project 个資料所做个分析，講做係 Free Law Project 製作、背書或者查核過个。
- 免費帳號每分鐘允許 5 擺請求，每點鐘 50 擺，逐日 125 擺。一擺檢索算一擺請求；打開一件裁判算兩擺。成為 Free Law Project 个會員做得提高限額。
- CourtListener 無保證正確性。倚靠一件判決意見以前，請對照法院个原本。

## 紐西蘭：國會法律顧問辦公室（免費）

有這把金鑰，紐西蘭个法律（法案同規章）就會從官方出版者 legislation.govt.nz 讀取。無金鑰个時節，紐西蘭仍然係從 Lexifina 个法律記錄來答。

1. 寄電子郵件到 contact@pco.govt.nz，寫你个名同你為麼个想要金鑰（比方講，"legal research with an AI assistant"）。
2. 金鑰會經由電子郵件寄來。維護者个金鑰兩日內就到，這無係保證。
3. 使用這把金鑰，就表示你同意 PCO 个 [API 使用條款](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/)。
4. 執行 **加入或者修改金鑰**，將金鑰貼做紐西蘭个金鑰。

大概講：

- 金鑰係你个人个：千萬毋好分享俾別人，也毋好同別人个軟體包在共下。
- 每日限額係每把金鑰 10,000 个請求（紐西蘭時間半暝重新計算），另外 5 分鐘內每一个 IP 位址 2,000 个請求。
- 機關（毋係 PCO）發佈个次級法規來自一个試行服務，可能毋準確或者毋完整（第 8 條）。Fontes 會列出這類文件个連結。若文本在 legislation.govt.nz，佢會讀，而且會連同警告講明；若文本在機關自家个網站，佢淨顯示連結，毋讀。
- 有金鑰个時節，Fontes 也會從官方網站讀過去版本：將 `date` 傳分 `get_legislation_provision`、`get_legislation_text` 或者 `get_legislation_toc`。`get_law_on_date` 同 `get_law_history` 仍然用 Lexifina 个記錄。
- 金鑰淨會以標頭个方式、透過 https 送到 `api.legislation.govt.nz` 同 `www.legislation.govt.nz`，毋會送到其他位址，就算經過重新導向都無。

## 紐約州：Open Legislation（免費）

紐約州需要你自家免費个金鑰。有這把金鑰，紐約州法規（NYS Laws）就會從 NY Senate Open Legislation 網站 legislation.nysenate.gov 讀取。無金鑰个時節，紐約州仍然係從 Lexifina 个記錄來答。

1. 到 NY Senate Open Legislation 網站（legislation.nysenate.gov）申請你自家免費个金鑰。
2. 執行 **加入或者修改金鑰**，將金鑰貼做紐約州个金鑰。

大概講：

- 金鑰會放在網址（URL 查詢參數）送到 legislation.nysenate.gov，這係該 API 唯一有文件說明个方法。毋會送到其他位址，就算經過重新導向都無。
- Fontes 个維護者佢喺 2026-12-02 讀過紐約州个條款頁面，揾無發現任何限制這用途个內容。

## 金鑰放在哪位

- **安裝程式或者用手設定：** 用純文字个形式放在每一个應用程式个 MCP 設定檔肚項，在 `fontes` 項目个 `env`
  區塊肚項。任何讀得著你使用者檔案个人都讀得著這兜金鑰。
  - Claude Desktop：`~/Library/Application Support/Claude/claude_desktop_config.json`（Mac），
    `%APPDATA%\Claude\claude_desktop_config.json`（Windows）
  - Claude Code：`~/.claude.json`
  - Codex：`~/.codex/config.toml`
  - Cursor：`~/.cursor/mcp.json`
  - VS Code（Copilot）：`~/.copilot/mcp-config.json`
  - Windsurf：`~/.config/devin/mcp_config.json` 或者 `~/.codeium/windsurf/mcp_config.json`
    （Windows：`%APPDATA%\devin\mcp_config.json`）
  - Gemini CLI：`~/.gemini/settings.json`
  - Zed：`~/.config/zed/settings.json`（Windows：`%APPDATA%\Zed\settings.json`）
  - LM Studio：`~/.lmstudio/mcp.json`
  - Cline：`~/.cline/data/settings/cline_mcp_settings.json`
- **Claude Desktop 擴充功能（.mcpb）：** Claude 將這兜欄位保存在佢个設定肚項，用你系統个安全儲存區保護
  （Mac 頂係鑰匙圈，Windows 頂係認證管理員）。

每一擺改以前，安裝程式都會在設定檔旁邊儲存一份副本（`<file>.fontes-backup-<time>`）。在你加金鑰以後做个
副本也包含金鑰。請刪忒你毋使个舊副本。

## 改或者移除金鑰

- 執行 **Add or change keys**。貼上新金鑰來取代舊金鑰，或者輸入 `-` 將佢移除。
- 或者用手改 `env` 區塊，再重新啟動應用程式。
- 解除安裝 Fontes 會移除佢整个項目，連金鑰也做一下。佢毋會刪忒備份副本。
- 若係金鑰洩漏，也愛在來源該片換：在 PISTE 頂，為你个應用程式產生新个憑證；api.data.gov 个話，重新申請
  一个新金鑰。

## 你可能看著个訊息

| 訊息 | 意思 |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | 無法國金鑰。請加一个。 |
| `Inactive: needs a free PISTE account. ...`（在 `list_jurisdictions` 肚項） | 同頂高共樣。 |
| `PISTE refused the client credentials ...` | ID 或者密碼毋著或者失效。請從 Authentification 分頁重新複製兩个。 |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | 你个應用程式無訂閱該 API，或者你還吂接受佢个條款。請看步驟 2 同 3。 |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | 無美國金鑰。逐日做得做少少个檢索。 |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | 示範金鑰个額度用忒了。請加你自家个金鑰。 |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | 金鑰毋著，或者還吂透過電子郵件確認。 |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | 金鑰無、錯，或者已經撤銷。重新複製，或者問 contact@pco.govt.nz。 |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | 值裡有空格，或者有金鑰毋應該有个別隻字元。重新貼過，毋好加別項文字。 |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | 網站拒絕咧這个請求。Fontes 毋會繞過佢；請用瀏覽器打開這頁。 |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | 等到紐西蘭時間半暝。 |

空白个值算做無金鑰。

## 許可（WLM_PERMITTED）

這毋係 API 金鑰，安裝程式也毋會設定佢。**單淨在你本人有該許可个時節正做得設定。**

有兜來源預設係關忒个，因為佢兜个書面條款禁止無許可个自動化使用。若係你已經拿著發布者个許可，
做得將該來源个代碼用逗號分開加到 `env` 區塊肚項个 `WLM_PERMITTED`，來打開該來源：`"WLM_PERMITTED": "in,de"`。

| 代碼 | 來源 |
|---|---|
| `az` | 亞塞拜然：e-qanun.az（司法部） |
| `bh` | 巴林：立法同法律意見委員會（lloc.gov.bh） |
| `co` | 哥倫比亞：Función Pública，Gestor Normativo（經過整合个現行法規） |
| `de` | 德國：NeuRIS（聯邦法律資訊入口網站，試營運服務） |
| `difc` | 杜拜國際金融中心法院（difccourts.ae） |
| `gr` | 希臘：國家印刷局，政府公報檢索（search.et.gr） |
| `mu` | 模里西斯：最高法院（supremecourt.govmu.org） |
| `sg` | 新加坡：法院判決（elitigation.sg） |

無許可个時節，Fontes 會顯示：`Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
