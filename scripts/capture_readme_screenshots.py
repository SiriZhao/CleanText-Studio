"""Capture the official v2.1.0 README images from the real Qt application.

The script uses native Windows Qt rendering, the application's FontManager,
the production cleaning pipeline, and public synthetic content.  It never
opens a browser, reads provider credentials, or paints a mock interface.
"""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtGui import QColor, QPainter, QPalette, QPixmap
from PySide6.QtWidgets import QApplication

from cleantext_studio.about_dialog import AboutDialog
from cleantext_studio.ai_dialogs import ProviderDialog
from cleantext_studio.app import MainWindow
from cleantext_studio.cleaners import clean_text
from cleantext_studio.exporters import export_docx_tree
from cleantext_studio.font_manager import FontManager
from cleantext_studio.help_dialog import HelpDialog
from cleantext_studio.models import CleanOptions, DocumentTemplate
from cleantext_studio.theme import Theme

ROOT = Path(__file__).parents[1]
OUTPUT = ROOT / "assets" / "screenshots" / "v2.1.0"
TEMP = ROOT / ".tmp" / "v2.1.0-screenshots"
WINDOW_SIZE = (1920, 1080)
DIALOG_SIZE = WINDOW_SIZE
MIN_BYTES = 20_000

MAIN_SAMPLE = r"""# Structured research notes

---

**Goal:** turn copied material into an editable document. ✨

- Preserve meaningful headings and lists
- Remove decorative formatting residue

| Capability | Structured result | Example |
| --- | --- | --- |
| Tables | Native Word table | Two-column summary |
| Equations | Editable Word equation | \( E=mc^2 \) |

\[
S = k_B \ln \Omega
\]

https://example.com/reference
"""

TABLE_SAMPLE = r"""# Experimental summary

The preview and DOCX export consume the same document tree.

<table>
<tr><th rowspan="2">Parameter</th><th colspan="2">Structured result</th></tr>
<tr><td>Formula</td><td>Interpretation</td></tr>
<tr><td>Learning rate</td><td>\(\alpha=0.3\)</td><td>Moderate adaptation</td></tr>
<tr><td>Energy</td><td>\(E=mc^2\)</td><td>Editable equation</td></tr>
</table>
"""

FORMULA_SAMPLE = r"""# Formula-aware document preview

The distribution evolves according to

$$
\frac{\partial p(x,t)}{\partial t}
$$

For each network neighborhood:

$$
\sum_{j \in \mathcal{N}(i,t)} x_j(t)
$$

The interaction update is

$$
\begin{cases}
x_i(t+1)=x_i(t)+\mu[x_j(t)-x_i(t)] \\
x_j(t+1)=x_j(t)+\mu[x_i(t)-x_j(t)]
\end{cases}
$$
"""

SAMPLE_BY_LOCALE = {
    "en_US": MAIN_SAMPLE,
    "zh_CN": "# 文档结构恢复示例\n\n**目标：** 将复制文本整理为可编辑文档。✨\n\n- 保留标题与列表\n- 恢复表格和公式\n\n\\[E=mc^2\\]\n",
    "zh_TW": "# 文件結構恢復範例\n\n**目標：** 將複製文字整理為可編輯文件。✨\n\n- 保留標題與清單\n- 恢復表格與公式\n\n\\[E=mc^2\\]\n",
    "ja_JP": "# 文書構造の復元例\n\n**目的:** コピーした文章を編集可能な文書に整えます。✨\n\n- 見出しとリストを保持\n- 表と数式を復元\n\n\\[E=mc^2\\]\n",
    "ko_KR": "# 문서 구조 복구 예시\n\n**목표:** 복사한 텍스트를 편집 가능한 문서로 정리합니다. ✨\n\n- 제목과 목록 유지\n- 표와 수식 복구\n\n\\[E=mc^2\\]\n",
    "es_ES": "# Ejemplo de recuperación de estructura\n\n**Objetivo:** convertir texto copiado en un documento editable. ✨\n\n- Conservar títulos y listas\n- Recuperar tablas y fórmulas\n\n\\[E=mc^2\\]\n",
    "fr_FR": "# Exemple de récupération de structure\n\n**Objectif :** transformer un texte copié en document modifiable. ✨\n\n- Conserver les titres et les listes\n- Restaurer les tableaux et les formules\n\n\\[E=mc^2\\]\n",
    "de_DE": "# Beispiel für Strukturwiederherstellung\n\n**Ziel:** kopierten Text in ein bearbeitbares Dokument umwandeln. ✨\n\n- Überschriften und Listen erhalten\n- Tabellen und Formeln wiederherstellen\n\n\\[E=mc^2\\]\n",
    "pt_BR": "# Exemplo de recuperação de estrutura\n\n**Objetivo:** transformar texto copiado em um documento editável. ✨\n\n- Preservar títulos e listas\n- Recuperar tabelas e fórmulas\n\n\\[E=mc^2\\]\n",
    "ru_RU": "# Пример восстановления структуры\n\n**Цель:** превратить скопированный текст в редактируемый документ. ✨\n\n- Сохранить заголовки и списки\n- Восстановить таблицы и формулы\n\n\\[E=mc^2\\]\n",
    "ar": "# مثال لاستعادة بنية المستند\n\n**الهدف:** تحويل النص المنسوخ إلى مستند قابل للتحرير. ✨\n\n- الاحتفاظ بالعناوين والقوائم\n- استعادة الجداول والمعادلات\n\n\\[E=mc^2\\]\n",
    "hi_IN": "# दस्तावेज़ संरचना पुनर्प्राप्ति उदाहरण\n\n**लक्ष्य:** कॉपी किए गए पाठ को संपादन योग्य दस्तावेज़ में बदलना। ✨\n\n- शीर्षक और सूचियाँ सुरक्षित रखें\n- तालिकाएँ और सूत्र पुनर्प्राप्त करें\n\n\\[E=mc^2\\]\n",
}

