"""Update committed READMEs with verified v2.5.0 cross-platform facts."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
README_FILES = (
    "README.md",
    "README.zh-CN.md",
    "README.zh-TW.md",
    "README.ja.md",
    "README.ko.md",
    "README.es.md",
    "README.fr.md",
    "README.de.md",
    "README.pt-BR.md",
    "README.ru.md",
    "README.ar.md",
    "README.hi.md",
)

DOWNLOAD_HEADINGS = {
    "README.md": "## Download for Windows",
    "README.zh-CN.md": "## 下载Windows",
    "README.zh-TW.md": "## 下載Windows",
    "README.ja.md": "## Windows をダウンロード",
    "README.ko.md": "## Windows용 다운로드",
    "README.es.md": "## Descargar para Windows",
    "README.fr.md": "## Télécharger pour Windows",
    "README.de.md": "## Herunterladen für Windows",
    "README.pt-BR.md": "## Baixar para Windows",
    "README.ru.md": "## Скачать для Windows",
    "README.ar.md": "## تنزيل لـ Windows",
    "README.hi.md": "## Windows के लिए डाउनलोड करें",
}
DOWNLOAD_HEADING_NEW = {
    "README.md": "## Download for Windows, macOS, and Linux",
    "README.zh-CN.md": "## 下载 Windows、macOS、Linux",
    "README.zh-TW.md": "## 下載 Windows、macOS、Linux",
    "README.ja.md": "## Windows、macOS、Linux をダウンロード",
    "README.ko.md": "## Windows, macOS, Linux용 다운로드",
    "README.es.md": "## Descargar para Windows, macOS y Linux",
    "README.fr.md": "## Télécharger pour Windows, macOS et Linux",
    "README.de.md": "## Herunterladen für Windows, macOS und Linux",
    "README.pt-BR.md": "## Baixar para Windows, macOS e Linux",
    "README.ru.md": "## Скачать для Windows, macOS и Linux",
    "README.ar.md": "## تنزيل لـ Windows و macOS و Linux",
    "README.hi.md": "## Windows, macOS और Linux के लिए डाउनलोड करें",
}
DUPLICATE_DOWNLOAD_HEADINGS = {
    "README.ar.md": "## تنزيل لـ Windows و macOS و Linux و macOS و Linux",
    "README.de.md": "## Herunterladen für Windows, macOS und Linux, macOS und Linux",
    "README.es.md": "## Descargar para Windows, macOS y Linux, macOS y Linux",
    "README.fr.md": "## Télécharger pour Windows, macOS et Linux, macOS et Linux",
    "README.pt-BR.md": "## Baixar para Windows, macOS e Linux, macOS e Linux",
    "README.ru.md": "## Скачать для Windows, macOS и Linux, macOS и Linux",
}
INTRO_REPLACEMENTS = {
    "README.md": (
        "  A privacy-first, local-first AI text cleanup and document formatting application for Windows.",
        "  A privacy-first, local-first AI text cleanup and document formatting application for Windows, macOS, and Linux.",
    ),
    "README.zh-CN.md": (
        "  Windows 的隐私优先、本地优先的 AI 文本清理和文档格式化应用程序。",
        "  Windows、macOS、Linux 的隐私优先、本地优先的 AI 文本清理和文档格式化应用程序。",
    ),
    "README.zh-TW.md": (
        "  Windows 的隱私優先、本地優先的 AI 文字清理和文件格式化應用程式。",
        "  Windows、macOS、Linux 的隱私優先、本地優先的 AI 文字清理和文件格式化應用程式。",
    ),
    "README.ja.md": (
        "  Windows 用のプライバシー優先、ローカル優先の AI テキスト クリーンアップおよびドキュメント フォーマット アプリケーション。",
        "  Windows、macOS、Linux 用のプライバシー優先、ローカル優先の AI テキスト クリーンアップおよびドキュメント フォーマット アプリケーション。",
    ),
    "README.ko.md": (
        "  Windows을 위한 개인 정보 보호 우선, 로컬 우선 AI 텍스트 정리 및 문서 서식 지정 애플리케이션입니다.",
        "  Windows, macOS, Linux를 위한 개인 정보 보호 우선, 로컬 우선 AI 텍스트 정리 및 문서 서식 지정 애플리케이션입니다.",
    ),
    "README.es.md": (
        "  Una aplicación de formato de documentos y limpieza de texto con IA que prioriza la privacidad y lo local para Windows.",
        "  Una aplicación de formato de documentos y limpieza de texto con IA que prioriza la privacidad y lo local para Windows, macOS y Linux.",
    ),
    "README.fr.md": (
        "  Une application de nettoyage de texte et de formatage de documents basée sur l'IA et axée sur la confidentialité pour Windows.",
        "  Une application de nettoyage de texte et de formatage de documents basée sur l'IA et axée sur la confidentialité pour Windows, macOS et Linux.",
    ),
    "README.de.md": (
        "  Eine KI-Anwendung zur Textbereinigung und Dokumentformatierung für Windows, bei der der Datenschutz und die Lokalität im Vordergrund stehen.",
        "  Eine KI-Anwendung zur Textbereinigung und Dokumentformatierung für Windows, macOS und Linux, bei der der Datenschutz und die Lokalität im Vordergrund stehen.",
    ),
    "README.pt-BR.md": (
        "  Um aplicativo de limpeza de texto e formatação de documentos com IA que prioriza a privacidade e o local para Windows.",
        "  Um aplicativo de limpeza de texto e formatação de documentos com IA que prioriza a privacidade e o local para Windows, macOS e Linux.",
    ),
    "README.ru.md": (
        "  Приложение для очистки текста и форматирования документов с использованием искусственного интеллекта, ориентированное на конфиденциальность и локальное использование, для Windows.",
        "  Приложение для очистки текста и форматирования документов с использованием искусственного интеллекта, ориентированное на конфиденциальность и локальное использование, для Windows, macOS и Linux.",
    ),
    "README.ar.md": (
        "  تطبيق يقوم على الخصوصية أولاً، وتنظيف النص بالذكاء الاصطناعي وتنسيق المستندات محليًا أولاً لـ Windows.",
        "  تطبيق يقوم على الخصوصية أولاً، وتنظيف النص بالذكاء الاصطناعي وتنسيق المستندات محليًا أولاً لـ Windows و macOS و Linux.",
    ),
    "README.hi.md": (
        "  Windows के लिए एक गोपनीयता-प्रथम, स्थानीय-प्रथम AI टेक्स्ट क्लीनअप और दस्तावेज़ फ़ॉर्मेटिंग एप्लिकेशन।",
        "  Windows, macOS और Linux के लिए एक गोपनीयता-प्रथम, स्थानीय-प्रथम AI टेक्स्ट क्लीनअप और दस्तावेज़ फ़ॉर्मेटिंग एप्लिकेशन।",
    ),
}
DESKTOP_ENVIRONMENT_REPLACEMENTS = {
    "README.md": (
        "- A current supported Windows desktop environment",
        "- A current supported Windows, macOS, or Linux desktop environment",
    ),
    "README.zh-CN.md": (
        "- 当前支持的 Windows 桌面环境",
        "- 当前支持的 Windows、macOS 或 Linux 桌面环境",
    ),
    "README.zh-TW.md": (
        "- 目前支援的 Windows 桌面環境",
        "- 目前支援的 Windows、macOS 或 Linux 桌面環境",
    ),
    "README.ja.md": (
        "- 現在サポートされている Windows デスクトップ環境",
        "- 現在サポートされている Windows、macOS、Linux デスクトップ環境",
    ),
    "README.ko.md": (
        "- 현재 지원되는 Windows 데스크탑 환경",
        "- 현재 지원되는 Windows, macOS, Linux 데스크탑 환경",
    ),
    "README.es.md": (
        "- Un entorno de escritorio Windows compatible actualmente",
        "- Un entorno de escritorio Windows, macOS o Linux compatible actualmente",
    ),
    "README.fr.md": (
        "- Un environnement de bureau Windows actuellement pris en charge",
        "- Un environnement de bureau Windows, macOS ou Linux actuellement pris en charge",
    ),
    "README.de.md": (
        "- Eine aktuell unterstützte Windows-Desktopumgebung",
        "- Eine aktuell unterstützte Windows-, macOS- oder Linux-Desktopumgebung",
    ),
    "README.pt-BR.md": (
        "- Um ambiente de desktop Windows atualmente suportado",
        "- Um ambiente de desktop Windows, macOS ou Linux atualmente suportado",
    ),
    "README.ru.md": (
        "- Текущая поддерживаемая среда рабочего стола Windows.",
        "- Текущая поддерживаемая среда рабочего стола Windows, macOS и Linux.",
    ),
    "README.ar.md": (
        "- بيئة سطح المكتب Windows المدعومة حاليًا",
        "- بيئة سطح المكتب Windows و macOS و Linux المدعومة حاليًا",
    ),
    "README.hi.md": (
        "- एक वर्तमान समर्थित Windows डेस्कटॉप वातावरण",
        "- एक वर्तमान समर्थित Windows, macOS और Linux डेस्कटॉप वातावरण",
    ),
}
DEVELOPMENT_CI_REPLACEMENTS = {
    "README.zh-CN.md": (
        "使用 Python 3.12 和开发附加功能。该项目的 Windows 工具由 CI 在 Windows 运行器上执行。",
        "使用 Python 3.12 和开发附加功能。该项目的所有平台工具由 CI 在真实的 Windows、macOS 和 Linux 运行器上执行。",
    ),
    "README.zh-TW.md": (
        "使用 Python 3.12 和開發附加功能。此專案的 Windows 工具由 CI 在 Windows 運行器上執行。",
        "使用 Python 3.12 和開發附加功能。此專案的所有平台工具由 CI 在真實的 Windows、macOS 和 Linux 運行器上執行。",
    ),
    "README.ja.md": (
        "Python 3.12 および開発エクストラを使用します。プロジェクトの Windows ツールは、Windows ランナー上の CI によって実行されます。",
        "Python 3.12 および開発エクストラを使用します。プロジェクトの全プラットフォーム ツールは、実際の Windows、macOS、Linux ランナー上の CI によって実行されます。",
    ),
    "README.ko.md": (
        "Python 3.12 및 개발 추가 기능을 사용하세요. 프로젝트의 Windows 도구는 Windows 실행기에서 CI에 의해 실행됩니다.",
        "Python 3.12 및 개발 추가 기능을 사용하세요. 프로젝트의 모든 플랫폼 도구는 실제 Windows, macOS, Linux 실행기에서 CI에 의해 실행됩니다.",
    ),
    "README.es.md": (
        "Utilice Python 3.12 y los extras de desarrollo. CI ejerce las herramientas Windows del proyecto en un ejecutor Windows.",
        "Utilice Python 3.12 y los extras de desarrollo. Las herramientas de todas las plataformas del proyecto se ejecutan en CI en ejecutores reales de Windows, macOS y Linux.",
    ),
    "README.fr.md": (
        "Utilisez Python 3.12 et les extras de développement. L’outillage Windows du projet est exercé par CI sur un coureur Windows.",
        "Utilisez Python 3.12 et les extras de développement. L’outillage de toutes les plateformes du projet est exercé par CI sur de vrais coureurs Windows, macOS et Linux.",
    ),
    "README.de.md": (
        "Verwenden Sie Python 3.12 und die Entwicklungs-Extras. Die Windows-Tools des Projekts werden von CI auf einem Windows-Läufer ausgeführt.",
        "Verwenden Sie Python 3.12 und die Entwicklungs-Extras. Alle Plattform-Tools des Projekts werden von CI auf echten Windows-, macOS- und Linux-Läufern ausgeführt.",
    ),
    "README.pt-BR.md": (
        "Use Python 3.12 e os extras de desenvolvimento. As ferramentas Windows do projeto são exercidas pelo CI em um executor Windows.",
        "Use Python 3.12 e os extras de desenvolvimento. As ferramentas de todas as plataformas do projeto são exercidas pelo CI em executores reais de Windows, macOS e Linux.",
    ),
    "README.ru.md": (
        "Используйте Python 3.12 и дополнительные средства разработки. Инструментарий Windows проекта используется CI на бегуне Windows.",
        "Используйте Python 3.12 и дополнительные средства разработки. Инструментарий всех платформ проекта используется CI на реальных бегунах Windows, macOS и Linux.",
    ),
    "README.ar.md": (
        "استخدم Python 3.12 وإضافات التطوير. يتم ممارسة أدوات المشروع Windows بواسطة CI على عداء Windows.",
        "استخدم Python 3.12 وإضافات التطوير. يتم ممارسة أدوات جميع منصات المشروع بواسطة CI على عداءات حقيقية لـ Windows و macOS و Linux.",
    ),
    "README.hi.md": (
        "Python 3.12 और विकास अतिरिक्त का उपयोग करें। प्रोजेक्ट की Windows टूलींग का प्रयोग CI द्वारा Windows धावक पर किया जाता है।",
        "Python 3.12 और विकास अतिरिक्त का उपयोग करें। प्रोजेक्ट के सभी प्लेटफ़ॉर्म टूलिंग का प्रयोग CI द्वारा वास्तविक Windows, macOS और Linux धावकों पर किया जाता है।",
    ),
}
PLATFORM_ARTIFACTS = (
    "- `CleanText-Studio-v2.5.0-macOS-arm64.zip`\n",
    "- `CleanText-Studio-v2.5.0-Linux-x86_64.tar.gz`\n",
)


def sync_file(name: str) -> None:
    path = ROOT / name
    content = path.read_text(encoding="utf-8")
    old_heading = DOWNLOAD_HEADINGS[name]
    new_heading = DOWNLOAD_HEADING_NEW[name]
    duplicate_heading = DUPLICATE_DOWNLOAD_HEADINGS.get(name)
    if duplicate_heading:
        content = content.replace(duplicate_heading, new_heading, 1)
    content = content.replace(new_heading + ", macOS, and Linux", new_heading, 1)
    if new_heading not in content:
        content = content.replace(old_heading, new_heading, 1)
    content = content.replace('href="#download-for-windows"', 'href="#download"')

    windows_badge = '<img src="https://img.shields.io/badge/Windows-x64-0078D4" alt="Windows x64">'
    platform_badges = (
        windows_badge
        + '\n  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon-000000" alt="macOS Apple Silicon">'
        + '\n  <img src="https://img.shields.io/badge/Linux-x86_64-FCC624" alt="Linux x86_64">'
    )
    if "macOS-Apple" not in content:
        content = content.replace(windows_badge, platform_badges, 1)
    content = re.sub(
        r"(  <img src=\"https://img\.shields\.io/badge/macOS-Apple%20Silicon-000000\" "
        r"alt=\"macOS Apple Silicon\">\n"
        r"  <img src=\"https://img\.shields\.io/badge/Linux-x86_64-FCC624\" "
        r"alt=\"Linux x86_64\">\n)+",
        r"  <img src=\"https://img.shields.io/badge/macOS-Apple%20Silicon-000000\" "
        r"alt=\"macOS Apple Silicon\">\n"
        r"  <img src=\"https://img.shields.io/badge/Linux-x86_64-FCC624\" "
        r"alt=\"Linux x86_64\">\n",
        content,
    )

    old_intro, new_intro = INTRO_REPLACEMENTS[name]
    content = content.replace(old_intro, new_intro, 1)
    old_nav = DOWNLOAD_HEADINGS[name].replace("## ", "").strip()
    new_nav = DOWNLOAD_HEADING_NEW[name].replace("## ", "").strip()
    content = content.replace(f"<strong>{old_nav}</strong>", f"<strong>{new_nav}</strong>", 1)

    portable = "- `CleanText-Studio-v2.5.0-Windows-x64-Portable.zip`\n"
    if "CleanText-Studio-v2.5.0-macOS-arm64.zip" not in content:
        content = content.replace(portable, portable + "".join(PLATFORM_ARTIFACTS), 1)
    if name == "README.pt-BR.md":
        content = content.replace(
            "-`CleanText-Studio-v2.5.0-Windows-x64-Portable.zip`",
            "- `CleanText-Studio-v2.5.0-Windows-x64-Portable.zip`\n"
            + "".join(PLATFORM_ARTIFACTS),
            1,
        )

    if name == "README.md":
        content = content.replace(
            "The project’s Windows tooling is exercised by CI on a Windows runner.",
            "All platform tooling is exercised by CI on real Windows, macOS, and Linux runners.",
        )
        content = content.replace(
            "The project’s All platform tooling is exercised by CI on real Windows, macOS, and Linux runners.",
            "All platform tooling is exercised by CI on real Windows, macOS, and Linux runners.",
        )
    old_env, new_env = DESKTOP_ENVIRONMENT_REPLACEMENTS[name]
    content = content.replace(old_env, new_env, 1)
    if name in DEVELOPMENT_CI_REPLACEMENTS:
        old_dev, new_dev = DEVELOPMENT_CI_REPLACEMENTS[name]
        content = content.replace(old_dev, new_dev, 1)

    path.write_text(content.rstrip() + "\n", encoding="utf-8")
    print(name)


def main() -> int:
    for name in README_FILES:
        sync_file(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
