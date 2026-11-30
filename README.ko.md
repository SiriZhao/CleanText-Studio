<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio 로고"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>사람과 AI 에이전트를 위한 오픈 소스 문서 및 Markdown 작업 공간.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT 라이선스</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web 작업 공간 열기</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">데스크톱 앱 다운로드</a> · <a href="docs/USER_GUIDE.md">사용자 가이드</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [최신 릴리스](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio 데스크톱 작업 공간](assets/screenshots/current/locale-main-ko.png)

CleanText Studio는 복사한 텍스트와 작업 중인 문서를 구조를 유지한 Markdown, TXT, Word 파일로 정리합니다. 데스크톱 앱은 문서 정리와 변환을 폭넓게 지원하며, Web 앱은 브라우저 안에서 파일을 처리하고 내보냅니다.

<!-- topic:why -->
## CleanText Studio를 사용하는 이유

- 복사한 글이나 AI 초안을 정리하면서 제목, 목록, 표, 코드, 링크, 지원되는 수식을 보존합니다.
- Markdown, TXT, DOCX 사이에서 변환하고 진단 정보를 확인할 수 있습니다. Agent-ready Markdown 프리셋은 지시문과 코드를 그대로 유지합니다.
- 내보내기 전에 결과를 검토할 수 있습니다. 데스크톱 앱은 로컬에 설치된 LibreOffice를 통해 구형 바이너리 DOC도 읽습니다.

<!-- topic:features -->
## 주요 기능

- **텍스트 정리:** Markdown 표시, 문단, URL, 잘게 나뉜 작업 레이블을 원하는 방식으로 처리합니다.
- **문서 구조:** 공통 문서 트리가 제목, 목록, 표, 병합 셀, 링크, 지원되는 Word 수식을 미리 보기와 내보내기까지 전달합니다.
- **형식 변환:** Markdown, TXT, DOCX 입출력을 지원합니다. 지원되는 수식은 편집 가능한 Word 수식으로 내보낼 수 있습니다. 보존되지 않을 수 있는 요소는 진단에 표시되며 확인이 필요할 수 있습니다.
- **선택형 AI 개선:** 자신의 키로 제공자를 설정하고 전송 전에 내용을 검토할 수 있습니다. AI 제안이 로컬 결과를 자동으로 덮어쓰지 않습니다.
- **인터페이스:** 아랍어 RTL을 포함한 12개 언어와 라이트, 다크, 시스템 테마를 지원합니다.

<!-- topic:desktop -->
<!-- topic:web -->
## 데스크톱과 Web 비교

| 기능 | 데스크톱 | Web |
| --- | --- | --- |
| 입력 및 출력 | Markdown, TXT, DOCX | Markdown, TXT, DOCX |
| 바이너리 `.doc` | 로컬 LibreOffice 필요 | 지원 안 함 |
| 일괄 변환 | 파일 대기열 | 한 번에 파일 하나 |
| 정리 | 구조를 보존하는 전체 기능 | 브라우저 내 정리 흐름 |
| 파일 제한 | 시스템 가용 리소스에 따름 | 파일당 20 MiB |
| Word 구조 | 기본 표, 지원되는 병합 셀과 OMML 수식 | Word 전용 요소가 단순화될 수 있으며 수식은 텍스트로 표시 |
| AI 개선 | 선택형 BYOK 제공자 | 제공 안 함 |
| 언어와 테마 | 12개 언어, 라이트·다크·시스템 | 12개 언어, 라이트·다크·시스템 |

Web 앱은 브라우저 Web Worker에서 문서를 처리하며 파일을 업로드하지 않습니다. 형식별 지원 범위와 제한은 [변환 안내](docs/DOCUMENT_CONVERSION.md)를 참고하세요.

<!-- topic:download -->
## 다운로드와 빠른 시작

[Web 작업 공간](https://sirizhao.github.io/CleanText-Studio/)은 설치 없이 사용할 수 있습니다. 데스크톱 빌드는 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest)에서 받으세요.

- Windows x64 설치 프로그램 및 포터블 ZIP
- macOS Apple Silicon ZIP
- Linux x86_64 tar.gz
- 오프라인용 Web ZIP

**v2.5.5-r1** 릴리스는 수정된 패키지를 제공하며 앱 버전은 **2.5.5**입니다. 기존 `v2.5.5` 태그의 파일과는 별개입니다. 같은 릴리스 페이지에서 `SHA256SUMS.txt`를 내려받아 파일 해시를 확인하세요. Windows 패키지는 서명되지 않았습니다. macOS 패키지도 서명되지 않았고 공증되지 않았습니다.

소스에서 개발하려면 Python 3.12를 사용하세요.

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
## 개인정보 보호

텍스트 정리와 문서 변환은 로컬에서 실행됩니다. Web 앱의 파일은 브라우저 안에 머뭅니다. 데스크톱의 선택형 AI 개선은 사용자가 고른 텍스트를 확인하고 전송에 동의한 뒤 설정한 제공자로 보냅니다. 제공자의 데이터 처리 방식은 해당 정책에 따릅니다. 지원되는 환경에서는 API 키를 운영체제 자격 증명 저장소에 보관하며, 현재 세션에서만 사용할 수도 있습니다. 일반 설정 JSON에는 키를 기록하지 않습니다. 자세한 내용은 [AI 및 개인정보 안내](docs/AI_PRIVACY.md)를 확인하세요.

<!-- topic:developer -->
## 개발자와 기여자

데스크톱 앱은 Python과 PySide6, 정적 Web 앱은 TypeScript, Vite, 브라우저 Worker로 구성됩니다. 핵심 코드는 `src/cleantext_studio/`, Web 코드는 `web/src/`에 있습니다. [개발 안내](docs/DEVELOPMENT.md), [아키텍처](docs/ARCHITECTURE.md), [기여 안내](CONTRIBUTING.md)를 참고하세요.

`ruff check .`, `mypy src`, `python -m pytest`로 검사합니다. `web/`에서는 `npm ci`, `npm test`, `npm run build`, `npm run e2e`를 실행하세요.

<!-- topic:license -->
## 프로젝트 정보

[MIT 라이선스](LICENSE)로 공개합니다. [변경 내역](CHANGELOG.md), [보안 정책](SECURITY.md), [제3자 라이선스](THIRD_PARTY_LICENSES.md), [제3자 고지](THIRD_PARTY_NOTICES.md)도 확인하세요. 버그 보고, 범위가 명확한 수정, 문서 및 현지화 기여를 환영합니다.
