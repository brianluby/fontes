> Detta är en maskinstödd översättning. Den engelska versionen gäller.

# Integritetsmeddelande för Fontes

Fontes körs på din dator. Dina sökningar och de dokument du öppnar stannar
mellan din dator, de källor du söker i (officiella, plus CourtListener och Lexifina där du använder dem, se nedan) och den AI-app du använder (enligt den
appens egna villkor). Fontes självt skickar **ingenting som standard** till Fontes
utvecklare.

## Vad som kan lämna din dator, och när

**1. Uppdateringskontroll (på som standard).** En gång om dagen frågar Fontes PyPI, det offentliga
paketregistret för Python, vilken version som är den senaste. Förfrågan innehåller ingenting om dig eller ditt arbete;
PyPI ser din IP-adress, som vid all nedladdning. För att stänga av den, ange `FONTES_NO_UPDATE_CHECK=1`
(meddelandet i appen) och `FONTES_NO_AUTO_UPDATE=1` (installationsprogrammets automatiska uppdateringar).

**2. Användningssiffror (avstängda om du inte slår på dem).** Om du väljer att delta (opt-in) skickar Fontes en gång om dagen:

- Fontes-versionen och din operativsystemfamilj (macOS, Windows, Linux);
- per dag, hur många gånger varje verktyg användes för varje jurisdiktionskod, till exempel
  ”2026-11-10, nl, search_caselaw, 12”.

Det är hela meddelandet. Det innehåller aldrig dina sökningar, dokument- eller mål-id:n, dokumenttext,
ditt namn, ett konto eller något id för dig eller din dator. Siffrorna väntar på din dator
(i Fontes cachemapp, `stats.json`) tills de skickas; om sändningen misslyckas väntar de till
nästa dag.

- **Delta (opt-in)**: svara ”j” när installationsprogrammet frågar, eller ange `FONTES_STATS=1` för Fontes-servern.
- **Avstå (opt-out)**: kör installationsprogrammet igen och tryck Enter vid den frågan, eller ta bort
  `FONTES_STATS`. Om du raderar `stats.json` förkastas allt som ännu inte har skickats.

**3. Felrapporter (endast när du skickar en).** När du begär en (`fontes report-bug`, eller ber
din AI-app rapportera ett fel i Fontes) visar Fontes dig först hela rapporten och skickar den endast om
du bekräftar. Den innehåller Fontes-versionen, din operativsystemfamilj, jurisdiktionskoden, verktygsnamnet och
felmeddelandet från det senaste misslyckade verktygsanropet (med dina sökord och id:n bortklippta), och
en anteckning om du skriver en. Skriv inte klientuppgifter i anteckningen. För att stödja detta sparar Fontes
det senaste felet på din dator (`last-error.json` i dess cachemapp, ersätts varje gång);
det skickas aldrig på egen hand.

**4. Lexifina (på som standard).** `get_law_on_date`, `get_law_history`, de 86 länderna och Indiens lagar läses via Lexifinas lagregister, så de går till Lexifina lika väl som, eller i stället för, den officiella webbplatsen. Dina sökord, citat och datum går till Lexifinas kostnadsfria server, `global-law.lexifina.com`, som drivs av Lexifina, inte av Fontes utvecklare. Lexifina dokumenterar att dess server loggar vilket verktyg som anropades och hur lång tid det tog, aldrig vad som efterfrågades; Fontes kan inte kontrollera det, och Lexifinas egna villkor gäller. Lexifina ser din IP-adress, som all webbserver gör. För att stänga av Lexifina helt, ange `WLM_LEXIFINA=0`; de två verktygen och länderna slutar då fungera och inget skickas dit.

**5. Nyckeln för Nya Zeeland (endast om du anger en).** `WLM_NZ_LEGISLATION_KEY` skickas bara till `api.legislation.govt.nz` och `www.legislation.govt.nz`, i en begäran som header och aldrig i en webbadress. Fontes följer inte en omdirigering med nyckeln, och dess egna felmeddelanden upprepar den inte.

**6. Nyckeln för OpenLaw (endast om du anger en).** `WLM_NZ_OPENLAW_KEY` är din egen kostnadsfria nyckel från https://www.openlaw.nz/api-key. Den skickas bara till `api.openlaw.nz`, aldrig till någon annan värd. Dina sökningar och citeringar av domstolsavgöranden från Nya Zeeland går också dit. OpenLaw NZ drivs av en välgörenhetsorganisation, inte av Fontes utvecklare, och dess villkor gäller.

**7. New York-nyckeln (bara om du anger en).** `WLM_US_NY_KEY` är din egen gratis nyckel från webbplatsen NY Senate Open Legislation. Den skickas bara till `legislation.nysenate.gov`. Den färdas i webbadressen (URL:ens query), eftersom det är API:ts enda dokumenterade metod. Fontes följer inte en omdirigering med den, och dess egna felmeddelanden upprepar den inte. Fontes underhållare läste New Yorks villkorssida den 2026-12-02 och hittade inget som begränsar denna användning.

## Vart det går och hur länge det sparas

Användningssiffror och felrapporter går till en liten server som drivs av Fontes utvecklare
(`relay.kinetra.fit`). Den lagrar inga IP-adresser: de används endast i minnet, kortvarigt, för att
stoppa överbelastning, och webbservern för ingen åtkomstlogg för den. Siffrorna läggs ihop till dagliga
summor; enskilda inskick sparas inte. Summorna sparas i upp till 2 år, felrapporter i upp till
1 år, och raderas sedan. Ingenting säljs eller delas.

Om servern inte kan nås skickas ingenting: siffrorna stannar på din dator och felrapporter
hänvisar dig i stället till ärendehanteringen (issue tracker).

## Vem som är ansvarig, och på vilken grund

Personuppgiftsansvarig för användningssiffror och felrapporter är Yüce Karapazar, utvecklaren av
Fontes. Kontakt: fontesmcp@proton.me.

Den rättsliga grunden är ditt samtycke (artikel 6.1 a i UK GDPR och EU:s dataskyddsförordning, GDPR). Användningssiffror
skickas endast om du väljer att delta (opt-in), och en felrapport endast efter att du har bekräftat den. Du kan när som helst återkalla
ditt samtycke genom att avstå enligt beskrivningen ovan; detta påverkar inte det som skickats
tidigare.

## Kontakt

Frågor eller begäranden: mejla fontesmcp@proton.me, eller öppna ett ärende (issue) på
<https://github.com/ykarapazar/fontes/issues>.