LOCALE_FILES = {
    "en_US": "locale-main-en.png",
    "zh_CN": "locale-main-zh-CN.png",
    "zh_TW": "locale-main-zh-TW.png",
    "ja_JP": "locale-main-ja.png",
    "ko_KR": "locale-main-ko.png",
    "es_ES": "locale-main-es.png",
    "fr_FR": "locale-main-fr.png",
    "de_DE": "locale-main-de.png",
    "pt_BR": "locale-main-pt-BR.png",
    "ru_RU": "locale-main-ru.png",
    "ar": "locale-main-ar.png",
    "hi_IN": "locale-main-hi.png",
}

EXPECTED = {
    "01-main-light-en.png",
    "02-main-dark-en.png",
    "03-before-after-en.png",
    "04-table-preview-en.png",
    "05-formula-preview-en.png",
    "06-word-export-en.png",
    "07-settings-en.png",
    "08-ai-config-en.png",
    "09-help-en.png",
    "10-about-en.png",
    *LOCALE_FILES.values(),
}


def pump(app: QApplication, milliseconds: int = 350) -> None:
    deadline = time.monotonic() + milliseconds / 1_000
    while time.monotonic() < deadline:
        app.processEvents()


def save_widget(
    widget: object,
    path: Path,
    app: QApplication,
    background: QColor | None = None,
    size: tuple[int, int] = WINDOW_SIZE,
) -> None:
    window = widget
    window.resize(*size)  # type: ignore[attr-defined]
    window.show()  # type: ignore[attr-defined]
    pump(app, 500)
    if background is None:
        pixmap = window.grab()  # type: ignore[attr-defined]
    else:
        grabbed = window.grab()  # type: ignore[attr-defined]
        pixmap = QPixmap(grabbed.size())
        pixmap.fill(background)
        painter = QPainter(pixmap)
        painter.drawPixmap(0, 0, grabbed)
        painter.end()
    # PNG compression is lossless, so the default encoder preserves UI text
    # without inflating each 4K capture to tens of megabytes.
    if not pixmap.save(str(path), "PNG"):
        raise RuntimeError(f"could not write {path}")
    window.hide()  # type: ignore[attr-defined]


def set_locale(window: MainWindow, locale: str, app: QApplication) -> None:
    window.i18n.set_language(locale)
    app.setFont(FontManager(locale=locale).application_font())
    pump(app, 250)


def load_result(window: MainWindow, sample: str, app: QApplication, mode: int) -> object:
    result = clean_text(sample, CleanOptions())
    if result.structure_report.get("degraded_nodes", 0):
        raise RuntimeError("showcase sample unexpectedly requires a degraded node")
    window.input.setPlainText(sample)
    window._cleaned(result)
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    window.result_mode.setCurrentIndex(mode)
    pump(app, 450)
    return result


