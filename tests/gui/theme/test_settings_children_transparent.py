"""Regression coverage for settings scroll surfaces."""

from cleantext_studio.theme import Theme, stylesheet


def test_settings_content_matches_its_card_and_hides_the_viewport_edge() -> None:
    css = stylesheet(Theme.LIGHT)
    assert "QScrollArea#settingsScrollView, QScrollArea#settingsScrollView::viewport" in css
    assert "QScrollArea#settingsScrollView::viewport" in css
    assert "QScrollArea::viewport, QAbstractScrollArea::viewport" in css
    assert "QScrollArea::viewport, QAbstractScrollArea::viewport { background:#ffffff;" in css
