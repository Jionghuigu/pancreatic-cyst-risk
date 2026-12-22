from core.theme import CSS


def test_theme_contains_core_selectors():
    for selector in [
        ".brandline",
        ".research-notice",
        ".result-shell",
        ".meter",
        ".footerline",
    ]:
        assert selector in CSS


def test_theme_keeps_design_tokens():
    for token in ["--accent: #21745b", "--warn: #9a6327", "--danger: #9b4242"]:
        assert token in CSS
