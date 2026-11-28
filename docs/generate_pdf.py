"""Convertit le cahier des charges Markdown en PDF avec la mise en page conservée."""
import html
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "CAHIER_DES_CHARGES.md"
TARGET = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT.parent / "CAHIER_DES_CHARGES_SAHEL-ENERGY_AI.pdf"

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=19, spaceAfter=10,
                    textColor=colors.HexColor("#E4572E"))
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13.5, spaceBefore=12,
                    spaceAfter=6, textColor=colors.HexColor("#2A6F97"))
H3 = ParagraphStyle("H3", parent=styles["Heading3"], fontSize=11, spaceBefore=8,
                    spaceAfter=4, textColor=colors.HexColor("#0c1520"))
BODY = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=9.5, leading=14,
                      alignment=TA_LEFT, spaceAfter=5)
LIST = ParagraphStyle("List", parent=BODY, leftIndent=12, bulletIndent=3)
CODE = ParagraphStyle("Code", parent=BODY, fontName="Courier", fontSize=8,
                      backColor=colors.HexColor("#f2f4f7"), leftIndent=8, spaceAfter=2)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=8, leading=10.5, spaceAfter=0)
CELLH = ParagraphStyle("CellH", parent=CELL, fontName="Helvetica-Bold",
                       textColor=colors.white)


def inline(text):
    cleaned = html.escape(text, quote=False)
    cleaned = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", cleaned)
    cleaned = re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', cleaned)
    return cleaned


def build():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    story = []
    i = 0
    in_code = False
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if stripped.startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            if stripped:
                story.append(Paragraph(html.escape(stripped), CODE))
            i += 1
            continue
        if not stripped or stripped == "---":
            if stripped == "---":
                story.append(HRFlowable(width="100%", thickness=0.6,
                                         color=colors.HexColor("#d8dee8"),
                                         spaceBefore=6, spaceAfter=6))
            i += 1
            continue

        if stripped.startswith("# "):
            story.append(Paragraph(inline(stripped[2:]), H1))
        elif stripped.startswith("## "):
            story.append(Paragraph(inline(stripped[3:]), H2))
        elif stripped.startswith("### "):
            story.append(Paragraph(inline(stripped[4:]), H3))
        elif stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|$", lines[i + 1]):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not re.match(r"^[\s:|-]+$", " ".join(cells)):
                    rows.append(cells)
                i += 1
            data = [[Paragraph(inline(c), CELLH if r == 0 else CELL)
                     for c in row] for r, row in enumerate(rows)]
            table = Table(data, repeatRows=1, colWidths=[155 * mm / len(rows[0])] * len(rows[0]))
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2A6F97")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c7d0dc")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#f5f7fa")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(table)
            story.append(Spacer(1, 6))
            continue
        elif re.match(r"^\d+\.\s", stripped):
            story.append(Paragraph(inline(re.sub(r"^\d+\.\s+", "", stripped)), LIST,
                                   bulletText=stripped.split(".")[0] + "."))
        elif stripped.startswith("- "):
            story.append(Paragraph(inline(stripped[2:]), LIST, bulletText="•"))
        else:
            story.append(Paragraph(inline(stripped), BODY))
        i += 1

    doc = SimpleDocTemplate(str(TARGET), pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Cahier des charges SAHEL-ENERGY AI",
                            author="Mamadou Koly Keita")
    doc.build(story)
    print("PDF créé :", TARGET)


if __name__ == "__main__":
    build()
