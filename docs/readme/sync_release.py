"""Synchronize release facts and official screenshots across committed READMEs.

This tool is intentionally deterministic and offline.  It does not translate
prose; it updates only versioned assets and release URLs in already reviewed
localized pages.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
RELEASE = "https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.1.0"
LATEST = "https://github.com/SiriZhao/CleanText-Studio/releases/latest"
TRANSLATED_LICENSE_TARGETS = {
    "الترخيص",
    "LIZENZ",
    "LICENCIA",
    "LICENCE",
    "लाइसेंस",
    "ライセンス",
    "LICENÇA",
    "ЛИЦЕНЗИЯ",
}
README_HEROES = {
    "README.md": "locale-main-en.png",
    "README.zh-CN.md": "locale-main-zh-CN.png",
    "README.zh-TW.md": "locale-main-zh-TW.png",
    "README.ja.md": "locale-main-ja.png",
    "README.ko.md": "locale-main-ko.png",
    "README.es.md": "locale-main-es.png",
    "README.fr.md": "locale-main-fr.png",
    "README.de.md": "locale-main-de.png",
    "README.pt-BR.md": "locale-main-pt-BR.png",
    "README.ru.md": "locale-main-ru.png",
    "README.ar.md": "locale-main-ar.png",
    "README.hi.md": "locale-main-hi.png",
}
LATEST_LABELS = {
    "README.md": "Latest release",
    "README.zh-CN.md": "最新版本",
    "README.zh-TW.md": "最新版本",
    "README.ja.md": "最新リリース",
    "README.ko.md": "최신 릴리스",
    "README.es.md": "Última versión",
    "README.fr.md": "Dernière version",
    "README.de.md": "Neueste Version",
    "README.pt-BR.md": "Versão mais recente",
    "README.ru.md": "Последний выпуск",
    "README.ar.md": "أحدث إصدار",
    "README.hi.md": "नवीनतम रिलीज़",
}
WORD_ALT = {
    "README.zh-CN.md": "Microsoft Word 中的可编辑公式",
    "README.zh-TW.md": "Microsoft Word 中的可編輯公式",
    "README.ja.md": "Microsoft Word の編集可能な数式",
    "README.ko.md": "Microsoft Word의 편집 가능한 수식",
    "README.es.md": "Ecuaciones editables en Microsoft Word",
    "README.fr.md": "Équations modifiables dans Microsoft Word",
    "README.de.md": "Bearbeitbare Formeln in Microsoft Word",
    "README.pt-BR.md": "Equações editáveis no Microsoft Word",
    "README.ru.md": "Редактируемые формулы в Microsoft Word",
    "README.ar.md": "معادلات قابلة للتحرير في Microsoft Word",
    "README.hi.md": "Microsoft Word में संपादन योग्य समीकरण",
}
SETTINGS_ALT = {
    "README.zh-CN.md": "CleanText Studio 清理设置",
    "README.zh-TW.md": "CleanText Studio 清理設定",
    "README.ja.md": "CleanText Studio のクリーニング設定",
    "README.ko.md": "CleanText Studio 정리 설정",
    "README.es.md": "Ajustes de limpieza de CleanText Studio",
    "README.fr.md": "Réglages de nettoyage de CleanText Studio",
    "README.de.md": "Bereinigungseinstellungen in CleanText Studio",
    "README.pt-BR.md": "Configurações de limpeza do CleanText Studio",
    "README.ru.md": "Настройки очистки CleanText Studio",
    "README.ar.md": "إعدادات التنظيف في CleanText Studio",
    "README.hi.md": "CleanText Studio सफाई सेटिंग",
}


def _release_links(content: str) -> str:
    return re.sub(
        r"https://github\.com/SiriZhao/CleanText-Studio/releases/download/"
        r"v1\.6\.0/[A-Za-z0-9._-]+",
        RELEASE,
        content,
    )


def _remove_demo(content: str) -> str:
    return re.sub(
        r'\n<div align="center">\s*<img src="assets/demo\.gif".*?</div>\s*\n',
        "\n",
        content,
        count=1,
        flags=re.DOTALL,
    )


def _fix_known_links(content: str) -> str:
    for target in TRANSLATED_LICENSE_TARGETS:
        content = content.replace(f"]({target})", "](LICENSE)")
    return content


def _repair_localized_markdown(content: str) -> str:
    """Repair fence boundaries damaged by the original translation generator."""

    content = re.sub(
        r"(?m)^(\*\*[^*\n]+\*\*)```markdown$",
        r"\1\n\n```markdown",
        content,
    )
    content = re.sub(
        r"(?m)^```(\*\*[^*\n]+\*\*)```text$",
        r"```\n\n\1\n\n```text",
        content,
    )
    content = re.sub(r"(?m)^`$", "```", content)
    content = re.sub(
        r"(?m)^([^\n`].+?)```text$",
        r"\1\n\n```text",
        content,
    )
    content = re.sub(
        r"(?m)^```(##\s*[^\n]+)$",
        r"```\n\n\1",
        content,
    )
    content = re.sub(
        r"(?m)^([^\n`].+?)```powershell$",
        r"\1\n\n```powershell",
        content,
    )
    content = re.sub(
        r"(?m)^```(##\s*[^\n]+)```powershell$",
        r"```\n\n\1\n\n```powershell",
        content,
    )
    content = re.sub(
        r"(?m)^(\\.\\scripts\\build_windows\\.ps1)$\n```([^\n`#].+)$",
        r"\1\n```\n\n\2",
        content,
    )
    content = re.sub(
        r"(?m)^(Get-Content .+SHA256SUMS\\.txt)$\n```(##\s*[^\n]+)$",
        r"\1\n```\n\n\2",
        content,
    )
    content = re.sub(
        r"(?m)^```(?!markdown$|text$|powershell$|bash$|shell$)([^`#\n].+)$",
        r"```\n\n\1",
        content,
    )
    return content.replace(
        "使用 Inno Setup 進行 __TOKEN17__ 進行便攜式安裝，"
        "使用 Inno Setup 進行 __TOK",
        "使用 Inno Setup 建立 Windows 安裝程式，並使用 "
        "pytest/Ruff/mypy 進行品質檢查。",
    )


def _ensure_latest_link(name: str, content: str) -> str:
    if LATEST in content:
        return content
    marker = f"**[{LATEST_LABELS[name]}]({LATEST})**"
    release_match = re.search(
        rf"(?m)^.*{re.escape(RELEASE)}.*$",
        content,
    )
    if release_match:
        end = release_match.end()
        return content[:end] + f"\n\n{marker}" + content[end:]
    return marker + "\n\n" + content


def _sync_localized(name: str, content: str) -> str:
    content = _repair_localized_markdown(content)
    content = content.replace(
        "assets/screenshots/v2.1.0/01-main-light.png",
        f"assets/screenshots/v2.1.0/{README_HEROES[name]}",
        1,
    )
    content = content.replace(
        "assets/screenshots/v2.1.0/05-table-export.png",
        "assets/screenshots/v2.1.0/04-table-preview-en.png",
    )
    content = content.replace(
        "assets/screenshots/v2.1.0/03-before-after-light.png",
        "assets/screenshots/v2.1.0/03-before-after-en.png",
    )
    formula_old = "assets/screenshots/v2.1.0/06-word-export.png"
    formula_new = "assets/screenshots/v2.1.0/05-formula-preview-en.png"
    content = content.replace(formula_old, formula_new)
    formula_line = next(
        (line for line in content.splitlines() if formula_new in line),
        "",
    )
    word_line = (
        f"\n![{WORD_ALT[name]}]"
        "(assets/screenshots/v2.1.0/06-word-export-en.png)"
    )
    if formula_line and "06-word-export-en.png" not in content:
        content = content.replace(formula_line, formula_line + word_line, 1)

    old_settings = "assets/screenshots/v2.1.0/07-settings.png"
    content = content.replace(
        old_settings,
        "assets/screenshots/v2.1.0/02-main-dark-en.png",
        1,
    )
    content = content.replace(
        old_settings,
        "assets/screenshots/v2.1.0/08-ai-config-en.png",
        1,
    )
    dark_line = next(
        (
            line
            for line in content.splitlines()
            if "assets/screenshots/v2.1.0/02-main-dark-en.png" in line
        ),
        "",
    )
    settings_line = (
        f"\n![{SETTINGS_ALT[name]}]"
        "(assets/screenshots/v2.1.0/07-settings-en.png)"
    )
    if dark_line and "07-settings-en.png" not in content:
        content = content.replace(dark_line, dark_line + settings_line, 1)
    return content


def _sync_english(content: str) -> str:
    replacements = {
        "01-main-light.png": "locale-main-en.png",
        "02-main-dark.png": "02-main-dark-en.png",
        "03-before-after-light.png": "03-before-after-en.png",
        "05-table-export.png": "04-table-preview-en.png",
        "06-word-export.png": "06-word-export-en.png",
        "07-settings.png": "07-settings-en.png",
        "08-about.png": "10-about-en.png",
    }
    for old, new in replacements.items():
        content = content.replace(old, new)
    table_line = next(
        (
            line
            for line in content.splitlines()
            if "assets/screenshots/v2.1.0/04-table-preview-en.png" in line
        ),
        "",
    )
    formula_line = (
        '  <img src="assets/screenshots/v2.1.0/05-formula-preview-en.png" '
        'alt="Formula-aware preview with fractions, scripts, sums, and cases" width="48%">'
    )
    if table_line and "05-formula-preview-en.png" not in content:
        content = content.replace(table_line, table_line + "\n" + formula_line, 1)
    main_line = (
        '  <img src="assets/screenshots/v2.1.0/01-main-light-en.png" '
        'alt="CleanText Studio light theme document preview" width="48%">'
    )
    dark_line = next(
        (
            line
            for line in content.splitlines()
            if "assets/screenshots/v2.1.0/02-main-dark-en.png" in line
        ),
        "",
    )
    if dark_line and "01-main-light-en.png" not in content:
        content = content.replace(dark_line, main_line + "\n" + dark_line, 1)
    about_line = next(
        (
            line
            for line in content.splitlines()
            if "assets/screenshots/v2.1.0/10-about-en.png" in line
        ),
        "",
    )
    dialogs = (
        '  <img src="assets/screenshots/v2.1.0/08-ai-config-en.png" '
        'alt="AI provider configuration with no API Key entered" width="48%">\n'
        '  <img src="assets/screenshots/v2.1.0/09-help-en.png" '
        'alt="Localized CleanText Studio help dialog" width="48%">'
    )
    if about_line and "08-ai-config-en.png" not in content:
        content = content.replace(about_line, about_line + "\n" + dialogs, 1)
    artifact_block = (
        "\nPublished release filenames:\n\n"
        "- `CleanText-Studio-v2.1.0-Windows-x64-Setup.exe`\n"
        "- `CleanText-Studio-v2.1.0-Windows-x64-Portable.zip`\n"
        "- `SHA256SUMS.txt`\n"
    )
    if "CleanText-Studio-v2.1.0-Windows-x64-Portable.zip" not in content:
        anchor = "### Verify a download"
        content = content.replace(anchor, artifact_block + "\n" + anchor, 1)
    return content


def main() -> int:
    for name in README_HEROES:
        path = ROOT / name
        content = path.read_text(encoding="utf-8")
        content = _fix_known_links(_release_links(_remove_demo(content)))
        content = _sync_english(content) if name == "README.md" else _sync_localized(name, content)
        content = _ensure_latest_link(name, content)
        path.write_text(content.rstrip() + "\n", encoding="utf-8")
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
