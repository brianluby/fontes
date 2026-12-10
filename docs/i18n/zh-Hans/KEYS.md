> 本文为机器辅助翻译，以英文版本为准。

# API 密钥

Fontes 中几乎所有来源都无需密钥即可使用。有四个需要免费密钥：

| 密钥 | 开启的内容 | 没有它时 |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | 法国：Judilibre（裁判文书）和 Légifrance（法律法规） | 法国处于关闭状态。`list_jurisdictions` 将其显示为未启用。 |
| `WLM_US_GOVINFO_KEY` | 美国：govinfo 检索（联邦法院判决意见、Statutes at Large、公法） | Fontes 使用共享的 `DEMO_KEY`：每个 IP 地址每天约 10 次检索。打开已知的裁判文书和 US Code 无需密钥。 |
| `WLM_US_COURTLISTENER_KEY` | 美国州法院（`us-states`）：来自 CourtListener 的全部 50 个州及 DC 的最高法院和上诉法院的裁判意见 | 没有它时，CourtListener 裁判意见处于关闭状态（`list_jurisdictions` 会将其显示为未启用）。伊利诺伊州、南达科他州、华盛顿州、西弗吉尼亚州、弗吉尼亚州、蒙大拿州、缅因州、爱荷华州、新墨西哥州、罗得岛州、哥伦比亚特区、科罗拉多州、康涅狄格州、俄亥俄州、怀俄明州和特拉华州的法院，以及 Lexifina 记录中较早的裁判，仍会作答。 |
| `WLM_NZ_LEGISLATION_KEY` | 新西兰：来自 Parliamentary Counsel Office（legislation.govt.nz）的法律文本，官方发布者 | 新西兰仍像以前一样从 Lexifina 的记录中回答（并非官方发布者，可能滞后）。 |
| `WLM_NZ_OPENLAW_KEY` | 新西兰法院判决，来自 OpenLaw NZ（非官方；适用 OpenLaw 的条款；仅限非商业用途）。该副本止于 2024 年 1 月（地区法院 ACC 上诉：2019 年 8 月） | 新西兰法院判决未启用。 |
| `WLM_US_NY_KEY` | 纽约法规（NYS Laws），来自 NY Senate Open Legislation 网站 legislation.nysenate.gov | 纽约法规仍从 Lexifina 的记录中作答（并非官方发布者，记录可能滞后）。 |

密钥是可选的。您可以以后再添加。

## 添加密钥

**使用安装程序。** Fontes 设置完成后，安装程序会提示您添加密钥。在 Mac 上，点击 **添加密钥**，或点击
**完成** 跳过；在 Windows 上，回答提问（按 Enter 跳过）。以后要添加或更改密钥，请运行
**添加或更改密钥**：

- Mac：再次打开 Fontes Installer 应用并选择 **添加或更改密钥**。
- Windows：打开开始菜单，然后点击 **Fontes** → **添加或更改密钥**。

输入内容不会显示。对于每个密钥：粘贴密钥，按 Enter 保留现有值，或输入 `-` 将其删除。密钥会写入每个已安装
Fontes 的应用。

**使用 Claude Desktop 扩展（.mcpb）。** 打开 Claude > Settings > Extensions > Fontes 并填写字段。所有字段
都是可选的。

**手动设置。** 将这些变量添加到您应用的 MCP 配置中 `fontes` 条目的 `env` 块：

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

任何更改之后都请重新启动应用。

## 法国：PISTE（免费）

