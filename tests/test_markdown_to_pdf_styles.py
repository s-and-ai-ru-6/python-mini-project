import copy
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from reportlab.lib import colors
from reportlab.lib.styles import StyleSheet1, getSampleStyleSheet

# Import only utilities/Markdown-PDF-Converter/markdown_to_pdf.py
MODULE_DIR = Path(__file__).resolve().parents[1] / "utilities" / "Markdown-PDF-Converter"
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import markdown_to_pdf  # noqa: E402


# Smallest valid input: exact 8 keys read by setup_styles (lines 90, 93, 101, 109, 119, 125, 164, 175)
MINIMAL_THEME = {
    "font_family_headings": "Times-Roman",
    "font_family_body": "Helvetica",
    "h1": "#000000",
    "h2": "#111111",
    "h3": "#222222",
    "text": "#333333",
    "quote_text": "#444444",
    "table_header_text": "#FFFFFF",
}

# Ordinary input: full Classic theme from THEMES (lines 25-43)
ORDINARY_CLASSIC_THEME = {
    "background": "#FFFFFF",
    "text": "#2C3E50",
    "h1": "#1A365D",
    "h2": "#2C3E50",
    "h3": "#34495E",
    "accent": "#2980B9",
    "code_bg": "#F8F9F9",
    "code_text": "#C0392B",
    "quote_bg": "#F4F6F6",
    "quote_text": "#7F8C8D",
    "quote_border": "#BDC3C7",
    "table_header_bg": "#34495E",
    "table_header_text": "#FFFFFF",
    "table_row_bg1": "#FFFFFF",
    "table_row_bg2": "#F2F4F4",
    "font_family_headings": "Times-Roman",
    "font_family_body": "Helvetica",
}


def test_setup_styles_smallest_valid_input():
    """Valid boundary: minimal 8-key theme produces all expected styles without mutating input."""
    # Preconditions: lines 90, 93, 101, 109, 119, 125, 164, 175 require the 8 theme keys.
    theme_input = copy.deepcopy(MINIMAL_THEME)
    styles = markdown_to_pdf.setup_styles(theme_input)

    assert isinstance(styles, StyleSheet1)
    assert theme_input == MINIMAL_THEME

    # Heading1 (lines 90-96)
    assert styles["Heading1"].fontName == "Times-Roman"
    assert styles["Heading1"].fontSize == 24
    assert styles["Heading1"].leading == 28
    assert styles["Heading1"].textColor == colors.HexColor("#000000")
    assert styles["Heading1"].spaceAfter == 12
    assert styles["Heading1"].spaceBefore == 10
    assert styles["Heading1"].keepWithNext is True

    # Heading2 (lines 98-104)
    assert styles["Heading2"].fontName == "Times-Roman"
    assert styles["Heading2"].fontSize == 18
    assert styles["Heading2"].leading == 22
    assert styles["Heading2"].textColor == colors.HexColor("#111111")
    assert styles["Heading2"].spaceBefore == 14
    assert styles["Heading2"].spaceAfter == 8
    assert styles["Heading2"].keepWithNext is True

    # Heading3 (lines 106-112)
    assert styles["Heading3"].fontName == "Times-Roman"
    assert styles["Heading3"].fontSize == 14
    assert styles["Heading3"].leading == 18
    assert styles["Heading3"].textColor == colors.HexColor("#222222")
    assert styles["Heading3"].spaceBefore == 12
    assert styles["Heading3"].spaceAfter == 6
    assert styles["Heading3"].keepWithNext is True

    # Heading4-6 (lines 115-122)
    for level in ("Heading4", "Heading5", "Heading6"):
        assert styles[level].fontName == "Times-Roman"
        assert styles[level].fontSize == 11.5
        assert styles[level].leading == 15
        assert styles[level].textColor == colors.HexColor("#333333")
        assert styles[level].spaceBefore == 10
        assert styles[level].spaceAfter == 4
        assert styles[level].keepWithNext is True

    # Normal & BodyText (lines 125-136)
    assert styles["Normal"].fontName == "Helvetica"
    assert styles["Normal"].fontSize == 10
    assert styles["Normal"].leading == 15
    assert styles["Normal"].textColor == colors.HexColor("#333333")
    assert styles["Normal"].spaceAfter == 10
    assert styles["BodyText"].fontName == "Helvetica"
    assert styles["BodyText"].textColor == colors.HexColor("#333333")

    # Custom styles (lines 139-187)
    assert styles["CustomListItem"].leftIndent == 24
    assert styles["CustomListItem"].firstLineIndent == -12
    assert styles["CustomListItem"].spaceAfter == 5

    assert styles["CodeStyle"].fontName == "Courier"
    assert styles["CodeStyle"].fontSize == 8.5
    assert styles["CodeStyle"].leading == 12
    assert styles["CodeStyle"].textColor == colors.HexColor("#333333")
    assert styles["CodeStyle"].spaceAfter == 0

    assert styles["QuoteParaStyle"].fontName == "Helvetica-Oblique"
    assert styles["QuoteParaStyle"].textColor == colors.HexColor("#444444")
    assert styles["QuoteParaStyle"].spaceAfter == 6

    assert styles["TableHeaderStyle"].fontName == "Times-Roman"
    assert styles["TableHeaderStyle"].fontSize == 9.5
    assert styles["TableHeaderStyle"].leading == 12
    assert styles["TableHeaderStyle"].textColor == colors.HexColor("#FFFFFF")

    assert styles["TableCellStyle"].fontSize == 9
    assert styles["TableCellStyle"].leading == 12
    assert styles["TableCellStyle"].spaceAfter == 0


