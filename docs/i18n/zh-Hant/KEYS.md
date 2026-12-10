> 本文為機器輔助翻譯，以英文版本為準。

# API 金鑰

Fontes 中幾乎所有來源都不需要金鑰即可使用。有四個需要免費金鑰：

| 金鑰 | 開啟的內容 | 沒有金鑰時 |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | 法國：Judilibre（法院裁判）與 Légifrance（法規） | 法國處於關閉狀態。`list_jurisdictions` 會將其顯示為未啟用。 |
| `WLM_US_GOVINFO_KEY` | 美國：govinfo 檢索（聯邦法院判決意見、Statutes at Large、公法） | Fontes 使用共用的 `DEMO_KEY`：每個 IP 位址每天約 10 次檢索。開啟已知的裁判與 US Code 不需要金鑰。 |
| `WLM_US_COURTLISTENER_KEY` | 美國州法院（`us-states`）：來自 CourtListener 的全部 50 個州及 DC 的最高法院與上訴法院的裁判意見 | 沒有它時，CourtListener 裁判意見處於關閉狀態（`list_jurisdictions` 會將其顯示為未啟用）。伊利諾州、南達科他州、華盛頓州、西維吉尼亞州、維吉尼亞州、蒙大拿州、緬因州、愛荷華州、新墨西哥州、羅德島州、哥倫比亞特區、科羅拉多州、康乃狄克州、俄亥俄州、懷俄明州與德拉瓦州的法院，以及 Lexifina 紀錄中較早的裁判，仍會作答。 |
| `WLM_NZ_LEGISLATION_KEY` | 紐西蘭：來自 Parliamentary Counsel Office（legislation.govt.nz）的法律文本，官方發布者 | 紐西蘭仍像以前一樣從 Lexifina 的紀錄中回答（並非官方發布者，可能落後）。 |
| `WLM_NZ_OPENLAW_KEY` | 紐西蘭法院判決，來自 OpenLaw NZ（非官方；適用 OpenLaw 的條款；僅限非商業用途）。該副本止於 2024 年 1 月（地方法院 ACC 上訴：2019 年 8 月） | 紐西蘭法院判決未啟用。 |
| `WLM_US_NY_KEY` | 紐約法規（NYS Laws），來自 NY Senate Open Legislation 網站 legislation.nysenate.gov | 紐約法規仍從 Lexifina 的紀錄中作答（並非官方發布者，紀錄可能落後）。 |

金鑰為選用。您可以日後再新增。

## 新增金鑰

**使用安裝程式。** Fontes 設定完成後，安裝程式會提供新增金鑰的選項。在 Mac 上，按一下 **新增金鑰**，
或按 **完成** 略過；在 Windows 上，回答提問（按 Enter 略過）。日後要新增或變更金鑰，請執行
**Add or change keys**：

- Mac：再次開啟 Fontes Installer 應用程式並選擇 **新增或變更金鑰**。
- Windows：開啟開始功能表，然後點選 **Fontes** → **新增或變更金鑰**。

輸入內容不會顯示。對於每個金鑰：貼上金鑰、按 Enter 保留現有值，或輸入 `-` 將其移除。金鑰會寫入每個已安裝
Fontes 的應用程式。

**使用 Claude Desktop 擴充功能（.mcpb）。** 開啟 Claude > Settings > Extensions > Fontes 並填寫欄位。所有欄位
皆為選填。

**手動設定。** 將這些變數加入您應用程式 MCP 設定中 `fontes` 項目的 `env` 區塊：

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

任何變更之後都請重新啟動應用程式。

## 法國：PISTE（免費）

