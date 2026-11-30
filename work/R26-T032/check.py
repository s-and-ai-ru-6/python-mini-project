#!/usr/bin/env python3
"""Focused check runner for R26-T032 (setup_styles in markdown_to_pdf.py)."""

import json
import re
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
TEST_FILE = REPO_ROOT / "tests" / "test_markdown_to_pdf_styles.py"
PYPROJECT_FILE = REPO_ROOT / "pyproject.toml"
MODULE_PATH = REPO_ROOT / "utilities" / "Markdown-PDF-Converter" / "markdown_to_pdf.py"


def resolve_python_executable() -> Path:
    venv_python = REPO_ROOT / ".venv" / "bin" / "python"
    if venv_python.exists():
        return venv_python
    return Path(sys.executable)


def run_focused_pytest(python_exe: Path) -> dict:
    cmd = [
        str(python_exe),
        "-m",
        "pytest",
        "-c",
        str(PYPROJECT_FILE),
        str(TEST_FILE),
        "-v",
        "--tb=short",
    ]
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)
    if proc.returncode != 0:
        raise RuntimeError(f"Focused pytest failed with exit code {proc.returncode}")

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    passed_count = int(match.group(1)) if match else 0
    if passed_count <= 0:
        raise RuntimeError(f"Expected nonzero passed test count, got {passed_count}")

    return {
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "passed_count": passed_count,
        "stdout": proc.stdout,
    }


