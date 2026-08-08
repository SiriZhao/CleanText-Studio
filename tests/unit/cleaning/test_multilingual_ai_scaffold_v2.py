import pytest

from cleantext_studio.cleaners import clean_text
from cleantext_studio.models import CleanOptions


@pytest.mark.parametrize(
    ("source", "body"),
    [
        ("Certainly: This is the retained body.", "This is the retained body."),
        ("Por supuesto: Este texto se conserva.", "Este texto se conserva."),
        ("Конечно: Этот текст сохраняется.", "Этот текст сохраняется."),
        ("بالطبع: يبقى هذا النص.", "يبقى هذا النص."),
        ("もちろん：本文は保持されます。", "本文は保持されます。"),
    ],
)
def test_high_confidence_multilingual_chat_prefix_is_removed(source: str, body: str) -> None:
    result = clean_text(source, CleanOptions(clean_instructional_labels=True))
    assert result.text == body


def test_uncertain_foreign_language_sentence_is_not_removed() -> None:
    source = "Sure methods improve reliability in this experiment."
    result = clean_text(source, CleanOptions(clean_instructional_labels=True))
    assert result.text == source
