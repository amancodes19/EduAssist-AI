"""In-memory PDF export for generated notes."""

from __future__ import annotations

from fpdf import FPDF


def _wrapped_lines(text: str, width: int = 100) -> list[str]:
    lines: list[str] = []
    for raw_line in text.splitlines() or [text]:
        line = raw_line.strip()
        if not line:
            lines.append("")
            continue
        while len(line) > width:
            break_at = line.rfind(" ", 0, width)
            break_at = break_at if break_at > 0 else width
            lines.append(line[:break_at])
            line = line[break_at:].lstrip()
        lines.append(line)
    return lines


def create_pdf(text: str) -> bytes:
    """Return a downloadable PDF as bytes; never writes a shared local file."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    # Core FPDF fonts are Latin-1. Replace unsupported glyphs predictably.
    safe_text = text.encode("latin-1", "replace").decode("latin-1")
    for line in _wrapped_lines(safe_text):
        if line:
            pdf.multi_cell(w=0, h=7, text=line)
        else:
            pdf.ln(4)
    return bytes(pdf.output())
