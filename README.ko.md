<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio 로고"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>문서를 정리하고, 다음 작업으로.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT 라이선스</a> · Tauri 2 · React · Rust · Python sidecar · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web 버전 사용해 보기</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">데스크톱 앱 다운로드</a> · <a href="docs/USER_GUIDE.md">사용 안내</a></p>

<!-- release:begin -->
**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [최신 릴리스](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio 텍스트 정리 작업 공간](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio는 복사한 글과 업무 문서를 구조가 살아 있는 Markdown, TXT, Word 파일로 정리하는 오픈 소스 문서 작업 공간입니다. 텍스트 정리, 형식 변환, 미리 보기와 구조 확인을 한곳에서 할 수 있습니다. 데스크톱 앱은 여러 파일 처리와 폭넓은 Word 문서 작업에 적합하고, Web 앱은 설치 없이 브라우저에서 파일 하나를 간편하게 다룹니다.

[**Web에서 바로 사용하기**](https://sirizhao.github.io/CleanText-Studio/) · [**데스크톱 앱 다운로드**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [사용 안내 읽기](docs/USER_GUIDE.md)

학습이나 업무, 개발에 도움이 되었다면 [GitHub에서 Star](https://github.com/SiriZhao/CleanText-Studio)를 눌러 필요한 사람에게 프로젝트를 알려 주세요.

<!-- topic:toc -->
## 목차

[사용하는 이유](#cleantext-studio를-사용하는-이유) · [주요 기능](#주요-기능) · [데스크톱과-web](#데스크톱과-web-비교) · [빠른 시작](#5분-안에-시작하기) · [사용 사례](#누구에게-도움이-될까요) · [형식 지원](#형식-지원-표) · [예시](#재현-가능한-처리-예시) · [구조](#아키텍처-한눈에-보기) · [개인정보](#개인정보와-데이터-관리) · [FAQ](#자주-묻는-질문) · [참여](#프로젝트에-참여하기)

<!-- topic:why -->
## CleanText Studio를 사용하는 이유

웹페이지, 채팅, AI 도구에서 복사한 글에는 어색한 줄바꿈, 불필요한 Markdown 기호, 일관성 없는 목록이 섞여 있을 수 있습니다. Word 문서의 제목, 표 셀, 수식도 단순한 문자열이 아닙니다. 찾기·바꾸기만으로는 유용한 구조와 서식 흔적을 구분하기 어렵습니다.

CleanText Studio에서는 문서를 정리하고 형식을 바꾼 뒤, 구조화된 미리 보기와 진단 정보를 확인하고 내보낼 수 있습니다. Markdown은 제목, 목록, 링크, 코드, 표를 간단한 기호로 표현하는 텍스트 형식이고 DOCX는 Word에서 편집할 수 있는 문서 형식입니다. 서로 변환하면 문서를 계속 편집하거나 공유하고, AI 작업에 필요한 맥락을 정리하기 편합니다.

Web 버전은 설치 없이 시험해 볼 수 있습니다. 어느 버전이든 CleanText Studio 계정이 필요하지 않습니다. 프로젝트는 MIT 라이선스로 공개되며, 기본 정리와 변환에는 AI 서비스나 API 키, 모델 사용료가 필요 없습니다.

<!-- topic:features -->
## 주요 기능

- **텍스트 정리:** Markdown 기호, 문단과 줄바꿈, URL, 잘게 나뉜 작업 레이블을 원하는 방식으로 다룹니다. 결과를 확인한 뒤 복사하거나 내보낼 수 있습니다.
- **문서 구조 보존:** 제목, 문단, 목록, 링크, 코드, 표, 지원되는 수식을 문서 요소로 처리하며 기호를 무조건 지우지 않습니다.
- **Markdown·TXT·Word 변환:** Markdown, UTF-8 텍스트, DOCX를 가져오고 내보냅니다. 변환 후 확인이 필요한 요소는 진단에 표시됩니다.
- **표와 수식:** 데스크톱 버전은 Word 표, 지원되는 병합 셀, 인식 가능한 LaTeX 계열 또는 Word OMML 수식을 처리합니다. 지원되는 수식은 편집 가능한 Word 수식으로 내보낼 수 있지만 LaTeX 전체를 지원한다는 뜻은 아닙니다.
- **Agent-ready Markdown:** 규칙 기반 프리셋이 인식 가능한 단계와 목록을 정리하면서 코드 펜스, 경로, 지시문을 보존합니다. Codex, Claude Code 등의 Agent를 호출하거나 제어하거나 공식 연동하지 않습니다.
- **선택형 AI 다듬기:** 데스크톱에서 제공자와 본인의 키를 설정하고, 선택한 텍스트와 요청 정보를 검토한 뒤 확인하면 전송됩니다. 제안은 검토 후 적용합니다.
- **다국어 인터페이스:** 두 클라이언트 모두 아랍어 RTL을 포함한 12개 언어와 라이트·다크·시스템 테마를 제공합니다.



- **AI Writing 및 Prompt Studio:** v3.0.0 후보 버전에는 교정, 다듬기, 다시 쓰기와 제안 변경 검토를 위한 데스크톱 작업 공간이 포함됩니다. 프롬프트 편집은 데스크톱과 Web에서 사용할 수 있습니다. 모델 설정과 추론에는 데스크톱 앱이 필요하며, 클라우드 제공업체는 사용자가 직접 자격 증명을 설정해야 합니다.

<!-- topic:desktop -->
<!-- topic:web -->
## 데스크톱과 Web 비교

| 기능 | 데스크톱 | Web |
| --- | --- | --- |
| Markdown, TXT, DOCX 입력·출력 | 지원 | 지원 |
| 구형 바이너리 `.doc` | 로컬 LibreOffice 필요 | 지원 안 함 |
| 여러 파일 처리 | 파일 대기열 | 한 번에 한 파일 |
| 파일 크기 제한 | 시스템 가용 리소스에 따름 | 파일당 20 MiB |
| Word 표와 병합 셀 | 기본 표와 지원되는 병합 구조 | 가져오는 과정에서 구조가 정규화될 수 있음 |
| Word 수식 | 지원되는 OMML은 편집 가능한 형태로 유지 가능 | 수식은 텍스트로 표현 |
| 선택형 AI 다듬기 | 사용자 설정 제공자 지원 | 제공 안 함 |
| 언어와 테마 | 12개, 라이트·다크·시스템 | 12개, 라이트·다크·시스템 |

Web 앱은 정적 브라우저 앱입니다. Web Worker가 선택한 파일을 브라우저 안에서 처리하므로 정리·변환 과정에서 파일 내용을 업로드하지 않습니다. 호스팅 사이트를 열 때 일반적인 사이트 요청은 발생하며 오프라인 사용은 보장되지 않습니다. 설치 없이 파일 하나를 처리하려면 Web을, 파일 대기열·구형 `.doc`·더 많은 Word 구조 처리·선택형 AI 기능이 필요하면 데스크톱을 이용하세요.

![CleanText Studio 문서 변환 작업 공간](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## 5분 안에 시작하기

### Web 버전 사용해 보기

1. [CleanText Studio Web 작업 공간](https://sirizhao.github.io/CleanText-Studio/)을 엽니다. 계정이나 API 키가 필요하지 않습니다.
2. 사이드바에서 **Text Cleaning** 또는 **Document Conversion**을 선택합니다.
3. 입력란에 텍스트를 붙여 넣거나 **Open file**을 선택해 20 MiB 이하의 Markdown, TXT, DOCX 파일을 엽니다.
4. 변환할 때는 출력 형식과 필요에 따라 **Agent-ready Markdown** 같은 프리셋을 선택합니다.
5. **Clean text** 또는 **Convert**를 실행하고 미리 보기와 진단을 확인한 뒤 **Copy** 또는 **Download**를 선택합니다.

굵게 표시한 이름은 현재 영어 인터페이스의 실제 메뉴입니다. 앱은 12개 언어를 지원합니다. Web은 바이너리 `.doc`, 일괄 처리, AI 다듬기를 지원하지 않습니다. Word 전용 개체가 단순화될 수 있고 수식은 네이티브 Word 수식이 아닌 텍스트로 출력됩니다. 자세한 내용은 [문서 변환 안내](docs/DOCUMENT_CONVERSION.md)를 확인하세요.

### 튜토리얼 1: AI 도구에서 복사한 글 정리

**Text Cleaning**을 열고 초안을 붙여 넣은 다음, 원문에 맞는 정리 옵션을 선택해 실행합니다. 텍스트 보기나 문서 미리 보기에서 제목, 목록, 링크, 수식을 원문과 비교합니다. 확인이 끝나면 Markdown, TXT, DOCX로 복사하거나 내보냅니다. 결과를 확인하기 전까지 원본 문서를 보관하세요.

### 튜토리얼 2: Markdown을 편집 가능한 Word 파일로 변환

**Document Conversion**에서 `.md` 파일을 열고 대상 형식을 DOCX로 지정한 뒤 문서에 맞는 구조 프리셋을 선택합니다. 변환 후 미리 보기, 진단, 표와 수식을 확인하고 파일을 내려받아 Word 또는 다른 DOCX 편집기에서 검토합니다. 페이지 레이아웃까지 완전히 같아지는 것은 아닙니다.

### 튜토리얼 3: Agent 작업용 Markdown 준비

데스크톱 **Document Conversion**에서 TXT 또는 DOCX를 열고 Markdown 출력과 **Agent-ready Markdown** 프리셋을 선택합니다. 내보내기 전에 제목, 단계, 목록, 코드 블록, 경로, 진단을 확인한 뒤 결과를 사용하는 Agent의 맥락이나 지시문에 추가합니다. 문서를 정리하는 것은 CleanText Studio이며 Agent는 별도로 실행합니다.

<!-- topic:download -->
## 다운로드와 설치

최신 패키지는 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest)에서 받을 수 있습니다.

- **Windows x64:** 일반 설치를 위한 Inno Setup 설치 프로그램 `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe`.
- **macOS Apple Silicon(arm64):** `CleanText-Studio-v3.0.0-macOS-arm64.dmg`.
- **Linux x86_64(Ubuntu 24.04):** `CleanText-Studio-v3.0.0-Linux-x86_64.deb`.
- **Web:** 브라우저 작업 공간의 오프라인 사본 `CleanText-Studio-v3.0.0-Web.zip`. 완전한 오프라인 동작은 보장하지 않습니다.

v3.0.0부터 데스크톱 배포는 표준 설치 프로그램만 제공하며, Portable ZIP, macOS ZIP, Linux tar.gz는 더 이상 포함하지 않습니다. 이전 형식은 릴리스 기록에서 확인할 수 있습니다. 각 패키지에는 정확한 소스 커밋과 태그를 담은 `BUILD_MANIFEST.json`이 포함됩니다.

Windows 패키지는 서명되지 않았습니다. macOS 패키지도 서명과 공증이 되어 있지 않아 운영체제에서 경고할 수 있습니다. 공식 Release에서 받은 파일인지와 체크섬을 확인하고 시스템 보호 기능은 끄지 마세요. Windows 설치판은 시스템 설정에서 제거하고, Portable판은 압축을 푼 폴더를 삭제하면 됩니다. macOS는 압축을 푼 뒤 일반적인 보안 안내를 따르세요. Linux에서 시스템 라이브러리 누락이 표시되면 Release 설명을 확인하세요.

같은 Release의 `SHA256SUMS.txt`를 내려받아 패키지 해시와 비교하세요. Windows PowerShell 예시:

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
```

해시 비교는 게시된 체크섬과 파일이 일치하는지 확인하는 것이며 코드 서명은 아닙니다. 자세한 내용은 [빌드 및 릴리스 안내](docs/RELEASE.md)를 참고하세요.

<!-- topic:privacy -->
## 개인정보와 데이터 관리

기본 텍스트 정리, 미리 보기, 문서 변환은 로컬에서 실행됩니다. Web Worker가 선택한 파일을 브라우저에서 처리하므로 정리·변환 과정에서 내용을 업로드하지 않습니다. 호스팅된 Web 페이지를 열 때 일반적인 웹 요청은 발생하며 오프라인 사용은 보장되지 않습니다.

AI 다듬기는 데스크톱에서 선택적으로 사용할 수 있습니다. 제공자를 설정하고 텍스트를 선택한 뒤 요청 내용을 검토하고 전송을 확인하면 해당 텍스트가 설정한 서비스로 전달됩니다. 이후 보관과 처리는 서비스 제공자의 정책을 따릅니다. 지원되는 환경에서는 API 키를 운영체제 자격 증명 저장소에 보관하며 현재 세션에만 유지할 수도 있습니다. 일반 설정 JSON에는 키를 기록하지 않습니다. 민감정보 검사는 최선을 다할 뿐 보증이 아닙니다. 전송 전에 텍스트와 제공자를 확인하세요.

[개인정보 안내](docs/PRIVACY.md), [AI 데이터 처리](docs/AI_PRIVACY.md), [API 설정](docs/API_CONFIGURATION.md), [보안 정책](SECURITY.md)을 확인하세요.

<!-- topic:scenarios -->
## 누구에게 도움이 될까요

| 사용자 | 흔한 작업 | 시작 방법 |
| --- | --- | --- |
| 일반 사용자 | 웹이나 채팅에서 복사한 줄바꿈 정리 | 붙여 넣고 미리 보기를 확인한 뒤 복사 또는 다운로드 |
| 학생 | 강의 노트와 복습 자료 정리 | 제목과 목록을 유지하고 편집 가능한 DOCX로 내보내기 |
| 연구자 | 지원되는 수식과 표를 Word로 옮기기 | 데스크톱에서 변환하고 수식·표 진단 확인 |
| 사무직 사용자 | 회의록이나 보고서 정리 | TXT, Markdown, DOCX를 열어 구조 확인 후 내보내기 |
| 작가 | 초안을 다른 형식으로 정리 | 미리 보기와 내보내기 결과를 비교한 뒤 공유 |
| AI 도구 사용자 | 작업 지시와 프로젝트 맥락 준비 | Agent-ready Markdown으로 내보내고 코드·경로 확인 |
| 개발자 | 사양서와 저장소 메모 정리 | 제목, 링크, 목록, 코드 블록을 읽기 쉽게 유지 |

<!-- topic:conversion -->
## 형식 지원 표

표에 나온 원본은 표시된 출력 형식으로 변환할 수 있습니다. 바이너리 `.doc`는 구형 Word 형식이며 DOCX의 다른 이름이 아닙니다.

| 원본 | 데스크톱 출력 | Web 출력 | 참고 |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | 구조를 분석해 미리 보기와 내보내기에 사용 |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | 구조 인식은 내용과 선택한 프리셋에 따라 달라짐 |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Web은 Word 전용 요소를 단순화할 수 있음 |
| 바이너리 `.doc` | Markdown, TXT, DOCX, 로컬 LibreOffice 필요 | 지원 안 함 | LibreOffice를 별도로 설치해야 함 |

데스크톱 변환은 구조화된 문서 트리로 지원되는 내용을 다루며 기본 표, 지원되는 병합 셀, 인식 가능한 수식을 보존할 수 있습니다. 머리글·바닥글, 텍스트 상자, 주석, 필드, 각주, 이미지, 복잡한 표 레이아웃, 미지원 수식은 완전히 변환되지 않을 수 있습니다. Markdown으로 표현할 수 없는 Word 레이아웃도 있습니다. 진단을 확인하고 중요한 결과는 대상 편집기에서 열어 보세요. 손실 없는 변환이나 픽셀 단위의 동일한 모양을 보장하지 않습니다. 자세한 범위는 [문서 변환 안내](docs/DOCUMENT_CONVERSION.md)를 참고하세요.

<!-- topic:examples -->
## 재현 가능한 처리 예시

Agent-ready Markdown 프리셋은 인식 가능한 번호 단계의 구조를 규칙에 따라 정리합니다. 모델이 문장을 다시 쓰는 기능은 아닙니다.

**입력**

```text
1. 프로젝트 목표
대상과 범위를 설명한다.
2. 제약 조건
원본 파일은 변경하지 않는다.
```

**데스크톱 변환기의 실제 출력**

```markdown
# 프로젝트 목표
대상과 범위를 설명한다.
## 제약 조건
원본 파일은 변경하지 않는다.
```

일반 작업 목록은 내용 그대로 보존됩니다.

```text
- 원본 확인
- 경고 검토
- 결과 내보내기
```
Markdown에서도 목록 그대로 유지되며 제목으로 바뀌거나 모델이 다시 작성하지 않습니다.

`$x^2 + y^2 = z^2$` 같은 지원 수식은 데스크톱 DOCX 변환에서 편집 가능한 Word 수식으로 출력될 수 있습니다. 진단과 실제 결과를 확인하세요. 이 예시가 모든 LaTeX 지원을 뜻하지는 않으며 Web에서는 수식이 텍스트로 표현됩니다.

<!-- topic:architecture -->

## 아키텍처 한눈에 보기

데스크톱 UI는 Tauri 2, React, TypeScript로 구성됩니다. Rust 호스트가 버전이 지정된 JSON Lines Python sidecar와 연결되어 문서 처리와 모델 기능을 제공합니다. Web 클라이언트는 정적 React/Vite 앱이며 TypeScript worker가 브라우저 안에서 텍스트 정리와 지원되는 형식 변환을 수행합니다. 프롬프트 편집은 Web에서도 가능하고 모델 설정과 추론은 데스크톱 전용입니다.

```text
web/src/                 React UI, TypeScript workers, localization
web/src-tauri/           Rust/Tauri desktop host
web/src-tauri/python/    JSON Lines bridge to the Python sidecar
src/cleantext_studio/    Python document and intelligence modules
```

<!-- topic:limitations -->
## 알려진 제한

- 구조를 고려한 변환도 완전한 무손실이나 픽셀 단위의 레이아웃 일치를 보장하지 않습니다.
- Web은 파일 하나씩 처리하며 20 MiB 제한이 있습니다. `.doc`와 AI 다듬기는 지원하지 않습니다.
- Web의 DOCX 가져오기는 Word 전용 요소를 단순화할 수 있습니다. 수식은 편집 가능한 OMML이 아닌 텍스트로 출력됩니다.
- 데스크톱에서 바이너리 `.doc`를 변환하려면 로컬 LibreOffice가 필요합니다.
- 지원되는 수식만 분석해 편집 가능한 Word 수식으로 출력할 수 있습니다. 잘못된 형식이나 미지원 수식은 직접 확인해야 합니다.
- 일부 문서 요소는 단순화되거나 빠질 수 있으므로 진단과 대상 앱에서 중요한 결과를 확인하세요.
- 선택형 AI 다듬기는 본인의 제공자 설정이 필요하며 비용이 발생할 수 있습니다. 공용 API 키는 제공하지 않습니다.

<!-- topic:faq -->
## 자주 묻는 질문

**무료인가요? 계정을 만들어야 하나요?**

프로젝트는 MIT 라이선스로 공개되어 있습니다. Web과 데스크톱 앱 모두 CleanText Studio 계정이 필요하지 않습니다.

**AI나 API 키가 꼭 필요한가요?**

아니요. 정리와 변환은 AI 없이 사용할 수 있습니다. 데스크톱 AI 다듬기를 설정할 때만 본인의 키가 필요합니다.

**파일을 업로드하나요?**

정리와 변환은 로컬에서 처리하며 Web은 브라우저 Worker를 사용합니다. AI 요청을 확인해 전송하면 선택한 텍스트는 설정한 제공자에게 전달됩니다.

**Word 문서와 수식을 지원하나요?**

두 버전 모두 DOCX를 지원하지만 보존 범위는 다릅니다. 데스크톱은 지원 구조를 유지하고 인식 가능한 수식을 편집 가능한 Word 수식으로 내보낼 수 있습니다. Web은 Word 요소를 단순화할 수 있고 수식은 텍스트입니다. 바이너리 `.doc`에는 데스크톱과 로컬 LibreOffice가 필요합니다.

**Word 레이아웃이 달라지는 이유는 무엇인가요?**

Word에는 Markdown이나 브라우저 변환기가 표현하지 못하는 레이아웃과 개체가 있습니다. 진단과 [변환 참고 사항](docs/DOCUMENT_CONVERSION.md)을 확인하고 DOCX 편집기에서 결과를 검토하세요.

**운영체제에서 다운로드를 경고하는 이유는 무엇인가요?**

Windows 패키지는 서명되지 않았고 macOS 패키지도 서명·공증되지 않았습니다. 공식 Release에서 내려받아 체크섬을 확인하고 운영체제 안내를 따르세요. 보안 기능을 끄지 마세요.

**언어와 테마는 어디서 바꾸나요?**

**Settings**에서 언어 또는 **Light**, **Dark**, **System**을 선택하세요. 두 클라이언트 모두 12개 언어와 세 가지 테마를 지원합니다.

<!-- topic:contribute -->
## 프로젝트에 참여하기

코드를 작성하지 않아도 참여할 수 있습니다. 실제 사용 경험이나 구체적인 사례를 공유하고, 재현 가능한 문제를 보고하거나 어색한 번역을 알려 주세요. 문서와 현지화 개선도 좋은 기여입니다.

1. [기존 Issues](https://github.com/SiriZhao/CleanText-Studio/issues)와 Pull Request를 살펴보세요. 큰 변경은 시작 전에 논의해 주세요.
2. 버그를 보고할 때는 버전, 운영체제, 재현 절차, 기대한 동작과 실제 동작을 [버그 제보 양식](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml)에 적어 주세요.
3. 개발자는 저장소를 Fork하고 범위가 분명한 브랜치에서 변경과 테스트를 진행한 뒤 Pull Request를 보낼 수 있습니다.
4. [기여 안내](CONTRIBUTING.md), [개발 안내](docs/DEVELOPMENT.md), [번역 안내](docs/TRANSLATION_GUIDE.md)를 읽어 주세요.

공개 Issue에 개인 문서, API 키, 개인정보, 가리지 않은 로그를 첨부하지 마세요. 보안 취약점은 [SECURITY.md](SECURITY.md)의 절차로 비공개 제보해 주세요. 프로젝트가 도움이 되었다면 [GitHub Star](https://github.com/SiriZhao/CleanText-Studio)로 필요한 사람에게 알려 주세요.

<!-- topic:developer -->
## 개발자를 위한 안내

데스크톱은 Python 3.12와 PySide6, 정적 Web 앱은 TypeScript, Vite, 브라우저 Web Worker를 사용합니다. CI는 Node.js 24.14.0을 고정해 사용합니다. [개발 안내](docs/DEVELOPMENT.md), [아키텍처](docs/ARCHITECTURE.md), [문서 변환](docs/DOCUMENT_CONVERSION.md), [기여 안내](CONTRIBUTING.md)부터 살펴보세요.

Windows에서 환경을 만들고 데스크톱 앱 실행:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

저장소 루트에서 Web 개발 서버를 시작합니다.

```sh
cd web
npm ci
npm run dev
```

주요 검사는 `ruff check .`, `mypy src`, `python -m pytest`입니다. `web/`에서 `npm test`, `npm run build`, `npm run e2e`를 실행합니다. CI는 현지화, 고정된 정리 동작, 변환 회귀, 의존성 보안, 지원 플랫폼 패키징도 확인합니다. 플랫폼 매트릭스와 기준은 워크플로를 확인하세요. 한 운영체제에서 실행한 결과로 다른 운영체제 검증을 주장할 수는 없습니다.

<!-- topic:license -->
## 프로젝트 정보

CleanText Studio는 [MIT 라이선스](LICENSE)로 배포됩니다. 프로젝트 기록은 [변경 내역](CHANGELOG.md), 취약점 보고는 [보안 정책](SECURITY.md), 의존성 표기는 [제3자 라이선스](THIRD_PARTY_LICENSES.md)와 [제3자 고지](THIRD_PARTY_NOTICES.md), 배포 파일은 [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases)를 참고하세요. 메인테이너: SiriZhao. 구체적인 버그 보고와 문서·현지화 개선을 환영합니다.
