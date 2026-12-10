> Detta är en maskinstödd översättning. Den engelska versionen gäller.

# Fontes: frågor och svar

## Vad är Fontes?

En kostnadsfri MCP-server med öppen källkod (Apache 2.0). Den låter alla appar som talar Model Context
Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI med flera) söka i domstolsavgöranden och
lagstiftning direkt på domstolars och myndigheters webbplatser i 130 jurisdiktioner och internationella domstolar, plus 86 fler länder genom Lexifinas register (se nedan). Varje resultat anger sin källa och länkar till originalet.

## Är texterna officiella?

För det mesta, men inte alltid.

- De flesta källor drivs av en domstol, ett ministerium eller en officiell kungörelsetidning.
- Vissa konsoliderade texter publiceras av en myndighet men är uttryckligen inofficiella: endast
  den officiella kungörelsetidningen är autentisk.
- Några få källor är inte myndigheters webbplatser alls (till exempel LexiVox, LawPhil, Maqam,
  Wikisource).

Fontes lägger till ett meddelande om ”inofficiell källa” i varje svar som kommer från en av dessa. Innan
du citerar något, kontrollera den officiella publiceringen. Täckningstabellen i
[README](README.md#täckning) och `list_jurisdictions` anger källan för varje jurisdiktion.

## Vilka jurisdiktioner täcker det, och hur väl?

130 adaptrar: 113 FN-medlemsstater, Hongkong, Kosovo, Palestina, Taiwan, DIFC Courts, de amerikanska delstatsdomstolarna och 11 internationella domstolar och organ (som Europeiska domstolen för de mänskliga rättigheterna, EU,
ICJ och WTO).

Täckningen skiljer sig mycket. Enligt en strikt regel (den högsta allmänna domstolens prejudikat, eller
grundlagen och de primära lagarna, nådda fullständigt) räknas 72 av de 130 som täckta.
[COVERAGE.md](../../COVERAGE.md) anger för varje jurisdiktion vad Fontes når, vad det inte når
och varför.

## Behöver jag en API-nyckel?

För nästan alla jurisdiktioner, nej. Vissa källor kräver en kostnadsfri nyckel: se [KEYS.md](KEYS.md).

- **Frankrike:** ja. Frankrike är avstängt tills du anger `WLM_FR_PISTE_CLIENT_ID` och
  `WLM_FR_PISTE_CLIENT_SECRET`. Dessa får du från ett kostnadsfritt PISTE-konto (piste.gouv.fr) med en
  app som abonnerar på Judilibre och Légifrance.
- **USA:** valfritt. Sökning i rättspraxis fungerar utan nyckel, men den delade demonyckeln
  tillåter bara omkring 10 sökningar om dagen per IP-adress. En kostnadsfri api.data.gov-nyckel i
  `WLM_US_GOVINFO_KEY` höjer gränsen.
- **USA:s delstatsdomstolar:** delvis. Yttranden från delstaternas högsta och appellationsdomstolar (`us-states`) hämtas från CourtListener när du anger din egen kostnadsfria API-token i `WLM_US_COURTLISTENER_KEY`. Domstolarna i Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, District of Columbia, Colorado, Connecticut, Ohio, Wyoming och Delaware läses direkt från domstolarnas webbplatser, och äldre avgöranden kommer från Lexifinas register, utan nyckel. CourtListener drivs av den ideella organisationen Free Law Project; det är ingen officiell källa, och varje svar anger detta.
- **Nya Zeeland:** valfritt. Utan nyckel svarar Nya Zeelands lagstiftning fortfarande från Lexifinas lagregister, som förut. Med `WLM_NZ_LEGISLATION_KEY` (din egen kostnadsfria nyckel från Parliamentary Counsel Office, via e-post till contact@pco.govt.nz) läser Fontes den från legislation.govt.nz. Nyckeln är personlig och skickas bara till den webbplatsen och dess API.
- **Nya Zeeland, domstolsavgöranden:** valfritt. Med `WLM_NZ_OPENLAW_KEY` (din egen kostnadsfria nyckel från https://www.openlaw.nz/api-key) kan Fontes söka efter och läsa domstolsavgöranden från Nya Zeeland från OpenLaw NZ. OpenLaws villkor gäller, användningen är icke-kommersiell och källan är inte officiell. Kopian slutar i januari 2024 (ACC-överklaganden i District Court: augusti 2019). Nyckeln skickas bara till api.openlaw.nz.
- **New York-lagstiftning:** valfritt. New York behöver en egen gratis nyckel från webbplatsen NY Senate Open Legislation (legislation.nysenate.gov). Ange den som `WLM_US_NY_KEY` så läser Fontes New York-lagar från den webbplatsen; utan den svarar de fortfarande från Lexifinas register. Nyckeln skickas i webbadressen till legislation.nysenate.gov, API:ts enda dokumenterade metod, och ingen annanstans. Fontes underhållare läste New Yorks villkorssida den 2026-12-02 och hittade inget som begränsar denna användning.

Ange dessa som miljövariabler för Fontes-servern i appens MCP-inställningar. Installationsprogrammen
frågar efter dem efter installationen, och deras startfil **Add or change keys** ändrar dem
senare.

Därutöver anger några få källor i sina villkor att automatiserad åtkomst kräver utgivarens
tillstånd. De är markerade OFF och förblir avstängda. En nyckel ändrar inte det; endast
utgivarens tillstånd gör det (ange då `WLM_PERMITTED=<codes>`).

## Var kommer de äldre versionerna och de extra länderna ifrån?

I 13 länder kommer äldre versioner från den officiella utgivaren: Australien, Österrike, Spanien, Japan, Frankrike, Nederländerna, Slovakien, Brasilien, Storbritannien, Nya Zeeland, Costa Rica, Albanien samt Trinidad och Tobago. Ange `date` till `get_legislation_provision`, `get_legislation_text` eller `get_legislation_toc`; svaret anger versionen och de datum då den gällde. Nya Zeeland kräver din egen kostnadsfria nyckel (se KEYS.md). Albanien och Trinidad och Tobago behåller ögonblicksbilder, så en senare ändring kan saknas. På alla andra håll kommer äldre versioner från Lexifina.

Från [Lexifina](https://github.com/lexifina/global-law), som behåller lagen i ungefär 200 länder som git-historik: varje ändring är en commit daterad den dag den trädde i kraft. Fontes läser den via Lexifinas kostnadsfria hostade server. Två verktyg använder den: `get_law_on_date` (en bestämmelse så som den gällde på ett datum, även i det förflutna, med lagen som senast ändrade den) och `get_law_history` (varje lag som ändrade en bestämmelse, eller den ordagranna ändringen mellan två datum). Fontes läser även 86 fler länder och territorier på detta sätt, enbart för lagstiftning (till exempel Ghana, Kenya, Sri Lanka, Kazakstan, Ryssland, Sydkorea, Belgien, Litauen, Ukraina, Malaysia, Thailand och Saudiarabien). De är separata från de 130 adaptrarna med direkt officiell täckning, och täckningen per land varierar mycket (Kenyas nationella register innehåller 9 lagar). Indiens lagar kommer också från Lexifinas register, eftersom India Codes villkor förbjuder automatiserad åtkomst; dess domar från högsta domstolen hämtas direkt.

Lexifina är inte den officiella utgivaren, och dess register är inte löpande: Lexifina kontrollerar varje land mot sin officiella källa från tid till annan. Varje svar anger Lexifina som källa, länkar till den officiella utgivarens sida och anger hur långt registret når.

Lexifina anser att officiella rättstexter inte skyddas av upphovsrätt, så i vissa länder kopierar den webbplatser vars villkor hindrar Fontes från att använda dem. Fontes följer varje källas skriftliga användarvillkor och hastighetsgränser för allt det hämtar själv; det som kommer via Lexifina följer Lexifinas egen bedömning, registrerad per land i deras arkiv. Några begränsar användningen (utgivaren för Kenya: CC BY-NC). Dina sökord, citat och datum går för dessa till Lexifinas server. Sätt `WLM_LEXIFINA=0` för att stänga av det. Den kostnadsfria servern tillåter 60 anrop per minut och 10 000 per dygn och internetadress; ingen nyckel eller konto krävs. Fontes är inte kopplat till Lexifina.

Dina sökord, citat och datum går till Lexifinas server (`global-law.lexifina.com`) för dessa. Ange `WLM_LEXIFINA=0` för att stänga av det. Ingen nyckel eller konto krävs. Den kostnadsfria servern tillåter 60 anrop per minut och 10 000 per dag och internetadress. Fontes är inte anknutet till Lexifina.

## Vad lämnar min dator?

Dina sökningar går endast till den källa som genomsöks (för Lexifina-verktygen och -länderna är det Lexifinas server). Fontes för ingen databas och kräver inget
konto.

Utöver källorna frågar Fontes PyPI en gång om dagen om det finns en nyare version (stängs av
med `FONTES_NO_UPDATE_CHECK=1`). Användningssiffror är avstängda om du inte slår på dem, och en felrapport
skickas endast efter att du har sett den och bekräftat. Din AI-app ser din konversation enligt sina
egna villkor.

Alla detaljer: [PRIVACY.md](PRIVACY.md).

## Är detta juridisk rådgivning?

Nej. Fontes är ett researchverktyg. Det hittar texter; det säger inte vad de betyder för ditt
ärende, och att använda det skapar inte något klientförhållande med en advokat för någon. AI-appen kan
läsa fel i en text, så läs hela avgörandet eller hela bestämmelsen innan du förlitar dig på det. För rådgivning, fråga
en advokat som är behörig där din fråga uppstår.

## Vem underhåller det? Kommer det att fortsätta fungera?

En person: Yüce Karapazar. Det finns inget företag bakom Fontes, inget supportavtal och inget
löfte om servicenivå. Inga juridiska tjänster erbjuds.

Källorna kontrolleras en gång om dagen och resultaten publiceras på
[statussidan](https://ykarapazar.github.io/fontes/status/?lang=sv). Domstolars och myndigheters webbplatser
ändras utan förvarning, så en källa kan sluta fungera när som helst. Det finns ingen garanti för att någon källa,
eller Fontes självt, fortsätter att fungera. Fontes tillhandahålls ”i befintligt skick”, utan garanti (avsnitt 7
och 8 i [LICENSE](../../../LICENSE)).

## En text är fel eller inaktuell, eller en källa fungerar inte. Hur rapporterar jag det?

- Öppna ett ärende (issue) med formuläret ”Broken or wrong source”:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Ange vilken jurisdiktion, vad du
  frågade, vad du fick och den officiella sida som visar rätt text.
- Eller be din AI-app att ”rapportera ett fel i Fontes” (eller kör `fontes report-bug`). Du ser rapporten innan
  något skickas.
- Eller mejla fontesmcp@proton.me.

Ta inte med klientuppgifter eller konfidentiella fakta i en rapport.

**Om du driver en av källorna** och något är fel (dina villkor, din robots.txt, dina
anropsgränser), mejla fontesmcp@proton.me. Källan rättas eller stängs av.

## Hur skiljer sig Fontes från webbaserade verktyg för juridisk research?

- **Det körs på din dator.** Det finns ingen Fontes-server och inget konto. Det betyder också att det
  bara fungerar i appar som kan starta en lokal MCP-server (Claude Desktop, ChatGPT-appen för datorn, Codex, Cursor, VS Code
  och liknande), inte i rena webbappar som bara tar emot värdbaserade anslutningar (hosted connectors).
- **Det har ingen databas.** Varje sökning går direkt till utgivarens egen webbplats eller API, så
  resultaten är lika aktuella som källan, och sökkvaliteten är källans egen. Det finns ingen
  semantisk sökning i ett kurerat index.
- **Det sätter ingen användningsgräns.** Fontes har inget månatligt tak för anrop. Det glesar ut sina förfrågningar till varje
  webbplats, och vissa källor begränsar hur snabbt eller hur ofta de kan frågas.
- **Det har öppen källkod.** Du kan läsa varje adapter och se exakt varifrån varje text kommer.
- **Det finns ingen leverantör bakom det.** Inget avtal, ingen supportfunktion och inget löfte om drifttid (se ”Vem
  underhåller det?”).

## Vilka appar och system fungerar det med?

Alla MCP-appar som kan köra en lokal server (stdio), till exempel Claude Desktop, Claude Code,
Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio och Cline. Fontes
körs på macOS, Windows och Linux, överallt där uv körs (Python 3.13+). På en Mac eller Windows-dator konfigurerar ett installationsprogram med ett klick
Claude Desktop, Codex (och ChatGPT-appen för datorn), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio och
Cline på en gång. Steg för varje app: [INSTALL.md](INSTALL.md).

## Kan jag bidra med kod?

Inte för närvarande. Ärenden, rapporter om källor och önskemål om jurisdiktioner är välkomna. Se
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
