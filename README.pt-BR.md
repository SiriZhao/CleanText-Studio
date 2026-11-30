<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5, versão estável** · [Usar a Web on-line](https://sirizhao.github.io/CleanText-Studio/) · [Baixar pacotes para desktop](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Executar localmente](web/README.md)
>
> CleanText Studio is an open-source Document & Markdown Studio for humans and AI agents. Text Cleaning removes presentation residue. Document Conversion preserves structure across Markdown, TXT, DOCX, and real binary DOC input through the desktop LibreOffice bridge.


<p align="center"><strong>Transforme textos confusos gerados e copiados por IA em documentos limpos, estruturados e profissionais.</strong></p>

<p align="center">
  Um aplicativo de limpeza de texto e formatação de documentos com IA que prioriza a privacidade e o local para Windows, macOS e Linux.
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.ru.md">Русский</a> · <a href="README.ar.md">العربية</a> · <a href="README.hi.md">हिन्दी</a>
</p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases"><img src="https://img.shields.io/github/v/tag/SiriZhao/CleanText-Studio?label=release&sort=semver" alt="Latest tag"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Windows-x64-0078D4" alt="Windows x64">
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon-000000" alt="macOS Apple Silicon">
  <img src="https://img.shields.io/badge/Linux-x86_64-FCC624" alt="Linux x86_64">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea44f" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/open%20source-community%20welcome-8250df" alt="Open source">
</p>

<p align="center">
  <a href="#download"><strong>Baixar para Windows, macOS e Linux</strong></a> ·
  <a href="#quick-start">Início rápido</a> ·
  <a href="#contributing">Contribuir</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-pt-BR.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

No aplicativo para desktop, use a barra lateral para alternar entre limpeza e conversão sem perder documentos ou resultados. O idioma e o tema seguem o sistema por padrão, e as escolhas manuais são salvas. A versão web oferece os mesmos 12 idiomas e exporta como TXT UTF-8, Word DOCX ou Markdown estruturado. Os arquivos ficam no navegador. Objetos específicos do Word podem ser simplificados e as fórmulas são mantidas como texto.

>  [v2.5.5 ? Compila??o original](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**Lançado:** v2.5.5 · **Downloads para desktop:** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Espaço Web:** [usar on-line](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio ajuda a transformar páginas copiadas, notas e rascunhos assistidos por IA em documentos editáveis sem nivelar sua estrutura útil. Ele limpa resíduos de apresentação, recupera títulos, listas, tabelas e expressões matemáticas suportadas e, em seguida, exporta arquivos DOCX ou UTF-8 TXT polidos.

- **Manter estrutura:** recupere títulos, citações, listas, tabelas, links e parágrafos em vez de tratar o documento como um fluxo de caracteres.
- **Mantenha as fórmulas editáveis:** detecte LaTeX com suporte, importe Word OMML com suporte e emita equações nativas Word OMML.
- **Mantenha a estrutura DOCX nativa:** abra documentos Word por meio de uma árvore canônica, preserve as células da tabela mescladas e limpe sem nivelar a fonte de volta ao texto.
- **Mantenha o controle local:** limpeza básica, visualização e exportação de trabalho no dispositivo; o refinamento opcional da IA ​​é explicitamente iniciado pelo usuário.
- **Mantenha a revisão informada:** inspecione o modo de texto ou o modo de visualização antes de exportar.

### Conversão de documentos no v2.5.0

A versão estável v2.5.0 separa a limpeza de texto da conversão que preserva a estrutura. O preset Agent-ready Markdown mantém instruções, blocos de código e caminhos sem reescrever o conteúdo nem enviá-lo a um serviço de IA. O espaço Web processa arquivos Markdown, TXT e DOCX de até 20 MiB localmente no navegador. [Use on-line](https://sirizhao.github.io/CleanText-Studio/) ou consulte as [instruções para executar a Web localmente](web/README.md). A conversão de DOC binário, a limpeza completa e o OMML compatível continuam disponíveis no desktop. Consulte a [matriz de conversão](docs/DOCUMENT_CONVERSION.md).

## ✨ Recursos

### Limpeza de texto AI para qualidade do documento

CleanText Studio é uma ferramenta de produtividade de escrita e formatação de documentos. Ele remove resíduos de formatação desnecessários de texto copiado e assistido por IA, preservando o significado. Tem como objetivo a qualidade de documentos, recuperação de estrutura e exportação.

- Remova marcadores Markdown, resíduos de ênfase, regras horizontais, fragmentos HTML copiados, emoji decorativos e rótulos de instruções fragmentados.
- Restaure parágrafos naturais com os modos compacto, seção inteligente ou preservação de todas as quebras de linha.
- Escolha como o texto de exibição, os links e os URLs independentes devem ser mantidos.

### Markdown limpeza

Remova Markdown apenas de apresentação, mantendo o conteúdo que um documento precisa: títulos, significado de ênfase, links, código e tabelas podem ser tratados de forma independente, em vez de por uma substituição global destrutiva.

### Refinamento de parágrafo

Escolha se os resumos curtos das fontes devem se tornar prosa compacta, permanecer separados em limites significativos ou reter cada quebra de parágrafo para revisão editorial.

## Mecanismo de recuperação de estrutura de documento

v2.1.0 transforma a saída protegida de limpeza em uma digitada `DocumentTree`.
Modo de texto, visualização de documentos, relatórios de estrutura e exportação DOCX consomem isso
mesma árvore, portanto tabelas e fórmulas não são detectadas novamente de forma independente por cada
caminho de saída.- Títulos e hierarquia
- Listas ordenadas e não ordenadas
- Citações e blocos de código
- Markdown tabelas e células limpas
- Parágrafos, links e execuções inline com reconhecimento de fonte
- IDs de nós estáveis, intervalos de origem, avisos de validação e metadados de fallback explícitos

Para entrada nativa DOCX, o adaptador de origem lê parágrafos, listas, hiperlinks,
tabelas, células mescladas, fórmulas e ordem do corpo diretamente no canônico
árvore. O texto DOCX não editado permanece ciente da estrutura durante a limpeza; editando o
a projeção do texto invalida a árvore de origem e volta ao normal
caminho de recuperação de texto. Word OMML é importado para a mesma fórmula AST usada por
Visualize e exporte DOCX, para que as equações suportadas possam percorrer
`Formula AST -> OMML -> Formula AST` sem ser tratado como texto simples.

As tabelas mescladas são representadas com extensões de linhas, extensões de colunas, âncoras de mesclagem e
células de continuação no AST canônico e no Preview. DOCX `w:gridSpan` e
`w:vMerge`, mais HTML `rowspan` e `colspan`, mapeiam para esse modelo compartilhado e são
restaurado durante a exportação Word.

O complexo dispositivo de regressão contém 33 títulos, 20 tabelas Markdown, 160
linhas de dados, 1.221 células de tabela incluindo cabeçalhos e 39 nós de fórmula. O
O portão de paridade v2.1.0 verifica as mesmas 20 tabelas, 180 linhas de tabela, 1.221 células e
39 equações OMML editáveis no DOCX gerado, com zero suportado LaTeX
resíduo. Expressões personalizadas não suportadas ou malformadas permanecem passíveis de revisão e são
relatado; CleanText Studio não reivindica cobertura completa de LaTeX.

### Títulos e listas

Use modos de preservação ou naturalização para manter uma hierarquia útil sem carregar marcadores Markdown acidentais em um documento profissional.

### Tabelas e cotações

As células da tabela Markdown recebem a mesma proteção de limpeza que a prosa normal, e as citações/blocos de código permanecem blocos distintos em vez de serem mesclados no texto circundante.

v2.1.0 adiciona suporte canônico a células mescladas. A visualização usa intervalos reais de linha/coluna,
e DOCX export grava mesclagens horizontais e verticais da mesma árvore.
Tabelas mescladas HTML são aceitas como entrada e convertidas para o mesmo canônico
representação.

### Suporte avançado a fórmulas

O tratamento de fórmulas é deliberadamente estrutural, em vez de uma coleção de substituições de texto de exibição.

- Detecte `$...$`, `$$...$$`, `\(...\)`, `\[...]` e candidatos de fórmula simples limitados em prosa, listas e células de tabela.
- Analise um subconjunto LaTeX seguro em um AST compartilhado pela visualização e exportação DOCX.
- Suporta frações, raízes indexadas, scripts, delimitadores, acentos, estilos comuns, símbolos gregos, funções, integrais, somas, produtos, limites e matrizes suportadas.
- Exporte fórmulas suportadas como editável Word OMML em vez de fonte visível LaTeX.
- Importação suportada de Word OMML para a fórmula AST em vez de perder equações nativas para nivelamento de texto.

**Limites de detecção.**

Os candidatos à fórmula são protegidos antes da limpeza normal. O detector rejeita URLs óbvios, caminhos Windows, texto semelhante a código e valores em dólares semelhantes a moeda para evitar transformar texto normal em equações.

**Normalização da fórmula.**

Problemas de espaçamento e delimitadores óbvios podem ser normalizados na execução da fórmula protegida. O texto fonte em torno de uma fórmula embutida permanece como texto comum e mantém sua pontuação.

**Word OMML.**

As fórmulas suportadas tornam-se elementos nativos do Office Math, como frações, raízes, scripts, acentos, delimitadores, matrizes e operadores n-ários. Eles devem permanecer editáveis ​​em Word.

**OMML importação.**Quando um DOCX já contém Office Math nativo, o adaptador preserva a fórmula
limites e analisa estruturas suportadas no AST compartilhado. Não compatível
OMML fica visível na projeção do texto, marcado com um aviso e nunca
silenciosamente substituído por uma equação parcial.

### Exportar e revisar

| Capacidade | O que você ganha |
| --- | --- |
| **DOCX exportação** | Títulos Word nativos, listas, tabelas e equações editáveis ​​suportadas. |
| **TXT exportação** | Uma transferência de texto UTF-8 limpa, sem objetos de documento rich. |
| **Markdown entrada** | Limpe a fonte Markdown/MD enquanto preserva a estrutura significativa. |
| **Modos de texto e visualização** | Revise o texto normalizado ou uma visualização orientada ao documento antes de exportar. |

### DOCX exportação

Use DOCX quando um destinatário precisar de um documento editável com títulos, listas, tabelas nativas e equações suportadas. O exportador relata limitações estruturais em vez de achatar silenciosamente um objeto reconhecido.

### TXT exportação

Use TXT para uma transferência portátil UTF-8. Ele retém a semântica de texto normalizada, mas intencionalmente não pode codificar tabelas Word nativas ou objetos OMML.

**Visualização antes da entrega.**

O modo de visualização renderiza o mesmo modelo de bloco e fórmula usado pela exportação. É uma superfície de revisão, não um mecanismo de reescrita separado.

### Privacidade em primeiro lugar

- Limpeza básica, visualização e exportação DOCX/TXT são realizadas localmente.
- O texto não é carregado apenas porque foi colado, limpo, visualizado ou exportado.
- O aprimoramento de IA é opcional e usa um provedor, endpoint, modelo e chave API escolhidos por você.
- As chaves API nunca são incluídas na configuração do documento exportado.

**Processamento local.**

A limpeza local não requer uma conta. O aplicativo não possui chave pública compartilhada e não carrega um documento como parte de uma colagem, visualização, limpeza ou exportação normal.

**Acesso à IA de propriedade do usuário.**

Quando o refinamento de IA é usado, o fornecedor selecionado recebe apenas o material exigido pela solicitação iniciada pelo usuário. Os termos do provedor e a política de compartilhamento da sua organização ainda se aplicam.

## Capturas de tela

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-light.png" alt="Browser workspace in Light appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/desktop-dark.png" alt="Desktop workspace in Dark appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/web-collapsed.png" alt="Browser workspace with collapsed navigation" width="48%">
</div>

<div align="center">
  <img src="assets/screenshots/v2.5.5/desktop-collapsed.png" alt="Desktop preview and collapsed navigation with the rules inspector open" width="48%">
  <img src="assets/screenshots/v2.5.5/web-dark.png" alt="Browser workspace in Dark appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/desktop-conversion.png" alt="Desktop Markdown to DOCX conversion" width="48%">
</div>

<div align="center">
  <img src="assets/screenshots/v2.5.5/desktop-about.png" alt="Desktop About and help" width="48%">
  <img src="assets/screenshots/v2.5.5/web-mobile.png" alt="Mobile browser workspace" width="48%">
  <img src="assets/screenshots/v2.5.5/web-about.png" alt="Browser About and help" width="48%">
</div>

Todas as capturas de tela são capturadas do aplicativo Qt real com conteúdo de amostra público. Eles não contêm chave API, caminho privado, janela do navegador ou maquete gerada.

<a id="download"></a>

## Baixar para Windows, macOS e Linux

CleanText Studio v2.5.5 oferece pacotes para Windows x64, macOS arm64 e Linux x86_64. Baixe os arquivos e consulte as notas e somas SHA256 no [GitHub Release v2.5.5](https://github.com/SiriZhao/CleanText-Studio/releases/latest).

**[Última versão](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

| Pacote | Melhor para | Notas |
| --- | --- | --- |
| **Windows Instalador** | Uso diário | Instalação por usuário, entrada no menu Iniciar e suporte para desinstalação. |
| **ZIP portátil** | Uma pasta independente | Extraia primeiro e depois execute o executável; nenhuma instalação Python separada. |
| **SHA256SUMS.txt** | Verificação de download | Compare o pacote baixado antes da instalação. |

> v2.5.5 é a versão estável oficial. Baixe o pacote da sua plataforma no GitHub Releases e verifique-o com o arquivo SHA256SUMS.txt incluído.

### Instalador

Escolha o instalador quando desejar integração normal com Windows, uma entrada no menu Iniciar e desinstalação por meio de Windows.

### Versão portátilEscolha o ZIP portátil quando quiser uma pasta independente. Extraia-o para um local gravável e mantenha os arquivos extraídos juntos.


Nomes de arquivos de lançamento publicados:

- `CleanText-Studio-v2.5.5-Windows-x64-Setup.exe`
- `CleanText-Studio-v2.5.5-Windows-x64-Portable.zip`
- `CleanText-Studio-v2.5.5-macOS-arm64.zip`
- `CleanText-Studio-v2.5.5-Linux-x86_64.tar.gz`
- `CleanText-Studio-v2.5.5-Web.zip`
- `CleanText-Studio-v2.5.5-Windows-x64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-macOS-arm64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-Linux-x86_64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-Web-SBOM.cdx.json`
- `SHA256SUMS.txt`

### Verifique um download

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## Início rápido

1. **Colar ou abrir texto.** Adicione texto copiado, Markdown, TXT ou um documento compatível.
2. **Escolha regras de limpeza.** Selecione uma predefinição e ajuste Markdown, links, parágrafos, títulos/listas, tabelas e opções de fórmulas.
3. **Processar e revisar.** Clique em **Limpar**, alterne entre os modos Texto e Visualização e inspecione o resultado.
4. **Exportar.** Escolha Word para estrutura de documento recuperada ou TXT para um arquivo de texto normalizado portátil.

### Importar texto

Cole diretamente no painel de origem ou abra a entrada de texto/documento compatível. Mantenha a fonte original ao trabalhar com material de arquivo, contratual ou de publicação.

### Selecionar regras

Comece com uma predefinição e depois altere apenas as configurações necessárias para o documento atual. As seleções de limpeza são valores estáveis ​​em vez de rótulos traduzidos.

### Revise o resultado

Use o modo Texto para inspecionar o texto normalizado e o modo Visualização para inspecionar títulos, listas, tabelas e fórmulas antes de confirmar uma exportação.

## Um breve exemplo de antes e depois

**Entrada**

```markdown
### **Research notes** ✨
---

Read the **draft** first.

- Keep the main conclusion
- Remove decorative labels

| Item | Value |
| --- | --- |
| Formula | \( E = mc^2 \) |

https://example.com/reference
```

**Resultado**

```text
Research notes

Read the draft first.

• Keep the main conclusion
• Remove decorative labels

The table and supported formula remain structured in Preview and DOCX export.
```

## Tabelas, fórmulas e exportação de Word

As tabelas Markdown tornam-se blocos de tabelas estruturados. O modo de visualização exibe uma tabela e a exportação DOCX grava uma tabela Word nativa com uma linha de cabeçalho e larguras sensíveis ao conteúdo.

Para fórmulas, CleanText Studio protege a matemática suportada enquanto a prosa circundante é limpa. A v2.1.0 melhora especificamente expressões incorporadas em prosa, listas e células de tabelas. A regressão dinâmica de opinião mapeia 172 nós matemáticos de origem para 172 nós de visualização e DOCX sem nós descartados, duplicados, movidos, marcadores de falha ou nós brutos LaTeX suportados.

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### Fluxo de trabalho da tabela

Revise os cabeçalhos, as células e o layout das tabelas no modo de visualização. O resultado DOCX é uma tabela nativa em vez de uma grade separadora Markdown colada.

### Fluxo de trabalho de fórmula

Mantenha as fórmulas em seu contexto textual. Para sintaxe suportada, exporte equações Word como OMML; para macros desconhecidas, revise o aviso de reserva de toda a fórmula antes da entrega.

## Refinamento opcional de IA (BYOK)

O refinamento da IA é opcional. A limpeza local não requer uma conta, uma conexão de rede ou uma chave API. Ao usar deliberadamente o refinamento de IA, você fornece sua própria configuração de provedor e chave API. DeepSeek e outros provedores expostos pela configuração instalada são apresentados na caixa de diálogo de configurações do AI; revise os termos de dados do fornecedor selecionado antes de enviar material confidencial.

### Configuração do provedor

Provedor, endpoint, modelo, estilo API e armazenamento de chaves são configurados no aplicativo. Os IDs técnicos permanecem independentes dos rótulos de exibição localizados.

### Fluxo de dados

O aplicativo não opera um proxy compartilhado API. Uma solicitação viaja apenas para o endpoint do provedor que você configura quando solicita explicitamente o refinamento de IA.

## Localização e temas

A IU da área de trabalho oferece suporte a chinês simplificado, chinês tradicional, inglês, japonês, coreano, espanhol, francês, alemão, português do Brasil, russo, árabe e hindi. As alterações de idioma ocorrem em tempo de execução e retêm a origem, o resultado, as seleções e o estado de desfazer. O árabe usa o layout RTL enquanto URLs, código e valores técnicos permanecem legíveis.

Os temas claros e escuros compartilham um sistema de componentes arredondado. O projeto não redistribui fontes Apple PingFang.

### Idiomas

Doze catálogos oficiais da UI são verificados quanto à integridade das chaves e consistência do texto em tempo de execução. A revisão das traduções pela comunidade é bem-vinda.

### Temas

As paletas claras e escuras usam as mesmas regras de cartão, foco, caixa de seleção e superfície de rolagem para que a hierarquia visual permaneça consistente.

## Requisitos do sistema

- Windows / macOS / Linux
- Um ambiente de desktop Windows, macOS ou Linux atualmente suportado
- Nenhum tempo de execução Python separado para pacotes de lançamento
- Internet apenas para downloads de GitHub, links externos ou uma solicitação de IA que você fizer explicitamente

Windows O SmartScreen pode alertar sobre uma nova compilação não assinada ou de baixa reputação. Baixe na página de versões do repositório, verifique a soma de verificação SHA256 e siga a política de instalação da sua organização.

### Uso off-line

Nenhuma conexão de rede é necessária para limpeza local, visualização ou exportação DOCX/TXT após a instalação.

## Executar a partir da fonte

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### Ambiente de desenvolvimento

Use Python 3.12 e os extras de desenvolvimento. As ferramentas de todas as plataformas do projeto são exercidas pelo CI em executores reais de Windows, macOS e Linux.

## Teste e construa

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\ruff check .
.\.venv\Scripts\mypy src/cleantext_studio
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python scripts/check_translations.py
.\.venv\Scripts\python scripts/audit_user_visible_strings.py
.\.venv\Scripts\pip-audit -r requirements.lock
.\.venv\Scripts\python scripts/verify_cleaning_freeze.py
.\scripts\build_windows.ps1
```

A compilação grava artefatos portáteis e de instalação, somas de verificação, um SBOM e
notas de lançamento para `dist/`. A saída da compilação não é confirmada intencionalmente.

### Portões de qualidade

Ruff, mypy, pytest, portões de cobertura de pacotes, verificações de tradução,
auditorias de string visíveis ao usuário, auditorias de dependência, verificações de captura de tela e
a limpeza da proteção contra congelamento é executada localmente e em CI. Uma mudança que afeta estável
a saída de limpeza deve explicar e testar esse impacto de compatibilidade.

## Arquitetura do projeto

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### Camada de apresentação

A interface do desktop, o sistema de tema e o serviço i18n renderizam dados e IDs de mensagens estáveis. A mudança de idioma ou tema não deve executar novamente a limpeza ou alterar o estado do documento.

### Camada principal

Limpadores, análise de fórmulas, manipulação de tabelas e exportadores consomem blocos de documentos estruturados. Essa separação evita que o trabalho da UI altere silenciosamente a semântica do conteúdo.

## Roteiro

### v1.5 – concluído

- UI multilíngue em tempo de execução
- Detecção de fórmula e exportação de Word OMML
- Tabelas nativas Word, exportação DOCX e empacotamento Windows

### Exploração futura

- Suporte Linux
- suporte macOS
- Sistema de plug-ins
- Mais provedores de IA opcionais

Os itens do roteiro não são promessas ou plataformas lançadas atualmente.

### Prioridades da comunidade

Relatórios de bugs de alta qualidade, revisão de tradução, melhorias na documentação e acessórios de exportação reproduzíveis são contribuições particularmente úteis.

## Limitações conhecidas

- Macros LaTeX personalizadas desconhecidas podem exigir um fallback de fórmula inteira legível em vez de equações Word nativas.
- A importação DOCX preserva a estrutura suportada, células mescladas e OMML, mas não pode preservar todos os layouts, objetos incorporados, configurações de página ou estilos originais de Word.
- Word OMML não suportado permanece visível e revisável, mas não é convertido silenciosamente em uma fórmula adivinhada.
- TXT não pode carregar tabelas Word nativas ou equações editáveis.
- A conversão entre Markdown, TXT e DOCX é compatível. Arquivos DOC binários são exclusivos do desktop e exigem LibreOffice local; a Web processa arquivos Markdown, TXT e DOCX de até 20 MiB.
- O pacote Windows x64 não é assinado. O ZIP para macOS arm64 não é assinado nem notarizado; o sistema operacional pode pedir confirmação na primeira abertura.

## Perguntas frequentes

**Preciso estar on-line?** Não. A limpeza local, a visualização e a exportação local funcionam off-line. A rede é necessária apenas para ações que você escolher, como refinamento de IA ou abertura de links externos.

### Meu texto é carregado automaticamente?

**Meu documento será carregado?** Não para processamento local normal. Uma solicitação de terceiros ocorre apenas quando você invoca explicitamente o refinamento de IA com seu próprio provedor.

### É necessária uma chave API?

**Preciso de uma chave API?** Não. Uma chave só é necessária para refinamento opcional de IA.

### Quais documentos são suportados?

**Por que a exportação de Word é recomendada?** DOCX preserva a hierarquia recuperada, tabelas nativas e equações editáveis ​​suportadas com mais fidelidade do que TXT.

### As equações são editáveis?

**As fórmulas são editáveis?** As fórmulas suportadas são exportadas como equações Word OMML. Verifique macros personalizadas desconhecidas antes de publicar um documento.

### Como posso mudar de idioma ou tema?

Use os controles de idioma e tema na interface do desktop. A alternância de tempo de execução mantém o documento atual e as opções de limpeza.

### Como posso contribuir?

**Como posso relatar um problema?** Use os modelos de problemas e inclua uma amostra mínima e não confidencial, além do resultado esperado.

## Contribuindo

Contribuições são bem-vindas: relatórios de bugs, correções específicas, testes, documentação, traduções e pesquisa de plataforma. Leia [CONTRIBUTING.md](CONTRIBUTING.md) antes de abrir uma solicitação pull e [SECURITY.md](SECURITY.md) antes de relatar uma vulnerabilidade.

Se CleanText Studio economizar seu tempo, uma **Estrela** ajudará outros desenvolvedores a descobri-lo e oferecerá suporte à manutenção contínua. ⭐

## Apresentação e material de lançamento

- [Por que CleanText Studio?](docs/showcase.md)
- [GitHub cópia de lançamento](docs/launch/github-launch.md)
- [Kit de lançamento de código aberto](docs/launch/README.md)
- [Glossário de tradução](docs/TRANSLATION_GLOSSARY.md)

## Licença

CleanText Studio está disponível sob [MIT License](LICENSE). Consulte [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) para avisos de dependência e fonte.

> A revisão comunitária desta tradução do README é bem-vinda.
