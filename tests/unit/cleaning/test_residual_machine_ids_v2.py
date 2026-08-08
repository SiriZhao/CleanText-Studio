from cleantext_studio.cleaners.residuals import detect_residuals


def test_unmatched_math_delimiter_uses_machine_readable_warning() -> None:
    warnings = detect_residuals("Text with $x+1 and no closing delimiter")
    assert [warning.kind for warning in warnings] == ["unmatched_math_delimiter"]
    assert all("公式" not in warning.suggestion for warning in warnings)