def collect_expected_vs_actual(python_exe: Path) -> dict:
    probe_script = r"""
import json
import sys
from pathlib import Path
from unittest.mock import patch

import markdown2
import pytest
import reportlab
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

repo_root = Path(sys.argv[1])
sys.path.insert(0, str(repo_root / "utilities" / "Markdown-PDF-Converter"))
import markdown_to_pdf

minimal_theme = {
    "font_family_headings": "Times-Roman",
    "font_family_body": "Helvetica",
    "h1": "#000000",
    "h2": "#111111",
    "h3": "#222222",
    "text": "#333333",
    "quote_text": "#444444",
    "table_header_text": "#FFFFFF",
}

classic_theme = dict(markdown_to_pdf.THEMES["Classic"])

results = []

# 1. Smallest valid input (minimal 8-key theme)
s_min = markdown_to_pdf.setup_styles(minimal_theme)
min_actual = {
    "Heading1.fontName": s_min["Heading1"].fontName,
    "Heading1.fontSize": s_min["Heading1"].fontSize,
    "Heading1.textColor": str(s_min["Heading1"].textColor),
    "QuoteParaStyle.fontName": s_min["QuoteParaStyle"].fontName,
    "TableHeaderStyle.textColor": str(s_min["TableHeaderStyle"].textColor),
}
min_expected = {
    "Heading1.fontName": "Times-Roman",
    "Heading1.fontSize": 24,
    "Heading1.textColor": str(colors.HexColor("#000000")),
    "QuoteParaStyle.fontName": "Helvetica-Oblique",
    "TableHeaderStyle.textColor": str(colors.HexColor("#FFFFFF")),
}
assert min_actual == min_expected, f"Mismatch: {min_actual} != {min_expected}"
results.append({
    "case": "smallest_valid_input",
    "partition": "valid_boundary",
    "precondition_source_lines": "lines 85-189 (REQUIRED_STYLE_THEME_KEYS)",
    "input": minimal_theme,
    "expected": min_expected,
    "actual": min_actual,
    "passed": True,
})

# 2. Ordinary input (THEMES['Classic'])
s_ord = markdown_to_pdf.setup_styles(classic_theme)
ord_actual = {
    "Heading1.textColor": str(s_ord["Heading1"].textColor),
    "Normal.textColor": str(s_ord["Normal"].textColor),
    "QuoteParaStyle.fontName": s_ord["QuoteParaStyle"].fontName,
    "QuoteParaStyle.textColor": str(s_ord["QuoteParaStyle"].textColor),
}
ord_expected = {
    "Heading1.textColor": str(colors.HexColor("#1A365D")),
    "Normal.textColor": str(colors.HexColor("#2C3E50")),
    "QuoteParaStyle.fontName": "Helvetica-Oblique",
    "QuoteParaStyle.textColor": str(colors.HexColor("#7F8C8D")),
}
assert ord_actual == ord_expected, f"Mismatch: {ord_actual} != {ord_expected}"
results.append({
    "case": "ordinary_classic_theme",
    "partition": "valid_interior",
    "precondition_source_lines": "lines 25-43 (THEMES['Classic']), line 87",
    "input": classic_theme,
    "expected": ord_expected,
    "actual": ord_actual,
    "passed": True,
})

# 3. Non-Helvetica body font boundary
non_helv = dict(minimal_theme, font_family_body="Times-Roman")
s_nh = markdown_to_pdf.setup_styles(non_helv)
assert s_nh["QuoteParaStyle"].fontName == "Times-Italic"
results.append({
    "case": "non_helvetica_body_font",
    "partition": "valid_boundary",
    "precondition_source_lines": "line 163 (font_family_body == 'Helvetica' branch)",
    "input": non_helv,
    "expected": {"QuoteParaStyle.fontName": "Times-Italic"},
    "actual": {"QuoteParaStyle.fontName": s_nh["QuoteParaStyle"].fontName},
    "passed": True,
})

# 4. Missing BodyText in stylesheet boundary
base_styles = getSampleStyleSheet()
del base_styles.byName["BodyText"]
if "BodyText" in base_styles.byAlias:
    del base_styles.byAlias["BodyText"]
with patch.object(markdown_to_pdf, "getSampleStyleSheet", return_value=base_styles):
    s_nobt = markdown_to_pdf.setup_styles(minimal_theme)
assert "BodyText" not in s_nobt
results.append({
    "case": "missing_bodytext_in_stylesheet",
    "partition": "valid_boundary",
    "precondition_source_lines": "line 131 (`if 'BodyText' in styles:`)",
    "input": {"theme": minimal_theme, "stylesheet_has_BodyText": False},
    "expected": {"BodyText_present": False},
    "actual": {"BodyText_present": "BodyText" in s_nobt},
    "passed": True,
})

# 5. Missing required key (unsupported boundary)
incomplete = dict(minimal_theme)
del incomplete["table_header_text"]
try:
    markdown_to_pdf.setup_styles(incomplete)
    raise AssertionError("Expected KeyError for missing table_header_text")
except KeyError as exc:
    assert exc.args == ("table_header_text",)
    results.append({
        "case": "missing_required_key",
        "partition": "explicitly_unsupported",
        "precondition_source_lines": "lines 85-106 & 175 (table_header_text required)",
        "input": incomplete,
        "expected": {"exception": "KeyError", "args": ["table_header_text"]},
        "actual": {"exception": type(exc).__name__, "args": list(exc.args)},
        "passed": True,
    })

# 6. Invalid hex color (unsupported boundary)
bad_color = dict(minimal_theme, h1="not-a-hex-color")
try:
    markdown_to_pdf.setup_styles(bad_color)
    raise AssertionError("Expected ValueError for invalid hex color")
except ValueError as exc:
    results.append({
        "case": "invalid_hex_color",
        "partition": "explicitly_unsupported",
        "precondition_source_lines": "line 93 (colors.HexColor(theme['h1']))",
        "input": bad_color,
        "expected": {"exception": "ValueError"},
        "actual": {"exception": type(exc).__name__, "message": str(exc)},
        "passed": True,
    })

# 7. Non-subscriptable theme (unsupported boundary)
try:
    markdown_to_pdf.setup_styles(None)
    raise AssertionError("Expected TypeError for None theme")
except TypeError as exc:
    results.append({
        "case": "non_subscriptable_theme_none",
        "partition": "explicitly_unsupported",
        "precondition_source_lines": "line 90/99 (theme subscript/membership)",
        "input": None,
        "expected": {"exception": "TypeError"},
        "actual": {"exception": type(exc).__name__, "message": str(exc)},
        "passed": True,
    })

payload = {
    "tool_versions": {
        "python": sys.version.split()[0],
        "pytest": pytest.__version__,
        "reportlab": reportlab.__version__,
        "markdown2": markdown2.__version__,
    },
    "results": results,
}
print(json.dumps(payload, indent=2))
"""
    proc = subprocess.run(
        [str(python_exe), "-c", probe_script, str(REPO_ROOT)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        if proc.stderr:
            print(proc.stderr, end="", file=sys.stderr)
        raise RuntimeError(f"Boundary probe failed with exit code {proc.returncode}")
    return json.loads(proc.stdout)


def main() -> int:
    python_exe = resolve_python_executable()
    pytest_summary = run_focused_pytest(python_exe)
    probe_data = collect_expected_vs_actual(python_exe)

    output = {
        "task": "R26-T032",
        "module": str(MODULE_PATH.relative_to(REPO_ROOT)),
        "function": "setup_styles",
        "pytest": {
            "command": pytest_summary["command"],
            "returncode": pytest_summary["returncode"],
            "passed_count": pytest_summary["passed_count"],
        },
        "tool_versions": probe_data["tool_versions"],
        "cases": probe_data["results"],
    }

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    results_path = WORK_DIR / "results.json"
    results_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Saved results to {results_path} ({pytest_summary['passed_count']} pytest tests passed).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Check failed: {exc}", file=sys.stderr)
        sys.exit(1)
