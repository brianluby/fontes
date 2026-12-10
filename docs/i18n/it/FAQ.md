> Questa è una traduzione assistita da macchina. Fa fede la versione inglese.

# Fontes: domande e risposte

## Che cos'è Fontes?

Un server MCP gratuito e open source (Apache 2.0). Consente a qualsiasi app che parli il Model
Context Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI e altre) di cercare decisioni
giudiziarie e normativa in tempo reale dai siti web giudiziari e istituzionali in 130 giurisdizioni e
corti internazionali, più altri 86 paesi tramite la raccolta di Lexifina (vedi sotto). Ogni risultato
indica la sua fonte e rimanda all'originale.

## I testi sono ufficiali?

Per lo più, ma non sempre.

- La maggior parte delle fonti è gestita da un organo giurisdizionale, un ministero o una gazzetta
  ufficiale.
- Alcuni testi consolidati sono pubblicati da un governo ma sono espressamente non ufficiali: solo la
  gazzetta ufficiale è autentica.
- Alcune fonti non sono nemmeno siti istituzionali (ad esempio LexiVox, LawPhil, Maqam, Wikisource).

Fontes aggiunge un avviso "Unofficial source" (fonte non ufficiale) a ogni risposta che proviene da
una di queste. Prima di citare qualcosa, verifichi la pubblicazione ufficiale. La tabella di
copertura nel [README](README.md#copertura) e `list_jurisdictions` indicano la fonte di ogni
giurisdizione.

## Quali giurisdizioni copre, e in che misura?

130 adattatori: 113 Stati membri dell'ONU, Hong Kong, Kosovo, Palestina, Taiwan, le DIFC Courts, i tribunali statali degli Stati Uniti e 11
corti e organismi internazionali (come la Corte europea dei diritti dell'uomo, l'UE, la CIG e l'OMC).

La copertura varia molto. Secondo un criterio rigoroso (la giurisprudenza della corte suprema della
giurisdizione ordinaria, oppure la costituzione e le leggi, coperte integralmente), 72 su 130 risultano
coperte. [COVERAGE.md](../../COVERAGE.md) indica, per ogni giurisdizione, che cosa Fontes copre, che
cosa non copre e perché.

## Mi serve una chiave API?

Per quasi tutte le giurisdizioni, no. Alcune fonti richiedono una chiave gratuita: veda
[KEYS.md](KEYS.md).

- **Francia:** sì. La Francia è disattivata finché non imposta `WLM_FR_PISTE_CLIENT_ID` e
  `WLM_FR_PISTE_CLIENT_SECRET`. Si ottengono da un account PISTE gratuito (piste.gouv.fr) con
  un'applicazione abbonata a Judilibre e Légifrance.
- **Stati Uniti:** facoltativa. La ricerca nella giurisprudenza funziona senza chiave, ma la chiave
  dimostrativa condivisa consente solo circa 10 ricerche al giorno per indirizzo IP. Una chiave
  gratuita di api.data.gov in `WLM_US_GOVINFO_KEY` aumenta questo limite.
- **Tribunali statali degli Stati Uniti:** in parte. Le sentenze delle corti supreme e d'appello statali (`us-states`) arrivano da CourtListener quando imposta `WLM_US_COURTLISTENER_KEY` con il Suo token API gratuito. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, Nuovo Messico, Rhode Island, Distretto di Columbia, Colorado, Connecticut, Ohio, Wyoming e Delaware vengono letti in tempo reale dai siti dei tribunali, e le decisioni più vecchie vengono dalla raccolta di Lexifina, senza chiave. CourtListener è gestito da Free Law Project, un'organizzazione senza scopo di lucro; non è una fonte ufficiale, e ogni risposta lo dichiara.
- **Nuova Zelanda:** facoltativa. Senza chiave, la normativa della Nuova Zelanda risponde ancora dalla raccolta di Lexifina, come prima. Con `WLM_NZ_LEGISLATION_KEY` (la Sua chiave gratuita personale del Parliamentary Counsel Office, da richiedere scrivendo a contact@pco.govt.nz), Fontes la legge da legislation.govt.nz. La chiave è personale e viene inviata solo a quel sito e alle sue API.
- **Sentenze della Nuova Zelanda:** facoltativa. Con `WLM_NZ_OPENLAW_KEY` (la vostra chiave gratuita da https://www.openlaw.nz/api-key), Fontes può cercare e leggere le sentenze della Nuova Zelanda da OpenLaw NZ. Si applicano i termini di OpenLaw, l'uso è non commerciale e la fonte non è ufficiale. La copia termina a gennaio 2024 (ricorsi ACC presso il District Court: agosto 2019). La chiave viene inviata solo a api.openlaw.nz.
- **Normativa di New York:** facoltativa. New York richiede una chiave gratuita personale dal sito NY Senate Open Legislation (legislation.nysenate.gov). La imposti come `WLM_US_NY_KEY` e Fontes legge le leggi di New York da quel sito; senza, continuano a rispondere dalla raccolta di Lexifina. La chiave viene inviata nell'indirizzo web a legislation.nysenate.gov, l'unico metodo documentato dell'API, e da nessun'altra parte. Il responsabile di Fontes ha letto la pagina dei termini di New York il 2026-12-02 e non vi ha trovato nulla che limiti questo uso.

Le imposti come variabili d'ambiente per il server Fontes nella configurazione MCP della Sua app.
I programmi di installazione Le chiedono le chiavi dopo l'installazione, e il loro
collegamento **Add or change keys** consente di modificarle in seguito.

A parte questo, alcune fonti dichiarano nelle loro condizioni che l'accesso automatizzato richiede
l'autorizzazione dell'editore. Sono indicate come OFF e restano disattivate. Una chiave non cambia
questa situazione; solo l'autorizzazione dell'editore la cambia (poi imposti
`WLM_PERMITTED=<codes>`).

## Da dove vengono le versioni passate e i paesi in più?

In 13 paesi le versioni passate provengono dall'editore ufficiale: Australia, Austria, Spagna, Giappone,
Francia, Paesi Bassi, Slovacchia, Brasile, Regno Unito, Nuova Zelanda, Costa Rica, Albania e Trinidad e
Tobago. Passi `date` a `get_legislation_provision`, `get_legislation_text` o `get_legislation_toc`; la
risposta indica la versione e le date in cui era in vigore. La Nuova Zelanda richiede una Sua chiave gratuita (veda KEYS.md). Albania e Trinidad e Tobago conservano
istantanee, quindi una modifica successiva può mancare. Ovunque altrove le versioni passate provengono da
Lexifina.

Dalla [raccolta di Lexifina](https://github.com/lexifina/global-law), che conserva la normativa di circa
200 paesi come cronologia git: ogni modifica è un commit datato al giorno in cui è entrata in vigore.
Fontes la legge tramite il server gratuito ospitato da Lexifina. Due strumenti la usano:
`get_law_on_date` (una disposizione come era in vigore a una data, anche passata, con la legge che
l'ha modificata per ultima) e `get_law_history` (ogni legge che ha modificato una disposizione, oppure
la modifica parola per parola tra due date). Fontes legge in questo modo altri 86 paesi e territori, solo
per la normativa (ad esempio Ghana, Kenya, Sri Lanka, Kazakistan, Russia, Corea del Sud, Belgio,
Lituania, Ucraina, Malaysia, Thailandia e Arabia Saudita). Sono separati dalle 130 giurisdizioni con
copertura ufficiale in tempo reale, e la copertura di ciascun paese varia molto (il registro nazionale del
Kenya contiene 9 atti). Anche gli atti dell'India provengono dalla raccolta di Lexifina, perché le
condizioni di India Code vietano l'accesso automatizzato; le sue sentenze della Corte suprema sono in tempo
reale.

Lexifina non è l'editore ufficiale, e la sua raccolta non è in tempo reale: Lexifina ricontrolla ogni paese
di tanto in tanto. Ogni risposta indica Lexifina come fonte, rimanda alla pagina
dell'editore ufficiale e dice fino a dove arriva la raccolta.

Lexifina ritiene che i testi giuridici ufficiali non siano protetti da copyright, quindi in alcuni paesi copia
siti i cui termini vietano a Fontes di usarli. Fontes rispetta i termini scritti e i limiti di richiesta di
ogni fonte per tutto ciò che recupera direttamente; ciò che passa da Lexifina segue il giudizio di Lexifina,
registrato per paese nei suoi repository. Alcuni editori limitano l'uso (quello del Kenya è CC BY-NC). Le Sue
parole di ricerca, le citazioni e le date vanno al server di Lexifina per questi strumenti e paesi. Imposti
`WLM_LEXIFINA=0` per disattivarlo. Il server gratuito consente 60 chiamate al minuto e 10.000 al giorno per
indirizzo IP; nessuna chiave né account. Fontes non è affiliato a Lexifina.

## Che cosa lascia il mio computer?

Le Sue ricerche vanno solo alla fonte in cui si cerca (per gli strumenti e i paesi di Lexifina, il server di Lexifina). Fontes non mantiene alcuna banca dati e non
richiede alcun account.

Oltre alle fonti, Fontes chiede a PyPI una volta al giorno se esiste una versione più recente (la
disattivi con `FONTES_NO_UPDATE_CHECK=1`). I conteggi di utilizzo sono disattivati a meno che Lei non
li attivi, e una segnalazione di errore viene inviata solo dopo che Lei l'ha vista e confermata. La
Sua app di IA vede la Sua conversazione secondo le proprie condizioni.

Tutti i dettagli: [PRIVACY.md](PRIVACY.md).

## È consulenza legale?

No. Fontes è uno strumento di ricerca. Trova testi; non Le dice che cosa significano per il Suo caso,
e il suo uso non crea alcun rapporto avvocato-cliente con nessuno. L'app di IA può leggere male un
testo, quindi legga la decisione o la disposizione completa prima di farvi affidamento. Per una
consulenza, si rivolga a un avvocato abilitato nel luogo in cui sorge la Sua questione.

## Chi lo mantiene? Continuerà a funzionare?

Una persona: Yüce Karapazar. Non c'è alcuna società dietro Fontes, nessun contratto di assistenza,
nessun accordo sul livello di servizio. Non vengono offerti servizi legali.

Le fonti vengono verificate una volta al giorno e i risultati sono pubblicati nella
[pagina di stato](https://ykarapazar.github.io/fontes/status/?lang=it). I siti web giudiziari e
istituzionali cambiano senza preavviso, quindi una fonte può smettere di funzionare in qualsiasi
momento. Non c'è alcuna garanzia che una fonte, o Fontes stesso, continui a funzionare. Fontes è
fornito "così com'è", senza garanzia (sezioni 7 e 8 della [LICENSE](../../../LICENSE)).

## Un testo è errato, non aggiornato o una fonte non funziona. Come lo segnalo?

- Apra una issue con il modulo "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Indichi quale giurisdizione, che cosa ha
  chiesto, che cosa ha ottenuto e la pagina ufficiale che mostra il testo corretto.
- Oppure chieda alla Sua app di IA di "segnalare un errore di Fontes" (o esegua
  `fontes report-bug`). Vede la segnalazione prima che venga inviato qualsiasi cosa.
- Oppure scriva a fontesmcp@proton.me.

Non includa dati dei clienti né fatti riservati in una segnalazione.

**Se gestisce una delle fonti** e qualcosa non è corretto (le Sue condizioni, robots.txt, i limiti di
richieste), scriva a fontesmcp@proton.me. La fonte verrà corretta o disattivata.

## In che cosa Fontes differisce dagli strumenti di ricerca giuridica ospitati?

- **Viene eseguito sul Suo computer.** Non c'è alcun server Fontes né alcun account. Ciò significa
  anche che funziona solo nelle app in grado di avviare un server MCP locale (Claude Desktop, app desktop di ChatGPT, Codex,
  Cursor, VS Code e simili), non nelle app solo web che accettano soltanto connettori ospitati.
- **Non ha una banca dati.** Ogni ricerca va in tempo reale al sito web o all'API dell'editore
  stesso, quindi i risultati sono aggiornati quanto la fonte e la qualità della ricerca è quella della
  fonte stessa. Non c'è ricerca semantica su un indice curato.
- **Non impone limiti di utilizzo.** Fontes non ha un tetto mensile di chiamate. Distanzia le
  richieste a ciascun sito, e alcune fonti limitano la velocità o la frequenza con cui possono essere
  interrogate.
- **È open source.** Può leggere ogni adattatore e vedere esattamente da dove proviene ogni testo.
- **Non c'è alcun fornitore dietro.** Nessun contratto, servizio di assistenza o impegno di
  disponibilità (veda "Chi lo mantiene?").

## Con quali app e sistemi funziona?

Con qualsiasi app MCP in grado di eseguire un server locale (stdio), ad esempio Claude Desktop,
Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio e Cline.
Fontes funziona su macOS, Windows e Linux, ovunque funzioni uv (Python 3.13+). Su Mac o PC Windows, un programma di
installazione con un clic configura Claude Desktop, Codex (e l'app desktop di ChatGPT), Claude Code, Cursor,
VS Code, Windsurf, Gemini CLI, Zed, LM Studio e Cline in una volta sola. Passaggi per ogni app:
[INSTALL.md](INSTALL.md).

## Posso contribuire con codice?

Per ora no. Issue, segnalazioni sulle fonti e richieste di giurisdizioni sono benvenute. Veda
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
