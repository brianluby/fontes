> Aceasta este o traducere asistată automat. Versiunea în limba engleză este cea care prevalează.

# Fontes: întrebări și răspunsuri

## Ce este Fontes?

Un server MCP gratuit, cu sursă deschisă (Apache 2.0). Permite oricărei aplicații care folosește Model
Context Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI și altele) să caute hotărâri judecătorești și
legislație în timp real pe site-urile instanțelor și ale autorităților publice, în 130 de jurisdicții
și la instanțe internaționale, plus 86 de țări în plus prin registrul Lexifina (vedeți mai jos). Fiecare rezultat își numește sursa și are un link către original.

## Sunt textele oficiale?

În mare parte, dar nu întotdeauna.

- Majoritatea surselor sunt administrate de o instanță, un minister sau un monitor oficial.
- Unele texte consolidate sunt publicate de un guvern, dar sunt declarate expres neoficiale: doar monitorul
  oficial este autentic.
- Câteva surse nu sunt deloc site-uri guvernamentale (de exemplu LexiVox, LawPhil, Maqam, Wikisource).

Fontes adaugă mențiunea „Sursă neoficială” la fiecare răspuns care provine de la una dintre acestea. Înainte
de a cita ceva, verificați publicația oficială. Tabelul de acoperire din [README](README.md#acoperire) și
`list_jurisdictions` indică sursa pentru fiecare jurisdicție.

## Ce jurisdicții acoperă și cât de bine?

130 de adaptoare: 113 state membre ONU, Hong Kong, Kosovo, Palestina, Taiwan, instanțele DIFC, instanțele statale din SUA și 11 instanțe
și organisme internaționale (precum Curtea Europeană a Drepturilor Omului, UE, CIJ și OMC).

Acoperirea diferă mult. Conform unei reguli stricte (precedentele instanței generale supreme sau constituția
și actele normative primare, accesate integral), 72 din cele 130 sunt considerate acoperite.
[COVERAGE.md](../../COVERAGE.md) (în limba engleză) arată, pentru fiecare jurisdicție, ce accesează Fontes,
ce nu accesează și de ce.

## Am nevoie de o cheie API?

Pentru aproape toate jurisdicțiile, nu. Unele surse necesită o cheie gratuită: vedeți [KEYS.md](KEYS.md).

- **Franța:** da. Franța este dezactivată până când setați `WLM_FR_PISTE_CLIENT_ID` și
  `WLM_FR_PISTE_CLIENT_SECRET`. Acestea provin dintr-un cont PISTE gratuit (piste.gouv.fr), cu o aplicație
  abonată la Judilibre și Légifrance.
- **Statele Unite:** opțional. Căutarea în jurisprudență funcționează fără cheie, dar cheia demo comună
  permite doar aproximativ 10 căutări pe zi pentru fiecare adresă IP. O cheie api.data.gov gratuită în
  `WLM_US_GOVINFO_KEY` crește această limită.
- **Instanțele statale din SUA:** parțial. Hotărârile curților supreme și de apel ale statelor (`us-states`) vin de la CourtListener după ce setați `WLM_US_COURTLISTENER_KEY` cu propriul token API gratuit. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, Districtul Columbia, Colorado, Connecticut, Ohio, Wyoming și Delaware sunt citite direct de pe site-urile instanțelor, iar hotărârile mai vechi vin din înregistrarea Lexifina, fără cheie. CourtListener este administrat de organizația non-profit Free Law Project; nu este o sursă oficială, iar fiecare răspuns spune acest lucru.
- **Noua Zeelandă:** opțional. Fără cheie, legislația Noii Zeelande răspunde în continuare din registrul legii al Lexifina, ca înainte. Cu `WLM_NZ_LEGISLATION_KEY` (cheia dumneavoastră gratuită de la Parliamentary Counsel Office, prin e-mail la contact@pco.govt.nz), Fontes o citește de pe legislation.govt.nz. Cheia este personală și este trimisă doar către acel site și API-ul său.
- **Noua Zeelandă, hotărâri judecătorești:** opțional. Cu `WLM_NZ_OPENLAW_KEY` (cheia dumneavoastră gratuită de la https://www.openlaw.nz/api-key), Fontes poate căuta și citi hotărâri judecătorești din Noua Zeelandă de la OpenLaw NZ. Se aplică termenii OpenLaw, utilizarea este necomercială, iar sursa este neoficială. Copia se încheie în ianuarie 2024 (apelurile ACC la District Court: august 2019). Cheia este trimisă doar către api.openlaw.nz.
- **Legislația New York:** opțională. New York are nevoie de propria cheie gratuită de la site-ul NY Senate Open Legislation (legislation.nysenate.gov). Setați-o ca `WLM_US_NY_KEY` și Fontes citește legislația New York de pe acest site; fără ea, aceasta răspunde în continuare din înregistrarea Lexifina. Cheia este trimisă în adresa web către legislation.nysenate.gov, singura metodă documentată a API-ului, și nicăieri altundeva. Întreținătorul Fontes a citit pagina de termeni a New York la 2026-12-02 și nu a găsit nimic care să restricționeze această utilizare.

Setați-le ca variabile de mediu pentru serverul Fontes în setările MCP ale aplicației. Programele
de instalare vi le cer după instalare, iar lansatorul lor **Adăugați sau modificați
cheile** le modifică ulterior.

Separat, câteva surse precizează în condițiile lor că accesul automatizat necesită permisiunea editorului.
Acestea sunt marcate OFF și rămân dezactivate. O cheie nu schimbă acest lucru; doar permisiunea editorului o
face (setați apoi `WLM_PERMITTED=<codes>`).

## De unde vin versiunile anterioare și celelalte țări?

În 13 țări, versiunile anterioare provin de la editorul oficial: Australia, Austria, Spania, Japonia, Franța, Țările de Jos, Slovacia, Brazilia, Regatul Unit, Noua Zeelandă, Costa Rica, Albania și Trinidad și Tobago. Transmiteți `date` către `get_legislation_provision`, `get_legislation_text` sau `get_legislation_toc`; răspunsul indică versiunea și datele în care a fost în vigoare. Noua Zeelandă necesită propria dumneavoastră cheie gratuită (vedeți KEYS.md). Albania și Trinidad și Tobago păstrează instantanee, așa că o modificare ulterioară poate lipsi. În toate celelalte locuri, versiunile anterioare provin de la Lexifina.

Din [Lexifina](https://github.com/lexifina/global-law), care păstrează legea a aproximativ 200 de țări sub formă de istoric git: fiecare modificare este un commit datat cu ziua în care a intrat în vigoare. Fontes o citește prin serverul gratuit găzduit de Lexifina. Două instrumente o folosesc: `get_law_on_date` (o dispoziție așa cum era în vigoare la o dată, și în trecut, cu legea care a modificat-o ultima dată) și `get_law_history` (fiecare lege care a modificat o dispoziție sau modificarea cuvânt cu cuvânt între două date). Fontes citește în acest fel și alte 86 de țări și teritorii, doar pentru legislație (de exemplu Ghana, Kenya, Sri Lanka, Kazahstan, Rusia, Coreea de Sud, Belgia, Lituania, Ucraina, Malaezia, Thailanda și Arabia Saudită). Acestea sunt separate de cele 130 de adaptoare cu acoperire oficială live, iar acoperirea variază mult de la o țară la alta (registrul național al Kenyei cuprinde 9 legi). Legile Indiei vin și ele din registrul Lexifina, deoarece condițiile India Code interzic accesul automatizat; hotărârile sale ale Curții Supreme sunt live.

Lexifina nu este editorul oficial, iar registrul său nu este live: Lexifina verifică din când în când fiecare țară. Fiecare răspuns numește Lexifina drept sursă, leagă pagina editorului oficial și spune până unde ajunge registrul.

Lexifina consideră că textele juridice oficiale nu sunt protejate de drepturi de autor, astfel încât, în unele țări, copiază site-uri ale căror termeni scriși interzic Fontes să le folosească. Fontes respectă termenii scriși și limitele de cereri ale fiecărei surse pentru tot ce preia el însuși; ce vine prin Lexifina urmează propria apreciere juridică a Lexifina, consemnată pentru fiecare țară în repozitoriile sale. Câteva restricționează uzul (editorul din Kenya: CC BY-NC). Cuvintele dumneavoastră de căutare, citările și datele ajung pentru acestea la serverul Lexifina. Setați `WLM_LEXIFINA=0` pentru a-l dezactiva. Serverul gratuit permite 60 de apeluri pe minut și 10.000 pe zi per adresă de internet; fără cheie și fără cont. Fontes nu este afiliat cu Lexifina.

## Ce părăsește computerul meu?

Căutările dumneavoastră ajung doar la sursa în care se caută (pentru instrumentele și țările Lexifina, aceasta este serverul Lexifina). Fontes nu păstrează nicio bază de date și nu
necesită niciun cont.

În afară de surse, Fontes întreabă PyPI o dată pe zi dacă există o versiune mai nouă (o puteți dezactiva cu
`FONTES_NO_UPDATE_CHECK=1`). Contorizările de utilizare sunt dezactivate, cu excepția cazului în care le
activați, iar un raport de eroare este trimis doar după ce l-ați văzut și l-ați confirmat. Aplicația
dumneavoastră de IA vede conversația conform propriilor sale condiții.

Detalii complete: [PRIVACY.md](PRIVACY.md).

## Este aceasta consultanță juridică?

Nu. Fontes este un instrument de cercetare. Găsește texte; nu vă spune ce înseamnă ele pentru cauza
dumneavoastră, iar folosirea lui nu creează o relație avocat–client cu nimeni. Aplicația de IA poate
interpreta greșit un text, așa că citiți hotărârea sau dispoziția integrală înainte de a vă baza pe ea.
Pentru consultanță, adresați-vă unui avocat calificat în locul unde se pune întrebarea dumneavoastră.

## Cine îl întreține? Va funcționa în continuare?

O singură persoană: Yüce Karapazar. În spatele Fontes nu există nicio companie, niciun contract de asistență
și nicio promisiune privind nivelul serviciului. Nu se oferă servicii juridice.

Sursele sunt verificate o dată pe zi, iar rezultatele sunt publicate pe
[pagina de stare](https://ykarapazar.github.io/fontes/status/?lang=ro). Site-urile instanțelor și ale
autorităților publice se schimbă fără preaviz, astfel încât o sursă se poate defecta oricând. Nu există nicio
garanție că vreo sursă sau Fontes însuși va funcționa în continuare. Fontes este furnizat „ca atare”, fără
garanție (secțiunile 7 și 8 din [LICENȚĂ](../../../LICENSE)).

## Un text este greșit sau învechit ori o sursă nu funcționează. Cum raportez?

- Deschideți un issue cu formularul „Broken or wrong source”:
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Precizați jurisdicția, ce ați întrebat, ce ați
  primit și pagina oficială care arată textul corect.
- Sau cereți aplicației dumneavoastră de IA să „raporteze o eroare Fontes” (sau rulați `fontes report-bug`).
  Vedeți raportul înainte de a se trimite ceva.
- Sau trimiteți un e-mail la fontesmcp@proton.me.

Nu includeți în raport detalii despre clienți sau fapte confidențiale.

**Dacă administrați una dintre surse** și ceva nu este în regulă (condițiile dumneavoastră, robots.txt,
limitele de trafic), trimiteți un e-mail la fontesmcp@proton.me. Sursa va fi reparată sau dezactivată.

## Prin ce se deosebește Fontes de instrumentele de cercetare juridică găzduite?

- **Rulează pe computerul dumneavoastră.** Nu există niciun server Fontes și niciun cont. Asta înseamnă și că
  funcționează doar în aplicațiile care pot porni un server MCP local (Claude Desktop, aplicația desktop ChatGPT, Codex, Cursor, VS Code
  și altele similare), nu în aplicațiile exclusiv web care acceptă doar conectori găzduiți.
- **Nu are bază de date.** Fiecare căutare merge în timp real la site-ul sau API-ul propriu al editorului,
  astfel încât rezultatele sunt la fel de actuale ca sursa, iar calitatea căutării este cea a sursei. Nu
  există căutare semantică într-un index selectat.
- **Nu impune nicio limită de utilizare.** Fontes nu are o limită lunară de apeluri. Își eșalonează cererile
  către fiecare site, iar unele surse limitează cât de repede sau cât de des pot fi interogate.
- **Are sursă deschisă.** Puteți citi fiecare adaptor și vedea exact de unde provine fiecare text.
- **Nu există un furnizor în spatele lui.** Niciun contract, birou de asistență sau promisiune de
  disponibilitate (vedeți „Cine îl întreține?”).

## Cu ce aplicații și sisteme funcționează?

Cu orice aplicație MCP care poate rula un server local (stdio), de exemplu Claude Desktop, Claude Code,
Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio și Cline. Fontes rulează pe
macOS, Windows și Linux, oriunde rulează uv (Python 3.13+). Pe Mac sau PC Windows, un program de instalare cu un clic
configurează deodată Claude Desktop, Codex (și aplicația desktop ChatGPT), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed,
LM Studio și Cline. Pașii pentru fiecare aplicație: [INSTALL.md](INSTALL.md).

## Pot contribui cu cod?

Nu în acest moment. Issue-urile, rapoartele despre surse și solicitările de jurisdicții sunt binevenite.
Vedeți [CONTRIBUTING.md](../../../CONTRIBUTING.md).
