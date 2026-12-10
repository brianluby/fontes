> Esta é uma tradução feita com auxílio de máquina. A versão em inglês prevalece.

# Fontes: perguntas e respostas

## O que é o Fontes?

Um servidor MCP gratuito e de código aberto (Apache 2.0). Ele permite que qualquer app que use o Model Context Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI e outros) pesquise decisões judiciais e legislação ao vivo nos sites de tribunais e governos de 130 jurisdições e tribunais internacionais, além de 86 outros países pelo registro da Lexifina (veja abaixo). Cada resultado indica sua fonte e traz o link para o original.

## Os textos são oficiais?

Na maioria das vezes, mas nem sempre.

- A maioria das fontes é mantida por um tribunal, um ministério ou um diário oficial.
- Alguns textos compilados são publicados por um governo, mas são expressamente não oficiais: só o
  diário oficial é autêntico.
- Algumas fontes nem sequer são sites governamentais (por exemplo LexiVox, LawPhil, Maqam,
  Wikisource).

O Fontes acrescenta um aviso "Unofficial source" (fonte não oficial) a toda resposta que vem de uma
delas. Antes de citar qualquer coisa, verifique a publicação oficial. A tabela de cobertura no
[README](README.md#cobertura) e `list_jurisdictions` indicam a fonte de cada jurisdição.

## Quais jurisdições ele cobre, e em que medida?

130 adaptadores: 113 Estados-membros da ONU, Hong Kong, Kosovo, Palestina, Taiwan, os DIFC Courts, os tribunais estaduais dos EUA e 11 tribunais e órgãos internacionais (como a Corte Europeia de Direitos Humanos, a UE, a CIJ e a
OMC).

A cobertura varia muito. Por um critério estrito (os precedentes do tribunal de cúpula da justiça
comum, ou a constituição e as leis, alcançados por completo), 72 das 130 contam como cobertas.
[COVERAGE.md](../../COVERAGE.md) lista, para cada jurisdição, o que o Fontes alcança, o que não
alcança e por quê.

## Preciso de uma chave de API?

Para quase todas as jurisdições, não. Algumas fontes precisam de uma chave gratuita: veja
[KEYS.md](KEYS.md).

- **França:** sim. A França fica desativada até você definir `WLM_FR_PISTE_CLIENT_ID` e
  `WLM_FR_PISTE_CLIENT_SECRET`. Eles vêm de uma conta PISTE gratuita (piste.gouv.fr) com um app
  assinado no Judilibre e no Légifrance.
- **Estados Unidos:** opcional. A pesquisa de jurisprudência funciona sem chave, mas a chave de
  demonstração compartilhada permite apenas cerca de 10 pesquisas por dia por endereço IP. Uma chave
  gratuita do api.data.gov em `WLM_US_GOVINFO_KEY` aumenta esse limite.
- **Tribunais estaduais dos EUA:** em parte. Os acórdãos dos tribunais supremos e de apelação estaduais (`us-states`) vêm do CourtListener quando você definir `WLM_US_COURTLISTENER_KEY` com o seu próprio token de API gratuito. Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, Novo México, Rhode Island, Distrito de Colúmbia, Colorado, Connecticut, Ohio, Wyoming e Delaware são lidos diretamente dos sites dos tribunais, e as decisões mais antigas vêm do registro da Lexifina, sem chave. O CourtListener é mantido pela organização sem fins lucrativos Free Law Project; não é uma fonte oficial, e toda resposta informa isso.
- **Nova Zelândia:** opcional. Sem chave, a legislação da Nova Zelândia continua respondendo pelo registro da Lexifina, como antes. Com `WLM_NZ_LEGISLATION_KEY` (sua própria chave gratuita do Parliamentary Counsel Office, por e-mail para contact@pco.govt.nz), o Fontes a lê em legislation.govt.nz. A chave é pessoal e é enviada somente para esse site e para a API dele.
- **Nova Zelândia, decisões judiciais:** opcional. Com `WLM_NZ_OPENLAW_KEY` (sua própria chave gratuita em https://www.openlaw.nz/api-key), o Fontes pode pesquisar e ler decisões judiciais da Nova Zelândia no OpenLaw NZ. Aplicam-se os termos do OpenLaw, o uso é não comercial, e a fonte não é oficial. A cópia termina em janeiro de 2024 (recursos ACC no District Court: agosto de 2019). A chave é enviada somente para api.openlaw.nz.
- **Legislação de Nova York:** opcional. Nova York exige a sua própria chave gratuita do site NY Senate Open Legislation (legislation.nysenate.gov). Defina-a como `WLM_US_NY_KEY` e o Fontes lê as leis de Nova York desse site; sem ela, continuam respondendo pelo registro da Lexifina. A chave é enviada no endereço web para legislation.nysenate.gov, o único método documentado da API, e para nenhum outro lugar. O mantenedor do Fontes leu a página de termos de Nova York em 2026-12-02 e não encontrou nada que restrinja este uso.

Defina-as como variáveis de ambiente para o servidor Fontes nas configurações MCP do seu app. Os
instaladores as pedem após a instalação, e o atalho deles **Add or change keys**
permite alterá-las depois.

À parte isso, algumas fontes dizem em seus termos que o acesso automatizado exige a permissão do
publicador. Elas estão marcadas como OFF e continuam desativadas. Uma chave não muda isso; só a
permissão do publicador muda (então defina `WLM_PERMITTED=<codes>`).

## De onde vêm as versões anteriores e os países extras?

Em 13 países, as versões anteriores vêm do publicador oficial: Austrália, Áustria, Espanha, Japão, França, Países Baixos, Eslováquia, Brasil, Reino Unido, Nova Zelândia, Costa Rica, Albânia e Trinidad e Tobago. Passe `date` a `get_legislation_provision`, `get_legislation_text` ou `get_legislation_toc`; a resposta indica a versão e as datas em que esteve em vigor. A Nova Zelândia exige a sua própria chave gratuita (veja KEYS.md). A Albânia e Trinidad e Tobago mantêm instantâneos, então uma alteração posterior pode estar ausente. Em todos os outros lugares, as versões anteriores vêm da Lexifina.

Da [Lexifina](https://github.com/lexifina/global-law), que mantém a lei de cerca de 200 países como histórico do git: cada mudança é um commit datado do dia em que passou a valer. O Fontes a lê pelo servidor MCP gratuito hospedado da Lexifina. Duas ferramentas a usam: `get_law_on_date` (um dispositivo como estava em vigor numa data, também no passado, com a lei que o alterou por último) e `get_law_history` (cada lei que alterou um dispositivo, ou a mudança palavra por palavra entre duas datas). O Fontes também lê desse modo outros 86 países e territórios, só para legislação (por exemplo Gana, Quênia, Sri Lanka, Cazaquistão, Rússia, Coreia do Sul, Bélgica, Lituânia, Ucrânia, Malásia, Tailândia e Arábia Saudita). Eles são separados das 130 jurisdições com cobertura oficial ao vivo, e a cobertura por país varia muito (o registro nacional do Quênia tem 9 leis). As leis da Índia também vêm do registro da Lexifina, porque os termos do India Code proíbem o acesso automatizado; os acórdãos da Suprema Corte dela são ao vivo.

A Lexifina não é o publicador oficial, e o registro dela não é ao vivo: a Lexifina verifica cada país de tempos em tempos. Toda resposta indica a Lexifina como fonte, traz o link para a página do publicador oficial e diz até onde vai o registro.

A Lexifina entende que os textos jurídicos oficiais não são protegidos por direitos autorais e, por isso, em alguns países copia sites cujos termos impedem o Fontes de os usar. O Fontes respeita os termos escritos e os limites de requisições de cada fonte, para tudo o que ele mesmo busca; o que vem pela Lexifina segue o juízo próprio da Lexifina, registrado por país nos repositórios dela. Algumas fontes restringem o uso (o publicador do Quênia: CC BY-NC). Nesses casos, as suas palavras de pesquisa, citações e datas vão para o servidor da Lexifina. Defina `WLM_LEXIFINA=0` para desativá-lo. O servidor gratuito permite 60 chamadas por minuto e 10.000 por dia por endereço de internet; sem chave nem conta. O Fontes não é afiliado à Lexifina.

## O que sai do meu computador?

Suas pesquisas vão apenas para a fonte pesquisada (para as ferramentas e os países da Lexifina, é o servidor da Lexifina). O Fontes não mantém banco de dados e não exige conta.

Além das fontes, o Fontes pergunta ao PyPI uma vez por dia se existe uma versão mais nova (desative
com `FONTES_NO_UPDATE_CHECK=1`). As contagens de uso ficam desativadas, a menos que você as ative, e
um relatório de erro só é enviado depois que você o viu e confirmou. O seu app de IA vê a sua
conversa nos termos dele.

Todos os detalhes: [PRIVACY.md](PRIVACY.md).

## Isto é consultoria jurídica?

Não. O Fontes é uma ferramenta de pesquisa. Ele encontra textos; não diz o que eles significam para o
seu caso, e usá-lo não cria uma relação advogado-cliente com ninguém. O app de IA pode interpretar um
texto de forma errada, então leia a decisão ou o dispositivo na íntegra antes de confiar nele. Para
obter orientação, consulte um advogado habilitado no lugar onde surge a sua questão.

## Quem o mantém? Ele vai continuar funcionando?

Uma pessoa: Yüce Karapazar. Não há empresa por trás do Fontes, nem contrato de suporte, nem promessa
de nível de serviço. Não são oferecidos serviços jurídicos.

As fontes são verificadas uma vez por dia e os resultados são publicados na
[página de status](https://ykarapazar.github.io/fontes/status/?lang=pt). Sites de tribunais e
governos mudam sem aviso, então uma fonte pode parar de funcionar a qualquer momento. Não há garantia
de que qualquer fonte, ou o próprio Fontes, continue funcionando. O Fontes é fornecido "no estado em
que se encontra", sem garantia (seções 7 e 8 da [LICENSE](../../../LICENSE)).

## Um texto está errado, desatualizado ou uma fonte não funciona. Como informo?

- Abra uma issue com o formulário "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Diga qual jurisdição, o que você
  perguntou, o que recebeu e a página oficial que mostra o texto correto.
- Ou peça ao seu app de IA que "relate um erro do Fontes" (ou execute `fontes report-bug`). Você vê o
  relatório antes de qualquer envio.
- Ou escreva para fontesmcp@proton.me.

Não inclua dados de clientes nem fatos confidenciais em um relatório.

**Se você administra uma das fontes** e algo está errado (seus termos, seu robots.txt, seus limites
de requisições), escreva para fontesmcp@proton.me. A fonte será corrigida ou desativada.

## Em que o Fontes difere das ferramentas de pesquisa jurídica hospedadas?

- **Ele é executado no seu computador.** Não há servidor do Fontes nem conta. Isso também significa
  que ele só funciona em apps capazes de iniciar um servidor MCP local (Claude Desktop, app ChatGPT para desktop, Codex,
  Cursor, VS Code e similares), não em apps só para web que aceitam apenas conectores hospedados.
- **Ele não tem banco de dados.** Cada pesquisa vai ao vivo ao próprio site ou API do publicador,
  então os resultados são tão atuais quanto a fonte, e a qualidade da pesquisa é a da própria fonte.
  Não há pesquisa semântica sobre um índice curado.
- **Ele não impõe limite de uso.** O Fontes não tem um teto mensal de chamadas. Ele espaça as
  requisições a cada site, e algumas fontes limitam a rapidez ou a frequência com que podem ser
  consultadas.
- **Ele é de código aberto.** Você pode ler cada adaptador e ver exatamente de onde vem cada texto.
- **Não há fornecedor por trás.** Nenhum contrato, central de suporte ou promessa de disponibilidade
  (veja "Quem o mantém?").

## Com quais apps e sistemas ele funciona?

Com qualquer app MCP capaz de executar um servidor local (stdio), por exemplo Claude Desktop, Claude
Code, Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio e Cline. O Fontes
roda no macOS, Windows e Linux, em qualquer lugar onde o uv rode (Python 3.13+). No Mac ou PC com Windows, um instalador
de um clique configura o Claude Desktop, Codex (e o app ChatGPT para desktop), Claude Code,
Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio e Cline de uma só vez. Etapas para cada app:
[INSTALL.md](INSTALL.md).

## Posso contribuir com código?

No momento, não. Issues, relatos sobre fontes e pedidos de jurisdições são bem-vindos. Veja
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
