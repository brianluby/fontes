> Ceci est une traduction assistée par machine. La version anglaise fait foi.

# Clés d'API

Presque toutes les sources de Fontes fonctionnent sans clé. Quatre en nécessitent une, gratuite :

| Clé | Débloque | Sans elle |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | France : Judilibre (décisions de justice) et Légifrance (législation) | La France est désactivée. `list_jurisdictions` l'affiche comme inactive. |
| `WLM_US_GOVINFO_KEY` | États-Unis : recherche govinfo (décisions des juridictions fédérales, Statutes at Large, public laws) | Fontes utilise la `DEMO_KEY` partagée : environ 10 recherches par jour et par adresse IP. L'ouverture d'une décision connue et le US Code ne nécessitent pas de clé. |
| `WLM_US_COURTLISTENER_KEY` | Juridictions des États américains (`us-states`) : décisions des cours suprêmes et des cours d'appel des 50 États et du district de Columbia, issues de CourtListener | Les décisions de CourtListener sont désactivées (`list_jurisdictions` les affiche comme inactives). Les tribunaux de l'Illinois, du South Dakota, de Washington, de West Virginia, Virginie, Montana, Maine, Iowa, Nouveau-Mexique, Rhode Island, district de Columbia, Colorado, Connecticut, Ohio, Wyoming et Delaware, ainsi que les décisions plus anciennes de la base de Lexifina, répondent toujours. |
| `WLM_NZ_LEGISLATION_KEY` | Nouvelle-Zélande : législation du Parliamentary Counsel Office (legislation.govt.nz), l'éditeur officiel | La Nouvelle-Zélande répond toujours à partir de la base de Lexifina, comme avant (qui n'est pas l'éditeur officiel, et peut être en retard sur lui). |
| `WLM_NZ_OPENLAW_KEY` | Décisions de justice néo-zélandaises d'OpenLaw NZ (non officiel ; conditions d'OpenLaw applicables ; usage non commercial). La copie s'arrête en janvier 2024 (recours ACC devant le District Court : août 2019) | Les décisions de justice néo-zélandaises sont désactivées. |
| `WLM_US_NY_KEY` | Législation de New York (NYS Laws) depuis le site NY Senate Open Legislation, legislation.nysenate.gov | Les lois de New York répondent toujours à partir de la base de Lexifina (qui n'est pas l'éditeur officiel et peut avoir du retard sur lui). |

Les clés sont facultatives. Vous pouvez les ajouter plus tard.

## Ajouter une clé

**Avec le programme d'installation.** Une fois Fontes configuré, le programme d'installation propose d'ajouter
des clés. Sur un Mac, cliquez sur **Ajouter des clés**, ou sur **Terminé** pour passer ; sous Windows, répondez à
la question (appuyez sur Entrée pour passer). Pour ajouter ou modifier des clés plus tard, lancez **Ajouter ou
modifier des clés** :

- Mac : rouvrez l'application Fontes Installer et choisissez **Ajouter ou modifier des clés**.
- Windows : ouvrez le menu Démarrer, puis **Fontes** → **Ajouter ou modifier des clés**.

La saisie est masquée. Pour chaque clé : collez-la, appuyez sur Entrée pour conserver la valeur existante, ou
tapez `-` pour la supprimer. Les clés sont ajoutées à toutes les applications où Fontes est déjà installé.

**Avec l'extension Claude Desktop (.mcpb).** Ouvrez Claude > Settings > Extensions > Fontes et remplissez les
champs. Ils sont tous facultatifs.

**À la main.** Ajoutez les variables au bloc `env` de l'entrée `fontes` dans la configuration MCP de votre
application :

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Redémarrez l'application après toute modification.

## France : PISTE (gratuit)

1. Créez un compte sur [piste.gouv.fr](https://piste.gouv.fr). Cela implique d'accepter les conditions
   générales d'utilisation (CGU) de PISTE.
2. Allez dans API > **Consentement CGU API**. Acceptez les CGU pour **JUDILIBRE** et **Légifrance** (production).
3. Créez une **application de production**. L'`APP_SANDBOX` créée pour vous ne peut pas accéder à la production.
   Sous « Modifier l'application », cochez **JUDILIBRE (production)** et **Légifrance (production)**, puis
   appliquez.
4. Ouvrez l'onglet **Authentification** de l'application. Copiez le `client_id` et le `client_secret`.
5. Lancez **Ajouter ou modifier des clés** et collez-les.

Les conditions, en bref :

- Données : Licence Ouverte / Etalab 2.0. La réutilisation, y compris commerciale, est autorisée avec mention
  de la source.
- Ne publiez ni ne partagez vos identifiants. Prévenez PISTE en cas de fuite.
- L'API Légifrance est un service en version bêta. Elle peut être suspendue, et elle a des quotas (par seconde,
  par minute et par jour).
- Les textes de Légifrance ne sont pas la version authentique. Seul le PDF signé du Journal officiel l'est.
- Judilibre : n'utilisez pas les noms des magistrats ou des greffiers pour évaluer, comparer ou prédire leurs
  pratiques (Code de l'organisation judiciaire, art. L111-13 ; c'est une infraction pénale).
