> Dies ist eine maschinengestützte Übersetzung. Maßgeblich ist die englische Fassung.

# Fontes: Fragen und Antworten

## Was ist Fontes?

Ein kostenloser Open-Source-MCP-Server (Apache 2.0). Mit ihm kann jede App, die das Model Context
Protocol spricht (Claude, Codex, Cursor, VS Code, Gemini CLI und andere), Gerichtsentscheidungen und
Rechtsvorschriften live auf Websites von Gerichten und Behörden durchsuchen, in 130
Rechtsordnungen und internationalen Gerichten, dazu 86 weitere Länder über Lexifinas Rechtsbestand
(siehe unten). Jedes Ergebnis nennt seine Quelle und verlinkt auf das Original.

## Sind die Texte amtlich?

Meistens, aber nicht immer.

- Die meisten Quellen werden von einem Gericht, einem Ministerium oder einem Amtsblatt betrieben.
- Manche konsolidierten Texte werden von einer Regierung veröffentlicht, sind aber ausdrücklich
  nichtamtlich: Nur das Amtsblatt ist authentisch.
- Einige wenige Quellen sind überhaupt keine staatlichen Websites (zum Beispiel LexiVox, LawPhil,
  Maqam, Wikisource).

Fontes versieht jede Antwort, die aus einer dieser Quellen stammt, mit dem Hinweis „Nichtamtliche
Quelle“. Prüfen Sie die amtliche Veröffentlichung, bevor Sie etwas zitieren. Die Abdeckungstabelle in
der [README](README.md#abdeckung) und `list_jurisdictions` nennen die Quelle für jede Rechtsordnung.

## Welche Rechtsordnungen deckt es ab, und wie gut?

130 Adapter: 113 UN-Mitgliedstaaten, Hongkong, Kosovo, Palästina, Taiwan, die DIFC Courts, die Gerichte der US-Bundesstaaten und 11 internationale Gerichte und Gremien (etwa der Europäische Gerichtshof für Menschenrechte, die EU,
der IGH und die WTO).

Die Abdeckung unterscheidet sich stark. Nach einer strengen Regel (die Präjudizien des obersten
ordentlichen Gerichts oder die Verfassung und die Parlamentsgesetze, jeweils vollständig erreicht)
gelten 72 der 130 als abgedeckt. [COVERAGE.md](COVERAGE.md) gibt für jede Rechtsordnung an, was Fontes
erreicht, was nicht, und warum.

## Brauche ich einen API-Schlüssel?

Für fast jede Rechtsordnung nicht. Einige Quellen benötigen einen kostenlosen Schlüssel: siehe
[KEYS.md](KEYS.md).

- **Frankreich:** ja. Frankreich ist aus, bis Sie `WLM_FR_PISTE_CLIENT_ID` und
  `WLM_FR_PISTE_CLIENT_SECRET` setzen. Diese erhalten Sie über ein kostenloses PISTE-Konto
  (piste.gouv.fr) mit einer Anwendung, die Judilibre und Légifrance abonniert hat.
- **Vereinigte Staaten:** optional. Die Suche in der Rechtsprechung funktioniert ohne Schlüssel, aber
  der gemeinsame Demo-Schlüssel erlaubt nur etwa 10 Suchen pro Tag und IP-Adresse. Ein kostenloser
  api.data.gov-Schlüssel in `WLM_US_GOVINFO_KEY` erhöht diese Grenze.
- **Gerichte der US-Bundesstaaten:** teilweise. Entscheidungen der obersten und Berufungsgerichte der Bundesstaaten (`us-states`) kommen von CourtListener, sobald Sie `WLM_US_COURTLISTENER_KEY` auf Ihr eigenes kostenloses API-Token setzen. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, District of Columbia, Colorado, Connecticut, Ohio, Wyoming und Delaware werden direkt von den Websites der Gerichte gelesen, ältere Entscheidungen stammen aus Lexifinas Rechtsbestand, ohne Schlüssel. CourtListener wird von der gemeinnützigen Organisation Free Law Project betrieben; es ist keine amtliche Quelle, und jede Antwort sagt das.
- **Neuseeland:** optional. Ohne Schlüssel wird die neuseeländische Gesetzgebung weiterhin aus Lexifinas Rechtsbestand beantwortet, wie bisher. Mit `WLM_NZ_LEGISLATION_KEY` (Ihr eigener kostenloser Schlüssel des Parliamentary Counsel Office, per E-Mail an contact@pco.govt.nz) liest Fontes die Gesetze von legislation.govt.nz. Der Schlüssel ist persönlich und wird nur an diese Website und ihre API gesendet.
- **Gerichtsentscheidungen aus Neuseeland:** optional. Mit `WLM_NZ_OPENLAW_KEY` (Ihr eigener kostenloser Schlüssel von https://www.openlaw.nz/api-key) kann Fontes Gerichtsentscheidungen aus Neuseeland bei OpenLaw NZ suchen und lesen. Es gelten die Bedingungen von OpenLaw, die Nutzung ist nicht kommerziell, und die Quelle ist inoffiziell. Der Bestand endet im Januar 2024 (ACC-Berufungen beim District Court: August 2019). Der Schlüssel wird nur an api.openlaw.nz gesendet.
- **New Yorker Gesetze:** optional. New York braucht Ihren eigenen kostenlosen Schlüssel von der Seite NY Senate Open Legislation (legislation.nysenate.gov). Setzen Sie ihn als `WLM_US_NY_KEY`, dann liest Fontes die New Yorker Gesetze von dieser Seite; ohne ihn beantworten sie weiterhin aus Lexifinas Rechtsbestand. Der Schlüssel wird in der Webadresse an legislation.nysenate.gov gesendet, die einzige dokumentierte Methode der API, und sonst nirgends hin. Der Betreuer von Fontes hat die Nutzungsbedingungen von New York am 2026-12-02 gelesen und nichts gefunden, was diese Nutzung einschränkt.

Setzen Sie diese als Umgebungsvariablen für den Fontes-Server in den MCP-Einstellungen Ihrer App.
Die Installationsprogramme fragen nach der Installation danach, und ihr Starter
**Add or change keys** ändert sie später.

Unabhängig davon sagen einige Quellen in ihren Nutzungsbedingungen, dass der automatisierte Zugriff
die Erlaubnis des Herausgebers erfordert. Sie sind mit OFF markiert und bleiben aus. Ein Schlüssel
ändert daran nichts; nur die Erlaubnis des Herausgebers tut das (setzen Sie dann
`WLM_PERMITTED=<codes>`).

## Woher kommen die früheren Fassungen und die zusätzlichen Länder?

In 13 Ländern stammen frühere Fassungen vom amtlichen Herausgeber: Australien, Österreich, Spanien,
Japan, Frankreich, die Niederlande, die Slowakei, Brasilien, das Vereinigte Königreich, Neuseeland,
Costa Rica, Albanien sowie Trinidad und Tobago. Übergeben Sie `date` an `get_legislation_provision`,
`get_legislation_text` oder `get_legislation_toc`; die Antwort nennt die Fassung und die Daten ihrer
Geltung. Neuseeland braucht Ihren eigenen kostenlosen Schlüssel (siehe KEYS.md). Albanien sowie Trinidad und Tobago führen Momentaufnahmen, daher kann eine spätere Änderung
fehlen. Überall sonst stammen frühere Fassungen von Lexifina.

Aus [Lexifina](https://github.com/lexifina/global-law), das das Recht von rund 200 Ländern als
Git-Historie vorhält: Jede Änderung ist ein Commit mit dem Datum des Tages, an dem sie in Kraft trat.
Fontes liest es über den kostenlosen gehosteten Server von Lexifina. Zwei Tools nutzen ihn:
`get_law_on_date` (eine Vorschrift, wie sie an einem Datum galt, auch in der Vergangenheit, mit dem
Gesetz, das sie zuletzt geändert hat) und `get_law_history` (jedes Gesetz, das eine Vorschrift
geändert hat, oder die Wort-für-Wort-Änderung zwischen zwei Daten). Auf diesem Weg liest Fontes
außerdem 86 weitere Länder und Territorien, nur für Gesetzgebung (z. B. Ghana, Kenia, Sri Lanka,
Kasachstan, Russland, Südkorea, Belgien, Litauen, Ukraine, Malaysia, Thailand und Saudi-Arabien). Sie
sind getrennt von den 130 Adaptern mit live amtlicher Abdeckung, und die Abdeckung je Land variiert
stark (der nationale Bestand Kenias umfasst 9 Gesetze). Die Gesetze Indiens stammen ebenfalls aus
Lexifinas Rechtsbestand, weil die Nutzungsbedingungen von India Code den automatisierten Zugriff
ausschließen; seine Urteile des Obersten Gerichtshofs sind live.

Lexifina ist nicht der amtliche Herausgeber, und sein Rechtsbestand ist nicht live: Lexifina prüft
jedes Land von Zeit zu Zeit erneut. Jede Antwort nennt
Lexifina als Quelle, verlinkt die Seite des amtlichen Herausgebers und sagt, wie weit der Bestand
reicht.

Lexifina vertritt die Auffassung, dass amtliche Rechtstexte nicht urheberrechtlich geschützt sind; deshalb kopiert es in einigen Ländern Websites, deren Nutzungsbedingungen Fontes die Nutzung verbieten. Fontes respektiert weiterhin die schriftlichen Nutzungsbedingungen und Ratenbegrenzungen jeder Quelle für alles, was es selbst abruft; was über Lexifina kommt, folgt Lexifinas eigener Einschätzung, die für jedes Land in deren Repositories festgehalten ist. Einige schränken die Nutzung ein (Kenias Herausgeber: CC BY-NC). Für diese Quellen gehen Ihre Suchbegriffe, Zitate und Daten an den Server von Lexifina. Setzen Sie `WLM_LEXIFINA=0`, um es abzuschalten. Der kostenlose Server erlaubt 60 Aufrufe pro Minute und 10.000 pro Tag und Internetadresse; kein Schlüssel und kein Konto. Fontes ist nicht mit Lexifina verbunden.

## Was verlässt meinen Computer?

Ihre Suchen gehen nur an die durchsuchte Quelle (für die Lexifina-Tools und -Länder ist das der Server
von Lexifina). Fontes führt keine Datenbank und braucht kein Konto.

Neben den Quellen fragt Fontes einmal täglich bei PyPI, ob es eine neuere Version gibt (abschaltbar
mit `FONTES_NO_UPDATE_CHECK=1`). Nutzungszahlen sind aus, außer Sie schalten sie ein, und ein
Fehlerbericht wird erst gesendet, nachdem Sie ihn gesehen und bestätigt haben. Ihre KI-App sieht Ihr
Gespräch nach ihren eigenen Bedingungen.

Alle Einzelheiten: [PRIVACY.md](PRIVACY.md).

## Ist das Rechtsberatung?

Nein. Fontes ist ein Recherchewerkzeug. Es findet Texte; es sagt Ihnen nicht, was sie für Ihren Fall
bedeuten, und seine Nutzung begründet mit niemandem ein Mandatsverhältnis. Die KI-App kann einen Text
falsch lesen; lesen Sie daher die vollständige Entscheidung oder Vorschrift, bevor Sie sich darauf
verlassen. Für eine Beratung wenden Sie sich an eine Rechtsanwältin oder einen Rechtsanwalt, die oder
der dort zugelassen ist, wo sich Ihre Frage stellt.

## Wer pflegt es? Wird es weiter funktionieren?

Eine Person: Yüce Karapazar. Hinter Fontes steht kein Unternehmen, es gibt keinen Supportvertrag und
keine Zusage zur Dienstgüte. Es werden keine Rechtsdienstleistungen angeboten.

Die Quellen werden einmal täglich geprüft, und die Ergebnisse werden auf der
[Statusseite](https://ykarapazar.github.io/fontes/status/?lang=de) veröffentlicht. Websites von
Gerichten und Behörden ändern sich ohne Vorankündigung, daher kann eine Quelle jederzeit ausfallen.
Es gibt keine Garantie, dass irgendeine Quelle oder Fontes selbst weiter funktioniert. Fontes wird
„wie besehen“ bereitgestellt, ohne Gewährleistung (Abschnitte 7 und 8 der [LICENSE](../../../LICENSE)).

## Ein Text ist falsch oder veraltet, oder eine Quelle funktioniert nicht. Wie melde ich das?

- Eröffnen Sie ein Issue mit dem Formular „Broken or wrong source“:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Geben Sie an, welche Rechtsordnung, was
  Sie gefragt haben, was Sie erhalten haben und die amtliche Seite, die den richtigen Text zeigt.
- Oder bitten Sie Ihre KI-App, „einen Fontes-Fehler zu melden“ (oder führen Sie `fontes report-bug`
  aus). Sie sehen den Bericht, bevor etwas gesendet wird.
- Oder schreiben Sie an fontesmcp@proton.me.

Nehmen Sie keine Mandantendaten oder vertraulichen Tatsachen in einen Bericht auf.

**Wenn Sie eine der Quellen betreiben** und etwas nicht stimmt (Ihre Nutzungsbedingungen, Ihre
robots.txt, Ihre Ratenbegrenzungen), schreiben Sie an fontesmcp@proton.me. Die Quelle wird korrigiert
oder abgeschaltet.

## Worin unterscheidet sich Fontes von gehosteten Werkzeugen für die juristische Recherche?

- **Es läuft auf Ihrem Computer.** Es gibt keinen Fontes-Server und kein Konto. Das bedeutet auch,
  dass es nur in Apps funktioniert, die einen lokalen MCP-Server starten können (Claude Desktop,
  die ChatGPT-Desktop-App, Codex, Cursor, VS Code und ähnliche), nicht in reinen Web-Apps, die nur gehostete Connectoren
  akzeptieren.
- **Es hat keine Datenbank.** Jede Suche geht live an die eigene Website oder API des Herausgebers,
  daher sind die Ergebnisse so aktuell wie die Quelle, und die Suchqualität ist die der Quelle selbst.
  Es gibt keine semantische Suche über einen kuratierten Index.
- **Es setzt keine Nutzungsgrenze.** Fontes hat keine monatliche Obergrenze für Aufrufe. Es verteilt
  seine Anfragen an jede Website zeitlich, und manche Quellen begrenzen, wie schnell oder wie oft sie
  abgefragt werden können.
- **Es ist Open Source.** Sie können jeden Adapter lesen und genau sehen, woher jeder Text stammt.
- **Es steht kein Anbieter dahinter.** Kein Vertrag, kein Support, keine Verfügbarkeitszusage (siehe
  „Wer pflegt es?“).

## Mit welchen Apps und Systemen funktioniert es?

Mit jeder MCP-App, die einen lokalen (stdio-)Server ausführen kann, zum Beispiel Claude Desktop,
Claude Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio und Cline.
Fontes läuft unter macOS, Windows und Linux, überall dort, wo uv läuft (Python 3.13+). Auf einem Mac oder
Windows-PC richtet ein Ein-Klick-Installationsprogramm Claude Desktop, Codex (und die ChatGPT-Desktop-App), Claude Code, Cursor, VS Code,
Windsurf, Gemini CLI, Zed, LM Studio und Cline in einem Durchgang ein. Schritte für jede App: [INSTALL.md](INSTALL.md).

## Kann ich Code beitragen?

Derzeit nicht. Issues, Meldungen zu Quellen und Wünsche nach Rechtsordnungen sind willkommen. Siehe
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
