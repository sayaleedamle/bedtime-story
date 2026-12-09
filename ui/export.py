"""Turn a story into a downloadable PDF, Word or text file."""

import re
from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from fpdf import FPDF


def as_text(story: str) -> str:
    """The story with markdown symbols removed, so the file reads cleanly."""
    return story.replace("**", "").replace("#", "").replace("*", "").strip() + "\n"


def _parts(story: str) -> tuple:
    """(title, [paragraph, ...]) from the story text."""
    title, _, body = as_text(story).strip().partition("\n")
    return title.strip(), [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]


def as_docx(story: str) -> bytes:
    """The story as a Word file."""
    title, paragraphs = _parts(story)
    doc = Document()
    style = doc.styles["Normal"]
    style.font.size = Pt(14)  # large enough to read aloud from
    style.paragraph_format.space_after = Pt(10)
    doc.add_heading(title, level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER
    for paragraph in paragraphs:
        doc.add_paragraph(paragraph)
    out = BytesIO()
    doc.save(out)
    return out.getvalue()


def as_pdf(story: str) -> bytes:
    """The story as a PDF file."""
    title, paragraphs = _parts(story)
    pdf = FPDF()
    # The built-in fonts cover curly quotes and dashes with this encoding.
    pdf.core_fonts_encoding = "windows-1252"
    pdf.set_margins(22, 22)
    pdf.add_page()

    def write(text: str, size: int, style: str = "", align: str = "L", gap: float = 4):
        """Add one block of text to the PDF, followed by a gap."""
        # Characters the font lacks, such as emoji, are dropped.
        text = text.encode("cp1252", "ignore").decode("cp1252")
        pdf.set_font("Times", style, size)
        pdf.multi_cell(0, size * 0.52, text, align=align, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(gap)

    write(title, 20, "B", "C", gap=8)
    for paragraph in paragraphs:
        write(paragraph, 14)
    return bytes(pdf.output())


# Label shown on the page -> (builder, file extension, MIME type)
FORMATS = {
    "PDF": (as_pdf, "pdf", "application/pdf"),
    "Word": (as_docx, "docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    "Text": (as_text, "txt", "text/plain"),
}


def file_name(story: str, extension: str) -> str:
    """A safe file name made from the title, such as pip-and-the-moon-pebble.pdf."""
    title = story.strip().partition("\n")[0].lower().replace("'", "").replace("’", "")
    slug = re.sub(r"[^a-z0-9]+", "-", title).strip("-")[:60]
    return f"{slug or 'bedtime-story'}.{extension}"
