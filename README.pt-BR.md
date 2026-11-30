<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="Logotipo do CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Documentos claros, prontos para o próximo passo.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">Licença MIT</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Experimentar a versão Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Baixar o aplicativo para desktop</a> · <a href="docs/USER_GUIDE.md">Guia do usuário</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Versão mais recente](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![Área de trabalho do CleanText Studio](assets/screenshots/current/locale-main-pt-BR.png)

CleanText Studio é um espaço de trabalho de código aberto para organizar textos copiados e documentos do dia a dia em arquivos Markdown, TXT e Word bem estruturados. Você pode limpar o texto, converter formatos, visualizar o resultado e conferir a estrutura do documento. O aplicativo para desktop atende a filas de arquivos e documentos Word mais completos; a versão Web processa um arquivo no navegador sem exigir instalação.

[**Experimentar a versão Web**](https://sirizhao.github.io/CleanText-Studio/) · [**Baixar o aplicativo para desktop**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Ler o guia do usuário](docs/USER_GUIDE.md)

Se o CleanText Studio ajuda nos estudos, no trabalho ou no desenvolvimento, [deixe uma estrela no GitHub](https://github.com/SiriZhao/CleanText-Studio) para que mais pessoas encontrem o projeto.

<!-- topic:toc -->
## Nesta página

[Por que usar](#por-que-usar-o-cleantext-studio) · [Recursos](#recursos) · [Desktop ou Web](#desktop-ou-web) · [Primeiros passos](#comece-em-cinco-minutos) · [Para quem serve](#para-quem-é-útil) · [Formatos](#matriz-de-formatos) · [Exemplos](#exemplos-reproduzíveis) · [Arquitetura](#arquitetura-em-resumo) · [Privacidade](#privacidade-e-controle-dos-dados) · [Perguntas frequentes](#perguntas-frequentes) · [Contribuir](#participe-do-projeto)

<!-- topic:why -->
## Por que usar o CleanText Studio

Um texto copiado de uma página, conversa ou ferramenta de IA pode vir com quebras de linha estranhas, marcas Markdown desnecessárias e listas inconsistentes. Em um documento do Word, título, célula de tabela e fórmula não são apenas uma sequência de caracteres. Uma simples busca e substituição não consegue distinguir com segurança a estrutura útil do ruído de formatação.

O CleanText Studio permite limpar e converter o documento, conferir uma prévia estruturada e analisar os avisos antes de exportar. Markdown é um formato de texto com marcações simples para títulos, listas, links, código e tabelas; DOCX é o formato editável de documentos do Word. Converter entre eles facilita continuar a edição, compartilhar o arquivo ou organizar o contexto de um fluxo com IA.

Você pode testar a versão Web sem instalar o aplicativo para desktop. Nenhuma das versões exige uma conta do CleanText Studio. O projeto usa a licença MIT; a limpeza e a conversão básicas não precisam de serviço de IA, chave de API ou pagamento a um provedor de modelos.

<!-- topic:features -->
## Recursos

- **Limpeza de texto:** configure o tratamento de marcações Markdown, parágrafos, quebras de linha, URLs e rótulos de ação fragmentados. Confira a origem e o resultado antes de copiar ou exportar.
- **Estrutura do documento:** títulos, parágrafos, listas, links, blocos de código, tabelas e fórmulas compatíveis são tratados como conteúdo estruturado, em vez de terem os símbolos removidos indiscriminadamente.
- **Conversão entre Markdown, TXT e Word:** importe e exporte Markdown, texto UTF-8 e DOCX. Os diagnósticos indicam o que pode precisar de revisão.
- **Tabelas e fórmulas:** a versão para desktop processa tabelas nativas do Word, células mescladas compatíveis e fórmulas reconhecidas no estilo LaTeX ou OMML do Word. Fórmulas compatíveis podem ser exportadas como equações editáveis do Word; isso não significa suporte completo a LaTeX.
- **Agent-ready Markdown:** uma predefinição determinística organiza etapas e listas reconhecíveis e preserva blocos de código, caminhos e instruções. Ela não chama, controla nem oferece integração oficial com Codex, Claude Code ou outros agentes.
- **Aprimoramento opcional com IA:** no desktop, configure seu provedor e sua chave, revise o texto selecionado e os detalhes da solicitação e confirme antes do envio. Confira a sugestão antes de aceitá-la.
- **Interface localizada:** os dois clientes oferecem doze idiomas, incluindo árabe RTL, e temas claro, escuro ou conforme o sistema.

<!-- topic:desktop -->
<!-- topic:web -->
## Desktop ou Web

| Recurso | Desktop | Web |
| --- | --- | --- |
| Entrada e saída Markdown, TXT e DOCX | Sim | Sim |
| `.doc` binário antigo | Sim, com LibreOffice local | Não |
| Vários arquivos | Fila de arquivos | Um arquivo por vez |
| Limite por arquivo | Depende dos recursos disponíveis no sistema | 20 MiB |
| Tabelas Word e células mescladas | Tabelas nativas e mesclagens compatíveis | A estrutura importada pode ser normalizada |
| Equações do Word | OMML compatível pode continuar editável | Fórmulas são representadas como texto |
| Aprimoramento opcional com IA | Sim, com provedor configurado por você | Não disponível |
| Idiomas e temas | 12; claro, escuro, sistema | 12; claro, escuro, sistema |

O cliente Web é um aplicativo estático. Um Web Worker processa localmente no navegador o arquivo selecionado; o fluxo de limpeza e conversão não envia o conteúdo do arquivo. Abrir o site hospedado ainda gera as solicitações normais ao serviço de hospedagem, e o uso offline não é garantido. Para uma tarefa rápida com um arquivo, use a versão Web. Para fila de arquivos, `.doc` antigo, mais recursos de estrutura Word ou IA opcional, prefira o aplicativo para desktop.

![Área de conversão de documentos do CleanText Studio](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## Comece em cinco minutos

### Experimente a versão Web

1. Abra o [espaço de trabalho Web do CleanText Studio](https://sirizhao.github.io/CleanText-Studio/). Não é preciso criar conta nem informar chave de API.
2. Na barra lateral, selecione **Text Cleaning** ou **Document Conversion**.
3. Cole o texto na área de origem ou escolha **Open file** para abrir um Markdown, TXT ou DOCX de até 20 MiB.
4. Para converter, selecione o formato de saída e, se fizer sentido, uma predefinição como **Agent-ready Markdown**.
5. Clique em **Clean text** ou **Convert**, confira a prévia e os diagnósticos e depois escolha **Copy** ou **Download**.

Os nomes em negrito são os rótulos atuais da interface em inglês; o app oferece doze idiomas. A Web não aceita `.doc` binário, processamento em lote ou aprimoramento com IA. Alguns objetos específicos do Word podem ser simplificados, e as fórmulas são exportadas como texto, não como equações nativas do Word. Consulte o [guia de conversão](docs/DOCUMENT_CONVERSION.md).

### Tutorial 1: limpar texto copiado de uma ferramenta de IA

Abra **Text Cleaning**, cole o rascunho, escolha as opções adequadas à origem e execute a limpeza. Compare a origem e o resultado na visualização de texto ou documento. Confira títulos, listas, links e fórmulas; então copie ou exporte em Markdown, TXT ou DOCX. Mantenha o original até revisar o arquivo exportado.

### Tutorial 2: converter Markdown em um documento Word editável

Em **Document Conversion**, abra um arquivo `.md`, defina DOCX como destino e escolha a predefinição de estrutura adequada ao conteúdo. Depois da conversão, revise a prévia, os diagnósticos, as tabelas e as fórmulas. Baixe o DOCX e abra-o no Word ou em outro editor compatível. A paginação e o layout podem mudar.

### Tutorial 3: preparar Markdown para um fluxo com agente

No **Document Conversion** do desktop, abra um TXT ou DOCX, escolha Markdown como saída e selecione **Agent-ready Markdown**. Antes de exportar, confira títulos, etapas, listas, blocos de código, caminhos e diagnósticos. Inclua o Markdown no contexto ou nas instruções do agente que você utiliza. O CleanText Studio organiza o documento; o agente é executado separadamente.

<!-- topic:download -->
## Download e instalação

Os pacotes mais recentes estão em [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest):

- **Windows x64:** instalador Setup para instalação convencional ou Portable ZIP para extrair e executar.
- **macOS Apple Silicon:** ZIP para Macs com Apple Silicon.
- **Linux x86_64:** pacote tar.gz.
- **Web:** ZIP para uso offline; alguns recursos ou integrações do navegador ainda podem exigir conexão.

Os pacotes desktop já incluem o ambiente necessário e não exigem instalar Python separadamente. A versão atual do aplicativo é **2.5.5**; a revisão **v2.5.5-r1** tem arquivos próprios, diferentes dos publicados originalmente na tag `v2.5.5`. Use o link da versão mais recente em vez de procurar nomes antigos.

Os pacotes de Windows não são assinados. O pacote de macOS também não é assinado nem notarizado, então o sistema pode exibir um alerta. Confirme que o download veio da publicação oficial e verifique o hash; não desative as proteções do sistema. Remova o instalador do Windows pelas configurações do sistema. Para a versão portátil, apague a pasta extraída. No macOS, siga o procedimento de segurança habitual após extrair. No Linux, consulte as notas da versão se faltar alguma biblioteca do sistema.

Baixe `SHA256SUMS.txt` na mesma publicação e compare o hash do pacote. Exemplo no Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-r1-Windows-x64-Setup.exe -Algorithm SHA256
```

A comparação do hash confirma que o arquivo corresponde ao valor publicado; não equivale a uma assinatura de código. Consulte o [guia de build e publicação](docs/RELEASE.md).

<!-- topic:privacy -->
## Privacidade e controle dos dados

A limpeza básica, a prévia e a conversão de documentos são executadas localmente. O Web Worker processa no navegador o arquivo escolhido; o fluxo de limpeza e conversão não envia seu conteúdo. Acessar o site hospedado envolve as solicitações Web normais, e o funcionamento offline não é garantido.

O aprimoramento com IA é opcional e exclusivo do desktop. Depois de configurar um provedor, selecionar o texto, revisar a solicitação e confirmar o envio, o trecho escolhido é encaminhado ao serviço configurado. O tratamento e a retenção seguem as políticas desse provedor. Quando há suporte, a chave de API fica no gerenciador de credenciais do sistema; também pode permanecer apenas na sessão atual. Ela não é gravada no JSON normal de configurações. A verificação de informações sensíveis é uma tentativa, não uma garantia. Confira o texto e o provedor antes de enviar.

Leia [privacidade](docs/PRIVACY.md), [dados e IA](docs/AI_PRIVACY.md), [configuração da API](docs/API_CONFIGURATION.md) e a [política de segurança](SECURITY.md).

<!-- topic:scenarios -->
## Para quem é útil

| Perfil | Tarefa comum | Como começar |
| --- | --- | --- |
| Usuário iniciante | Corrigir quebras ao copiar de uma página ou conversa | Colar, revisar a prévia e copiar ou baixar |
| Estudante | Organizar anotações e material de estudo | Manter títulos e listas e exportar um DOCX editável |
| Pesquisador | Levar fórmulas e tabelas compatíveis para o Word | Converter no desktop e revisar os diagnósticos |
| Profissional de escritório | Organizar atas, relatórios e documentos | Abrir TXT, Markdown ou DOCX, conferir e exportar |
| Redator | Reaproveitar um rascunho em outro formato | Comparar a prévia antes de compartilhar |
| Usuário de IA | Preparar instruções e contexto de projeto | Exportar Agent-ready Markdown e revisar códigos e caminhos |
| Desenvolvedor | Organizar especificações e notas do repositório | Manter títulos, links, listas e blocos de código legíveis |

<!-- topic:conversion -->
## Matriz de formatos

As fontes listadas podem ser convertidas para os formatos de destino indicados. O `.doc` binário é um formato antigo do Word, não outro nome para DOCX.

| Origem | Destinos no desktop | Destinos na Web | Observações |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Estrutura analisada para prévia e exportação |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | O reconhecimento depende do conteúdo e da predefinição |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | A Web pode simplificar objetos específicos do Word |
| `.doc` binário | Markdown, TXT, DOCX com LibreOffice local | Não compatível | É preciso instalar o LibreOffice separadamente |

A conversão desktop usa uma árvore documental para o conteúdo compatível e pode preservar tabelas nativas, mesclagens suportadas e fórmulas reconhecidas. Cabeçalhos, rodapés, caixas de texto, comentários, campos, notas de rodapé, imagens, tabelas complexas ou fórmulas não compatíveis podem não ser mantidos por completo. Markdown também não representa todo layout do Word. Confira os diagnósticos e abra documentos importantes no aplicativo de destino. Nenhuma conversão garante ausência de perdas ou aparência idêntica. Veja os limites no [guia de conversão](docs/DOCUMENT_CONVERSION.md).

<!-- topic:examples -->
## Exemplos reproduzíveis

A predefinição Agent-ready Markdown organiza de forma determinística etapas numeradas que consegue reconhecer; ela não pede a um modelo para reescrever o conteúdo.

**Texto de entrada**

```text
1. Objetivo do projeto
Descrever o público e o escopo.
2. Restrições
Manter os arquivos de origem inalterados.
```

**Saída real do conversor desktop**

```markdown
# Objetivo do projeto
Descrever o público e o escopo.
## Restrições
Manter os arquivos de origem inalterados.
```

Uma lista comum de ações mantém o conteúdo:

```text
- Conferir a origem
- Verificar avisos
- Exportar o resultado
```
Em Markdown, ela continua sendo uma lista; não vira título nem é reescrita por um modelo.

No fluxo DOCX do desktop, uma fórmula compatível como `$x^2 + y^2 = z^2$` pode ser exportada como equação editável do Word. Confira o diagnóstico e o arquivo resultante: o exemplo não indica suporte completo a LaTeX, e a Web representa fórmulas como texto.

<!-- topic:architecture -->
## Arquitetura em resumo

Os clientes desktop e navegador seguem caminhos de processamento separados. Eles compartilham conceitos do produto e o trabalho de localização, não um único runtime multiplataforma.

```mermaid
flowchart LR
  U["Usuário"] --> D["Desktop: Python / PySide6"]
  U --> W["Web: TypeScript / Vite"]
  D --> DC["Limpeza e conversão de documentos"]
  DC --> DT["Árvore documental / importação / exportação / fórmulas"]
  DT --> DP["Prévia e diagnósticos"]
  D --> AI["Interface opcional de provedores"]
  AI --> EXT["Solicitação confirmada pelo usuário"]
  W --> WW["Web Worker do navegador"]
  WW --> WC["Limpeza e conversão no navegador"]
  WC --> WP["Prévia e download"]
```

O app desktop separa os limpadores, modelos e adaptadores documentais, conversores, importação e exportação, tratamento de fórmulas, interface PySide6 e provedores de IA opcionais. O aplicativo Web estático tem seu próprio pipeline TypeScript com Worker e bibliotecas de navegador; não usa o conector do LibreOffice nem a camada de provedores de IA do desktop.

```text
src/cleantext_studio/  aplicativo desktop e pipeline documental
web/src/               espaço Web, Worker, conversão e localização
tests/                 testes unitários, documentais, integração, regressão e UI
docs/                  guias de uso, conversão, privacidade, arquitetura e desenvolvimento
```

<!-- topic:limitations -->
## Limitações conhecidas

- A conversão que considera a estrutura não garante ausência de perdas nem fidelidade visual pixel a pixel.
- A Web processa um arquivo por vez, até 20 MiB; não oferece suporte a `.doc` nem a aprimoramento com IA.
- A importação DOCX na Web pode simplificar objetos específicos do Word. As fórmulas saem como texto, não como equações OMML editáveis.
- Converter `.doc` binário no desktop exige o LibreOffice instalado localmente.
- Somente fórmulas compatíveis podem ser transformadas em equações editáveis do Word. Expressões inválidas ou não compatíveis precisam de revisão.
- Alguns elementos do documento podem ser simplificados ou omitidos; confira os diagnósticos e os resultados importantes no aplicativo de destino.
- O aprimoramento opcional com IA exige configurar seu próprio provedor e pode gerar cobranças. O projeto não fornece uma chave API pública.

<!-- topic:faq -->
## Perguntas frequentes

**É gratuito? Preciso criar uma conta?**

O projeto usa a licença MIT. A versão Web e o app desktop não exigem conta do CleanText Studio.

**Preciso usar IA ou informar uma chave API?**

Não. A limpeza e a conversão funcionam sem IA. Sua chave só é necessária se você configurar o aprimoramento com IA no desktop.

**Meus arquivos são enviados para algum servidor?**

Os fluxos de limpeza e conversão processam o conteúdo localmente; a Web usa um Worker no navegador. Se você confirmar uma solicitação de IA, o texto selecionado será enviado ao provedor configurado.

**O programa aceita documentos do Word e fórmulas?**

As duas versões aceitam DOCX, com níveis diferentes de preservação. O desktop mantém estruturas compatíveis e exporta fórmulas reconhecidas como equações editáveis do Word. A Web pode simplificar objetos e representa fórmulas como texto. O `.doc` binário exige o desktop e o LibreOffice local.

**Por que a aparência do Word mudou?**

O Word permite layouts e objetos que o Markdown ou o conversor do navegador não consegue representar. Confira os diagnósticos e as [notas de conversão](docs/DOCUMENT_CONVERSION.md) e abra o arquivo em um editor DOCX.

**Por que o sistema exibe um alerta ao baixar?**

Os pacotes atuais de Windows não são assinados; o pacote de macOS também não é assinado nem notarizado. Baixe pela página oficial de Releases, confira o hash e siga as orientações do sistema. Não desative as proteções.

**Como altero o idioma ou o tema?**

Abra **Settings** e escolha um idioma ou **Light**, **Dark** ou **System**. Os dois clientes oferecem doze idiomas e essas três opções de tema.

<!-- topic:contribute -->
## Participe do projeto

Não é preciso programar para colaborar. Experimente um fluxo, compartilhe um caso real, relate um problema reproduzível ou aponte uma tradução pouco natural. Melhorias na documentação e na localização também são bem-vindas.

1. Consulte as [Issues existentes](https://github.com/SiriZhao/CleanText-Studio/issues) e os Pull Requests; converse antes de iniciar mudanças maiores.
2. Ao relatar um bug, informe versão, sistema operacional, etapas para reproduzir, comportamento esperado e resultado observado no [formulário de bug](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml).
3. Quem desenvolve pode fazer um Fork, criar uma branch focada, adicionar ou atualizar testes e abrir um Pull Request.
4. Leia as orientações de [contribuição](CONTRIBUTING.md), o [guia de desenvolvimento](docs/DEVELOPMENT.md) e o [guia de tradução](docs/TRANSLATION_GUIDE.md).

Não publique documentos privados, chaves API, dados pessoais ou logs sem anonimização em Issues públicos. Relate vulnerabilidades em particular conforme a [SECURITY.md](SECURITY.md). Se o projeto for útil, uma [estrela no GitHub](https://github.com/SiriZhao/CleanText-Studio) ajuda outras pessoas a conhecê-lo.

<!-- topic:developer -->
## Para desenvolvedores

O cliente desktop usa Python 3.12 e PySide6. O cliente Web estático usa TypeScript, Vite e Web Workers; a CI fixa Node.js 24.14.0. Comece pelos guias de [desenvolvimento](docs/DEVELOPMENT.md), [arquitetura](docs/ARCHITECTURE.md), [conversão de documentos](docs/DOCUMENT_CONVERSION.md) e [contribuição](CONTRIBUTING.md).

No Windows, crie o ambiente e execute o app desktop:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

Para iniciar o servidor de desenvolvimento Web a partir da raiz do repositório:

```sh
cd web
npm ci
npm run dev
```

As verificações principais são `ruff check .`, `mypy src` e `python -m pytest`. Em `web/`, execute `npm test`, `npm run build` e `npm run e2e`. A CI também verifica localização, comportamento de limpeza congelado, regressões de conversão, segurança das dependências e pacotes das plataformas compatíveis. Consulte o workflow para conhecer a matriz e os limites; uma execução local não comprova testes em outros sistemas.

<!-- topic:license -->
## Informações do projeto

O CleanText Studio é distribuído sob a [Licença MIT](LICENSE). O [histórico de alterações](CHANGELOG.md) registra a evolução; a [SECURITY.md](SECURITY.md) explica como relatar vulnerabilidades; as [licenças de terceiros](THIRD_PARTY_LICENSES.md) e os [avisos](THIRD_PARTY_NOTICES.md) atribuem as dependências; os pacotes publicados ficam em [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases). Mantenedor: SiriZhao. Relatos objetivos, melhorias de documentação e contribuições de localização são bem-vindos.
