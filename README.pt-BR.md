<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Um espaço de trabalho local e de código aberto para textos, documentos, escrita com IA e engenharia de prompts.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="Status da CI"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Versão mais recente"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/SiriZhao/CleanText-Studio" alt="Licença MIT"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Abrir o espaço de trabalho na web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Baixar para desktop</a> · <a href="docs/USER_GUIDE.md">Guia do usuário</a></p>

<!-- release:begin -->
**CleanText Studio v3.1.0-rc.1 candidato**

Recupere tabelas sem separador e exporte fórmulas compatíveis como equações editáveis no Word. O código-fonte inclui um analisador compartilhado em Rust/WASM, CLI e servidor MCP local. Os downloads são da v3.0.0.

[CLI / MCP](docs/AUTOMATION.md) · [Showcase](docs/showcase.md) · [Rust / WASM](docs/architecture/structure-core.md)

**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [Versão mais recente](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->

![O espaço de trabalho Limpeza de texto na v3.0.0, com o texto original e a pré-visualização estruturada do documento](assets/screenshots/current/v3-cleanup-light.png)

O CleanText Studio transforma textos colados e documentos de trabalho em Markdown, TXT e Word limpos e estruturados — e vai além do que um limpador comum faz. Cinco espaços de trabalho interligados rodam no seu dispositivo: **Limpeza de texto** com controle de regras e comparação lado a lado, **Conversão de arquivos** que preserva tabelas e fórmulas do Word, **Escrita com IA (AI Writing)** com revisão, polimento, reescrita e conferência por diff, **Estúdio de prompts (Prompt Studio)** para criar, testar e versionar prompts estruturados e **Configurações e sobre** para modelos, provedores, idiomas, temas, armazenamento e atualizações.

Requisições à nuvem acontecem apenas quando você configura seu próprio provedor e confirma cada envio. Os fluxos principais não exigem conta, chave de API nem download de modelo.

[**TESTE NO NAVEGADOR**](https://sirizhao.github.io/CleanText-Studio/) · [**BAIXE O APLICATIVO PARA DESKTOP**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Leia o guia do usuário](docs/USER_GUIDE.md)

Se o CleanText Studio ajuda no seu trabalho, [dê uma estrela ao projeto](https://github.com/SiriZhao/CleanText-Studio) para que outras pessoas o encontrem.

<!-- topic:toc -->

## Nesta página

[Novidades](#novidades-da-v300) · [Espaços de trabalho](#espaços-de-trabalho) · [Tour pelo produto](#tour-pelo-produto) · [Desktop e web](#desktop-e-web) · [Download e instalação](#download-e-instalação) · [Primeiros passos](#primeiros-passos) · [Privacidade](#privacidade-e-prioridade-local) · [Arquitetura](#arquitetura) · [Qualidade](#qualidade-e-engenharia) · [FAQ](#perguntas-frequentes) · [Contribuir](#contribuir) · [Desenvolvedores](#para-desenvolvedores)

<!-- topic:whats-new -->

## Novidades da v3.0.0

A v3.0.0 constrói o produto de escrita com IA e engenharia de prompts sobre a estrutura de espaço de trabalho introduzida na 2.5.5. Adições verificadas:

- **Escrita com IA (AI Writing)** — revisar, polir, encurtar, expandir, reescrever em um estilo, traduzir e instruções personalizadas, com controles por ferramenta, proteções de conteúdo, processamento apenas da seleção e conferência em diff antes de qualquer alteração chegar ao seu texto.
- **Estúdio de prompts (Prompt Studio)** — uma bancada estruturada de prompts: 90 modelos prontos em nove categorias, seções e variáveis, anexos com trechos selecionados, orçamento de tokens, revisão estática, asserções, comparação com um segundo modelo, revisões e importação/exportação de ativos.
- **Gerenciamento de modelos locais** — recomendações conscientes do hardware, download dos GGUF Qwen3.5-2B e Qwen3.5-4B com SHA-256 fixo verificado, progresso e cancelamento, diretório de armazenamento escolhível e inferência pelo runtime llama.cpp incluído.
- **Provedores em nuvem, BYOK** — OpenAI, DeepSeek, Anthropic, Gemini e qualquer endpoint compatível com OpenAI. As chaves ficam no cofre de credenciais do sistema operacional ou apenas na sessão atual, nunca em arquivos de configuração.
- **Um interruptor para todo o acesso à rede** — desligar a opção de rede encerra downloads de modelos e todas as requisições à nuvem.
- **Canais de atualização** — estável e beta, conferindo o GitHub Releases com o asset da plataforma e o checksum correspondentes.
- **Uma interface mais leve** — a barra fina de largura compartilhada entre painéis redimensionáveis, rascunhos preservados ao trocar de espaço de trabalho e dados do Prompt Studio que sobrevivem à reinstalação (verificado nas evidências de aceite do Windows).
- **Lançamento para três plataformas** — instalador Windows x64, DMG para macOS arm64 e DEB para Linux x86_64, além do arquivo web offline; cada pacote traz o manifesto de compilação e recebe aceite nativo de instalação, inicialização, atualização e desinstalação na CI.

<!-- topic:why -->

## Por que assim

Texto copiado do navegador, de um chat ou de uma ferramenta de IA chega com quebras quebradas, marcas de Markdown indevidas e listas inconsistentes. No Word, um título, uma célula de tabela ou uma equação é mais do que uma sequência de caracteres, e um simples localizar-e-substituir não distingue estrutura útil de ruído de formatação. O CleanText Studio modela o documento: títulos, listas, tabelas, links, código e fórmulas suportadas permanecem visíveis na pré-visualização, sobrevivem à conversão quando o formato permite e saem como tabelas nativas do Word e equações OMML editáveis.

A mesma visão estruturada atravessa o trabalho com IA: as solicitações de escrita mostram o que será enviado e devolvem o resultado como diff revisável. Os prompts são montados a partir de seções, variáveis e contexto selecionado, com um orçamento de tokens sempre à vista. Nada sai do dispositivo a menos que você configure um provedor e confirme a requisição.

<!-- topic:features -->

## Espaços de trabalho

### Limpeza de texto

Escolha como marcas de Markdown, emojis, rótulos de ação fragmentados, URLs soltas, quebras de parágrafo e matemática serão tratados. Compare original e resultado em texto ou na pré-visualização estruturada e copie ou exporte TXT, Markdown ou DOCX. `Ctrl + Enter` executa o processamento. A limpeza é determinística e não depende de serviço de IA.

### Conversão de arquivos

Markdown, TXT e DOCX convertem em todas as direções nos dois clientes. O desktop acrescenta fila de arquivos, `.doc` binário clássico por meio de uma ponte com o LibreOffice local, tabelas nativas do Word com células mescladas suportadas e equações reconhecidas (estilo LaTeX ou OMML) exportadas como equações editáveis do Word. O diagnóstico sinaliza conteúdo que pode exigir revisão; a conversão nunca promete layout pixel-idêntico. Detalhes no [guia de conversão](docs/DOCUMENT_CONVERSION.md).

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
- **IA e modelos (desktop):** catálogo e download de modelos locais, progresso e cancelamento, diretório de armazenamento e modelo padrão; inferência pelo llama.cpp incluído.
- **Provedores (desktop):** configuração BYOK de OpenAI, DeepSeek, Anthropic, Gemini ou endpoints compatíveis com OpenAI, com chaves no cofre do sistema.
- **Privacidade:** interruptor-mestre de rede e notas sobre os limites de dados.
- **Armazenamento:** exportação e importação do backup do espaço de trabalho e limpeza de cache.
- **Sobre e atualizações:** versão, notas da versão, canal de atualização (estável/beta) e verificação manual.

<!-- topic:showcase -->

## Tour pelo produto

Capturas do espaço de trabalho v3.0.0 já lançado (compilação web; o aplicativo desktop usa a mesma interface).

| Escrita com IA | Estúdio de prompts |
| --- | --- |
| ![Espaço de trabalho da AI Writing com ferramentas de revisar, polir, encurtar, expandir e reescrever](assets/screenshots/current/v3-ai-writing.png) | ![Biblioteca de ativos do Prompt Studio com seções estruturadas, orçamento de tokens e temperatura](assets/screenshots/current/v3-prompt-studio.png) |

| Gerenciamento de modelos | Limpeza de texto, tema escuro |
| --- | --- |
| ![Gerenciamento de modelos com download de modelos locais e configuração de provedores](assets/screenshots/current/v3-model-settings.png) | ![Espaço de Limpeza de texto no tema escuro](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>Mais telas: conversão, configurações, celular, direita-para-esquerda</summary>

![Espaço de conversão de arquivos com o original e a pré-visualização do documento](assets/screenshots/current/v3-conversion.png)

![Espaço de configurações com opções de aparência e idioma](assets/screenshots/current/v3-settings.png)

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
| Vários arquivos | Fila de arquivos | Um arquivo por vez |
| Limite de tamanho por arquivo | Depende dos recursos do sistema | 20 MiB |
| Tabelas do Word e células mescladas | Tabelas nativas e mesclagens suportadas | Estruturas importadas podem ser normalizadas |
| Equações do Word | OMML suportado continua editável na exportação | 3.1 RC aceita parte do OMML e preserva o restante como texto com aviso |
| Escrita com IA: edição, rascunhos, diff, exportação | Sim | Sim |
| Escrita com IA: execução de modelos | Sim, com seu modelo ou provedor | Não |
| Prompt Studio: autoria e montagem determinística | Sim | Sim |
| Teste de prompts com segundo modelo, inferência ao vivo | Sim | Não |
| Download e gerenciamento de modelos locais | Sim | Não |
| Configuração de provedor em nuvem (BYOK) | Sim | Não |
| Dados do espaço de trabalho | Armazenamento local do aplicativo, sobrevivem à reinstalação (verificado) | Armazenamento do navegador neste dispositivo |
| Área de transferência e diálogos nativos de arquivo | Sim | Permissões do navegador se aplicam |
| Verificação de atualizações e canais | Sim | Implantado pelo mantenedor |
| Idiomas e temas | 12; claro, escuro, sistema | 12; claro, escuro, sistema |

O cliente web é um aplicativo estático: seu worker processa o arquivo selecionado dentro do navegador, e o fluxo de limpeza e conversão não envia conteúdo para fora. Carregar a página hospedada ainda contata o host dela, e o funcionamento offline não é garantido. Prefira a web para uma tarefa rápida com um arquivo; prefira o desktop para filas, `.doc` clássico, maior fidelidade em Word, modelos e inferência.

<!-- topic:download -->

## Download e instalação

A [versão v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) traz apenas instaladores padrão:

| Plataforma | Asset | Instalação |
| --- | --- | --- |
| Windows x64 | `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe` | Execute o Setup; escolha por usuário ou para todos; desinstale pelas configurações do Windows |
| macOS Apple Silicon (arm64) | `CleanText-Studio-v3.0.0-macOS-arm64.dmg` | Abra o DMG e arraste o aplicativo para Aplicativos; para remover, apague-o |
| Linux x86_64 (Ubuntu 24.04) | `CleanText-Studio-v3.0.0-Linux-x86_64.deb` | `sudo apt install ./CleanText-Studio-v3.0.0-Linux-x86_64.deb`; remova pelo gerenciador de pacotes |
| Arquivo web offline | `CleanText-Studio-v3.0.0-Web.zip` | Extraia e sirva os arquivos estáticos localmente |

A partir da v3.0.0, o lançamento para desktop não inclui mais os pacotes ZIP portátil, ZIP para macOS ou tar.gz para Linux; versões antigas permanecem no [histórico de lançamentos](https://github.com/SiriZhao/CleanText-Studio/releases). Cada pacote traz um `BUILD_MANIFEST.json` com o commit e a tag exatos do código-fonte.

Os pacotes do Windows não são assinados. O pacote do macOS tem assinatura ad hoc e não passou pela notarização, então o sistema pode exibir um alerta de segurança. Confirme que o download veio da página oficial e verifique o checksum; não desative as proteções do sistema. Na primeira execução, libere o acesso à rede apenas se você pretende baixar um modelo ou usar um provedor em nuvem.

Confira a integridade com o `SHA256SUMS.txt` da mesma versão. No Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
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

### Revise com a Escrita com IA

Selecione o texto na **Escrita com IA**, ative *Processar texto selecionado*, escolha **Revisar** e execute **Gerar**. No desktop com um modelo configurado, a prévia da requisição mostra o que será enviado; confirme, revise o resultado no diff e aplique apenas o que aceitar.

### Monte um prompt no Estúdio de prompts

Escolha um modelo (por exemplo, *Corrigir um bug* em código), preencha o objetivo e as variáveis, anexe o trecho relevante do código, confira a estimativa de tokens contra o orçamento, rode a revisão estática e exporte o prompt montado. Salve versões conforme o prompt evolui.

### Prepare contexto para fluxos com agentes

Use o preset **Markdown para agentes de IA** na conversão de arquivos para reorganizar passos numerados preservando cercas de código, caminhos e instruções, e cole o resultado no seu agente de código. O preset é determinístico; ele não chama nem controla nenhum agente.

### Configure um modelo (desktop)

Abra **Configurações e sobre → IA e modelos** para baixar um Qwen3.5 local (com recomendação consciente do seu hardware) ou **Provedores** para adicionar sua própria chave OpenAI, DeepSeek, Anthropic, Gemini ou compatível com OpenAI. O interruptor de rede vale para os dois caminhos.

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
| usuário de modelos locais | revisar sem enviar o texto para fora | baixar o Qwen3.5 no desktop e manter a rede desligada |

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

Uma lista simples de ações continua lista. Para uma fórmula suportada como `$x^2 + y^2 = z^2$`, o caminho DOCX do desktop pode exportar uma equação editável do Word; na web as fórmulas saem como texto.

No Estúdio de prompts, o modelo *Corrigir um bug* monta Objetivo, Fluxo, Requisitos e Critérios de aceite a partir das suas variáveis, anexa o trecho de código selecionado, informa a estimativa de tokens contra o orçamento e roda asserções como `contains:passos de reprodução` antes do envio.

<!-- topic:privacy -->

## Privacidade e prioridade local

- **Roda no seu dispositivo por padrão:** limpeza, pré-visualização estruturada, conversão, montagem determinística de prompts, revisão estática e exportações dispensam conta, chave e rede.
- **O navegador guarda o arquivo no navegador:** o worker web processa localmente o arquivo escolhido; o fluxo não envia conteúdo. Carregar a página hospedada ainda contata o host dela.
- **A rede é opcional e explícita:** o interruptor de rede do desktop segura os downloads de modelos e todas as requisições à nuvem. A requisição a um provedor mostra o texto selecionado, o provedor, o modelo e o tamanho, e só envia após sua confirmação.
- **As chaves ficam no sistema:** chaves de API vão para o cofre de credenciais do sistema operacional onde há suporte, ou vivem apenas na sessão atual. Nunca são gravadas no JSON de configurações.
- **O que os provedores em nuvem retêm** segue os termos e as políticas de privacidade deles; a varredura de conteúdo sensível é assistida, então revise o texto antes de enviar.
- **Modelos locais** fazem inferência na sua máquina; os pesos são baixados separadamente, verificados por SHA-256 fixo e permanecem sob os termos Apache-2.0 respectivos.
- **Os dados ficam locais:** os dados do espaço de trabalho no desktop persistem no armazenamento do aplicativo (verificado através de reinstalação) e, na web, no armazenamento deste navegador. Sem telemetria, sem conta CleanText Studio.

Leia também [privacidade](docs/PRIVACY.md), [tratamento de dados pela IA](docs/AI_PRIVACY.md) e [configuração de API](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Arquitetura

Uma única interface React roda nos dois invólucros. O aplicativo desktop a embute no Tauri 2 e alcança o motor Python por um host em Rust e um sidecar em JSON Lines. O cliente web executa a limpeza e a conversão suportada em workers TypeScript.

```mermaid
flowchart LR
    UI[Interface React do espaço de trabalho<br/>TypeScript + Vite] --> SHELL{Invólucro de execução}
    SHELL -->|desktop| TAURI[Host Rust do Tauri 2]
    TAURI -->|JSON Lines| SIDECAR[Sidecar Python 3.12<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|web| WORKERS[Web Workers<br/>limpeza e conversão no navegador]
    SIDECAR --> MODELS[Modelos locais via llama.cpp<br/>GGUF com SHA-256 fixo]
    SIDECAR --> CLOUD[Provedores BYOK<br/>OpenAI · DeepSeek · Anthropic · Gemini · compatíveis]
```

```text
web/src/                 interface React, workers TypeScript, localização
web/src-tauri/           host desktop Rust/Tauri 2
web/src-tauri/python/    ponte JSON Lines para o sidecar Python
src/cleantext_studio/    motor Python: cleaners, document, math, intelligence, llm
evaluation/              casos determinísticos do Prompt Studio
```

O aplicativo desktop legado em PySide6 (`python -m cleantext_studio.main`) é a versão histórica 2.x, mantida para cobertura de regressão do núcleo. Ele não é o ponto de entrada do desktop v3.0.0.

<!-- topic:quality -->

## Qualidade e engenharia

Os números abaixo têm lastro no pipeline de lançamento da v3.0.0:

- A suíte Python passa com 91,5 % de cobertura nos módulos do motor sob o portão (exigido: 90 %); 55 casos Vitest; ponta a ponta com Playwright em Chromium, Firefox e WebKit, incluindo janelas de celular.
- Avaliação determinística do Prompt Studio: 152 de 152 casos (`evaluation/intelligence_cases.json`). Ela mede o comportamento das regras, não a qualidade de saída de modelos reais.
- Doze catálogos de tradução com 897 chaves; consistência do idioma da interface, auditoria de strings visíveis ao usuário, limpeza de comportamento congelado e segurança de dependências rodam na CI.
- Portões de lançamento: aceite de instalação nativa nas três plataformas (instalar, iniciar, atualizar, desinstalar), manifesto da versão, SHA256SUMS, SBOM e rastreabilidade da compilação.

<!-- topic:faq -->

## Perguntas frequentes

**Preciso obrigatoriamente de um modelo ou de uma chave de API?**

Não. Limpeza, conversão, pré-visualização e exportação são locais e determinísticos; apenas a inferência com IA exige um modelo local ou sua chave em nuvem.

**A versão web envia meus documentos para algum servidor?**

O conteúdo não é enviado: o processamento ocorre no worker do navegador. Carregar a página hospedada, porém, contata o GitHub Pages; para operação totalmente offline, use o desktop ou o arquivo web baixado.

**A conversão web é igual à do desktop?**

Ambos analisam a estrutura, com fidelidades diferentes. O desktop preserva a estrutura suportada e exporta as equações reconhecidas como equações editáveis do Word; a web pode simplificar objetos do Word e representa fórmulas como texto. O `.doc` binário exige desktop e LibreOffice local.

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
4. Desenvolvedores podem fazer fork, criar branch, adicionar testes e abrir pull request; leia [CONTRIBUTING.md](CONTRIBUTING.md) e o [guia de desenvolvimento](docs/DEVELOPMENT.md).

Não anexe documentos privados, chaves de API, informações pessoais ou logs sem redação a issues públicas. Reporte vulnerabilidades de segurança em particular por [SECURITY.md](SECURITY.md). Uma [estrela no GitHub](https://github.com/SiriZhao/CleanText-Studio) ajuda outras pessoas a descobrirem o projeto.

<!-- topic:developer -->

## Para desenvolvedores

O aplicativo desktop lançado é Tauri 2 (Rust) hospedando o espaço de trabalho React/TypeScript com um sidecar Python 3.12 em JSON Lines. A CI fixa Node.js 24.14.0 e Rust stable.

Desenvolvimento web, a partir de `web/`:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # servidor de desenvolvimento Vite, modo web
npm run typecheck && npm test && npm run build
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desenvolvimento desktop, primeiro na raiz do repositório e depois em `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cd web
python src-tauri/build_sidecar.py   # compilação nativa para o seu SO
npm run tauri:dev                    # executa o aplicativo desktop
npm run tauri:build                  # empacota os instaladores
```

As compilações desktop para Windows usam WebView2 e MSVC; o instalador exige Inno Setup. As verificações centrais são `ruff check .`, `mypy src` e `python -m pytest`; a CI soma os portões de localização, limpeza congelada, regressão de conversão, segurança de dependências e empacotamento por plataforma. O aplicativo legado em PySide6 (`python -m cleantext_studio.main`) continua disponível para regressão do núcleo, não como entrada do produto v3.0.0.

<!-- topic:limitations -->

## Limites conhecidos

- A conversão estruturada não garante idas e voltas sem perda nem pixel-idênticas; revise o diagnóstico e abra exportações importantes no aplicativo de destino.
- A web processa um arquivo por vez, com limite de 20 MiB, sem `.doc`, sem gerenciamento de modelos e sem inferência.
- A importação de DOCX no navegador pode simplificar objetos do Word; a saída de fórmulas é texto, não OMML editável.
- A conversão de `.doc` no desktop exige LibreOffice instalado localmente.
- Apenas fórmulas suportadas viram equações editáveis do Word; expressões malformadas ou sem suporte pedem revisão.
- A inferência local cobre os modelos GGUF Qwen3.5-2B/4B fornecidos, pelo runtime llama.cpp fixo; outros arquivos de modelo não são gerenciados.
- As requisições à nuvem dependem da disponibilidade, dos termos e dos custos do seu provedor.
- Os pacotes do Windows não são assinados; o pacote do macOS tem assinatura ad hoc e sem notarização.
- A avaliação determinística do Prompt Studio mede o comportamento das regras, não a qualidade da saída de modelos reais.

<!-- topic:license -->

## Informações do projeto

O CleanText Studio é distribuído sob a [Licença MIT](LICENSE). Veja o histórico no [changelog](CHANGELOG.md), reporte vulnerabilidades pela [política de segurança](SECURITY.md), confira atribuições em [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) e [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) e os builds publicados no [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases). Os pesos dos modelos são licenciados Apache-2.0 e baixados à parte. Mantenedor: SiriZhao. Relatos de erros objetivos, melhorias de documentação e contribuições de localização são bem-vindas.
