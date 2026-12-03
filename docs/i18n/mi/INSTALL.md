> He whakamaoritanga ā-mīhini tēnei. Ko te tuhinga Ingarihi te mea whakamana.

# Whakauru a Fontes

Ka āwhina a Fontes i tō taupānga AI kia rapu whakataunga kōti me ngā ture i runga tōtika i ngā pae ipurangi
a te kōti me te kāwanatanga, i ngā mafai ture 130. Ka hono ia ki te puna taketake o ia otinga. He tūmau MCP
paerewa tēnei, nō reira ka mahi ia i ngā taupānga katoa ka taea te whakahaere i tētahi tūmau MCP ā-rohe: Claude Desktop,
ChatGPT (taupānga desktop), Codex, Claude Code, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio,
Cline me ētahi atu.

Kōwhiria tō taupānga, whai i āna mahi, katahi [tirohia kei te mahi](#te-tirotiro).

## Claude Desktop

1. Tikiria te kōnae `.mcpb` a Fontes mai i te
   [putanga hou rawa](https://github.com/ykarapazar/fontes/releases/latest).
2. Pāwhiri ki runga rua. Ka whakatuwhera a Claude Desktop i a ia.
3. Pāwhiri **Install**.

## Codex

I tētahi terminal:

```bash
codex mcp add fontes -- uvx fontes-mcp
```

Ka whai te Codex CLI, te tāpiri IDE a Codex me te taupānga desktop ChatGPT i tēnei tautuhinga
(`~/.codex/config.toml`). I roto i te taupānga ChatGPT, ka puta a Fontes i raro i **Settings**, **Plugins**,
**MCPs**.
Me whai koe i [uv](#me-whai-uv).

## Claude Code

I tētahi terminal:

```bash
claude mcp add fontes -- uvx fontes-mcp
```

Me whai koe i [uv](#me-whai-uv).

## Ētahi atu taupānga

Me whai ia tēnei i [uv](#me-whai-uv). Tāpiria te urunga, tiakina, katahi katia me te whakatuwhera anō i te taupānga.

**Cursor:** i `~/.cursor/mcp.json` (ngā kaupapa katoa) me `.cursor/mcp.json` (kaupapa kotahi):

```json
{
  "mcpServers": {
    "fontes": { "type": "stdio", "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

**VS Code (GitHub Copilot):** whakahaerea **MCP: Add Server** mai i te Command Palette, kōwhiria
**Command (stdio)**, tuhia `uvx fontes-mcp` ā, tapahia te tūmau `fontes`. Me tāpiri rānei tēnei ki
`~/.copilot/mcp-config.json`:

```json
{
  "mcpServers": {
    "fontes": { "type": "stdio", "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

Ka whakamahi ngā whakatūnga VS Code tawhito i `.vscode/mcp.json`, ā, ko te kī matua runga he `servers`
kāore he `mcpServers`.

**Gemini CLI:** i tētahi terminal, `gemini mcp add -s user fontes uvx fontes-mcp`. Me tāpiri rānei tēnei ki
`~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "fontes": { "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

**Zed:** whakatuwhera tō kōnae tautuhinga (**zed: open settings file**), ka tāpiri:

```json
{
  "context_servers": {
    "fontes": { "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

**LM Studio:** i te pae matau, whakatuwhera te ripa **Program**, pāwhiri **Install → Edit
mcp.json**, ka tāpiri:

```json
{
  "mcpServers": {
    "fontes": { "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

**Cline:** pāwhiri te aikona **MCP Servers** (i ngā putanga hou: **Customize**, katahi te ripa **MCP**), whakatuwhera
te ripa **Configure**, pāwhiri **Configure MCP Servers** (hou: **Edit Configuration**), ka tāpiri i te urunga
`mcpServers` ōrite ki tērā mō LM Studio.

**Claude Desktop, ā-ringa** (ināianei i te kōnae `.mcpb`): tāpiria te urunga `mcpServers` ōrite ki
`claude_desktop_config.json` (macOS: `~/Library/Application Support/Claude/`, Windows:
`%APPDATA%\Claude\`).

**Ētahi atu taupānga MCP** (Windsurf me ētahi atu): ko tōna ake pukapuka e kī ana ki hea e pupuri ai ōna tūmau MCP.
Ko te nuinga ka whai i taua urunga ōrite: te whakahau `uvx`, te tohutohu `fontes-mcp`.

Mēnā kāore e kitea e te taupānga te `uvx`, whakamahia tōna ara katoa (i macOS me Linux, ka whakaatu te `which uvx` i tērā).

## Me whai uv

Ka tīmata a Codex, Claude Code me ētahi atu taupānga i a Fontes mā te `uvx`, ka haere mai i te **uv**, he taputapu
iti, utu kore nā Astral. Hei whakaurua i a ia, tirohia [te aratohu a Astral](https://docs.astral.sh/uv/getting-started/installation/),
rānei whakahaerea:

- macOS, Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

## Kī

Ka hiahia ētahi puna i tētahi kī utu kore: tirohia [KEYS.md](KEYS.md).

## Te tirotiro

I tētahi kōrero hou, pātai: *"Ko ēhea ngā mafai ka rapua e Fontes?"* Me whakahua e te taupānga tētahi
rārangi whenua. Ki te kore, katia, ka whakatuwhera anō i te taupānga kotahi anō.

## Kaiwhakauru kotahi-pāwhiri (Mac me Windows)

Ka whakarite te kaiwhakauru i a Fontes i ō taupānga katoa i te wā kotahi: Claude Desktop, Codex (me te taupānga
desktop ChatGPT), Claude Code, Cursor, VS Code (GitHub Copilot), Windsurf, Gemini CLI, Zed, LM Studio me Cline.

**I mua i tō tīmatanga:** katia rawa ēnei taupānga katoa. He nui tēnei mō Claude Code: i a ia e rere ana, ka
tuhia anō e ia te `~/.claude.json` ā, ka taea e ia te whakakore i te whakarerekētanga a te kaiwhakauru. Ki te kore e taea
te katia a Claude Code, tāpirihia a Fontes ki a ia mā te `claude mcp add` (tirohia [Claude Code](#claude-code)).

**Mac**

1. Tikiria te kaiwhakauru Mac (`Fontes-Installer-…-mac.zip`) mai i te [putanga hou rawa](https://github.com/ykarapazar/fontes/releases/latest),
   ka pāwhiri ki runga rua hei wetewete.
2. Pāwhiri ki runga rua **Fontes Installer**. Ki te pātai tō Mac mēnā me whakatuwhera tētahi taupānga i tikitia mai i te
   ipurangi, pāwhiria **Open**.
3. Kōwhiria **Install**, ka pāwhiri **OK**. Hei te meneti tata te whakarite.
4. Ka rārangitia e te karere ngā taupānga i whakaritea e ia. Pāwhiria **Done**, katahi whakatuwhera anō
   aua taupānga. Hei tāpiri i ngā kī utu kore kōwhiri anō, pāwhiria **Add keys** i te wāhi; tirohia
   [te hipanga kī](#te-hipanga-kī).

**Windows**

Ka whakaatu a Windows i tētahi whakatūpato mō tēnei kaiwhakauru, nā te mea kāore anō kia hainatia e tōna
kōde. Ina pāwhiria e koe ki runga rua, ka kī a Windows "Windows protected your PC": pāwhiria **More info**,
katahi **Run anyway**. Ki te whakamahi koe i a Claude Desktop anake, ka karo te [kōnae `.mcpb`](#claude-desktop) i tēnei
whārangi.

1. Tikiria te kaiwhakauru Windows (`Fontes-Setup-….exe`) mai i te [putanga hou rawa](https://github.com/ykarapazar/fontes/releases/latest),
   ka pāwhiri ki runga rua.
2. Pāwhiria **Install**. Ka puare he matapihi, ka whakarite i a Fontes.
3. Ina pātaitia mēnā me tuku ngā tatau whakamahinga ingoa-kore, pēhia Enter mō te kore.
4. Ka pātai mēnā me tāpiri ngā kī inaianei. Pēhia Enter hei peke; tirohia [te hipanga kī](#te-hipanga-kī).
5. Ina kī ia **Done**, whakatuwhera anō ō taupānga AI. Ki te whakarere tonu tētahi, katia rawa (tae atu i te
   tēpu pūnaha, tata ki te karaka), katahi whakatuwhera anō.

I te mutunga, ka rārangitia e te kaiwhakauru ngā taupānga i whakaritea e ia.

### Ko ngā taupānga ka whakaritea

Ka whakarite ia i tētahi taupānga ina kei tō rorohiko kē te kōpaki tautuhinga o taua taupānga. Ka whakaritea a Claude
Code ina kei te `~/.claude.json`. Ka whakaritea a Claude Desktop i ngā wā katoa. Ka tāpiria ia taupānga i tētahi urunga kotahi,
`fontes`, ki tēnei kōnae:

| Taupānga | Kōnae (Mac me Linux) | Kōnae (Windows) |
|---|---|---|
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` (Linux: `~/.config/Claude/`) | `%APPDATA%\Claude\claude_desktop_config.json`, me te kape a te putanga Microsoft Store |
| Codex | `~/.codex/config.toml` | `%USERPROFILE%\.codex\config.toml` |
| Claude Code | `~/.claude.json` | `%USERPROFILE%\.claude.json` |
| Cursor | `~/.cursor/mcp.json` | `%USERPROFILE%\.cursor\mcp.json` |
| VS Code (Copilot) | `~/.copilot/mcp-config.json` | `%USERPROFILE%\.copilot\mcp-config.json` |
| Windsurf | `~/.config/devin/mcp_config.json`, rānei `~/.codeium/windsurf/mcp_config.json` i ngā putanga tawhito | `%APPDATA%\devin\mcp_config.json`, rānei `%USERPROFILE%\.codeium\windsurf\mcp_config.json` |
| Gemini CLI | `~/.gemini/settings.json` | `%USERPROFILE%\.gemini\settings.json` |
| Zed | `~/.config/zed/settings.json` | `%APPDATA%\Zed\settings.json` |
| LM Studio | `~/.lmstudio/mcp.json` | `%USERPROFILE%\.lmstudio\mcp.json` |
| Cline | `~/.cline/data/settings/cline_mcp_settings.json` | `%USERPROFILE%\.cline\data\settings\cline_mcp_settings.json` |

Ka whakaritea a VS Code ina kei `~/.copilot`, ina kei te kōpaki tautuhinga a VS Code rānei.

E rua ngā taupānga e hiahia ana i tētahi mahi anō:

- **Windsurf:** ina whakatuwhera anō, pāwhiria te whakahou i Cascade.
- **Cline i roto i te tāpiri VS Code tawhito:** tāpirihia a Fontes ā-ringa (tirohia [Cline](#ētahi-atu-taupānga)).

### Te hipanga kī

Ina oti te whakauru, ka tono te kaiwhakauru kia tāpirihia ngā kī utu kore: France (PISTE), api.data.gov me CourtListener.
Hei tāpiri, hei whakarerekē rānei ā muri ake:

- **Mac:** whakatuwhera anō **Fontes Installer**, kōwhiria **Add or change keys**.
- **Windows:** whakatuwhera te Start menu, katahi **Fontes** → **Add or change keys**.

Ka huna te tuhi. Ka hoki ngā kī ki ia taupānga kua whai i a Fontes. Whakatuwhera anō ngā taupānga i muri mai.
Ko ngā wāhi hei tiki ngā kī me ā rātou mahi: [KEYS.md](KEYS.md).

### Ngā kape tiaki, ngā whakahaerenga anō me te tango

Ka whakarerekē anake te kaiwhakauru i te urunga `fontes`. Ka mau ngā tautuhinga me ngā kōrero katoa atu. I mua i tana
whakarerekē i tētahi kōnae, ka tiakina he kape ki te taha, ka tapaina `<file>.fontes-backup-<date>`. Ko ngā kape
i hangaia i muri i tō tāpiritanga kī kei roto aua kī: muku ngā mea kāore e hiahiatia ana e koe. Ka whakauru anō hoki
i te uv. He haumaru te whakahaere anō: ka whakatika anake i te whakarite, ā, kāore he mea atu e whakarerekēa.

Hei tango i a Fontes, whakatuwhera **Fontes Installer** ka kōwhiri **Remove** (Mac), rānei whakakorea **Fontes** i
Settings → Apps (Windows). Ka tango ia i te urunga `fontes` mai i ia taupānga, me ngā kī. Ka noho ō tautuhinga
anō, me ngā kape tiaki.

## Ngā whakahou

- **Kaiwhakauru me te kōnae `.mcpb`:** kāore koe e hiahia ki te mahi tētahi mea. Kotahi i ia rā, ina
  tīmata te taupānga, ka tirotiro a Fontes mō tētahi putanga hou ki muri, ā, ka whakarite ia i a ia; ā, i te
  wā e tīmata anō ai te taupānga, ka whakamahi ia i taua putanga. Mēnā kāore e taea te tiki, kāore rānei e mahi
  te putanga hou, ka pupuri tonu a Fontes i te putanga i mahi.
- **`uvx`:** ka kī a Fontes ina wātea tētahi putanga hou, i te puta o tana rārangi mafai. Hei whakamahi i te putanga
  hou rawa i ia wā, whakamahia `fontes-mcp@latest` hei utu mō `fontes-mcp`.

Kāore he mōhiotanga mōu, mō ō rapu rānei, e tukuna ana mō tēnei.

## Tūmataiti

Kāore a Fontes e tuku kōrero mō koe, mō ō rapu mā te taunoa. Ko ngā tatau whakamahinga he mea whiriwhiri, ā, ka tukuna
he pūrongo hapa ina whakaū koe i a ia. Ngā taipitopito: [PRIVACY.md](PRIVACY.md).

## Te tango

Tangohia te urunga `fontes` i ngā tautuhinga MCP o tō taupānga (i Claude Code:
`claude mcp remove fontes`), katahi katia ka whakatuwhera anō i te taupānga.

## He mea hira

Ka pānui a Fontes i ngā puna tūmatanui, te nuinga he pae ipurangi a te kōti me te kāwanatanga. Ka tohu ia i ngā puna
kāore i te whaimana i ōna whakautu. Whakatuwhera tonu te hononga o te puna i mua i tō whakawhirinaki ki tētahi whakataunga
me tētahi tikanga.

Ki te hē tētahi mea, īmera mai i tāu i mahi ai me te hapa i kite ai koe ki fontesmcp@proton.me.

## I mua i tō whakawhirinaki

- He kaupapa rangahau a Fontes, ehara i te tohutohu ture. Ko te whakamahi i a ia kāore e hanga i tētahi tangata hei rōia mōu.
- Ka tukuna ia "e pēnei tonu ana", kāore he whakaū o te momo aha, ā, kāore ōna kaituhi e herea mō te whakamahinga,
  i te whānui e whakaaetia ana e te ture. Ko ngā tikanga katoa kei ngā wāhanga 7 me 8 o te [LICENSE](../../../LICENSE) (Apache 2.0).
