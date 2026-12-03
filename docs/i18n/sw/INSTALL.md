> Hii ni tafsiri iliyosaidiwa na mashine. Toleo la Kiingereza ndilo lenye mamlaka.

# Kusakinisha Fontes

Fontes inaruhusu programu yako ya AI kutafuta maamuzi ya mahakama na sheria moja kwa moja kwenye tovuti za mahakama na serikali katika mamlaka 130. Kila matokeo yanaunganisha kwenye chanzo asili. Ni seva ya kawaida ya MCP, kwa hiyo inafanya kazi katika programu yoyote inayoweza kuendesha seva ya MCP ya ndani: Claude Desktop, ChatGPT (programu ya eneo-kazi), Codex, Claude Code, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio, Cline na nyingine.

Chagua programu yako, fuata hatua zake, kisha [thibitisha kwamba inafanya kazi](#kuthibitisha-kwamba-inafanya-kazi).

## Claude Desktop

1. Pakua faili la `.mcpb` la Fontes kutoka [toleo la hivi karibuni](https://github.com/ykarapazar/fontes/releases/latest).
2. Bonyeza mara mbili. Claude Desktop itaifungua.
3. Bonyeza **Install**.

## Codex

Kwenye terminal:

```bash
codex mcp add fontes -- uvx fontes-mcp
```

Codex CLI, kiendelezi cha Codex IDE na programu ya eneo-kazi ya ChatGPT zinashiriki mpangilio huu (`~/.codex/config.toml`). Katika programu ya ChatGPT, Fontes kisha inaonekana chini ya **Settings**, **Plugins**, **MCPs**.
Unahitaji [uv](#unahitaji-uv).

## Claude Code

Kwenye terminal:

```bash
claude mcp add fontes -- uvx fontes-mcp
```

Unahitaji [uv](#unahitaji-uv).

## Programu nyingine

Kila moja ya hizi inahitaji [uv](#unahitaji-uv). Ongeza ingizo, hifadhi, kisha funga programu na uifungue tena.

**Cursor:** katika `~/.cursor/mcp.json` (miradi yote) au `.cursor/mcp.json` (mradi mmoja):

```json
{
  "mcpServers": {
    "fontes": { "type": "stdio", "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

**VS Code (GitHub Copilot):** endesha **MCP: Add Server** kutoka Command Palette, chagua **Command (stdio)**, weka `uvx fontes-mcp` kisha utaje seva `fontes`. Au ongeza hiki kwenye `~/.copilot/mcp-config.json`:

```json
{
  "mcpServers": {
    "fontes": { "type": "stdio", "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

Mipangilio ya zamani ya VS Code hutumia `.vscode/mcp.json`, ambapo ufunguo wa ngazi ya juu ni `servers` badala ya `mcpServers`.

**Gemini CLI:** kwenye terminal, `gemini mcp add -s user fontes uvx fontes-mcp`. Au ongeza hiki kwenye `~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "fontes": { "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

**Zed:** fungua faili lako la mipangilio (**zed: open settings file**) kisha ongeza:

```json
{
  "context_servers": {
    "fontes": { "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

**LM Studio:** kwenye upau wa kulia, fungua kichupo cha **Program**, bonyeza **Install → Edit mcp.json**, kisha ongeza:

```json
{
  "mcpServers": {
    "fontes": { "command": "uvx", "args": ["fontes-mcp"] }
  }
}
```

**Cline:** bonyeza ikoni ya **MCP Servers** (katika matoleo mapya: **Customize**, kisha kichupo cha **MCP**), fungua kichupo cha **Configure**, bonyeza **Configure MCP Servers** (mapya: **Edit Configuration**), kisha ongeza ingizo lile lile la `mcpServers` kama kwa LM Studio.

**Claude Desktop, kwa mkono** (badala ya faili la `.mcpb`): ongeza ingizo lile lile la `mcpServers` kwenye `claude_desktop_config.json` (macOS: `~/Library/Application Support/Claude/`, Windows: `%APPDATA%\Claude\`).

**Programu nyingine yoyote ya MCP** (Windsurf na nyingine): nyaraka zake zinaeleza mahali inapohifadhi seva zake za MCP. Nyingi zinakubali ingizo lile lile: amri `uvx`, hoja `fontes-mcp`.

Ikiwa programu haiwezi kupata `uvx`, tumia njia kamili yake (kwenye macOS na Linux, `which uvx` inaonyesha njia hiyo).

## Unahitaji uv

Codex, Claude Code na programu nyingine huanzisha Fontes kwa `uvx`, ambayo huja na **uv**, zana ndogo isiyolipishwa kutoka Astral. Ili kuisakinisha, angalia [mwongozo wa Astral](https://docs.astral.sh/uv/getting-started/installation/), au endesha:

- macOS au Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

## Funguo

Baadhi ya vyanzo vinahitaji ufunguo wa bure: angalia [KEYS.md](KEYS.md).

## Kuthibitisha kwamba inafanya kazi

Katika mazungumzo mapya, uliza: *"Ni mamlaka zipi Fontes inaweza kutafuta?"* Programu inapaswa kujibu kwa orodha ya nchi. Ikishindwa, funga programu na uifungue tena mara moja zaidi.

## Kisakinishi cha kubofya mara moja (Mac na Windows)

Kisakinishi kinasanidi Fontes katika programu zako zote kwa wakati mmoja: Claude Desktop, Codex (na programu ya eneo-kazi ya ChatGPT), Claude Code, Cursor, VS Code (GitHub Copilot), Windsurf, Gemini CLI, Zed, LM Studio na Cline.

**Kabla ya kuanza:** funga kila moja ya programu hizi kabisa. Hili ni muhimu zaidi kwa Claude Code: wakati inaendesha, huandika upya `~/.claude.json` na inaweza kutengua mabadiliko ya kisakinishi. Ikiwa huwezi kufunga Claude Code, ongeza Fontes kwake kwa `claude mcp add` badala yake (angalia [Claude Code](#claude-code)).

**Mac**

1. Pakua kisakinishi cha Mac (`Fontes-Installer-…-mac.zip`) kutoka [toleo la hivi karibuni](https://github.com/ykarapazar/fontes/releases/latest) kisha ubonyeze mara mbili ili kufungua zip.
2. Bonyeza mara mbili **Fontes Installer**. Ikiwa Mac yako inauliza kama ufungue programu iliyopakuliwa kutoka intaneti, bonyeza **Open**.
3. Chagua **Install** kisha bonyeza **OK**. Kusanidi kunachukua takriban dakika moja.
4. Ujumbe unaorodhesha programu ambazo zimesanidiwa. Bonyeza **Done**, kisha fungua programu hizo tena. Ili kwanza kuongeza funguo za bure za hiari, bonyeza **Add keys** badala yake; angalia [Hatua ya funguo](#hatua-ya-funguo).

**Windows**

Windows inaonyesha onyo kwa kisakinishi hiki, kwa sababu bado hakijasainiwa kwa msimbo. Unapobonyeza mara mbili, Windows inasema "Windows protected your PC": bonyeza **More info**, kisha **Run anyway**. Ikiwa unatumia Claude Desktop pekee, [faili la `.mcpb`](#claude-desktop) linaepuka skrini hii.

1. Pakua kisakinishi cha Windows (`Fontes-Setup-….exe`) kutoka [toleo la hivi karibuni](https://github.com/ykarapazar/fontes/releases/latest) kisha ubonyeze mara mbili.
2. Bonyeza **Install**. Dirisha litafunguka na kusanidi Fontes.
3. Ukiulizwa kama utume idadi isiyojulikana ya matumizi, bonyeza Enter kwa hapana.
4. Kinauliza kama ungependa kuongeza funguo sasa. Bonyeza Enter kuruka; angalia [Hatua ya funguo](#hatua-ya-funguo).
5. Likisema **Done**, fungua programu zako za AI tena. Ikiwa moja ilikuwa bado inaendeshwa, ifunge kabisa (pia kutoka kwenye tray ya mfumo, karibu na saa) kisha uifungue tena.

Mwishoni, kisakinishi kinaorodhesha programu ambazo kimezisanidi.

### Programu zipi inasanidi

Kinasanidi programu tu ikiwa folda ya mipangilio ya programu hiyo tayari ipo kwenye kompyuta yako. Claude Code inasanidiwa tu ikiwa `~/.claude.json` ipo. Claude Desktop daima inasanidiwa. Kila programu inapata ingizo moja, `fontes`, katika faili hii:

| Programu | Faili (Mac na Linux) | Faili (Windows) |
|---|---|---|
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` (Linux: `~/.config/Claude/`) | `%APPDATA%\Claude\claude_desktop_config.json`, na nakala ya toleo la Microsoft Store |
| Codex | `~/.codex/config.toml` | `%USERPROFILE%\.codex\config.toml` |
| Claude Code | `~/.claude.json` | `%USERPROFILE%\.claude.json` |
| Cursor | `~/.cursor/mcp.json` | `%USERPROFILE%\.cursor\mcp.json` |
| VS Code (Copilot) | `~/.copilot/mcp-config.json` | `%USERPROFILE%\.copilot\mcp-config.json` |
| Windsurf | `~/.config/devin/mcp_config.json`, au `~/.codeium/windsurf/mcp_config.json` kwenye matoleo ya zamani | `%APPDATA%\devin\mcp_config.json`, au `%USERPROFILE%\.codeium\windsurf\mcp_config.json` |
| Gemini CLI | `~/.gemini/settings.json` | `%USERPROFILE%\.gemini\settings.json` |
| Zed | `~/.config/zed/settings.json` | `%APPDATA%\Zed\settings.json` |
| LM Studio | `~/.lmstudio/mcp.json` | `%USERPROFILE%\.lmstudio\mcp.json` |
| Cline | `~/.cline/data/settings/cline_mcp_settings.json` | `%USERPROFILE%\.cline\data\settings\cline_mcp_settings.json` |

VS Code inasanidiwa ikiwa `~/.copilot` au folda ya mipangilio ya VS Code yenyewe ipo.

Programu mbili zinahitaji hatua moja zaidi:

- **Windsurf:** baada ya kuifungua tena, bonyeza refresh katika Cascade.
- **Cline ndani ya kiendelezi cha zamani cha VS Code:** ongeza Fontes kwa mkono (angalia [Cline](#programu-nyingine)).

### Hatua ya funguo

Mara tu baada ya kusakinisha, kisakinishi kinatoa kuongeza funguo za bure: Ufaransa (PISTE), api.data.gov na CourtListener. Ili kuongeza au kubadilisha baadaye:

- **Mac:** fungua **Fontes Installer** tena kisha uchague **Add or change keys**.
- **Windows:** fungua menyu ya Start, kisha **Fontes** → **Add or change keys**.

Uandishi umefichwa. Funguo zinaingia katika kila programu ambayo tayari ina Fontes. Funga na ufungue programu tena baadaye. Mahali pa kupata funguo na kile zinachofungua: [KEYS.md](KEYS.md).

### Nakala rudufu, kuendesha tena na kuondoa

Kisakinishi kinabadilisha ingizo la `fontes` tu. Mipangilio na maoni mengine yote yanabaki kama yalivyokuwa. Kabla ya kubadilisha faili, kinahifadhi nakala karibu nalo, iliyoitwa `<file>.fontes-backup-<date>`. Nakala zilizotengenezwa baada ya kuongeza funguo zina funguo hizo: futa zile usizohitaji tena. Pia kinasakinisha uv. Kuendesha tena ni salama: kinarekebisha usanidi na hakibadilishi kingine chochote.

Ili kuondoa Fontes, fungua **Fontes Installer** kisha uchague **Remove** (Mac), au uondoe **Fontes** katika Settings → Apps (Windows). Inaondoa ingizo la `fontes` kutoka kila programu, pamoja na funguo. Mipangilio yako mingine na nakala rudufu zinabaki.

## Masasisho

- **Kisakinishi na faili la `.mcpb`:** huhitaji kufanya lolote. Mara moja kwa siku, programu inapoanza, Fontes hukagua toleo jipya chinichini na kulitayarisha; mara inayofuata programu inapoanza, inalitumia. Ikiwa sasisho haliwezi kupakuliwa au halifanyi kazi, Fontes inaendelea kutumia toleo lililofanya kazi.
- **`uvx`:** Fontes inakuambia wakati toleo jipya linapatikana, juu ya orodha yake ya mamlaka. Ili kila mara uendeshe toleo jipya zaidi, tumia `fontes-mcp@latest` badala ya `fontes-mcp`.

Hakuna taarifa kukuhusu au kuhusu utafutaji wako inayotumwa popote kwa ajili ya hili.

## Faragha

Fontes haituma chochote kukuhusu au kuhusu utafutaji wako kwa chaguo-msingi. Idadi ya matumizi ni ya hiari, na ripoti ya hitilafu inatumwa tu baada ya wewe kuiona na kuithibitisha. Maelezo: [PRIVACY.md](PRIVACY.md).

## Kuiondoa

Ondoa ingizo la `fontes` kutoka mipangilio ya MCP ya programu yako (katika Claude Code: `claude mcp remove fontes`), kisha funga programu na uifungue tena.

## Mambo ya kujua

Fontes inasoma vyanzo vya umma, hasa tovuti za mahakama na serikali. Inaweka alama kwenye vile visivyo rasmi katika majibu yake. Fungua daima kiungo cha chanzo kabla ya kutegemea uamuzi au kifungu.

Ikiwa kuna tatizo, tuma barua pepe ukieleza ulichofanya na hitilafu uliyoona kwa fontesmcp@proton.me.

## Kabla ya kuitegemea

- Fontes ni zana ya utafiti, si ushauri wa kisheria. Kutumia Fontes hakumfanyi mtu kuwa wakili wako.
- Inatolewa "kama ilivyo", bila dhamana, na waandishi wake hawawajibiki kwa jinsi inavyotumika, kwa kadiri sheria inavyoruhusu. Masharti kamili yako katika [leseni](../../../LICENSE) (Apache 2.0).