def capture_word_output(tree: object, path: Path) -> None:
    """Render a page image from a DOCX that Microsoft Word opened and exported."""
    TEMP.mkdir(parents=True, exist_ok=True)
    docx = TEMP / "CleanText-Studio-v2.1.0-Word-example.docx"
    pdf = TEMP / "CleanText-Studio-v2.1.0-Word-example.pdf"
    export_docx_tree(  # type: ignore[arg-type]
        tree,
        docx,
        DocumentTemplate(
            name="English showcase",
            title_font="Arial",
            body_font="Calibri",
            title_size=22,
            body_size=12,
            line_spacing=1.35,
            first_line_chars=0,
            margin_cm=2.54,
        ),
    )

    docx_arg = str(docx.resolve()).replace("'", "''")
    pdf_arg = str(pdf.resolve()).replace("'", "''")
    word_script = (
        "$word = New-Object -ComObject Word.Application\n"
        "$word.Visible = $false\n"
        "$word.DisplayAlerts = 0\n"
        "$doc = $null\n"
        "try {\n"
        f"  $doc = $word.Documents.Open('{docx_arg}', $false, $true)\n"
        f"  $doc.ExportAsFixedFormat('{pdf_arg}', 17)\n"
        "} finally {\n"
        "  if ($null -ne $doc) { $doc.Close($false) }\n"
        "  $word.Quit()\n"
        "}\n"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", word_script],
        check=True,
    )

    output_stem = TEMP / "word-page"
    subprocess.run(
        [
            "pdftoppm",
            "-png",
            "-f",
            "1",
            "-singlefile",
            "-r",
            "220",
            str(pdf),
            str(output_stem),
        ],
        check=True,
    )
    rendered = output_stem.with_suffix(".png")
    rendered.replace(path)


def validate() -> None:
    found = {path.name for path in OUTPUT.glob("*.png")}
    missing = EXPECTED - found
    unexpected = found - EXPECTED
    small = [
        name
        for name in sorted(EXPECTED & found)
        if (OUTPUT / name).stat().st_size < MIN_BYTES
    ]
    if missing or unexpected or small:
        raise RuntimeError(
            f"bad screenshot set; missing={sorted(missing)}, "
            f"unexpected={sorted(unexpected)}, too_small={small}"
        )


def main() -> int:
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for path in OUTPUT.glob("*.png"):
        path.unlink()

    app = QApplication.instance() or QApplication([])
    app.setApplicationName("CleanText Studio")
    app.setFont(FontManager(locale="en_US").application_font())

    window = MainWindow()
    window.resize(*WINDOW_SIZE)
    set_locale(window, "en_US", app)
    window.apply_theme(Theme.LIGHT)
    window.show()

    load_result(window, MAIN_SAMPLE, app, mode=1)
    save_widget(window, OUTPUT / "01-main-light-en.png", app)

    window.apply_theme(Theme.DARK)
    load_result(window, MAIN_SAMPLE, app, mode=1)
    save_widget(window, OUTPUT / "02-main-dark-en.png", app)

    window.apply_theme(Theme.LIGHT)
    load_result(window, MAIN_SAMPLE, app, mode=0)
    save_widget(window, OUTPUT / "03-before-after-en.png", app)

    load_result(window, TABLE_SAMPLE, app, mode=1)
    save_widget(window, OUTPUT / "04-table-preview-en.png", app)

    formula_result = load_result(window, FORMULA_SAMPLE, app, mode=1)
    save_widget(window, OUTPUT / "05-formula-preview-en.png", app)
    capture_word_output(formula_result.document_tree, OUTPUT / "06-word-export-en.png")

    load_result(window, MAIN_SAMPLE, app, mode=0)
    window.clean_instructional.setChecked(True)
    window.math_output_mode.setCurrentIndex(1)
    pump(app, 250)
    save_widget(window, OUTPUT / "07-settings-en.png", app)
    window.clean_instructional.setChecked(False)
    window.math_output_mode.setCurrentIndex(0)

    provider = ProviderDialog(window)
    provider.setWindowTitle(window.tr("ai.title"))
    palette = provider.palette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#f5f7fb"))
    provider.setPalette(palette)
    provider.setAutoFillBackground(True)
    dialog_background = QColor("#f5f7fb")
    save_widget(
        provider,
        OUTPUT / "08-ai-config-en.png",
        app,
        dialog_background,
        DIALOG_SIZE,
    )
    save_widget(
        HelpDialog(window.i18n, window),
        OUTPUT / "09-help-en.png",
        app,
        dialog_background,
        DIALOG_SIZE,
    )
    save_widget(
        AboutDialog(window.i18n, window),
        OUTPUT / "10-about-en.png",
        app,
        dialog_background,
        DIALOG_SIZE,
    )

    window.apply_theme(Theme.LIGHT)
    for locale, filename in LOCALE_FILES.items():
        set_locale(window, locale, app)
        load_result(window, SAMPLE_BY_LOCALE[locale], app, mode=2 if locale == "en_US" else 1)
        save_widget(window, OUTPUT / filename, app)

    window.close()
    validate()
    print(f"Captured {len(EXPECTED)} real v2.1.0 screenshots in {OUTPUT}")
    print(f"Word source DOCX: {TEMP / 'CleanText-Studio-v2.1.0-Word-example.docx'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