1. 在 [piste.gouv.fr](https://piste.gouv.fr) 建立帳號。這表示您接受 PISTE 條款（CGU）。
2. 前往 API > **Consentement CGU API**。接受 **JUDILIBRE** 與 **Légifrance**（正式環境）的條款。
3. 建立一個**正式環境應用程式**。系統為您建立的 `APP_SANDBOX` 無法存取正式環境。
   在「Modifier l'application」下，勾選 **JUDILIBRE (production)** 與 **Légifrance (production)**，然後套用。
4. 開啟該應用程式的 **Authentification** 分頁。複製 `client_id` 與 `client_secret`。
5. 執行 **Add or change keys** 並貼上它們。

條款摘要：

- 資料：Licence Ouverte / Etalab 2.0。允許再利用，包括商業再利用，但須標示出處。
- 請勿公開或分享您的憑證。如果憑證外洩，請告知 PISTE。
- Légifrance API 是測試版服務。它可能被暫停，而且有配額（每秒、每分鐘與每天）。
- Légifrance 的文本不是正本。只有經簽署的 Journal officiel PDF 才是。
- Judilibre：請勿使用法官或書記官的姓名來評估、比較或預測其工作
  （Code de l'organisation judiciaire 第 L111-13 條；屬刑事犯罪）。
- Judilibre：遵守 GDPR。請勿嘗試重新識別當事人。

您的配額可在 PISTE 的 API Sélectionnées > Actions > Consulter les quotas 下查看。

## 美國：api.data.gov（免費）

1. 前往 [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup)（金鑰會顯示在畫面上）
   或 [api.data.gov/signup](https://api.data.gov/signup/)（金鑰會以電子郵件寄給您）。
2. 輸入您的姓名與電子郵件地址。「how will you use it」欄位為選填。
3. 複製這個 40 個字元的金鑰。
4. 執行 **Add or change keys** 並將其貼上作為美國金鑰。

條款摘要：

- 使用您自己的金鑰時，govinfo 每小時最多允許 36,000 次請求。
- 我們沒有找到專門針對此 API 的服務條款（api.data.gov/terms/ 不存在）。未經查證。
  請參閱 [govinfo 的政策](https://www.govinfo.gov/about/policies) 與
  [data.gov 隱私權政策](https://data.gov/privacy-policy/)。
- 請勿將金鑰告訴他人。

## 美國州法院：CourtListener（免費）

CourtListener 由 [Free Law Project](https://free.law) 營運，這是一個非營利組織，自 2010 年起蒐集美國法院的裁判意見，並向所有人免費開放。依其自身的統計，它收錄了超過九百萬份裁判。它不是官方來源：各法院自行發布裁判意見，CourtListener 從法院網站和掃描的判例彙編中蒐集它們。Fontes 來自它的每一則回答都會說明這一點。Fontes 與 Free Law Project 沒有任何隸屬關係。

1. 在 [courtlistener.com](https://www.courtlistener.com/sign-in/) 建立一個免費帳號。
2. 開啟您的個人資料，複製您的 API 權杖。
3. 執行 **Add or change keys**，將其貼上作為 CourtListener 金鑰。

條款摘要（[完整條款](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)）：

- 權杖僅供您本人使用：請勿分享、合併或轉售，也不要使用多個帳號。
- 您須對 AI 應用程式使用您的權杖所做的一切負責。
- 請勿將 AI 對其資料的分析表述為由 Free Law Project 製作、認可或查核。
- 免費帳號每分鐘允許 5 次請求，每小時 50 次，每天 125 次。一次檢索算一次請求；開啟一份裁判算兩次。成為 Free Law Project 會員可提高這些限額。
- CourtListener 不保證準確性。在依賴某份裁判意見之前，請對照法院的原件核對。

## 紐西蘭：Parliamentary Counsel Office（免費）

有了這個金鑰，紐西蘭法律（Acts 與 regulations）會從官方發布者 legislation.govt.nz 讀取。沒有它，紐西蘭仍從 Lexifina 的紀錄中回答。

1. 寄電子郵件至 contact@pco.govt.nz，註明您的姓名與需要金鑰的原因（例如，「使用 AI 助理進行法律研究」）。
2. 金鑰會透過電子郵件寄出。維護者的金鑰於兩天內收到；這並非承諾。
3. 使用即表示您同意 PCO 的 [API terms of use](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/)。
4. 執行 **Add or change keys**，並將其貼上為紐西蘭金鑰。

條款要點：

- 金鑰只屬於您個人：請勿分享，也不要將其與供他人使用的軟體綑綁。
- 每個金鑰每天限 10,000 次請求（紐西蘭時間午夜重設），每個 IP 位址 5 分鐘內限 2,000 次請求。
- 由機構（而非 PCO）發布的次級立法來自試辦服務，可能不準確或不完整（第 8 條）。Fontes 會列出此類文件及其連結。只有當文本位於 legislation.govt.nz 上時才會讀取，並附帶警告；當文本位於機構自己的網站上時，它只顯示連結，不予讀取。
- 有了金鑰，Fontes 也會從官方網站讀取舊版本：將 `date` 傳給 `get_legislation_provision`、`get_legislation_text` 或 `get_legislation_toc`。`get_law_on_date` 與 `get_law_history` 仍使用 Lexifina 的紀錄。
- 金鑰僅透過 https 以標頭的形式傳送至 `api.legislation.govt.nz` 和 `www.legislation.govt.nz`。即使經過重新導向，也不會傳送到其他位址。

## 紐約：Open Legislation（免費）

紐約需要您自己的免費金鑰。有了它，紐約法規（NYS Laws）會從 NY Senate Open Legislation 網站 legislation.nysenate.gov 讀取。沒有它，紐約仍從 Lexifina 的紀錄中作答。

1. 在 legislation.nysenate.gov 上的 NY Senate Open Legislation 網站取得您自己的免費金鑰。
2. 執行 **新增或變更金鑰**，並將其貼上為紐約金鑰。

需要了解：

- 金鑰以網址參數（URL 查詢部分）的形式發送到 legislation.nysenate.gov ，這是 API 唯一有文件記載的方式。即使經過重新導向，也不會發送到其他任何位址。
- Fontes 維護者於 2026-12-02 閱讀了紐約的條款頁面，未發現任何限制此用途的內容。

## 金鑰存放在哪裡

- **安裝程式或手動設定：** 以純文字形式存放在每個應用程式的 MCP 設定檔中，位於 `fontes` 項目的 `env` 區塊內。
  任何能讀取您使用者檔案的人都能讀取這些金鑰。
  - Claude Desktop：`~/Library/Application Support/Claude/claude_desktop_config.json`（Mac），
    `%APPDATA%\Claude\claude_desktop_config.json`（Windows）
  - Claude Code：`~/.claude.json`
  - Codex：`~/.codex/config.toml`
  - Cursor：`~/.cursor/mcp.json`
  - VS Code（Copilot）：`~/.copilot/mcp-config.json`
  - Windsurf：`~/.config/devin/mcp_config.json` 或 `~/.codeium/windsurf/mcp_config.json`
    （Windows：`%APPDATA%\devin\mcp_config.json`）
  - Gemini CLI：`~/.gemini/settings.json`
  - Zed：`~/.config/zed/settings.json`（Windows：`%APPDATA%\Zed\settings.json`）
  - LM Studio：`~/.lmstudio/mcp.json`
  - Cline：`~/.cline/data/settings/cline_mcp_settings.json`
- **Claude Desktop 擴充功能（.mcpb）：** Claude 將這些欄位保存在其設定中，並以您系統的安全儲存區加以保護
  （Mac 上為鑰匙圈，Windows 上為認證管理員）。

每次變更之前，安裝程式都會在設定檔旁邊儲存一份副本（`<file>.fontes-backup-<time>`）。在您新增金鑰之後產生的
副本也包含金鑰。請刪除您不需要的舊副本。

## 變更或移除金鑰

- 執行 **Add or change keys**。貼上新金鑰以取代舊金鑰，或輸入 `-` 將其移除。
- 或手動編輯 `env` 區塊，然後重新啟動應用程式。
- 解除安裝 Fontes 會移除其整個項目，包括金鑰。它不會刪除備份副本。
- 如果金鑰外洩，也要在來源端更換：在 PISTE 上，為您的應用程式產生新的憑證；對於 api.data.gov，重新申請
  一個新金鑰。

## 您可能看到的訊息

| 訊息 | 意義 |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | 沒有法國金鑰。請新增一個。 |
| `Inactive: needs a free PISTE account. ...`（在 `list_jurisdictions` 中） | 同上。 |
| `PISTE refused the client credentials ...` | ID 或密碼有誤或已失效。請從 Authentification 分頁重新複製兩者。 |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | 您的應用程式未訂閱該 API，或您尚未接受其條款。請參閱步驟 2 與 3。 |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | 沒有美國金鑰。每天可進行少量檢索。 |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | 示範金鑰的額度已用完。請新增您自己的金鑰。 |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | 金鑰有誤，或尚未透過電子郵件確認。 |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | 金鑰缺失、有誤或已被撤銷。請重新複製，或洽詢 contact@pco.govt.nz。 |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | 金鑰中含有空白或金鑰不應包含的其他字元。請不帶多餘文字重新貼上。 |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | 網站拒絕了該請求。Fontes 不會繞過此限制；請在瀏覽器中開啟該頁面。 |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | 請等到紐西蘭時間午夜。 |

空白值視為沒有金鑰。

## 許可（WLM_PERMITTED）

這不是 API 金鑰，安裝程式也不會設定它。**只有在您本人持有該許可時才可設定。**

有些來源預設關閉，因為其書面條款禁止未經許可的自動化使用。如果您已取得發布者的許可，可將該來源的
代碼以逗號分隔加入 `env` 區塊中的 `WLM_PERMITTED`，以開啟該來源：`"WLM_PERMITTED": "in,de"`。

| 代碼 | 來源 |
|---|---|
| `az` | 亞塞拜然：e-qanun.az（司法部） |
| `bh` | 巴林：立法與法律意見委員會（lloc.gov.bh） |
| `co` | 哥倫比亞：Función Pública，Gestor Normativo（經整合之現行法規） |
| `de` | 德國：NeuRIS（聯邦法律資訊入口網站，試營運服務） |
| `difc` | 杜拜國際金融中心法院（difccourts.ae） |
| `gr` | 希臘：國家印刷局，政府公報檢索（search.et.gr） |
| `mu` | 模里西斯：最高法院（supremecourt.govmu.org） |
| `sg` | 新加坡：法院判決（elitigation.sg） |

沒有許可時，Fontes 會顯示：`Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
