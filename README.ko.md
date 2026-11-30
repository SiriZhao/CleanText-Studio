<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5 정식 릴리스** · [Web 작업 공간 온라인 사용](https://sirizhao.github.io/CleanText-Studio/) · [데스크톱 패키지 다운로드](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [로컬 실행 안내](web/README.md)
>
> CleanText Studio는 사람과 AI Agent를 위한 오픈 소스 문서 및 Markdown 작업 공간입니다. 텍스트 정리는 서식 잔여물을 제거하고, 문서 변환은 Markdown, TXT, DOCX와 데스크톱 LibreOffice로 변환하는 실제 바이너리 DOC의 구조를 보존합니다.


<p align="center"><strong>복잡한 AI 생성 및 복사된 텍스트를 깔끔하고 구조화된 전문 문서로 변환합니다.</strong></p>

<p align="center">
  Windows, macOS, Linux를 위한 개인 정보 보호 우선, 로컬 우선 AI 텍스트 정리 및 문서 서식 지정 애플리케이션입니다.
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
  <a href="#download"><strong>Windows</strong></a>용 다운로드 ·
  <a href="#quick-start">빠른 시작</a> ·
  <a href="#contributing">기여</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-ko.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

데스크톱에서는 사이드바에서 텍스트 정리와 형식 변환을 전환해도 문서와 결과가 유지됩니다. 설정에서 인터페이스 언어와 테마를 변경할 수 있으며 기본값은 시스템 설정이고 직접 선택한 값은 저장됩니다. 웹 버전은 같은 12개 언어를 지원하며 UTF-8 TXT, Word DOCX 또는 구조화된 Markdown으로 내려받을 수 있습니다. 파일은 브라우저에서 처리됩니다. Word 전용 개체는 단순화될 수 있으며 수식은 텍스트로 유지됩니다.

>  [v2.5.5 ? ?? ??](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**출시 버전:** v2.5.5 · **데스크톱 다운로드:** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Web 작업 공간:** [온라인 사용](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio은 유용한 구조를 단순화하지 않고도 복사된 페이지, 메모 및 AI 지원 초안을 편집 가능한 문서로 변환하는 데 도움이 됩니다. 프레젠테이션 잔여물을 정리하고 제목, 목록, 표 및 지원되는 수학 표현식을 복구한 다음 세련된 DOCX 또는 UTF-8 TXT 파일을 내보냅니다.

- **구조 유지:** 문서를 문자 스트림으로 처리하는 대신 제목, 인용문, 목록, 표, 링크 및 단락을 복구합니다.
- **수식을 편집 가능하게 유지:** 지원되는 LaTeX을 감지하고, 지원되는 Word OMML을 가져오고, 기본 Word OMML 방정식을 내보냅니다.
- **DOCX 구조 기본 유지:** 표준 트리를 통해 Word 문서를 열고, 병합된 테이블 셀을 보존하고, 소스를 다시 텍스트로 평면화하지 않고 정리합니다.
- **로컬 제어 유지:** 장치 내 기본 정리, 미리 보기 및 내보내기 작업; 선택적 AI 개선은 명시적으로 사용자가 시작합니다.
- **루프에서 검토 유지:** 내보내기 전에 텍스트 모드 또는 미리보기 모드를 검사합니다.

### v2.5.0 문서 변환

정식 v2.5.0 릴리스는 텍스트 정리와 구조를 보존하는 문서 변환을 분리합니다. Agent-ready Markdown 프리셋은 내용을 다시 쓰거나 AI 서비스로 보내지 않고 지침, 코드 블록, 경로를 유지합니다. Web 작업 공간은 브라우저에서 최대 20 MiB의 Markdown, TXT, DOCX 파일을 로컬 처리합니다. [온라인 사용](https://sirizhao.github.io/CleanText-Studio) 또는 [로컬 실행 안내](web/README.md)를 참조하세요. 바이너리 DOC, 전체 정리, 지원되는 OMML은 데스크톱 기능입니다. [변환 표](docs/DOCUMENT_CONVERSION.md)도 참조하세요.

## ✨ 특징

### 문서 품질을 위한 AI 텍스트 정리

CleanText Studio은 쓰기 생산성 및 문서 서식 지정 도구입니다. 의미를 유지하면서 복사된 텍스트와 AI 지원 텍스트에서 불필요한 서식 잔여물을 제거합니다. 그 목적은 문서 품질, 구조 복구, 내보내기입니다.

- Markdown 마커, 강조 잔여물, 가로 규칙, 복사된 HTML 조각, 장식용 이모티콘 및 조각난 지침 레이블을 제거합니다.
- 압축, 스마트 섹션 또는 모든 줄 바꿈 모드를 사용하여 자연스러운 단락을 복원합니다.
- 표시 텍스트, 링크 및 독립형 URL을 보관하는 방법을 선택합니다.

### Markdown 정리

문서에 필요한 콘텐츠를 유지하면서 프레젠테이션 전용 Markdown을 제거합니다. 제목, 강조 의미, 링크, 코드 및 표는 파괴적인 전역 교체 대신 독립적으로 처리될 수 있습니다.

### 단락 개선

짧은 소스 랩을 간결한 산문으로 만들어야 할지, 의미 있는 경계에서 분리된 상태로 유지해야 할지, 편집 검토를 위해 모든 단락 구분을 유지해야 할지 선택하세요.

## 문서 구조 복구 엔진

v2.1.0은 보호된 청소 출력을 `DocumentTree` 유형으로 바꿉니다.
텍스트 모드, 문서 미리보기, 구조 보고 및 DOCX 내보내기는 이를 사용합니다.
동일한 트리이므로 테이블과 수식이 각각 독립적으로 다시 감지되지 않습니다.
출력 경로.- 제목 및 계층 구조
- 순서가 있는 목록과 순서가 없는 목록
- 인용문 및 코드 블록
- Markdown 테이블 및 정리된 셀
- 단락, 링크 및 소스 인식 인라인 실행
- 안정적인 노드 ID, 소스 범위, 유효성 검사 경고 및 명시적인 대체 메타데이터

기본 DOCX 입력의 경우 소스 어댑터는 단락, 목록, 하이퍼링크를 읽습니다.
테이블, 병합된 셀, 수식 및 본문 순서를 표준에 직접 추가
나무. 편집되지 않은 DOCX 텍스트는 청소 중에도 구조를 인식합니다. 편집
텍스트 투영은 소스 트리를 무효화하고 다시 일반으로 전환합니다.
텍스트 복구 경로. Word OMML은 다음에서 사용하는 것과 동일한 공식 AST로 가져옵니다.
미리보기 및 DOCX 내보내기를 통해 지원되는 방정식을 왕복할 수 있습니다.
`Formula AST -> OMML -> Formula AST`은 일반 텍스트로 처리되지 않습니다.

병합된 테이블은 행 범위, 열 범위, 병합 앵커로 표시됩니다.
표준 AST와 미리보기 모두의 연속 셀입니다. DOCX `w:gridSpan` 및
`w:vMerge`와 HTML `rowspan` 및 `colspan`는 해당 공유 모델에 매핑되며
Word 내보내기 중에 복원되었습니다.

복잡한 회귀 고정 장치에는 제목 33개, Markdown 테이블 20개, 테이블 160개가 포함되어 있습니다.
데이터 행, 헤더를 포함한 1,221개의 테이블 셀, 39개의 공식 노드. 는
v2.1.0 패리티 게이트는 동일한 20개의 테이블, 180개의 테이블 행, 1,221개의 셀 및
생성된 DOCX의 편집 가능한 39개 OMML 방정식(0 지원 LaTeX 포함)
잔여물. 지원되지 않거나 잘못된 형식의 사용자 정의 표현식은 계속 검토 가능하며
보고됨; CleanText Studio은 완전한 LaTeX 보장을 청구하지 않습니다.

### 제목 및 목록

보존 또는 귀화 모드를 사용하면 실수로 Markdown 마커를 전문 문서에 포함하지 않고 유용한 계층 구조를 유지할 수 있습니다.

### 표 및 인용문

Markdown 테이블 셀은 일반 산문과 동일한 정리 보호를 받으며 인용문/코드 블록은 주변 텍스트에 병합되지 않고 별개의 블록으로 유지됩니다.

v2.1.0에는 표준 병합 셀 지원이 추가되었습니다. 미리보기에서는 실제 행/열 범위를 사용합니다.
및 DOCX 내보내기는 동일한 트리에서 수평 및 수직 병합을 작성합니다.
HTML 병합 테이블은 입력으로 허용되고 동일한 표준으로 변환됩니다.
표현.

### 고급 수식 지원

수식 처리는 표시 텍스트 대체 모음이 아니라 의도적으로 구조적입니다.

- 산문, 목록 및 표 셀에서 `$...$`, `$$...$$`, `\(...\)`, `\[...]` 및 제한된 수식 후보를 감지합니다.
- 안전한 LaTeX 하위 집합을 미리 보기 및 DOCX 내보내기에서 공유하는 하나의 AST로 구문 분석합니다.
- 분수, 인덱싱된 루트, 스크립트, 구분 기호, 악센트, 일반 스타일, 그리스 기호, 함수, 적분, 합계, 곱, 극한 및 지원되는 행렬을 지원합니다.
- 지원되는 수식을 눈에 보이는 LaTeX 소스 대신 편집 가능한 Word OMML로 내보냅니다.
- 텍스트 병합으로 인해 기본 방정식을 잃는 대신 지원되는 Word OMML을 수식 AST로 가져옵니다.

**감지 경계.**

수식 후보는 일반 정리 전에 보호됩니다. 탐지기는 일반 텍스트가 방정식으로 바뀌는 것을 방지하기 위해 명확한 URL, Windows 경로, 코드와 유사한 텍스트 및 통화와 유사한 달러 값을 거부합니다.

**수식 정규화.**

공백 및 명확한 구분 기호 문제는 보호된 수식 실행 내에서 정규화될 수 있습니다. 인라인 수식 주변의 소스 텍스트는 일반 텍스트로 유지되며 구두점도 유지됩니다.

**Word OMML.**

지원되는 수식은 분수, 근, 스크립트, 액센트, 구분 기호, 행렬 및 n항 연산자와 같은 기본 Office 수학 요소가 됩니다. Word에서 편집 가능한 상태로 유지됩니다.

**OMML 가져오기.**DOCX에 이미 기본 Office Math가 포함되어 있는 경우 어댑터는 수식을 유지합니다.
경계를 파악하고 지원되는 구조를 공유 AST로 구문 분석합니다. 지원되지 않음
OMML은 텍스트 투영에 계속 표시되고 경고로 표시되며 절대
자동으로 부분 방정식으로 대체됩니다.

### 내보내기 및 검토

| 능력 | 당신이 얻는 것 |
| --- | --- |
| **DOCX 내보내기** | 기본 Word 제목, 목록, 표 및 지원되는 편집 가능한 방정식. |
| **TXT 내보내기** | 풍부한 문서 객체 없이 깔끔한 UTF-8 텍스트 전달. |
| **Markdown 입력** | 의미 있는 구조를 유지하면서 Markdown/MD 소스를 정리합니다. |
| **텍스트 및 미리보기 모드** | 내보내기 전에 정규화된 텍스트나 문서 중심 미리보기를 검토하세요. |

### DOCX 내보내기

수신자에게 제목, 목록, 기본 테이블 및 지원되는 방정식이 포함된 편집 가능한 문서가 필요한 경우 DOCX을 사용하세요. 내보내기는 인식된 개체를 자동으로 병합하는 대신 구조적 제한 사항을 보고합니다.

### TXT 내보내기

휴대용 UTF-8 핸드오프에는 TXT을 사용하세요. 정규화된 텍스트 의미 체계를 유지하지만 의도적으로 기본 Word 테이블 또는 OMML 개체를 인코딩할 수 없습니다.

**배송 전 미리보기.**

미리보기 모드는 내보내기에 사용되는 것과 동일한 블록 및 수식 모델을 렌더링합니다. 별도의 재작성 엔진이 아닌 검토 표면입니다.

### 개인정보 보호 우선

- 기본 정리, 미리보기 및 DOCX/TXT 내보내기가 로컬에서 수행됩니다.
- 단순히 붙여넣기, 정리, 미리보기, 내보내기 등의 작업만으로 텍스트가 업로드되지 않습니다.
- AI 향상은 선택 사항이며 귀하가 선택한 공급자, 엔드포인트, 모델 및 API 키를 사용합니다.
- API 키는 내보낸 문서 구성에 포함되지 않습니다.

**로컬 처리.**

로컬 정리에는 계정이 필요하지 않습니다. 애플리케이션에는 공유 공개 키가 없으며 일반적인 붙여넣기, 미리 보기, 정리 또는 내보내기의 일부로 문서를 업로드하지 않습니다.

**사용자 소유 AI 액세스.**

AI 개선을 사용하면 선택한 공급자는 사용자가 시작한 요청에 필요한 자료만 받습니다. 공급자 약관과 조직의 공유 정책은 계속 적용됩니다.

## 스크린샷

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

모든 스크린샷은 공개 샘플 콘텐츠가 포함된 실제 Qt 애플리케이션에서 캡처됩니다. 여기에는 API 키, 개인 경로, 브라우저 창 또는 생성된 모형이 포함되어 있지 않습니다.

<a id="download"></a>

## Windows, macOS, Linux용 다운로드

CleanText Studio v2.5.5은 Windows x64, macOS arm64, Linux x86_64 패키지를 제공합니다. 다운로드, 릴리스 노트 및 SHA256 체크섬은 [GitHub Release v2.5.5](https://github.com/SiriZhao/CleanText-Studio/releases/latest)에서 확인하세요.

**[최신 릴리스](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

| 패키지 | | 메모 |
| --- | --- | --- |
| **Windows 설치 프로그램** | 일상적인 사용 | 사용자별 설치, 시작 메뉴 항목 및 제거 지원. |
| **휴대용 ZIP** | 자체 포함된 폴더 | 먼저 압축을 푼 다음 실행 파일을 실행하세요. 별도의 Python을 설치하지 않습니다. |
| **SHA256SUMS.txt** | 다운로드 확인 | 설치하기 전에 다운로드한 패키지를 비교하십시오. |

> v2.5.5은 공식 안정 버전입니다. GitHub Release에서 플랫폼에 맞는 패키지를 다운로드하고 포함된 SHA256SUMS.txt로 확인하세요.

### 설치 프로그램

일반적인 Windows 통합, 시작 메뉴 항목 및 Windows을 통한 제거를 원할 경우 설치 프로그램을 선택하십시오.

### 휴대용 버전자체 폴더를 원할 경우 휴대용 ZIP을 선택하세요. 쓰기 가능한 위치에 압축을 풀고 추출된 파일을 함께 보관하세요.


출판된 릴리스 파일 이름:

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

### 다운로드 확인

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## 빠른 시작

1. **텍스트를 붙여넣거나 엽니다.** 복사한 텍스트, Markdown, TXT 또는 지원되는 문서를 추가합니다.
2. **정리 규칙을 선택합니다.** 사전 설정을 선택한 다음 Markdown, 링크, 단락, 제목/목록, 표 및 수식 옵션을 조정합니다.
3. **처리 및 검토.** **Clean**을 클릭하고 텍스트 모드와 미리 보기 모드 간에 전환한 다음 결과를 검사합니다.
4. **내보내기.** 복구된 문서 구조의 경우 Word을 선택하고 이식 가능한 정규화된 텍스트 파일의 경우 TXT을 선택합니다.

### 텍스트 가져오기

소스 패널에 직접 붙여넣거나 지원되는 텍스트/문서 입력을 엽니다. 보관, 계약 또는 출판 자료로 작업할 때 원본 소스를 유지하십시오.

### 규칙 선택

사전 설정으로 시작한 다음 현재 문서에 필요한 설정만 변경하세요. 정리 선택은 번역된 레이블이 아닌 안정적인 값입니다.

### 검토 결과

내보내기를 시작하기 전에 텍스트 모드를 사용하여 정규화된 텍스트를 검사하고 미리보기 모드를 사용하여 제목, 목록, 표 및 수식을 검사하세요.

## 간단한 전후 예시

**입력**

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

**결과**

```text
Research notes

Read the draft first.

• Keep the main conclusion
• Remove decorative labels

The table and supported formula remain structured in Preview and DOCX export.
```

## 테이블, 수식 및 Word 내보내기

Markdown 테이블은 구조화된 테이블 블록이 됩니다. 미리보기 모드는 테이블을 표시하고 DOCX 내보내기는 헤더 행과 내용 인식 너비가 있는 기본 Word 테이블을 작성합니다.

수식의 경우 CleanText Studio은 주변 산문을 정리하는 동안 지원되는 수학을 보호합니다. v2.1.0은 특히 산문, 목록 및 표 셀에 포함된 표현을 개선합니다. 의견 역학 회귀는 172개의 소스 수학 노드를 삭제, 복제, 이동, 실패 표시 또는 지원되는 원시 LaTeX 노드 없이 172개의 미리 보기 및 DOCX 노드에 매핑합니다.

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### 테이블 워크플로

미리보기 모드에서 테이블 헤더, 셀, 레이아웃을 검토하세요. DOCX 결과는 붙여넣은 Markdown 구분 기호 그리드가 아닌 기본 테이블입니다.

### 수식 작업 흐름

수식을 텍스트 맥락에 맞게 유지하세요. 지원되는 구문을 보려면 Word 방정식을 OMML로 내보내세요. 알 수 없는 매크로의 경우 배송 전에 전체 수식 대체 경고를 검토하세요.

## 선택적 AI 개선(BYOK)

AI 개선은 선택 사항입니다. 로컬 정리에는 계정, 네트워크 연결 또는 API 키가 필요하지 않습니다. 의도적으로 AI 개선을 사용하는 경우 자체 공급자 구성과 API 키를 제공합니다. DeepSeek 및 설치된 구성에 의해 노출된 기타 공급자는 AI 설정 대화 상자에 표시됩니다. 민감한 자료를 보내기 전에 선택한 제공업체의 데이터 약관을 검토하세요.

### 공급자 구성

공급자, 엔드포인트, 모델, API 스타일 및 키 저장소는 애플리케이션에서 구성됩니다. 기술 ID는 현지화된 디스플레이 라벨과 독립적으로 유지됩니다.

### 데이터 흐름

앱이 공유 프록시 API을(를) 운영하지 않습니다. 요청은 AI 개선을 명시적으로 요청할 때 구성한 공급자 엔드포인트로만 이동합니다.

## 현지화 및 테마

데스크탑 UI는 중국어 간체, 중국어 번체, 영어, 일본어, 한국어, 스페인어, 프랑스어, 독일어, 브라질 포르투갈어, 러시아어, 아랍어 및 힌디어를 지원합니다. 언어 변경은 런타임 시 발생하며 소스, 결과, 선택 사항 및 실행 취소 상태를 유지합니다. 아랍어는 RTL 레이아웃을 사용하지만 URL, 코드 및 기술 값은 계속 읽을 수 있습니다.

밝은 테마와 어두운 테마는 둥근 구성 요소 시스템을 공유합니다. 이 프로젝트는 Apple PingFang 글꼴을 재배포하지 않습니다.

### 언어

12개의 공식 UI 카탈로그를 통해 핵심 완성도와 런타임 텍스트 일관성을 확인합니다. 번역에 대한 커뮤니티 검토를 환영합니다.

### 테마

밝은 팔레트와 어두운 팔레트는 동일한 카드, 포커스, 확인란 및 스크롤 표면 규칙을 사용하므로 시각적 계층 구조가 일관되게 유지됩니다.

## 시스템 요구사항

- Windows / macOS / Linux
- 현재 지원되는 Windows, macOS, Linux 데스크탑 환경
- 릴리스 패키지에 대한 별도의 Python 런타임이 없습니다.
- GitHub 다운로드, 외부 링크 또는 귀하가 명시적으로 만든 AI 요청에 대한 인터넷 전용

Windows SmartScreen은 서명되지 않았거나 평판이 낮은 새로운 빌드에 대해 경고할 수 있습니다. 저장소 릴리스 페이지에서 다운로드하고 SHA256 체크섬을 확인한 후 조직의 설치 정책을 따르십시오.

### 오프라인 사용

설치 후 로컬 정리, 미리 보기 또는 DOCX/TXT 내보내기에는 네트워크 연결이 필요하지 않습니다.

## 소스에서 실행

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### 개발 환경

Python 3.12 및 개발 추가 기능을 사용하세요. 프로젝트의 모든 플랫폼 도구는 실제 Windows, macOS, Linux 실행기에서 CI에 의해 실행됩니다.

## 테스트 및 빌드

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

빌드는 이식 가능 및 설치 프로그램 아티팩트, 체크섬, SBOM 및
`dist/`에 대한 릴리스 노트. 빌드 출력은 의도적으로 커밋되지 않습니다.

### 품질 게이트

Ruff, mypy, pytest, 패키지 적용 범위 게이트, 번역 확인,
사용자에게 표시되는 문자열 감사, 종속성 감사, 스크린샷 확인 및
동결 가드 청소는 로컬 및 CI에서 실행됩니다. 안정성에 영향을 미치는 변화
정리 출력에서는 호환성 영향을 설명하고 테스트해야 합니다.

## 프로젝트 아키텍처

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### 프리젠테이션 레이어

데스크탑 UI, 테마 시스템 및 i18n 서비스는 안정적인 데이터 및 메시지 ID를 렌더링합니다. 언어나 테마를 전환해도 정리를 다시 실행하거나 문서 상태를 변경해서는 안 됩니다.

### 코어 레이어

클리너, 수식 구문 분석, 테이블 처리 및 내보내기는 구조화된 문서 블록을 사용합니다. 이러한 분리로 인해 UI 작업이 콘텐츠 의미 체계를 자동으로 변경하지 못하게 됩니다.

## 로드맵

### v1.5 — 완료

- 런타임 다국어 UI
- 수식 감지 및 Word OMML 내보내기
- 네이티브 Word 테이블, DOCX 내보내기 및 Windows 패키징

### 미래 탐색

- 리눅스 지원
- macOS 지원
- 플러그인 시스템
- 더 많은 선택적 AI 제공업체

로드맵 항목은 약속이나 현재 출시된 플랫폼이 아닙니다.

### 커뮤니티 우선순위

고품질 버그 보고서, 번역 검토, 문서 개선 및 재현 가능한 내보내기 장치는 특히 유용한 기여입니다.

## 알려진 제한사항

- 알 수 없는 사용자 정의 LaTeX 매크로에는 기본 Word 방정식 대신 읽기 가능한 전체 수식 대체가 필요할 수 있습니다.
- DOCX 가져오기는 지원되는 구조, 병합된 셀 및 OMML을 유지하지만 원본 Word 레이아웃, 포함된 개체, 페이지 설정 또는 스타일을 모두 유지할 수는 없습니다.
- 지원되지 않는 Word OMML은 계속 표시되고 검토 가능하지만 추측된 수식으로 자동 변환되지는 않습니다.
- TXT은 기본 Word 테이블이나 편집 가능한 방정식을 전달할 수 없습니다.
- Markdown, TXT, DOCX 간 변환을 지원합니다. 바이너리 DOC 입력은 로컬 LibreOffice가 필요한 데스크톱 전용이며 Web은 최대 20 MiB의 Markdown, TXT, DOCX 파일을 처리합니다.
- Windows x64 패키지는 서명되지 않았습니다. macOS arm64 ZIP은 서명 및 공증되지 않아 첫 실행 시 OS 확인이 필요할 수 있습니다.

## FAQ

**온라인 상태여야 합니까?** 아니요. 로컬 정리, 미리 보기 및 로컬 내보내기는 오프라인에서 작동합니다. 네트워킹은 AI 개선이나 외부 링크 열기 등 선택한 작업에만 필요합니다.

### 내 텍스트가 자동으로 업로드되나요?

**내 문서가 업로드됩니까?** 일반적인 로컬 처리용이 아닙니다. 타사 요청은 자체 공급자를 통해 AI 개선을 명시적으로 호출하는 경우에만 발생합니다.

### API 키가 필요합니까?

**API 키가 필요합니까?** 아니요. 키는 선택적 AI 개선에만 필요합니다.

### 어떤 문서가 지원되나요?

**Word 내보내기가 권장되는 이유는 무엇입니까?** DOCX은 복구된 계층 구조, 기본 테이블 및 지원되는 편집 가능한 방정식을 TXT보다 더 충실하게 보존합니다.

### 방정식을 편집할 수 있나요?

**수식을 편집할 수 있습니까?** 지원되는 수식은 Word OMML 방정식으로 내보내집니다. 문서를 게시하기 전에 알려지지 않은 사용자 정의 매크로를 확인하세요.

### 언어나 테마를 어떻게 전환하나요?

데스크탑 UI에서 언어 및 테마 컨트롤을 사용합니다. 런타임 전환은 현재 문서 및 정리 선택 사항을 유지합니다.

### 어떻게 기여할 수 있나요?

**문제를 보고하려면 어떻게 해야 합니까?** 문제 템플릿을 사용하고 민감하지 않은 최소한의 샘플과 예상 결과를 포함하십시오.

## 기여

버그 보고서, 집중 수정, 테스트, 문서화, 번역, 플랫폼 연구 등의 기여를 환영합니다. 풀 요청을 열기 전에 [CONTRIBUTING.md](CONTRIBUTING.md)를 읽고, 취약점을 보고하기 전에 [SECURITY.md](SECURITY.md)를 읽어보세요.

CleanText Studio을 사용하여 시간을 절약한다면 **별표**는 다른 개발자가 이를 발견하고 지속적인 유지 관리를 지원하는 데 도움이 됩니다. ⭐

## 쇼케이스 및 출시 자료

- [왜 CleanText Studio인가요?](docs/showcase.md)
- [GitHub 실행 사본](docs/launch/github-launch.md)
- [오픈소스 출시 키트](docs/launch/README.md)
- [번역 용어집](docs/TRANSLATION_GLOSSARY.md)

## 라이센스

CleanText Studio은 [MIT License](LICENSE)에서 사용할 수 있습니다. 종속성 및 글꼴 공지는 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)를 참조하세요.

> 이 README의 번역 검토에 대한 커뮤니티 참여를 환영합니다.