1. 在 [piste.gouv.fr](https://piste.gouv.fr) 创建账户。这意味着接受 PISTE 条款（CGU）。
2. 前往 API > **Consentement CGU API**。接受 **JUDILIBRE** 和 **Légifrance**（生产环境）的条款。
3. 创建一个**生产环境应用**。系统为您创建的 `APP_SANDBOX` 无法访问生产环境。
   在“Modifier l'application”下，勾选 **JUDILIBRE (production)** 和 **Légifrance (production)**，然后应用。
4. 打开该应用的 **Authentification** 选项卡。复制 `client_id` 和 `client_secret`。
5. 运行 **Add or change keys** 并粘贴它们。

条款要点：

- 数据：Licence Ouverte / Etalab 2.0。允许再利用，包括商业再利用，但须署名。
- 请勿公开或分享您的凭据。如果凭据泄露，请告知 PISTE。
- Légifrance API 是测试版服务。它可能被暂停，并且有配额（每秒、每分钟和每天）。
- Légifrance 的文本不是具有权威效力的版本。只有经签署的 Journal officiel PDF 才是。
- Judilibre：请勿使用法官或书记员的姓名来评估、比较或预测其工作
  （Code de l'organisation judiciaire 第 L111-13 条；属于刑事犯罪）。
- Judilibre：遵守 GDPR。请勿尝试重新识别当事人。

您的配额可在 PISTE 的 API Sélectionnées > Actions > Consulter les quotas 下查看。

## 美国：api.data.gov（免费）

1. 前往 [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup)（密钥显示在屏幕上）
   或 [api.data.gov/signup](https://api.data.gov/signup/)（密钥通过电子邮件发送给您）。
2. 输入您的姓名和电子邮件地址。“how will you use it”字段是可选的。
3. 复制这个 40 个字符的密钥。
4. 运行 **Add or change keys** 并将其粘贴为美国密钥。

条款要点：

- 使用您自己的密钥时，govinfo 每小时最多允许 36,000 次请求。
- 我们没有找到专门针对该 API 的服务条款（api.data.gov/terms/ 不存在）。未经核实。
  参见 [govinfo 的政策](https://www.govinfo.gov/about/policies) 和
  [data.gov 隐私政策](https://data.gov/privacy-policy/)。
- 请勿将密钥告诉他人。

## 美国州法院：CourtListener（免费）

CourtListener 由 [Free Law Project](https://free.law) 运营，这是一家非营利组织，自 2010 年起收集美国法院的裁判意见，并向所有人免费开放。按其自身的统计，它收录了超过九百万份裁判。它不是官方来源：各法院自行发布裁判意见，CourtListener 从法院网站和扫描的判例汇编中收集它们。Fontes 来自它的每一条回答都会说明这一点。Fontes 与 Free Law Project 没有任何隶属关系。

1. 在 [courtlistener.com](https://www.courtlistener.com/sign-in/) 创建一个免费账户。
2. 打开您的个人资料，复制您的 API 令牌。
3. 运行 **Add or change keys**，将其粘贴为 CourtListener 密钥。

条款要点（[完整条款](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)）：

- 令牌仅供您本人使用：请勿分享、合并或转售，也不要使用多个账户。
- 您需对 AI 应用使用您的令牌所做的一切负责。
- 请勿将 AI 对其数据的分析表述为由 Free Law Project 制作、认可或核查。
- 免费账户每分钟允许 5 次请求，每小时 50 次，每天 125 次。一次检索算一次请求；打开一份裁判算两次。成为 Free Law Project 会员可提高这些限额。
- CourtListener 不保证准确性。在依赖某份裁判意见之前，请对照法院的原件核对。

## 新西兰：Parliamentary Counsel Office（免费）

有了这个密钥，新西兰法律（Acts 和 regulations）会从官方发布者 legislation.govt.nz 读取。没有它，新西兰仍从 Lexifina 的记录中回答。

1. 发送电子邮件至 contact@pco.govt.nz，注明您的姓名以及需要密钥的原因（例如，"使用 AI 助手进行法律研究"）。
2. 密钥会通过电子邮件发送。维护者的密钥在两天内收到；这并非承诺。
3. 使用即表示您同意 PCO 的 [API terms of use](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/)。
4. 运行 **Add or change keys**，并将其粘贴为新西兰密钥。

条款要点：

- 密钥只属于您个人：请勿分享，也不要将其与供他人使用的软件捆绑。
- 每个密钥每天限 10,000 次请求（新西兰时间午夜重置），每个 IP 地址 5 分钟内限 2,000 次请求。
- 由机构（而非 PCO）发布的次级立法来自试点服务，可能不准确或不完整（第 8 条）。Fontes 会列出此类文件及其链接。只有当文本位于 legislation.govt.nz 上时才会读取，并附带警告；当文本位于机构自己的网站上时，它只显示链接，不予读取。
- 有了密钥，Fontes 也会从官方网站读取旧版本：将 `date` 传给 `get_legislation_provision`、`get_legislation_text` 或 `get_legislation_toc`。`get_law_on_date` 和 `get_law_history` 仍使用 Lexifina 的记录。
- 密钥仅通过 https 以请求头的形式发送至 `api.legislation.govt.nz` 和 `www.legislation.govt.nz`。即使经过重定向，也不会发送到其他地址。

## 纽约：Open Legislation（免费）

纽约需要您自己的免费密钥。有了它，纽约法规（NYS Laws）会从 NY Senate Open Legislation 网站 legislation.nysenate.gov 读取。没有它，纽约仍从 Lexifina 的记录中作答。

1. 在 legislation.nysenate.gov 上的 NY Senate Open Legislation 网站获取您自己的免费密钥。
2. 运行 **添加或更改密钥**，并将其粘贴为纽约密钥。

需要了解：

- 密钥以网址参数（URL 查询部分）的形式发送到 legislation.nysenate.gov ，这是 API 唯一有文档记载的方式。即使经过重定向，也不会发送到其他任何地址。
- Fontes 维护者于 2026-12-02 阅读了纽约的条款页面，未发现任何限制此用途的内容。

## 密钥保存在哪里

- **安装程序或手动设置：** 以明文形式保存在每个应用的 MCP 配置文件中，位于 `fontes` 条目的 `env` 块内。
  任何能够读取您的用户文件的人都能读取这些密钥。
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
- **Claude Desktop 扩展（.mcpb）：** Claude 将这些字段保存在其设置中，并使用您系统的安全存储加以保护
  （Mac 上为钥匙串，Windows 上为凭据管理器）。

每次更改之前，安装程序都会在配置文件旁边保存一份副本（`<file>.fontes-backup-<time>`）。在您添加密钥之后
生成的副本也包含密钥。请删除您不需要的旧副本。

## 更改或删除密钥

- 运行 **Add or change keys**。粘贴新密钥以替换旧密钥，或输入 `-` 将其删除。
- 或者手动编辑 `env` 块，然后重新启动应用。
- 卸载 Fontes 会删除其整个条目，包括密钥。它不会删除备份副本。
- 如果密钥泄露，还要在来源处更换：在 PISTE 上，为您的应用生成新的凭据；对于 api.data.gov，重新注册
  一个新密钥。

## 您可能看到的消息

| 消息 | 含义 |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | 没有法国密钥。请添加一个。 |
| `Inactive: needs a free PISTE account. ...`（在 `list_jurisdictions` 中） | 同上。 |
| `PISTE refused the client credentials ...` | ID 或密钥有误或已失效。请从 Authentification 选项卡重新复制两者。 |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | 您的应用未订阅该 API，或您尚未接受其条款。参见第 2 步和第 3 步。 |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | 没有美国密钥。每天可进行少量检索。 |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | 演示密钥的额度已用完。请添加您自己的密钥。 |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | 密钥有误，或尚未通过电子邮件确认。 |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | 密钥缺失、有误或已被撤销。请重新复制，或咨询 contact@pco.govt.nz。 |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | 密钥中含有空格或密钥不应包含的其他字符。请不带多余文字重新粘贴。 |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | 网站拒绝了该请求。Fontes 不会绕过此限制；请在浏览器中打开该页面。 |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | 请等到新西兰时间午夜。 |

空值视为没有密钥。

## 许可（WLM_PERMITTED）

这不是 API 密钥，安装程序也不会设置它。**只有在您本人持有该许可时才可设置。**

有些来源默认关闭，因为其书面条款禁止未经许可的自动使用。如果您已获得发布者的许可，可将该来源的
代码以逗号分隔添加到 `env` 块中的 `WLM_PERMITTED`，以开启该来源：`"WLM_PERMITTED": "in,de"`。

| 代码 | 来源 |
|---|---|
| `az` | 阿塞拜疆：e-qanun.az（司法部） |
| `bh` | 巴林：立法和法律意见委员会（lloc.gov.bh） |
| `co` | 哥伦比亚：Función Pública，Gestor Normativo（现行整合法律法规） |
| `de` | 德国：NeuRIS（联邦法律信息门户，试运行服务） |
| `difc` | 迪拜国际金融中心法院（difccourts.ae） |
| `gr` | 希腊：国家印刷局，政府公报检索（search.et.gr） |
| `mu` | 毛里求斯：最高法院（supremecourt.govmu.org） |
| `sg` | 新加坡：法院判决（elitigation.sg） |

没有许可时，Fontes 会显示：`Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