- Judilibre : respectez le RGPD. N'essayez pas de réidentifier les parties.

Vos quotas sont visibles sur PISTE sous API Sélectionnées > Actions > Consulter les quotas.

## États-Unis : api.data.gov (gratuit)

1. Allez sur [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (la clé s'affiche à l'écran)
   ou sur [api.data.gov/signup](https://api.data.gov/signup/) (la clé vous est envoyée par e-mail).
2. Saisissez votre nom et votre adresse e-mail. Le champ « how will you use it » est facultatif.
3. Copiez la clé de 40 caractères.
4. Lancez **Ajouter ou modifier des clés** et collez-la comme clé pour les États-Unis.

Les conditions, en bref :

- Avec votre propre clé, govinfo autorise jusqu'à 36 000 requêtes par heure.
- Nous n'avons trouvé aucune condition d'utilisation propre à l'API (api.data.gov/terms/ n'existe pas).
  Non vérifié. Voir les [politiques de govinfo](https://www.govinfo.gov/about/policies) et la
  [politique de confidentialité de data.gov](https://data.gov/privacy-policy/).
- Gardez la clé pour vous.

## Juridictions des États américains : CourtListener (gratuit)

CourtListener est géré par [Free Law Project](https://free.law), une organisation à but non lucratif qui collecte les décisions des juridictions américaines depuis 2010 et les met gratuitement à la disposition de tous. D'après son propre décompte, elle détient plus de neuf millions de décisions. Ce n'est pas une source officielle : les juridictions publient elles-mêmes leurs décisions, et CourtListener les rassemble à partir des sites des juridictions et de recueils de jurisprudence numérisés. Chaque réponse de Fontes qui en provient le précise. Fontes n'est pas affilié à Free Law Project.

1. Créez un compte gratuit sur [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Ouvrez votre profil et copiez votre jeton d'API.
3. Lancez **Ajouter ou modifier des clés** et collez-le comme clé CourtListener.

Les conditions, en bref ([conditions complètes](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)) :

- Le jeton vous est strictement personnel : ne le partagez pas, ne le mutualisez pas, ne le revendez pas, et n'utilisez pas plusieurs comptes.
- Vous êtes responsable de ce qu'une application d'IA fait avec votre jeton.
- Ne présentez pas l'analyse de leurs données par une IA comme produite, approuvée ou vérifiée par Free Law Project.
- Un compte gratuit permet 5 requêtes par minute, 50 par heure et 125 par jour. Une recherche compte pour une requête ; l'ouverture d'une décision pour deux. Une adhésion à Free Law Project relève les limites.
- CourtListener ne garantit pas l'exactitude. Vérifiez une décision sur la copie de la juridiction avant de vous y fier.

## Nouvelle-Zélande : Parliamentary Counsel Office (gratuit)

Avec cette clé, la législation néo-zélandaise (lois et règlements) est lue auprès de l'éditeur officiel, legislation.govt.nz. Sans elle, la Nouvelle-Zélande continue de répondre à partir de la base de Lexifina.

1. Écrivez à contact@pco.govt.nz en indiquant votre nom et la raison de votre demande (par exemple, « legal research with an AI assistant »).
2. La clé vous parvient par e-mail. Celle du mainteneur est arrivée en deux jours ; ce n'est pas une promesse.
3. En l'utilisant, vous acceptez les [conditions d'utilisation de l'API](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) du PCO.
4. Lancez **Ajouter ou modifier des clés** et collez-la comme clé de Nouvelle-Zélande.

En bref :

- La clé vous est personnelle : ne la partagez jamais, et ne la fournissez pas avec un logiciel destiné à d'autres personnes.
- La limite est de 10 000 requêtes par jour et par clé (elle se réinitialise à minuit, heure de Nouvelle-Zélande), et de 2 000 requêtes par adresse IP en 5 minutes.
- La législation secondaire publiée par un organisme (et non par le PCO) provient d'un service pilote et peut être inexacte ou incomplète (clause 8). Fontes répertorie ces textes avec leurs liens. Elle ne lit un texte que lorsqu'il figure sur legislation.govt.nz, et l'indique avec l'avertissement ; lorsqu'il se trouve sur le site de l'organisme, elle affiche les liens et ne le lit pas.
- Avec la clé, Fontes lit aussi les versions antérieures sur le site officiel : passez `date` à `get_legislation_provision`, `get_legislation_text` ou `get_legislation_toc`. `get_law_on_date` et `get_law_history` utilisent toujours la base de Lexifina.
- La clé n'est envoyée qu'à `api.legislation.govt.nz` et `www.legislation.govt.nz`, dans un en-tête, via https. Elle n'est envoyée à aucune autre adresse, même après une redirection.

## New York : Open Legislation (gratuit)

New York exige votre propre clé gratuite. Avec elle, les lois de New York (NYS Laws) sont lues sur le site NY Senate Open Legislation, legislation.nysenate.gov. Sans elle, New York continue de répondre à partir de la base de Lexifina.

1. Obtenez votre propre clé gratuite sur le site NY Senate Open Legislation (legislation.nysenate.gov).
2. Lancez **Ajouter ou modifier des clés** et collez-la comme clé de New York.

En bref :

- La clé est envoyée dans l'adresse web (la requête d'URL) à legislation.nysenate.gov, seule méthode documentée de l'API. Elle n'est envoyée à aucune autre adresse, même après une redirection.
- Le responsable de Fontes a lu la page des conditions de New York le 2026-12-02 et n'y a trouvé aucune restriction à cet usage.

## Où les clés sont stockées

- **Programme d'installation ou à la main :** en texte brut dans le fichier de configuration MCP de chaque
  application, dans le bloc `env` de l'entrée `fontes`. Toute personne pouvant lire vos fichiers utilisateur
  peut lire les clés.
  - Claude Desktop : `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code : `~/.claude.json`
  - Codex : `~/.codex/config.toml`
  - Cursor : `~/.cursor/mcp.json`
  - VS Code (Copilot) : `~/.copilot/mcp-config.json`
  - Windsurf : `~/.config/devin/mcp_config.json` ou `~/.codeium/windsurf/mcp_config.json`
    (Windows : `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI : `~/.gemini/settings.json`
  - Zed : `~/.config/zed/settings.json` (Windows : `%APPDATA%\Zed\settings.json`)
  - LM Studio : `~/.lmstudio/mcp.json`
  - Cline : `~/.cline/data/settings/cline_mcp_settings.json`
- **Extension Claude Desktop (.mcpb) :** Claude conserve ces champs dans ses paramètres et les protège avec le
  stockage sécurisé de votre système (Trousseau sur Mac, Gestionnaire d'identification sur Windows).

Avant chaque modification, le programme d'installation enregistre une copie du fichier de configuration à côté
de celui-ci (`<file>.fontes-backup-<time>`). Les copies faites après l'ajout de vos clés contiennent elles aussi
les clés. Supprimez les anciennes copies dont vous n'avez pas besoin.

## Modifier ou supprimer une clé

- Lancez **Ajouter ou modifier des clés**. Collez une nouvelle clé pour la remplacer, ou tapez `-` pour la
  supprimer.
- Ou modifiez le bloc `env` à la main et redémarrez l'application.
- La désinstallation de Fontes supprime toute son entrée, clés comprises. Elle ne supprime pas les copies de
  sauvegarde.
- Si une clé a fuité, remplacez-la aussi à la source : sur PISTE, créez de nouveaux identifiants pour votre
  application ; pour api.data.gov, demandez une nouvelle clé.

## Messages que vous pouvez voir

| Message | Signification |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Aucune clé pour la France. Ajoutez-en une. |
| `Inactive: needs a free PISTE account. ...` (dans `list_jurisdictions`) | Idem. |
| `PISTE refused the client credentials ...` | L'identifiant ou le secret est erroné ou n'est plus valide. Copiez-les à nouveau tous les deux depuis l'onglet Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Votre application n'est pas abonnée à cette API, ou vous n'avez pas accepté ses conditions. Voir les étapes 2 et 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | Aucune clé pour les États-Unis. La recherche fonctionne pour quelques appels par jour. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | La clé de démonstration est épuisée. Ajoutez votre propre clé. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | La clé est erronée, ou pas encore confirmée depuis l'e-mail. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | La clé est absente, erronée ou révoquée. Copiez-la à nouveau, ou demandez-la à contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | La valeur contient un espace ou un autre caractère qu'une clé ne contient pas. Collez-la à nouveau, sans texte supplémentaire. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Le site a refusé la requête. Fontes ne contourne pas ce blocage ; ouvrez la page dans un navigateur. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Attendez jusqu'à minuit, heure de Nouvelle-Zélande. |

Une valeur vide équivaut à l'absence de clé.

## Autorisations (WLM_PERMITTED)

Ce n'est pas une clé d'API, et le programme d'installation ne la définit pas. **Ne la définissez que si vous
détenez vous-même cette autorisation.**

Certaines sources sont désactivées par défaut parce que leurs conditions écrites interdisent l'usage
automatisé sans autorisation. Si vous avez l'autorisation de l'éditeur, activez une source en ajoutant son code
à `WLM_PERMITTED`, séparé par des virgules, dans le bloc `env` : `"WLM_PERMITTED": "in,de"`.

| Code | Source |
|---|---|
| `az` | Azerbaïdjan : e-qanun.az (ministère de la Justice) |
| `bh` | Bahreïn : Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Colombie : Función Pública, Gestor Normativo (législation consolidée) |
| `de` | Allemagne : NeuRIS (portail fédéral d'information juridique, service en phase d'essai) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Grèce : Imprimerie nationale, recherche dans le Journal officiel (search.et.gr) |
| `mu` | Maurice : Cour suprême (supremecourt.govmu.org) |
| `sg` | Singapour : décisions de justice (elitigation.sg) |

Sans autorisation, Fontes affiche : `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
