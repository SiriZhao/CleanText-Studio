<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Limpe textos copiados, transforme Markdown em documentos editáveis do Word e revise as alterações da IA no seu dispositivo.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="Status da CI"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Versão mais recente"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="Licença MIT"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>Abrir o espaço de trabalho na web</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Baixar para desktop</strong></a> · <a href="#primeiros-passos">Primeiros passos</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Versão estável · v3.5.0</strong></a> · <a href="docs/README.md">Guias e exemplos</a> · <a href="docs/release/v3.5.1.en.md"><strong>Prévia da v3.5.1</strong></a></p>

<!-- topic:product -->

Cole uma resposta de chat ou abra um arquivo Markdown, TXT ou DOCX. Compare a prévia com o original, confira os títulos, tabelas e equações e copie ou exporte o resultado. A limpeza e a conversão são locais e dispensam conta, chave de API e modelo.

![O espaço de trabalho Limpeza de texto na v3.5.0, com o texto original e a pré-visualização estruturada do documento](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## Nesta página

[Novidades](#novidades-da-v350) · [Teste uma tabela sem a linha separadora](#teste-uma-tabela-sem-a-linha-separadora) · [Espaços de trabalho](#espaços-de-trabalho) · [Tour pelo produto](#tour-pelo-produto) · [Desktop e web](#desktop-e-web) · [Download e instalação](#download-e-instalação) · [Primeiros passos](#primeiros-passos) · [CLI & MCP](#cli--mcp) · [Privacidade](#privacidade-e-prioridade-local) · [Arquitetura](#arquitetura) · [Qualidade](#qualidade-e-engenharia) · [FAQ](#perguntas-frequentes) · [Contribuir](#contribuir) · [Desenvolvedores](#para-desenvolvedores)

<!-- topic:whats-new -->

**[Prévia da v3.5.1](docs/release/v3.5.1.en.md)** · Ao exportar para o Word, as medidas com unidades permanecerão na frase.

## Novidades da v3.5.0

- O analisador de tabelas em Rust recupera a linha separadora nos casos compatíveis e preserva barras verticais em códigos e fórmulas. A conversão para Word preserva melhor células mescladas, links e formatação.
- No **AI Writing**, concentre-se em um painel ou compare as alterações lado a lado. No **Prompt Studio**, comece com uma tarefa e um modelo de prompt. Abra as variáveis e as ferramentas de revisão quando precisar.
- Converta arquivos em lote com `cts` ou conecte um cliente local com `cts-mcp`. Ambos usam o mesmo mecanismo de documentos do aplicativo para desktop.

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [Histórico de alterações](CHANGELOG.md) · [Guia do usuário (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## Teste uma tabela sem a linha separadora

Abra [field-notes.md](evaluation/showcase/field-notes.md?plain=1) na conversão de arquivos, exporte para DOCX e compare com [o documento do Word de exemplo](reports/showcase/automation/direct.docx?raw=1). A tabela tem três linhas e três colunas. O código `a|b` fica em uma única célula. As duas equações da tabela e o somatório abaixo dela são editáveis no Word.

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## Espaços de trabalho

### Limpeza de texto

Escolha como marcas de Markdown, emojis, rótulos de ação fragmentados, URLs soltas, quebras de parágrafo e matemática serão tratados. Compare original e resultado em texto ou na pré-visualização estruturada e copie ou exporte TXT, Markdown ou DOCX. `Ctrl + Enter` executa o processamento. A limpeza é determinística e não depende de serviço de IA.

### Conversão de arquivos

Nas duas versões, a fila de conversão aceita até 100 arquivos e mantém os rascunhos ao alternar entre eles. Converta entre Markdown, TXT e DOCX e confira a prévia e os avisos. O formato antigo `.doc` exige a versão para desktop e o LibreOffice instalado localmente. [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### Escrita com IA (AI Writing)

- **Ferramentas:** revisar, polir, encurtar, expandir, reescrever em um estilo, traduzir, corrigir idioma e instrução personalizada. Controles avançados definem intensidade, público, objetivo, tamanho e estrutura da saída por ferramenta.
- **Proteções:** títulos, listas, Markdown, tabelas e nomes podem ser fixados para que uma reescrita não os achate.
- **Seleção primeiro:** ative *Processar texto selecionado* para enviar apenas o que você destacou; a prévia da requisição mostra provedor, modelo e tamanho antes de confirmar.
- **Revisar, não sobrescrever:** os resultados chegam em um painel separado com visualizações Comparar e Diff; aceite ou rejeite alterações, aplique ao original ou exporte.
- **Estado que persiste:** rascunhos sobrevivem à troca de espaços de trabalho; o modo Foco e a barra leve compartilhada mantêm longas sessões legíveis.
- **Web e desktop:** edição, organização e exportação funcionam no navegador; configuração de modelos e inferência são recursos do desktop.

### Estúdio de prompts (Prompt Studio)

- **Biblioteca de ativos:** prompts, modelos, projetos, perfis, políticas, testes e fluxos de trabalho, com busca, favoritos, ordenação, importação e exportação de pacotes de ativos.
- **Construção estruturada:** comece por um objetivo e deixe o construtor rápido montar as seções Objetivo, Fluxo, Requisitos e Critérios de aceite; 13 tipos de variável preenchem os espaços na montagem.
- **90 modelos em nove categorias:** código (implementar recurso, corrigir bug, revisar arquitetura, refatorar, testes, revisão de código), pesquisa (revisão de literatura, artigo com tese, resposta a revisores, revisão de método), delegação multiagente, tarefas de desenvolvimento no estilo Codex e Claude Code, geração de imagens, otimização de tokens, assistentes gerais e modelos personalizados. Os modelos preparam instruções para agentes de código externos; o aplicativo não chama, não controla e não possui integração oficial com Codex, Claude Code ou qualquer agente.
- **Anexos e contexto:** anexe textos ou arquivos com intervalos de linhas selecionados e contexto do projeto para controlar exatamente o que vai ao modelo.
- **Orçamento de tokens:** padrão de 8192, estimativa durante a montagem, repartição por seção e avisos escalonados acima do orçamento.
- **Portões de qualidade:** a revisão estática lista problemas e corrige com um clique; asserções (`contains:`, `json`, `maxLength:`), entradas de teste, temperatura e comparação com um segundo modelo validam a montagem.
- **Versões e reaproveitamento:** histórico de revisões com diff por campo e restauração; perfis, políticas e nós de fluxo guardam as convenções do time.
- **Montagem determinística em qualquer cliente:** montagem, exportação e asserções rodam na web e no desktop; comparação com segundo modelo e inferência ao vivo exigem o desktop.

### Configurações e gerenciamento de modelos

- **Aparência:** tema sistema/claro/escuro e doze idiomas de interface (árabe com layout RTL).
- **IA e modelos (desktop):** No desktop, baixe separadamente o Qwen3.5-2B ou Qwen3.5-4B (GGUF) e o ambiente de execução llama.cpp. Os modelos rodam na CPU. As configurações recomendam um modelo para seu equipamento.
- **Provedores (desktop):** configuração BYOK de OpenAI, DeepSeek, Anthropic, Gemini ou endpoints compatíveis com OpenAI, com chaves no cofre do sistema.
- A configuração de rede da IA controla os downloads de modelos e do ambiente de execução e as solicitações à nuvem. A verificação de atualizações tem um controle separado.
- **Armazenamento:** exportação e importação do backup do espaço de trabalho e limpeza de cache.
- **Sobre e atualizações:** versão, notas da versão, canal de atualização (estável/beta) e verificação manual.

<!-- topic:showcase -->

## Tour pelo produto

Telas da versão web em inglês. O aplicativo para desktop usa a mesma interface.

| Escrita com IA | Estúdio de prompts |
| --- | --- |
| ![Espaço de trabalho da AI Writing com ferramentas de revisar, polir, encurtar, expandir e reescrever](assets/screenshots/current/v3-ai-writing.png) | ![Tarefa, seções e versão salva no Prompt Studio](assets/screenshots/current/v3-prompt-studio.png) |

| Revisar um parágrafo no AI Writing | Limpeza de texto, tema escuro |
| --- | --- |
| ![Revisão e seleção de alterações palavra por palavra no AI Writing](assets/screenshots/current/v3-ai-writing-dark.png) | ![Espaço de Limpeza de texto no tema escuro](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>Mais telas: conversão, configurações, celular, direita-para-esquerda</summary>

![Espaço de conversão de arquivos com o original e a pré-visualização do documento](assets/screenshots/current/v3-conversion.png)

![Espaço de configurações com opções de aparência e idioma](assets/screenshots/current/v3-settings.png)

![Configurações da web explicando que os modelos exigem o aplicativo para desktop](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![Espaço de trabalho web em uma janela de celular](assets/screenshots/current/v3-mobile.png)

![Interface em árabe da direita para a esquerda em uma janela de celular](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## Desktop e web

| Recurso | Desktop | Web |
| --- | --- | --- |
| Limpeza de texto com regras e pré-visualização | Sim | Sim |
| Entrada e saída de Markdown, TXT e DOCX | Sim | Sim |
| `.doc` binário clássico | Sim, com LibreOffice local | Não |
| Vários arquivos | Fila de arquivos (100) | Fila de arquivos (100) |
| Limite de tamanho por arquivo | 20 MiB | 20 MiB |
| Tabelas do Word e células mescladas | Tabelas nativas e mesclagens suportadas | Estruturas importadas podem ser normalizadas |
| Equações do Word | OMML suportado continua editável na exportação | 3.5 aceita parte do OMML e preserva o restante como texto com aviso |
| Escrita com IA: edição, rascunhos, diff, exportação | Sim | Sim |
| Escrita com IA: execução de modelos | Sim, com seu modelo ou provedor | Não |
| Prompt Studio: autoria e montagem determinística | Sim | Sim |
| Teste de prompts com segundo modelo, inferência ao vivo | Sim | Não |
| Download e gerenciamento de modelos locais | Sim | Não |
| Configuração de provedor em nuvem (BYOK) | Sim | Não |
| Dados do espaço de trabalho | Armazenamento local do aplicativo, sobrevivem à reinstalação (verificado) | Armazenamento do navegador neste dispositivo |
| Área de transferência e diálogos nativos de arquivo | Sim | Permissões do navegador se aplicam |
| Verificação de atualizações e canais | GitHub Releases · stable / beta | `version.json` |
| Idiomas e temas | 12; claro, escuro, sistema | 12; claro, escuro, sistema |

O navegador processa os arquivos localmente, até 20 MiB cada. Você pode editar rascunhos, comparar revisões e montar prompts. Use a versão para desktop para executar um modelo local ou confirmar o envio ao provedor escolhido.

<!-- topic:download -->

## Download e instalação

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [Versão mais recente](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| Plataforma | Asset | Instalação |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | Execute o Setup; escolha por usuário ou para todos; desinstale pelas configurações do Windows |
| macOS Apple Silicon (arm64) | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | Abra o DMG e arraste o aplicativo para Aplicativos; para remover, apague-o |
| Linux x86_64 (Ubuntu 24.04) | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`; remova pelo gerenciador de pacotes |
| Arquivo web offline | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | Extraia o ZIP e disponibilize os arquivos via HTTP local em `/CleanText-Studio/`. |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Os pacotes do Windows não são assinados. O pacote do macOS tem assinatura ad hoc e não passou pela notarização, então o sistema pode exibir um alerta de segurança. Confirme que o download veio da página oficial e verifique o checksum; não desative as proteções do sistema. Na primeira execução, libere o acesso à rede apenas se você pretende baixar um modelo ou usar um provedor em nuvem.

Confira a integridade com o [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) da mesma versão. No Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

O hash confirma que o arquivo bate com o checksum publicado; isso não é assinatura de código. Veja o [guia de lançamento e compilação](docs/RELEASE.md).

<!-- topic:getting-started -->

## Primeiros passos

### Experimente no navegador

1. Abra o [espaço de trabalho web do CleanText Studio](https://sirizhao.github.io/CleanText-Studio/). Sem conta e sem chave de API.
2. Na barra lateral, escolha **Limpeza de texto** ou **Conversão de arquivos**.
3. Cole um texto ou abra um arquivo Markdown, TXT ou DOCX de até 20 MiB.
4. Clique em **Limpar** ou **Converter documento**, examine a pré-visualização e os diagnósticos e copie ou baixe.

Os nomes em negrito são os rótulos reais da interface; o aplicativo oferece doze idiomas.

### Limpe um texto copiado de uma ferramenta de IA

Abra a **Limpeza de texto**, cole o rascunho, escolha as regras adequadas à origem e execute a limpeza. Confira títulos, listas, URLs e fórmulas na pré-visualização e então copie ou exporte. Guarde o original até revisar a exportação.

### Transforme Markdown em um arquivo Word editável

Na **Conversão de arquivos**, adicione um `.md`, defina o destino como DOCX, escolha um preset de estrutura e converta. Revise o resumo e os avisos, exporte e abra o resultado no Word; se algo foi simplificado, o diagnóstico reporta tabelas e equações.

### Revisar um parágrafo no AI Writing

Envie o parágrafo selecionado para o AI Writing. No navegador, crie uma revisão a partir do original e edite o resultado. No desktop, você também pode pedir uma correção ao modelo. Na comparação de diferenças, escolha quais alterações aplicar ao original.

### Monte um prompt no Estúdio de prompts

Descreva a tarefa, escolha um modelo de prompt e crie sua instrução. Confira a prévia e execute a análise estática. Salve uma versão com `Ctrl+S` ou `⌘S` para compará-la ou restaurá-la pelo histórico.

### Prepare contexto para fluxos com agentes

Use o preset **Markdown para agentes de IA** na conversão de arquivos para reorganizar passos numerados preservando cercas de código, caminhos e instruções, e cole o resultado no seu agente de código. O preset é determinístico; ele não chama nem controla nenhum agente.

### Configure um modelo (desktop)

Abra **Configurações e sobre → IA e modelos** para baixar um Qwen3.5 local (com recomendação consciente do seu hardware) ou **Provedores** para adicionar sua própria chave OpenAI, DeepSeek, Anthropic, Gemini ou compatível com OpenAI. O interruptor de rede vale para os dois caminhos.

### CLI & MCP

Instale o wheel da sua plataforma em um ambiente virtual Python 3.12. Adicione o extra `mcp` para usar o servidor local. O instalador para desktop não inclui esses comandos no PATH. Execute o exemplo na raiz do repositório com um nome de saída novo.

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## Para quem é

| Se você é… | Tarefa típica | Próximo passo útil |
| --- | --- | --- |
| iniciante em ferramentas de documentos | remover quebras estranhas de texto copiado | colar, inspecionar a pré-visualização e copiar o resultado conferido |
| estudante | organizar anotações e material de estudo | preservar títulos e listas e exportar um DOCX editável |
| pesquisador | levar fórmulas e tabelas suportadas para o Word | converter no desktop e revisar o diagnóstico de fórmulas/tabelas |
| profissional de escritório | limpar atas e relatórios | abrir TXT, Markdown ou DOCX e exportar após conferir a estrutura |
| escritor ou editor | migrar rascunhos entre formatos comuns | comparar a pré-visualização antes de compartilhar a exportação |
| editor com IA | revisar ou reescrever um parágrafo com segurança | olhar o diff e aceitar alterações seletivamente |
| engenheiro de prompts | criar e testar um prompt reaproveitável | rodar revisão estática e asserções antes de enviar |
| usuário de agentes de código | preparar instruções e contexto do projeto | exportar o Markdown para agentes e conferir código e caminhos |
| desenvolvedor | organizar especificações e notas do repositório | manter títulos, links, listas e blocos de código legíveis |
| usuário de modelos locais | revisar sem enviar o texto para fora | Usar o Qwen3.5 offline após baixar o modelo e o ambiente de execução |

<!-- topic:conversion -->

## Matriz de formatos

Cada origem suportada converte para os destinos listados no cliente indicado. O `.doc` binário é um formato Word mais antigo; não é outro nome para DOCX.

| Origem | Destinos no desktop | Destinos na web | Observações |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Analisado para pré-visualização estruturada e exportação |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | O reconhecimento de estrutura depende do conteúdo e do preset |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | A importação pelo navegador pode simplificar objetos do Word |
| `.doc` binário | Markdown, TXT, DOCX com LibreOffice local | Não suportado | Exige instalação local separada do LibreOffice |

A conversão no desktop usa uma árvore de documento estruturada. Ela pode preservar tabelas nativas, mesclagens suportadas e equações reconhecidas; cabeçalhos, rodapés, caixas de texto, comentários, campos, notas de rodapé, imagens, layouts de tabela complexos ou fórmulas não suportadas podem não sobreviver ao ciclo completo. Nenhum par de formatos garante conversão pixel-idêntica.

<!-- topic:examples -->

## Exemplos na prática

O preset determinístico para agentes reorganiza passos numerados reconhecíveis sem reescrever o sentido:

```text
1. Objetivo do projeto
Descreva o público e o escopo.
2. Restrições
Mantenha os arquivos-fonte inalterados.
```

```markdown
# Objetivo do projeto
Descreva o público e o escopo.
## Restrições
Mantenha os arquivos-fonte inalterados.
```

No Estúdio de prompts, o modelo *Corrigir um bug* monta Objetivo, Fluxo, Requisitos e Critérios de aceite a partir das suas variáveis, anexa o trecho de código selecionado, informa a estimativa de tokens contra o orçamento e roda asserções como `contains:passos de reprodução` antes do envio.

<!-- topic:privacy -->

## Privacidade e prioridade local

- **Roda no seu dispositivo por padrão:** limpeza, pré-visualização estruturada, conversão, montagem determinística de prompts, revisão estática e exportações dispensam conta, chave e rede.
- **O navegador guarda o arquivo no navegador:** o worker web processa localmente o arquivo escolhido; o fluxo não envia conteúdo. Carregar a página hospedada ainda contata o host dela.
- Confira o provedor, o modelo e o conteúdo selecionado antes de confirmar o envio à nuvem. O prompt pode incluir trechos que você selecionou nos anexos.
- **As chaves ficam no sistema:** chaves de API vão para o cofre de credenciais do sistema operacional onde há suporte, ou vivem apenas na sessão atual. Nunca são gravadas no JSON de configurações.
- **O que os provedores em nuvem retêm** segue os termos e as políticas de privacidade deles; a varredura de conteúdo sensível é assistida, então revise o texto antes de enviar.
- **Modelos locais** fazem inferência na sua máquina; os pesos são baixados separadamente, verificados por SHA-256 fixo e permanecem sob os termos Apache-2.0 respectivos.
- **Os dados ficam locais:** os dados do espaço de trabalho no desktop persistem no armazenamento do aplicativo (verificado através de reinstalação) e, na web, no armazenamento deste navegador. Sem telemetria, sem conta CleanText Studio.

Leia também [privacidade](docs/PRIVACY.md), [tratamento de dados pela IA](docs/AI_PRIVACY.md) e [configuração de API](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Arquitetura

O diagrama e os resultados dos testes se referem à [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0).

As duas versões compartilham a interface React e TypeScript. O Tauri 2 se comunica com o mecanismo Python por JSON Lines. No navegador, os workers executam o analisador de tabelas em Rust via WebAssembly. A CLI e o servidor MCP usam a biblioteca nativa. [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[Interface React do espaço de trabalho<br/>TypeScript + Vite] --> SHELL{Invólucro de execução}
    SHELL -->|desktop| TAURI[Host Rust do Tauri 2]
    TAURI -->|JSON Lines| SIDECAR[Sidecar Python 3.12<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|web| WORKERS[Web Workers<br/>limpeza e conversão no navegador]
    SIDECAR --> MODELS[Modelos locais via llama.cpp<br/>GGUF com SHA-256 fixo]
    SIDECAR --> CLOUD[Provedores BYOK<br/>OpenAI · DeepSeek · Anthropic · Gemini · compatíveis]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 interface React, workers TypeScript, localização
web/src-tauri/           host desktop Rust/Tauri 2
web/src-tauri/python/    ponte JSON Lines para o sidecar Python
src/cleantext_studio/    motor Python: cleaners, document, math, intelligence, llm
engine/                  Rust · cts-structure · WASM
evaluation/              casos determinísticos do Prompt Studio
```

O aplicativo desktop legado em PySide6 (`python -m cleantext_studio.main`) é a versão histórica 2.x, mantida para cobertura de regressão do núcleo. Ele não é o ponto de entrada do desktop v3.5.0.

<!-- topic:quality -->

## Qualidade e engenharia

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Avaliação determinística do Prompt Studio: 152 de 152 casos (`evaluation/intelligence_cases.json`). Ela mede o comportamento das regras, não a qualidade de saída de modelos reais.
- Doze catálogos de tradução com 929 chaves; consistência do idioma da interface, auditoria de strings visíveis ao usuário, limpeza de comportamento congelado e segurança de dependências rodam na CI.
- A página da versão inclui relatórios de instalação para Windows, macOS e Linux, um manifesto de compilação por plataforma, somas SHA-256 e um inventário dos componentes da versão web.

<!-- topic:faq -->

## Perguntas frequentes

**Preciso obrigatoriamente de um modelo ou de uma chave de API?**

Não. Limpeza, conversão, pré-visualização e exportação são locais e determinísticos; apenas a inferência com IA exige um modelo local ou sua chave em nuvem.

**A versão web envia meus documentos para algum servidor?**

O conteúdo não é enviado: o processamento ocorre no worker do navegador. Carregar a página hospedada, porém, contata o GitHub Pages; para operação totalmente offline, use o desktop ou o arquivo web baixado.

**A conversão web é igual à do desktop?**

As duas versões exportam equações compatíveis como objetos editáveis do Word. A versão web oferece suporte a parte do OMML e mantém as demais expressões em texto com um aviso. Confira documentos complexos na versão para desktop.

**Por que o documento Word exportado ficou diferente do esperado?**

O Word pode conter layout e objetos que o Markdown ou o conversor não representam. Revise o diagnóstico e as [notas de formato](docs/DOCUMENT_CONVERSION.md) e abra a exportação em um editor DOCX.

**Por que o sistema avisa sobre o instalador?**

Os pacotes do Windows não são assinados e o pacote do macOS tem assinatura ad hoc, sem notarização. Baixe da página oficial, verifique o checksum e siga as orientações do sistema sem desativar proteções.

**Como troco idioma e tema e recebo atualizações?**

Em **Configurações e sobre** ficam o tema (sistema/claro/escuro) e os doze idiomas; as verificações de atualização no desktop seguem o canal estável ou beta e apontam o asset da plataforma com seu checksum.

<!-- topic:contribute -->

## Contribuir

Você não precisa escrever código para ajudar. Experimente um fluxo, conte um caso de uso real, relate um problema reproduzível ou aponte uma tradução que soa estranha — documentação e localização também são contribuições.

1. Consulte as [issues](https://github.com/SiriZhao/CleanText-Studio/issues) e pull requests existentes; discuta mudanças maiores antes de começá-las.
2. Para erros, informe versão do aplicativo, sistema operacional, passos de reprodução e resultado esperado versus obtido no [modelo de bug report](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml).
3. Melhorias de tradução seguem o [guia de tradução](docs/TRANSLATION_GUIDE.md) e o [glossário](docs/TRANSLATION_GLOSSARY.md); mantenha nomes de produto, formatos, comandos e URLs inalterados.
4. Consulte o [guia de contribuição](CONTRIBUTING.md) para corrigir documentos, traduções e exemplos.

Não anexe documentos privados, chaves de API, informações pessoais ou logs sem redação a issues públicas. Reporte vulnerabilidades de segurança em particular por [SECURITY.md](SECURITY.md). Uma [estrela no GitHub](https://github.com/SiriZhao/CleanText-Studio) ajuda outras pessoas a descobrirem o projeto.

<!-- topic:developer -->

## Para desenvolvedores

> Execute os comandos abaixo no [código-fonte da v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0). Esta branch reúne downloads, guias e exemplos. O desenvolvimento continua em outro repositório. Os direitos concedidos pela licença MIT permanecem em vigor. [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

O aplicativo desktop lançado é Tauri 2 (Rust) hospedando o espaço de trabalho React/TypeScript com um sidecar Python 3.12 em JSON Lines. A CI fixa Node.js 24.14.0 e Rust stable.

Desenvolvimento web, a partir de `web/`:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # servidor de desenvolvimento Vite, modo web
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desenvolvimento desktop, primeiro na raiz do repositório e depois em `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # compilação nativa para o seu SO
npm run tauri:dev                    # executa o aplicativo desktop
npm run tauri:build                  # empacota os instaladores
```

As compilações desktop para Windows usam WebView2 e MSVC; o instalador exige Inno Setup. As verificações centrais são `ruff check .`, `mypy src` e `python -m pytest`; a CI soma os portões de localização, limpeza congelada, regressão de conversão, segurança de dependências e empacotamento por plataforma. O aplicativo legado em PySide6 (`python -m cleantext_studio.main`) continua disponível para regressão do núcleo, não como entrada do produto v3.5.0.

<!-- topic:limitations -->

## Limites conhecidos

- A conversão estruturada não garante idas e voltas sem perda nem pixel-idênticas; revise o diagnóstico e abra exportações importantes no aplicativo de destino.
- A conversão de `.doc` no desktop exige LibreOffice instalado localmente.
- Apenas fórmulas suportadas viram equações editáveis do Word; expressões malformadas ou sem suporte pedem revisão.
- As requisições à nuvem dependem da disponibilidade, dos termos e dos custos do seu provedor.
- Os pacotes do Windows não são assinados; o pacote do macOS tem assinatura ad hoc e sem notarização.
- A avaliação determinística do Prompt Studio mede o comportamento das regras, não a qualidade da saída de modelos reais.

<!-- topic:license -->

## Informações do projeto

O CleanText Studio é distribuído sob a [Licença MIT](LICENSE). Veja o histórico no [changelog](CHANGELOG.md), reporte vulnerabilidades pela [política de segurança](SECURITY.md), confira atribuições em [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) e [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) e os builds publicados no [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases). Os pesos dos modelos são licenciados Apache-2.0 e baixados à parte. Mantenedor: SiriZhao. Relatos de erros objetivos, melhorias de documentação e contribuições de localização são bem-vindas.