def test_setup_styles_ordinary_input_classic_theme():
    """Valid interior: full Classic theme produces independently expected colors and fresh StyleSheet1."""
    # Precondition: lines 25-43 define THEMES['Classic']; line 87 creates a fresh StyleSheet1.
    styles_a = markdown_to_pdf.setup_styles(ORDINARY_CLASSIC_THEME)
    styles_b = markdown_to_pdf.setup_styles(ORDINARY_CLASSIC_THEME)

    assert styles_a is not styles_b
    assert styles_a["Heading1"].textColor == colors.HexColor("#1A365D")
    assert styles_a["Heading2"].textColor == colors.HexColor("#2C3E50")
    assert styles_a["Heading3"].textColor == colors.HexColor("#34495E")
    assert styles_a["Normal"].textColor == colors.HexColor("#2C3E50")
    assert styles_a["QuoteParaStyle"].fontName == "Helvetica-Oblique"
    assert styles_a["QuoteParaStyle"].textColor == colors.HexColor("#7F8C8D")
    assert styles_a["TableHeaderStyle"].textColor == colors.HexColor("#FFFFFF")


def test_setup_styles_non_helvetica_body_font_boundary():
    """Valid boundary: non-Helvetica font_family_body selects Times-Italic for QuoteParaStyle (line 163)."""
    # Precondition: line 163 branches on theme['font_family_body'] == 'Helvetica'.
    theme = dict(MINIMAL_THEME)
    theme["font_family_body"] = "Times-Roman"
    styles = markdown_to_pdf.setup_styles(theme)

    assert styles["Normal"].fontName == "Times-Roman"
    assert styles["QuoteParaStyle"].fontName == "Times-Italic"


def test_setup_styles_missing_bodytext_in_stylesheet_boundary():
    """Valid boundary: if getSampleStyleSheet() lacks BodyText, setup_styles still succeeds (line 131)."""
    # Precondition: line 131 guards `if 'BodyText' in styles:` before styling BodyText.
    base_styles = getSampleStyleSheet()
    del base_styles.byName["BodyText"]
    if "BodyText" in base_styles.byAlias:
        del base_styles.byAlias["BodyText"]

    with patch.object(markdown_to_pdf, "getSampleStyleSheet", return_value=base_styles):
        styles = markdown_to_pdf.setup_styles(MINIMAL_THEME)

    assert "BodyText" not in styles
    assert styles["Normal"].fontName == "Helvetica"


def test_setup_styles_missing_required_key_raises_key_error():
    """Unsupported boundary: omitting a required key from the minimal 8-key theme raises KeyError."""
    # Precondition: line 175 reads theme['table_header_text'] without fallback.
    incomplete_theme = dict(MINIMAL_THEME)
    del incomplete_theme["table_header_text"]

    with pytest.raises(KeyError) as exc_info:
        markdown_to_pdf.setup_styles(incomplete_theme)

    assert exc_info.value.args == ("table_header_text",)


def test_setup_styles_invalid_hex_color_raises_value_error():
    """Unsupported boundary: invalid hex color string raises ValueError via colors.HexColor (line 93)."""
    # Precondition: line 93 passes theme['h1'] to colors.HexColor.
    bad_color_theme = dict(MINIMAL_THEME)
    bad_color_theme["h1"] = "not-a-hex-color"

    with pytest.raises(ValueError):
        markdown_to_pdf.setup_styles(bad_color_theme)


def test_setup_styles_non_subscriptable_theme_raises_type_error():
    """Unsupported boundary: None theme raises TypeError (line 90)."""
    # Precondition: line 90 subscripts theme['font_family_headings'].
    with pytest.raises(TypeError):
        markdown_to_pdf.setup_styles(None)
