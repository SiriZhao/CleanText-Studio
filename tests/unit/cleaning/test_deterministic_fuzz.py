from __future__ import annotations

import random

from cleantext_studio.cleaners import clean_text


def test_deterministic_fuzz_corpus_is_reproducible() -> None:
    rng = random.Random(20260811)
    cases = [
        "| a | b |\n| - | - |\n| 1 | 2 |",
        "before $E=mc^2$ after",
        "标题\n\n段落\n\n- 项目一\n- 项目二",
        "mixed 中文 and English text with  extra  spaces",
        "\\begin{cases}a & b \\\\ c & d\\end{cases}",
        "A\n\n\nB",
        "\r\nWindows line endings\r\n",
    ]
    for _index in range(80):
        source = rng.choice(cases)
        if rng.random() < 0.4:
            source = source.replace("|", rng.choice(["|", "¦", "\\|"]))
        if rng.random() < 0.3:
            source += rng.choice([" ", "  ", "\n", "\r\n"])
        first = clean_text(source)
        second = clean_text(source)
        assert first.text == second.text
        assert first.structure_report == second.structure_report
        assert "CTSMATH" not in first.text
