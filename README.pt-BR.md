<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="Logotipo do CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Um espaço de trabalho de código aberto para documentos e Markdown, feito para pessoas e agentes de IA.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">Licença MIT</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Abrir o espaço Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Baixar o aplicativo para desktop</a> · <a href="docs/USER_GUIDE.md">Guia do usuário</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Versão mais recente](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![Espaço de trabalho para desktop do CleanText Studio](assets/screenshots/current/locale-main-pt-BR.png)

O CleanText Studio transforma textos copiados e documentos de trabalho em arquivos Markdown, TXT e Word claros e estruturados. O aplicativo para desktop oferece a limpeza e a conversão completas; a versão Web processa e exporta arquivos localmente no navegador.

<!-- topic:why -->
## Por que usar o CleanText Studio

- Limpe textos copiados e rascunhos gerados por IA sem perder títulos, listas, tabelas, código, links e fórmulas compatíveis.
- Converta entre Markdown, TXT e DOCX, consulte os diagnósticos e use o modo Agent-ready Markdown para preservar instruções e código.
- Confira o resultado antes de exportar. O aplicativo para desktop também abre arquivos binários DOC antigos com o LibreOffice instalado localmente.

<!-- topic:features -->
## Recursos

- **Limpeza de texto:** escolha como tratar marcações Markdown, parágrafos, URLs e rótulos de ação fragmentados.
- **Estrutura do documento:** uma árvore compartilhada preserva títulos, listas, tabelas, células mescladas, links e fórmulas do Word compatíveis na visualização e na exportação.
- **Conversão:** aceita Markdown, TXT e DOCX como entrada e saída. Fórmulas compatíveis podem ser exportadas como equações editáveis do Word. Elementos que talvez sejam simplificados aparecem nos diagnósticos e podem precisar de revisão.
- **Aprimoramento opcional com IA:** configure um provedor com sua própria chave e revise o texto antes do envio. Uma sugestão da IA não substitui automaticamente o resultado local.
- **Interface:** doze idiomas, incluindo árabe RTL, e temas claro, escuro ou conforme o sistema.

<!-- topic:desktop -->
<!-- topic:web -->
## Desktop e Web

| Recurso | Desktop | Web |
| --- | --- | --- |
| Entrada e saída | Markdown, TXT, DOCX | Markdown, TXT, DOCX |
| `.doc` binário | Requer LibreOffice local | Não compatível |
| Conversão em lote | Fila de arquivos | Um arquivo por vez |
| Limpeza | Completa e estruturada | Fluxo de limpeza no navegador |
| Limite de arquivo | Depende dos recursos disponíveis | 20 MiB por arquivo |
| Estrutura do Word | Tabelas nativas, células mescladas e fórmulas OMML compatíveis | Objetos próprios do Word podem ser simplificados; fórmulas são representadas como texto |
| Aprimoramento com IA | Provedor BYOK opcional | Indisponível |
| Idiomas e temas | 12 idiomas; claro, escuro e sistema | 12 idiomas; claro, escuro e sistema |

A versão Web processa documentos em um Web Worker do navegador e não envia os arquivos a um servidor. Consulte o [guia de conversão](docs/DOCUMENT_CONVERSION.md) para conhecer os formatos e seus limites.

<!-- topic:download -->
## Download e início rápido

Use o [espaço Web](https://sirizhao.github.io/CleanText-Studio/) sem instalar nada. As versões para desktop estão no [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest):

- Instalador e ZIP portátil para Windows x64
- ZIP para macOS Apple Silicon
- tar.gz para Linux x86_64
- ZIP Web para uso offline

A versão **v2.5.5-r1** contém pacotes revisados; a versão do aplicativo continua **2.5.5**. Os arquivos são diferentes dos publicados na tag original `v2.5.5`. Baixe `SHA256SUMS.txt` da mesma versão e compare o hash do arquivo. Os pacotes para Windows não têm assinatura; os de macOS também não têm assinatura nem notarização.

Para desenvolver a partir do código-fonte, use Python 3.12:

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

<!-- topic:privacy -->
## Privacidade

A limpeza de texto e a conversão de documentos são executadas localmente. Os arquivos da versão Web permanecem no navegador. O aprimoramento opcional com IA no desktop envia o texto escolhido ao provedor configurado somente depois que você revisa e confirma a solicitação. O tratamento feito pelo provedor segue as políticas dele. Quando compatível, as chaves de API ficam no armazenamento de credenciais do sistema; também podem ser mantidas apenas durante a sessão. Elas não são gravadas no JSON comum de configurações. Consulte [IA e privacidade](docs/AI_PRIVACY.md).

<!-- topic:developer -->
## Desenvolvimento e contribuições

O aplicativo para desktop usa Python e PySide6; a Web estática usa TypeScript, Vite e workers do navegador. O código principal fica em `src/cleantext_studio/` e o código Web em `web/src/`. Consulte o [guia de desenvolvimento](docs/DEVELOPMENT.md), a [arquitetura](docs/ARCHITECTURE.md) e as [orientações para contribuir](CONTRIBUTING.md).

Execute `ruff check .`, `mypy src` e `python -m pytest`. Em `web/`, execute `npm ci`, `npm test`, `npm run build` e `npm run e2e`.

<!-- topic:license -->
## Projeto

O projeto é distribuído sob a [Licença MIT](LICENSE). Consulte também o [histórico de alterações](CHANGELOG.md), a [política de segurança](SECURITY.md), as [licenças de terceiros](THIRD_PARTY_LICENSES.md) e os [avisos de terceiros](THIRD_PARTY_NOTICES.md). Relatos de bugs, correções focadas e contribuições para a documentação e as traduções são bem-vindos.
