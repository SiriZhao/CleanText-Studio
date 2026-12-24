<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>복사한 글을 정리하고 Markdown을 편집 가능한 Word 문서로 바꾸세요. AI가 수정한 부분도 기기에서 직접 검토할 수 있습니다.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI 상태"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="최신 릴리스"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="MIT 라이선스"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>웹 작업 공간 열기</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>데스크톱 버전 다운로드</strong></a> · <a href="#빠른-시작">빠른 시작</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>안정 버전 다운로드 · v3.5.0</strong></a> · <a href="docs/README.md">안내서 및 예제</a> · <a href="docs/release/v3.5.1.en.md"><strong>v3.5.1 미리 보기</strong></a></p>

<!-- topic:product -->

채팅 답변을 붙여넣거나 Markdown, TXT, DOCX 파일을 여세요. 원문과 미리보기를 나란히 보며 제목, 표, 수식을 확인한 뒤 결과를 복사하거나 파일로 내보내세요. 정리와 변환은 기기에서 처리하므로 계정이나 API 키, 모델이 필요 없습니다.

![v3.5.0의 텍스트 정리 작업 공간: 원문과 구조화된 문서 미리보기](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## 이 페이지의 구성

[신규 기능](#v350의-새로운-기능) · [구분선이 빠진 표로 실습하기](#구분선이-빠진-표로-실습하기) · [작업 공간](#주요-작업-공간) · [제품 둘러보기](#제품-둘러보기) · [데스크톱과 웹](#데스크톱과-웹) · [다운로드와 설치](#다운로드와-설치) · [빠른 시작](#빠른-시작) · [CLI & MCP](#cli--mcp) · [개인정보](#개인정보와-로컬-우선) · [아키텍처](#아키텍처) · [품질](#품질과-엔지니어링) · [FAQ](#자주-묻는-질문) · [기여](#기여하기) · [개발자](#개발자를-위한-안내)

<!-- topic:whats-new -->

**[v3.5.1 미리 보기](docs/release/v3.5.1.en.md)** · Word로 내보낼 때 단위가 있는 측정값을 문장 안에 그대로 유지합니다.

## v3.5.0의 새로운 기능

- 공통 Rust 파서가 일부 표의 빠진 구분선을 복원하고 코드나 수식 안의 세로선을 유지합니다. Word 변환 시 병합된 셀과 링크, 글자 서식도 더 충실하게 보존합니다.
- **AI Writing**에서는 한쪽 편집 창에 집중하거나 양쪽에서 변경 사항을 비교할 수 있습니다. **Prompt Studio**에서는 작업과 템플릿을 고른 다음 필요할 때 변수와 검토 도구를 엽니다.
- `cts`로 문서를 일괄 변환하거나 `cts-mcp`로 로컬 클라이언트를 연결하세요. 두 도구 모두 데스크톱 앱과 같은 문서 엔진을 사용합니다.

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [변경 기록](CHANGELOG.md) · [사용 가이드 (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## 구분선이 빠진 표로 실습하기

파일 변환에서 [field-notes.md](evaluation/showcase/field-notes.md?plain=1)를 열고 DOCX로 내보낸 뒤 [Word 예제 문서](reports/showcase/automation/direct.docx?raw=1)와 비교하세요. 표는 3행 3열이며 코드 `a|b`는 한 셀에 들어갑니다. 표 안의 두 수식과 아래의 합계 수식은 Word에서 편집할 수 있습니다.

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## 주요 작업 공간

### 텍스트 정리

Markdown 기호, 이모지, 쪼개진 동작 라벨, 단독 URL, 문단 구분, 수식의 처리 방식을 선택할 수 있습니다. 원문과 결과를 텍스트 또는 구조화된 미리보기로 비교한 뒤 복사하거나 TXT, Markdown, DOCX로 내보냅니다. `Ctrl + Enter`로 실행합니다. 정리는 결정적(deterministic) 처리이며 AI 서비스가 필요 없습니다.

### 파일 변환

두 버전 모두 변환 대기열에 파일을 최대 100개까지 추가하고 초안을 유지한 채 전환할 수 있습니다. Markdown, TXT, DOCX 간 변환 후 미리보기와 경고를 확인하세요. 구형 `.doc`에는 데스크톱 앱과 로컬 LibreOffice가 필요합니다. [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### AI 글쓰기(AI Writing)

- **도구:** 교열, 윤문, 단축, 확장, 스타일 변환, 번역, 언어 교정, 사용자 지시. 고급 설정에서 도구별 강도, 독자, 목표, 분량, 출력 구조를 지정할 수 있습니다.
- **보호:** 제목, 목록, Markdown, 표, 고유명사를 고정해 삭제·삭필이 구조를 뭉개지 못하게 합니다.
- **선택 우선:** *선택 텍스트만 처리*를 켜면 강조한 부분만 전송합니다. 요청 미리보기에서 제공자, 모델, 크기를 확인한 후 전송합니다.
- **덮어쓰지 않고 검수:** 결과는 별도 결과 패널에 표시되고 비교·Diff 뷰로 각 변경을 승인 또는 거절하거나 원문에 적용하거나 내보낼 수 있습니다.
- **상태 유지:** 작업 공간을 바꿔도 초안이 보존되고, 포커스 모드와 공통 얇은 분할 바가 긴 집필 세션을 지탱합니다.
- **웹과 데스크톱:** 편집·정리·내보내기는 브라우저에서 동작합니다. 모델 설정과 추론은 데스크톱 전용 기능입니다.

### 프롬프트 스튜디오(Prompt Studio)

- **애셋 라이브러리:** 프롬프트, 템플릿, 프로젝트, 프로필, 정책, 테스트, 워크플로를 검색, 즐겨찾기, 정렬, 가져오기, 애셋 팩 내보내기로 관리합니다.
- **구조화 빌드:** 목표를 입력하면 퀵 빌더가 목표·진행 순서·요구 사항·인수 기준 섹션을 배치하고, 13가지 변수 유형이 조립 시 플레이스홀더를 채웁니다.
- **9개 범주에 걸친 기본 템플릿 90개**

  코딩 에이전트 (24) · 범용 AI (8) · 심층 조사 (10) · 학술 연구 (10) · 다중 에이전트 (10) · 이미지 생성 (8) · 토큰 및 컨텍스트 최적화 (7) · 에이전트 설정 및 스킬 (9) · 사용자 지정 템플릿 (4).

  버그 재현 절차나 논문 심사 답변을 정리할 수 있습니다. Codex나 Claude Code에 전달할 지시문을 작성할 수 있으며 앱이 해당 도구를 직접 호출하거나 제어하지는 않습니다.
- **첨부와 컨텍스트:** 텍스트나 파일을 행 범위·요약과 함께 첨부하고 프로젝트 컨텍스트를 묶어 모델에 들어갈 내용을 정밀하게 제어합니다.
- **토큰 예산:** 기본값 8192. 조립 중 추정치를 섹션별 내역으로 보여 주고 초과 시 단계별로 경고합니다.
- **품질 관문:** 정적 리뷰가 문제점을 제시하고 원클릭 수정할 수 있습니다. 단언(`contains:`, `json`, `maxLength:`), 테스트 입력, 온도, 두 번째 모델 비교로 조립 결과를 검증합니다.
- **버전과 재사용:** 리비전 이력은 필드 단위 Diff와 복원을 지원하고, 프로필·정책·워크플로 노드로 팀 관례를 자산화합니다.
- **결정적 조립은 양쪽 클라이언트에서:** 조립, 내보내기, 단언 검증은 웹과 데스크톱 모두에서 동작합니다. 두 번째 모델 비교와 실시간 추론은 데스크톱이 필요합니다.

### 설정과 모델 관리

- **화면:** 시스템/라이트/다크 테마, 12개 인터페이스 언어(아라비아어는 RTL 배치).
- **AI 및 모델(데스크톱):** 데스크톱에서 Qwen3.5-2B 또는 Qwen3.5-4B(GGUF)와 llama.cpp 런타임을 각각 다운로드하세요. CPU로 실행할 수 있으며 설정에서 하드웨어에 맞는 모델을 추천합니다.
- **제공자(데스크톱):** OpenAI, DeepSeek, Anthropic, Gemini, OpenAI 호환 엔드포인트의 BYOK 설정. 키는 OS 자격 증명 저장소에 보관합니다.
- 데스크톱의 AI 네트워크 설정은 모델 및 런타임 다운로드와 클라우드 요청을 제어합니다. 업데이트 확인은 별도로 설정합니다.
- **저장소:** 작업 공간 백업 내보내기/가져오기, 캐시 비우기.
- **정보와 업데이트:** 버전, 릴리스 노트, 업데이트 채널(stable/beta), 수동 확인.

<!-- topic:showcase -->

## 제품 둘러보기

영어로 표시한 웹 버전 화면입니다. 데스크톱 앱도 같은 인터페이스를 사용합니다.

| AI 글쓰기 | 프롬프트 스튜디오 |
| --- | --- |
| ![교열·윤문·단축·확장·삭필 도구가 놓인 AI Writing 작업 공간](assets/screenshots/current/v3-ai-writing.png) | ![Prompt Studio의 작업, 섹션 및 저장된 버전](assets/screenshots/current/v3-prompt-studio.png) |

| AI 글쓰기로 문단 검토하기 | 텍스트 정리(다크 테마) |
| --- | --- |
| ![AI Writing에서 단어별 변경 사항을 검토하고 선택하는 화면](assets/screenshots/current/v3-ai-writing-dark.png) | ![다크 테마의 텍스트 정리 작업 공간](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>추가 화면: 파일 변환, 설정, 모바일, 우측에서 좌측으로</summary>

![원본 파일과 문서 미리보기를 보여주는 파일 변환 작업 공간](assets/screenshots/current/v3-conversion.png)

![화면과 언어 옵션을 표시하는 설정 작업 공간](assets/screenshots/current/v3-settings.png)

![모델 실행에 데스크톱 앱이 필요하다는 웹 설정 안내](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![스마트폰 뷰포트에서 본 웹 작업 공간](assets/screenshots/current/v3-mobile.png)

![스마트폰 화면의 아라비아어 RTL 인터페이스](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## 데스크톱과 웹

| 기능 | 데스크톱 | 웹 |
| --- | --- | --- |
| 규칙 제어와 미리보기를 갖춘 텍스트 정리 | 지원 | 지원 |
| Markdown, TXT, DOCX 입출력 | 지원 | 지원 |
| 전통 바이너리 `.doc` | 지원(로컬 LibreOffice 필요) | 미지원 |
| 다중 파일 | 파일 대기열 (100) | 파일 대기열 (100) |
| 파일 크기 제한 | 20 MiB | 20 MiB |
| Word 표와 병합 셀 | 기본 표와 지원되는 병합 | 가져온 구조가 정규화될 수 있음 |
| Word 수식 | 지원되는 OMML은 내보내기 후에도 편집 가능 | 3.5에서 일부 OMML 지원, 나머지는 경고와 함께 텍스트로 보존 |
| AI Writing 편집·초안·Diff 검수·내보내기 | 지원 | 지원 |
| AI Writing 모델 실행 | 지원(자체 모델 또는 제공자) | 미지원 |
| Prompt Studio 작성과 결정적 조립 | 지원 | 지원 |
| 두 번째 모델 테스트, 실시간 추론 | 지원 | 미지원 |
| 로컬 모델 다운로드와 관리 | 지원 | 미지원 |
| 클라우드 제공자(BYOK) 구성 | 지원 | 미지원 |
| 작업 공간 데이터 | 앱 로컬 저장, 재설치 후 유지(검증됨) | 이 기기의 브라우저 저장 |
| 클립보드와 네이티브 파일 대화상자 | 지원 | 브라우저 권한을 따름 |
| 업데이트 확인과 채널 | GitHub Releases · stable / beta | `version.json` |
| 언어와 테마 | 12개; 라이트, 다크, 시스템 | 12개; 라이트, 다크, 시스템 |

브라우저는 파일당 20 MiB까지 기기에서 처리합니다. 초안 편집, 수정 비교, 프롬프트 조합도 가능합니다. 로컬 모델을 실행하거나 확인 후 외부 제공업체에 요청을 보내려면 데스크톱 앱을 사용하세요.

<!-- topic:download -->

## 다운로드와 설치

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [최신 릴리스](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| 플랫폼 | 릴리스 자산 | 설치 방법 |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | Setup 실행 후 사용자별 또는 전체 사용자 선택; 제거는 Windows 설정에서 |
| macOS Apple Silicon(arm64) | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | DMG를 열어 앱을 애플리케이션 폴더로 드래그; 삭제하면 제거 완료 |
| Linux x86_64(Ubuntu 24.04) | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`; 제거는 패키지 관리자로 |
| 오프라인 웹 아카이브 | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | ZIP을 풀고 로컬 HTTP 서버의 `/CleanText-Studio/` 경로에서 파일을 제공합니다. |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Windows 패키지는 서명되지 않았습니다. macOS 패키지는 ad-hoc 서명이며 공증(notarization)을 받지 않아 시스템 경고가 표시될 수 있습니다. 공식 릴리스 페이지에서 내려받은 것인지 확인하고 체크섬을 검증하세요. 시스템 보호 기능을 끄지 마십시오. 첫 실행 시에는 모델 다운로드나 클라우드 제공자 사용 계획이 있을 때에만 네트워크 접근을 허용하세요.

같은 릴리스의 [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt)로 무결성을 확인할 수 있습니다. Windows PowerShell 예시:

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

해시로 공개된 체크섬과의 일치를 확인할 수 있지만 이는 코드 서명이 아닙니다. [릴리스·빌드 가이드](docs/RELEASE.md)를 참고하세요.

<!-- topic:getting-started -->

## 빠른 시작

### 브라우저에서 시작하기

1. [CleanText Studio 웹 작업 공간](https://sirizhao.github.io/CleanText-Studio/)을 엽니다. 계정과 API 키가 필요 없습니다.
2. 사이드바에서 **텍스트 정리** 또는 **파일 변환**을 고릅니다.
3. 텍스트를 붙여넣거나 20 MiB 이하의 Markdown, TXT, DOCX 파일을 엽니다.
4. **정리 시작** 또는 **문서 변환**을 누르고 미리보기와 진단을 확인한 뒤 복사하거나 다운로드합니다.

굵게 쓴 이름은 실제 화면 라벨입니다. 앱은 12개 언어를 지원합니다.

### AI 도구에서 복사한 텍스트 정리

**텍스트 정리**를 열고 초안을 붙여넣은 뒤 출처에 맞는 규칙을 골라 실행합니다. 미리보기에서 제목, 목록, URL, 수식을 확인하고 복사하거나 내보냅니다. 내보낸 파일을 검수할 때까지 원본을 보관하세요.

### Markdown을 편집 가능한 Word 파일로

**파일 변환**에 `.md`를 추가하고 대상 형식을 DOCX로 지정해 구조 프리셋을 고른 뒤 변환합니다. 요약과 경고를 검토하고 내보낸 뒤 Word에서 확인하세요. 표와 수식이 단순화된 경우 진단 정보에 표시됩니다.

### AI 글쓰기로 문단 검토하기

문단을 선택해 AI Writing으로 보내세요. 브라우저에서는 원문을 복사해 수정하고 데스크톱에서는 모델에 교정을 맡길 수도 있습니다. 차이 보기에서 원하는 변경만 선택해 원문에 적용하세요.

### Prompt Studio에서 프롬프트 만들기

작업을 설명하고 템플릿을 선택해 프롬프트를 만드세요. 조합한 내용을 미리 본 뒤 정적 검사를 실행합니다. `Ctrl+S` 또는 `⌘S`로 저장하면 버전 기록에서 비교하거나 복원할 수 있습니다.

### 에이전트 작업 컨텍스트 준비

파일 변환의 **AI 에이전트용 Markdown**(Agent-ready) 프리셋을 사용하면 코드 펜스, 경로, 지시문을 보존한 채 번호가 매겨진 단계를 재구성할 수 있고 결과를 코딩 에이전트에 그대로 붙여넣을 수 있습니다. 이 프리셋은 결정적으로 동작하며 에이전트를 호출하거나 제어하지 않습니다.

### 모델 설정(데스크톱)

**설정 → AI 및 모델**에서 로컬 Qwen3.5 모델을 다운로드하거나(사용 환경 고려 권장 사양 포함), **제공자**에서 자신의 OpenAI, DeepSeek, Anthropic, Gemini 또는 OpenAI 호환 키를 추가하세요. 두 경로 모두 네트워크 스위치의 제한을 받습니다.

### CLI & MCP

Python 3.12 가상 환경에 플랫폼에 맞는 wheel을 설치합니다. 로컬 서버를 사용하려면 `mcp` 옵션을 추가하세요. 데스크톱 설치 프로그램은 이 명령을 PATH에 추가하지 않습니다. 저장소 루트에서 새 출력 파일 이름으로 예제를 실행하세요.

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## 이런 분께 유용합니다

| 이런 상황에 | 대표적인 작업 | 다음 한 걸음 |
| --- | --- | --- |
| 문서 도구가 처음 | 복사 특유의 어색한 줄바꿈 제거 | 붙여넣기 → 미리보기 확인 → 검수된 결과 복사 |
| 학생 | 수업 노트·학습 자료 정리 | 제목과 목록을 보존해 편집 가능한 DOCX로 내보내기 |
| 연구자 | 지원되는 수식과 표를 Word로 이동 | 데스크톱에서 변환하고 수식·표 진단 확인 |
| 사무 업무 | 회의록과 보고서 단장 | TXT·Markdown·DOCX를 열고 구조 확인 후 내보내기 |
| 집필·출판 | 초안을 주요 형식 사이로 이동 | 공유 전 문서 미리보기로 비교 |
| AI 보조 편집 | 단락을 안전하게 교열·수정 | Diff를 보고 변경 선택적 승인 |
| 프롬프트 엔지니어링 | 재사용 태스크 프롬프트 제작·시험 | 전송 전 정적 리뷰와 단언 실행 |
| 코딩 에이전트 사용 | 작업 지시문과 프로젝트 컨텍스트 준비 | 에이전트용 Markdown 내보내고 코드·경로 확인 |
| 소프트웨어 개발 | 사양서와 저장소 노트 정리 | 제목·링크·목록·코드 블록 가독성 유지 |
| 로컬 모델 운영 | 텍스트를 외부로 보내지 않고 교열 | 모델과 런타임을 내려받은 뒤 Qwen3.5를 오프라인으로 실행 |

<!-- topic:conversion -->

## 형식 매트릭스

지원되는 각 소스는 표시된 클라이언트에서 나열한 대상으로 변환됩니다. 바이너리 `.doc`은 더 오래된 Word 형식이며 DOCX의 다른 이름이 아닙니다.

| 소스 | 데스크톱 대상 | 웹 대상 | 비고 |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | 구조화 미리보기와 내보내기를 위해 파싱 |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | 구조 인식은 내용과 프리셋에 좌우 |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | 브라우저 가져오기는 Word 고유 개체를 단순화할 수 있음 |
| 바이너리 `.doc` | 로컬 LibreOffice로 Markdown, TXT, DOCX | 미지원 | 별도로 로컬 LibreOffice 설치 필요 |

데스크톱 변환은 구조화된 문서 트리를 사용합니다. 기본 표, 지원되는 병합, 인식된 수식을 보존할 수 있지만 헤더, 푸터, 텍스트 상자, 댓글, 필드, 각주, 이미지, 복잡한 표 레이아웃, 비지원 수식은 왕복에서 유실될 수 있습니다. 어떤 형식 조합도 픽셀 동일 변환을 보장하지 않습니다.

<!-- topic:examples -->

## 동작 예시

결정적인 에이전트용 프리셋은 의미를 바꾸지 않고 인식 가능한 번호 단계를 재배열합니다.

```text
1. 프로젝트 목표
대상 독자와 범위를 기술한다.
2. 제약
소스 파일은 변경하지 않는다.
```

```markdown
# 프로젝트 목표
대상 독자와 범위를 기술한다.
## 제약
소스 파일은 변경하지 않는다.
```

Prompt Studio에서는 *버그 수정* 템플릿이 목표·진행 순서·요구 사항·인수 기준을 변수에서 조립하고, 선택한 코드 범위를 첨부하고, 예산 대비 토큰 추정치를 알리고, `contains:재현 절차` 같은 단언을 전송 전에 실행합니다.

<!-- topic:privacy -->

## 개인정보와 로컬 우선

- **기본은 기기 내부에서 완결:** 정리, 구조 미리보기, 변환, 결정적 프롬프트 조립, 정적 리뷰, 내보내기에 계정·키·네트워크가 필요 없습니다.
- **브라우저는 파일을 브라우저에 둡니다:** 웹 워커가 선택 파일을 로컬에서 처리하고 워크플로가 내용을 업로드하지 않습니다. 다만 호스팅 페이지를 여는 동작은 그 호스트에 연결합니다.
- 클라우드 요청을 승인하기 전에 제공업체와 모델, 선택한 내용을 확인하세요. 프롬프트에는 첨부 파일에서 선택한 내용도 포함될 수 있습니다.
- **키는 OS에 보관:** API 키는 지원 환경에서 OS 자격 증명 저장소로 들어가고, 아니면 세션 안에만 존재합니다. 설정 JSON에는 절대 저장하지 않습니다.
- **클라우드 제공자의 데이터 보유**는 각 제공자의 약관과 개인정보 처리방침을 따릅니다. 민감 내용 검사는 최선(best-effort)이므로 전송 전 직접 확인하세요.
- **로컬 모델**은 사용자의 컴퓨터에서 추론합니다. 가중치는 별도로 다운로드하고 고정 SHA-256으로 검증하며, 각자의 Apache-2.0 조건을 따릅니다.
- **데이터는 로컬에:** 데스크톱 작업 공간 데이터는 앱 저장 영역에 유지되고(재설치 경유 동작 검증 완료), 웹 데이터는 해당 브라우저의 저장 영역에 있습니다. 텔레메트리 없음, CleanText Studio 계정 없음.

관련 문서: [개인정보 보호](docs/PRIVACY.md), [AI 데이터 처리](docs/AI_PRIVACY.md), [API 설정](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## 아키텍처

아래 구성도와 테스트 결과는 [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0) 기준입니다.

React와 TypeScript로 만든 화면을 두 버전이 공유합니다. Tauri 2는 JSON Lines로 Python 엔진과 통신합니다. 브라우저 Worker는 Rust 표 파서를 WebAssembly로 실행하고 CLI와 MCP 서버는 같은 코드로 빌드한 네이티브 라이브러리를 씁니다. [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[React 작업 공간 UI<br/>TypeScript + Vite] --> SHELL{실행 셸}
    SHELL -->|데스크톱| TAURI[Tauri 2 Rust 호스트]
    TAURI -->|JSON Lines| SIDECAR[Python 3.12 사이드카<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|웹| WORKERS[Web Worker<br/>브라우저 내 정리와 변환]
    SIDECAR --> MODELS[llama.cpp 로컬 추론<br/>GGUF + SHA-256 고정]
    SIDECAR --> CLOUD[BYOK 제공자<br/>OpenAI · DeepSeek · Anthropic · Gemini · 호환]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 React UI, TypeScript 워커, 로컬라이제이션
web/src-tauri/           Rust/Tauri 2 데스크톱 호스트
web/src-tauri/python/    Python 사이드카와의 JSON Lines 브리지
src/cleantext_studio/    Python 엔진: cleaners, document, math, intelligence, llm
engine/                  Rust · cts-structure · WASM
evaluation/              Prompt Studio 결정적 평가 케이스
```

레거시 PySide6 데스크톱(`python -m cleantext_studio.main`)은 v2.x 역사용 앱으로, 핵심 회귀 보장을 위해 남아 있습니다. 출시된 v3.5.0 데스크톱의 진입점이 아닙니다.

<!-- topic:quality -->

## 품질과 엔지니어링

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Prompt Studio 결정적 평가: 152/152 통과(`evaluation/intelligence_cases.json`). 규칙 동작 측정이며 실제 모델 출력 품질 평가가 아닙니다.
- 12개 번역 카탈로그 929개 키. UI 언어 일관성, 사용자 노출 문자열 감사, 동결 정리 동작 회귀, 의존성 보안 검토를 CI에서 실행.
- 릴리스에 Windows, macOS, Linux 설치 검증 기록, 플랫폼별 빌드 정보, SHA-256 체크섬과 웹용 소프트웨어 구성 명세서가 포함됩니다.

<!-- topic:faq -->

## 자주 묻는 질문

**모델이나 API 키가 반드시 필요한가요?**

아닙니다. 정리, 변환, 미리보기, 내보내기는 로컬에서 결정적으로 동작합니다. AI 추론에만 로컬 모델 또는 클라우드 키가 필요합니다.

**웹 버전이 문서를 업로드하나요?**

문서 내용은 전송하지 않습니다. 처리는 브라우저 워커 안에서 끝납니다. 다만 GitHub Pages에서 페이지를 여는 동작 자체는 그 호스트에 연결하므로, 완전 오프라인 운영은 데스크톱 버전 또는 다운로드한 웹 아카이브를 사용하세요.

**웹과 데스크톱 변환 품질이 동일한가요?**

두 버전 모두 지원하는 수식을 편집 가능한 Word 수식으로 내보냅니다. 웹은 OMML의 일부를 지원하며 지원하지 않는 수식은 경고와 함께 텍스트로 남깁니다. 복잡한 Word 문서는 데스크톱에서 확인하세요.

**내보낸 Word 문서가 다르게 보이는 이유는?**

Word에는 Markdown이나 변환기가 표현할 수 없는 레이아웃과 개체가 있을 수 있습니다. 진단 정보와 [형식 노트](docs/DOCUMENT_CONVERSION.md)를 확인하고 DOCX 편집기에서 결과를 점검하세요.

**시스템이 설치 프로그램에 경고하는 이유는?**

Windows 패키지는 서명되지 않았고, macOS 패키지는 ad-hoc 서명이자 공증이 없습니다. 공식 릴리스에서 다운로드했는지 확인하고 체크섬을 검증하세요. 보호 기능을 끄는 일은 없어야 합니다.

**언어, 테마, 업데이트는 어디서 바꾸나요?**

**설정** 화면에 테마(시스템/라이트/다크)와 12개 언어가 있습니다. 데스크톱 업데이트 확인은 stable 또는 beta 채널로 동작하며, 대상 플랫폼 자산과 체크섬으로 연결합니다.

<!-- topic:contribute -->

## 기여하기

코드를 쓰지 않아도 도움이 됩니다. 워크플로를 시험하고, 실제 사용 사례를 나누고, 재현 가능한 문제를 신고하고, 어색한 번역을 짚어 주세요. 문서와 로컬라이제이션도 기여입니다.

1. 기존 [이슈](https://github.com/SiriZhao/CleanText-Studio/issues)와 풀 리퀘스트를 확인하고, 큰 변경은 시작 전 논의하세요.
2. 버그 신고에는 앱 버전, 운영체제, 재현 절차, 기대 결과와 실제 결과를 [버그 리포트 템플릿](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml)에 담아 주세요.
3. 번역 개선은 [번역 가이드](docs/TRANSLATION_GUIDE.md)와 [용어집](docs/TRANSLATION_GLOSSARY.md)을 따르고, 제품명·형식명·명령어·URL은 바꾸지 마세요.
4. 문서, 번역, 예제를 수정하려면 [기여 안내서](CONTRIBUTING.md)를 참고하세요.

공개 이슈에 개인 문서, API 키, 개인정보, 마스킹되지 않은 로그를 첨부하지 마세요. 보안 취약점은 [SECURITY.md](SECURITY.md)의 절차에 따라 비공개로 신고해 주세요. [GitHub 스타](https://github.com/SiriZhao/CleanText-Studio)는 더 많은 사람이 프로젝트를 찾는 데 도움이 됩니다.

<!-- topic:developer -->

## 개발자를 위한 안내

> 아래 빌드 명령은 [v3.5.0 소스 코드](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0)에서 실행하세요. 이 브랜치에는 배포 자료, 안내서, 예제가 있습니다. 개발은 별도 저장소에서 진행하며 기존 MIT 라이선스는 그대로 유효합니다. [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

출시된 데스크톱 앱은 React/TypeScript 작업 공간 UI를 호스트하는 Tauri 2(Rust)와 JSON Lines로 연결된 Python 3.12 사이드카로 구성됩니다. CI는 Node.js 24.14.0과 Rust stable을 고정합니다.

웹 개발(`web/` 디렉터리):

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite 개발 서버, 웹 모드
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

데스크톱 개발(저장소 루트에서 시작해 `web/`로 이동):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # 사용 중인 OS용 네이티브 빌드
npm run tauri:dev                    # 데스크톱 앱 실행
npm run tauri:build                  # 설치 프로그램 패키징
```

Windows 데스크톱 빌드는 WebView2와 MSVC를 요구하고, 설치 프로그램에는 Inno Setup이 필요합니다. 핵심 점검은 `ruff check .`, `mypy src`, `python -m pytest`입니다. CI에서는 로컬라이제이션, 동결 정리, 변환 회귀, 의존성 보안, 플랫폼 패키징 게이트가 추가됩니다. 레거시 PySide6 앱(`python -m cleantext_studio.main`)은 핵심 회귀용으로 남아 있으며 v3.5.0 제품의 진입점이 아닙니다.

<!-- topic:limitations -->

## 알려진 한계

- 구조 기반 변환은 무손실·픽셀 동일 왕복을 보장하지 않습니다. 진단을 확인하고 중요한 내보내기는 대상 앱에서 열어 점검하세요.
- 데스크톱의 `.doc` 변환에는 로컬에 설치된 LibreOffice가 필요합니다.
- 지원되는 수식만 편집 가능한 Word 수식으로 변환되며, 잘못되거나 비지원 식은 검수가 필요합니다.
- 클라우드 요청은 사용 중인 제공자의 가용성, 약관, 요금에 좌우됩니다.
- Windows 패키지는 무서명, macOS 패키지는 ad-hoc 서명에 공증 미완료입니다.
- Prompt Studio 결정적 평가는 규칙 동작을 측정하며 실제 모델 출력 품질을 측정하지 않습니다.

<!-- topic:license -->

## 프로젝트 정보

CleanText Studio는 [MIT 라이선스](LICENSE)로 배포됩니다. 프로젝트 이력은 [체인지로그](CHANGELOG.md), 취약점 신고 절차는 [보안 정책](SECURITY.md), 의존성 귀속 표기는 [서드파티 라이선스](THIRD_PARTY_LICENSES.md)와 [고지 사항](THIRD_PARTY_NOTICES.md), 공개 빌드는 [GitHub 릴리스](https://github.com/SiriZhao/CleanText-Studio/releases)에서 확인할 수 있습니다. 모델 가중치는 Apache-2.0 라이선스이며 별도로 다운로드됩니다. 유지보수자: SiriZhao. 초점을 좁힌 버그 신고, 문서 개선, 로컬라이제이션 기여를 환영합니다.
