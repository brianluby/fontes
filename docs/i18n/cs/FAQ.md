> Toto je strojově asistovaný překlad. Závazná je anglická verze.

# Fontes: otázky a odpovědi

## Co je Fontes?

Bezplatný server MCP s otevřeným zdrojovým kódem (Apache 2.0). Umožňuje každé aplikaci, která
používá Model Context Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI a další), živě
vyhledávat soudní rozhodnutí a právní předpisy na webech soudů a státních orgánů ve 130
jurisdikcích a u mezinárodních soudů, a navíc v 86 dalších zemích prostřednictvím záznamu Lexifina
(viz níže). Každý výsledek uvádí svůj zdroj a odkazuje na originál.

## Jsou texty oficiální?

Většinou ano, ale ne vždy.

- Většinu zdrojů provozuje soud, ministerstvo nebo úřední věstník.
- Některá úplná znění zveřejňuje stát, ale jsou výslovně neoficiální: autentický je pouze
  úřední věstník.
- Několik zdrojů vůbec nejsou weby státních orgánů (například LexiVox, LawPhil, Maqam,
  Wikisource).

Fontes ke každé odpovědi, která pochází z jednoho z těchto zdrojů, přidá upozornění
„Unofficial source“. Než cokoli citujete, ověřte si oficiální publikaci. Tabulka pokrytí v
[README](README.md#pokrytí) a `list_jurisdictions` uvádějí zdroj pro každou jurisdikci.

## Které jurisdikce pokrývá a jak dobře?

130 adaptérů: 113 členských států OSN, Hongkong, Kosovo, Palestina, Tchaj-wan, soudy DIFC, soudy států USA a 11
mezinárodních soudů a orgánů (například Evropský soud pro lidská práva, EU, Mezinárodní soudní
dvůr a WTO).

Pokrytí se velmi liší. Podle přísného pravidla (precedenty nejvyššího obecného soudu nebo
ústava a základní zákony, dostupné v úplnosti) se 72 ze 130 počítá jako pokryté.
[COVERAGE.md](COVERAGE.md) pro každou jurisdikci uvádí, co Fontes zpřístupní, co ne a proč.

## Potřebuji klíč API?

U téměř každé jurisdikce ne. Některé zdroje vyžadují bezplatný klíč: viz [KEYS.md](KEYS.md).

- **Francie:** ano. Francie je vypnutá, dokud nenastavíte `WLM_FR_PISTE_CLIENT_ID` a
  `WLM_FR_PISTE_CLIENT_SECRET`. Získáte je z bezplatného účtu PISTE (piste.gouv.fr) s
  aplikací přihlášenou k odběru Judilibre a Légifrance.
- **Spojené státy:** volitelné. Vyhledávání judikatury funguje bez klíče, ale sdílený demo klíč
  povoluje jen přibližně 10 hledání denně na IP adresu. Bezplatný klíč api.data.gov v
  `WLM_US_GOVINFO_KEY` tento limit zvýší.
- **Soudy států USA:** částečně. Rozhodnutí nejvyšších a odvolacích soudů států (`us-states`) přicházejí z CourtListeneru, jakmile nastavíte `WLM_US_COURTLISTENER_KEY` na svůj vlastní bezplatný API token. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, District of Columbia, Colorado, Connecticut, Ohio, Wyoming a Delaware se čtou přímo z webů soudů a starší rozhodnutí pocházejí ze záznamu Lexifina, bez klíče. CourtListener provozuje nezisková organizace Free Law Project; není to oficiální zdroj a každá odpověď to uvádí.
- **Nový Zéland:** volitelné. Bez klíče novozélandská legislativa dál odpovídá ze záznamu Lexifina, jako dosud. S `WLM_NZ_LEGISLATION_KEY` (vaším vlastním bezplatným klíčem od Úřadu parlamentního právního poradce, e-mailem na contact@pco.govt.nz) čte Fontes zákony z legislation.govt.nz. Klíč je osobní a posílá se jen na tento web a jeho API.
- **Soudní rozhodnutí z Nového Zélandu:** volitelné. S `WLM_NZ_OPENLAW_KEY` (váš vlastní bezplatný klíč z https://www.openlaw.nz/api-key) může Fontes vyhledávat a číst soudní rozhodnutí z Nového Zélandu z OpenLaw NZ. Platí podmínky OpenLaw, použití je nekomerční a zdroj není oficiální. Kopie končí v lednu 2024 (odvolání ACC u okresního soudu: srpen 2019). Klíč se odesílá pouze na api.openlaw.nz.
- **Zákony New Yorku:** volitelné. New York potřebuje vlastní bezplatný klíč z webu NY Senate Open Legislation (legislation.nysenate.gov). Nastavte jej jako `WLM_US_NY_KEY` a Fontes čte zákony New Yorku z tohoto webu; bez něj dál odpovídají ze záznamu Lexifina. Klíč se posílá ve webové adrese na legislation.nysenate.gov, což je jediný zdokumentovaný způsob API, a nikam jinam. Správce Fontes přečetl stránku podmínek New Yorku dne 2026-12-02 a nenašel nic, co by toto použití omezovalo.

Nastavte je jako proměnné prostředí pro server Fontes v nastavení MCP své aplikace.
Instalátory se na ně po instalaci zeptají a jejich spouštěč **Add or change keys** je později změní.

Nezávisle na tom několik zdrojů ve svých podmínkách uvádí, že automatizovaný přístup vyžaduje
povolení vydavatele. Jsou označeny OFF a zůstávají vypnuté. Klíč na tom nic nemění; změní to
jen povolení vydavatele (pak nastavte `WLM_PERMITTED=<codes>`).

## Odkud pocházejí minulé verze a další země?

Ve 13 zemích pocházejí minulé verze od oficiálního vydavatele: Austrálie, Rakousko, Španělsko,
Japonsko, Francie, Nizozemsko, Slovensko, Brazílie, Spojené království, Nový Zéland, Kostarika,
Albánie a Trinidad a Tobago. Zadejte `date` u `get_legislation_provision`, `get_legislation_text`
nebo `get_legislation_toc`; odpověď uvádí verzi a data, kdy byla v platnosti. Nový Zéland potřebuje váš vlastní bezplatný klíč (viz KEYS.md). Albánie a Trinidad a
Tobago uchovávají snímky, takže pozdější novela může chybět. Jinde pocházejí minulé verze z
Lexifina.

Z [Lexifina](https://github.com/lexifina/global-law), který vede právo asi 200 zemí jako historii
v gitu: každá změna je commit datovaný dnem, kdy nabyla účinnosti. Fontes ho čte přes bezplatný
hostovaný server Lexifina. Dva nástroje ho používají: `get_law_on_date` (ustanovení v podobě
platné k datu, i v minulosti, se zákonem, který ho naposledy změnil) a `get_law_history` (každý
zákon, který ustanovení změnil, nebo změnu slovo po slovu mezi dvěma daty). Fontes takto čte také
86 dalších zemí a území, jen pro právní předpisy (například Ghana, Keňa, Srí Lanka,
Kazachstán, Rusko, Jižní Korea, Belgie, Litva, Ukrajina, Malajsie, Thajsko a Saúdská Arábie).
Jsou odděleny od 130 jurisdikcí s živým oficiálním pokrytím a pokrytí každé země se velmi liší
(vnitrostátní záznam Keni obsahuje 9 zákonů). Indické zákony pocházejí také ze záznamu Lexifina,
protože podmínky India Code zakazují automatizovaný přístup; její rozsudky Nejvyššího soudu jsou
živé.

Lexifina není oficiálním vydavatelem a její záznam není živý. Každá odpověď uvádí Lexifina jako zdroj, odkazuje na
stránku oficiálního vydavatele a říká, jak daleko záznam sahá.

Lexifina zastává názor, že úřední právní texty nejsou chráněny autorským právem, a proto v některých zemích kopíruje weby, jejichž podmínky Fontes nedovolují používat. Fontes u všeho, co sám stahuje, respektuje písemné podmínky každého zdroje a limity četnosti požadavků; u toho, co přichází přes Lexifina, platí její vlastní právní posouzení, zaznamenané pro každou zemi v jejích repozitářích. Několik zdrojů používání omezuje (vydavatel pro Keňu: CC BY-NC). Vaše hledaná slova, citace a data pro ně jdou na server Lexifina. Nastavením `WLM_LEXIFINA=0` to vypnete. Bezplatný server povoluje 60 volání za minutu a 10 000 za den na jednu internetovou adresu; bez klíče a účtu. Fontes není s Lexifinou spojen.

## Co opouští můj počítač?

Vaše vyhledávání jdou pouze ke zdroji, který prohledáváte (u nástrojů a zemí Lexifina je to server
Lexifina). Fontes nevede žádnou databázi a nevyžaduje účet.

Kromě zdrojů se Fontes jednou denně zeptá PyPI, zda existuje novější verze (vypnete to pomocí
`FONTES_NO_UPDATE_CHECK=1`). Počty použití jsou vypnuté, pokud je nezapnete, a hlášení chyby se
odešle teprve poté, co ho uvidíte a potvrdíte. Vaše aplikace s AI vidí váš rozhovor podle
vlastních podmínek.

Všechny podrobnosti: [PRIVACY.md](PRIVACY.md).

## Je to právní poradenství?

Ne. Fontes je nástroj pro rešerše. Vyhledává texty; neříká vám, co znamenají pro váš případ, a
jeho používáním nevzniká s nikým vztah advokáta a klienta. Aplikace s AI může text špatně
vyložit, proto si celé rozhodnutí nebo ustanovení přečtěte dříve, než se na ně spolehnete.
S žádostí o radu se obraťte na advokáta s kvalifikací v místě, kde vaše otázka vzniká.

## Kdo ho udržuje? Bude dál fungovat?

Jedna osoba: Yüce Karapazar. Za Fontes nestojí žádná společnost, neexistuje smlouva o podpoře
ani příslib úrovně služeb. Neposkytují se žádné právní služby.

Zdroje se kontrolují jednou denně a výsledky se zveřejňují na
[stránce stavu](https://ykarapazar.github.io/fontes/status/?lang=cs). Weby soudů a státních
orgánů se mění bez upozornění, takže zdroj může kdykoli přestat fungovat. Neexistuje záruka,
že jakýkoli zdroj nebo samotný Fontes bude dál fungovat. Fontes se poskytuje „tak, jak je“, bez
záruky (oddíly 7 a 8 [LICENSE](../../../LICENSE)).

## Text je chybný nebo zastaralý, nebo zdroj nefunguje. Jak to nahlásím?

- Založte issue pomocí formuláře "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Uveďte jurisdikci, na co jste se
  ptali, co jste dostali, a oficiální stránku, která ukazuje správný text.
- Nebo požádejte svou aplikaci s AI, aby „nahlásila chybu Fontes“ (nebo spusťte
  `fontes report-bug`). Hlášení uvidíte dříve, než se cokoli odešle.
- Nebo napište na fontesmcp@proton.me.

Do hlášení neuvádějte údaje o klientech ani důvěrné skutečnosti.

**Pokud provozujete některý ze zdrojů** a něco není v pořádku (vaše podmínky, váš robots.txt,
vaše limity počtu požadavků), napište na fontesmcp@proton.me. Zdroj bude opraven nebo vypnut.

## Čím se Fontes liší od hostovaných nástrojů pro právní rešerše?

- **Běží ve vašem počítači.** Neexistuje žádný server Fontes ani účet. To také znamená, že
  funguje jen v aplikacích, které dokážou spustit lokální server MCP (Claude Desktop, desktopová aplikace ChatGPT, Codex,
  Cursor, VS Code a podobné), ne v čistě webových aplikacích, které přijímají jen hostované
  konektory.
- **Nemá databázi.** Každé vyhledávání jde živě na web nebo API vydavatele, takže výsledky jsou
  tak aktuální jako zdroj a kvalita vyhledávání je kvalitou samotného zdroje. Neexistuje
  sémantické vyhledávání v kurátorovaném indexu.
- **Nestanoví limit použití.** Fontes nemá měsíční limit volání. Své požadavky na každý web
  rozkládá v čase a některé zdroje omezují, jak rychle nebo jak často se na ně lze dotazovat.
- **Má otevřený zdrojový kód.** Můžete si přečíst každý adaptér a přesně vidět, odkud každý text
  pochází.
- **Nestojí za ním žádný dodavatel.** Žádná smlouva, podpora ani příslib dostupnosti (viz „Kdo
  ho udržuje?“).

## S jakými aplikacemi a systémy funguje?

S každou aplikací MCP, která dokáže spustit lokální (stdio) server, například Claude Desktop,
Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio a
Cline. Fontes běží na macOS, Windows a Linuxu, všude, kde běží uv (Python 3.13+). Na Macu nebo na PC s Windows
najednou nastaví Claude Desktop, Codex (a desktopová aplikace ChatGPT), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed,
LM Studio a Cline instalátor na jedno kliknutí. Postup pro každou aplikaci:
[INSTALL.md](INSTALL.md).

## Mohu přispět kódem?

V tuto chvíli ne. Hlášení problémů, hlášení zdrojů a žádosti o jurisdikce jsou vítány. Viz
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
