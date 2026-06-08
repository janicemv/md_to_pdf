"""
md_to_pdf.py - Convert Markdown files to styled PDF documents.

Usage examples:
    python3 md_to_pdf.py README.md
    python3 md_to_pdf.py README.md --theme purple
    python3 md_to_pdf.py posts/site_a/*.md --output-dir exported_pdfs
    python3 md_to_pdf.py posts --recursive --theme purple
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path
from typing import Iterable

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


THEMES = {
    "classic": {
        "title": "#003366",
        "subtitle": "#4f5d75",
        "h1": "#003366",
        "h2": "#1f4e79",
        "h3": "#355f8a",
        "link": "#1f4e79",
        "rule": "#c7d2df",
        "header_text": "#4f5d75",
        "blockquote_border": "#c7d2df",
        "blockquote_text": "#243b53",
        "blockquote_bg": "#f5f8fb",
        "code_bg": "#f2f5f8",
        "code_border": "#d3dbe5",
        "code_text": "#243b53",
    },
    "purple": {
        "title": "#3f2b63",
        "subtitle": "#6f5a8d",
        "h1": "#4c2c72",
        "h2": "#6a3ea1",
        "h3": "#7c4ab8",
        "link": "#6a3ea1",
        "rule": "#d8c9ec",
        "header_text": "#5c4b72",
        "blockquote_border": "#d8c9ec",
        "blockquote_text": "#4f3a66",
        "blockquote_bg": "#f8f4fd",
        "code_bg": "#f7f1fc",
        "code_border": "#dcccf1",
        "code_text": "#3f2b63",
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert one or more Markdown files into nicely formatted PDFs."
    )
    parser.add_argument("inputs", nargs="+", help="Markdown files, globs, or directories.")
    parser.add_argument(
        "-o",   
        "--output",
        help="Output PDF path (only valid when converting a single input file).",
    )
    parser.add_argument(
        "--output-dir",
        help="Directory where PDFs will be written (default: same folder as source file).",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="When input is a directory, search recursively for .md files.",
    )
    parser.add_argument(
        "--theme",
        choices=sorted(THEMES.keys()),
        default="classic",
        help="Color theme for visual accents (default: classic).",
    )
    return parser.parse_args()


def find_markdown_files(inputs: Iterable[str], recursive: bool) -> list[Path]:
    files: list[Path] = []
    for raw in inputs:
        path = Path(raw)

        if any(ch in raw for ch in "*?[]"):
            files.extend(sorted(Path().glob(raw)))
            continue

        if path.is_dir():
            pattern = "**/*.md" if recursive else "*.md"
            files.extend(sorted(path.glob(pattern)))
            continue

        if path.is_file() and path.suffix.lower() == ".md":
            files.append(path)

    unique = sorted({p.resolve() for p in files})
    return [Path(p) for p in unique]


def build_styles(theme: dict[str, str]):
    sheet = getSampleStyleSheet()

    body = ParagraphStyle(
        "Body",
        parent=sheet["BodyText"],
        fontName="Helvetica",
        fontSize=10.8,
        leading=15,
        spaceAfter=8,
        alignment=TA_JUSTIFY,
        textColor=colors.HexColor("#1d1d1d"),
    )
    title = ParagraphStyle(
        "TitlePage",
        parent=sheet["Title"],
        fontName="Helvetica-Bold",
        fontSize=26,
        leading=30,
        alignment=TA_CENTER,
        textColor=colors.HexColor(theme["title"]),
        spaceAfter=16,
    )
    subtitle = ParagraphStyle(
        "Subtitle",
        parent=sheet["BodyText"],
        fontName="Helvetica",
        fontSize=11,
        leading=14,
        alignment=TA_CENTER,
        textColor=colors.HexColor(theme["subtitle"]),
        spaceAfter=10,
    )
    heading1 = ParagraphStyle(
        "H1",
        parent=sheet["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        spaceBefore=14,
        spaceAfter=8,
        textColor=colors.HexColor(theme["h1"]),
    )
    heading2 = ParagraphStyle(
        "H2",
        parent=sheet["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        spaceBefore=12,
        spaceAfter=6,
        textColor=colors.HexColor(theme["h2"]),
    )
    heading3 = ParagraphStyle(
        "H3",
        parent=sheet["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        spaceBefore=10,
        spaceAfter=4,
        textColor=colors.HexColor(theme["h3"]),
    )
    blockquote = ParagraphStyle(
        "BlockQuote",
        parent=body,
        leftIndent=14,
        rightIndent=8,
        borderColor=colors.HexColor(theme["blockquote_border"]),
        borderPadding=8,
        borderWidth=1,
        borderLeft=True,
        textColor=colors.HexColor(theme["blockquote_text"]),
        backColor=colors.HexColor(theme["blockquote_bg"]),
        spaceBefore=3,
        spaceAfter=8,
    )
    list_style = ParagraphStyle("List", parent=body, leftIndent=16, firstLineIndent=0)
    code = ParagraphStyle(
        "Code",
        parent=sheet["Code"],
        fontName="Courier",
        fontSize=9.2,
        leading=12,
        leftIndent=0,
        rightIndent=0,
        spaceBefore=3,
        spaceAfter=10,
        textColor=colors.HexColor(theme["code_text"]),
    )

    return {
        "body": body,
        "title": title,
        "subtitle": subtitle,
        "h1": heading1,
        "h2": heading2,
        "h3": heading3,
        "blockquote": blockquote,
        "list": list_style,
        "code": code,
    }


def strip_frontmatter(lines: list[str]) -> list[str]:
    if not lines:
        return lines
    if lines[0].strip() != "---":
        return lines

    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[i + 1 :]
    return lines


def md_inline_to_rl(text: str, link_color: str) -> str:
    text = html.escape(text)

    text = re.sub(r"`([^`]+)`", r"<font face='Courier'>\1</font>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"__([^_]+)__", r"<b>\1</b>", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)
    text = re.sub(r"_([^_]+)_", r"<i>\1</i>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        rf"<link href='\2' color='{link_color}'><u>\1</u></link>",
        text,
    )

    return text


def code_block_flowable(code_text: str, style: ParagraphStyle, theme: dict[str, str]):
    code = Preformatted(code_text.rstrip("\n"), style)
    tbl = Table([[code]], colWidths=[None])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(theme["code_bg"])),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor(theme["code_border"])),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return tbl


def markdown_to_story(
    md_text: str,
    source_name: str,
    styles,
    theme: dict[str, str],
) -> tuple[list, str]:
    lines = strip_frontmatter(md_text.splitlines())
    story = []

    doc_title = Path(source_name).stem.replace("_", " ").strip().title()
    for line in lines:
        if line.startswith("# "):
            doc_title = line[2:].strip()
            break

    in_code = False
    code_buffer: list[str] = []
    paragraph_buffer: list[str] = []

    def flush_paragraph() -> None:
        if paragraph_buffer:
            paragraph = " ".join(s.strip() for s in paragraph_buffer if s.strip())
            if paragraph:
                story.append(Paragraph(md_inline_to_rl(paragraph, theme["link"]), styles["body"]))
            paragraph_buffer.clear()

    for raw in lines:
        line = raw.rstrip("\n")
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_paragraph()
            if in_code:
                story.append(code_block_flowable("\n".join(code_buffer), styles["code"], theme))
                code_buffer.clear()
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            code_buffer.append(line)
            continue

        if not stripped:
            flush_paragraph()
            story.append(Spacer(1, 2))
            continue

        if re.match(r"^(-{3,}|\*{3,})$", stripped):
            flush_paragraph()
            story.append(Spacer(1, 4))
            story.append(HRFlowable(width="100%", color=colors.HexColor(theme["rule"]), thickness=0.8))
            story.append(Spacer(1, 6))
            continue

        if stripped.startswith("### "):
            flush_paragraph()
            story.append(Paragraph(md_inline_to_rl(stripped[4:], theme["link"]), styles["h3"]))
            continue

        if stripped.startswith("## "):
            flush_paragraph()
            story.append(Paragraph(md_inline_to_rl(stripped[3:], theme["link"]), styles["h2"]))
            continue

        if stripped.startswith("# "):
            flush_paragraph()
            story.append(Paragraph(md_inline_to_rl(stripped[2:], theme["link"]), styles["h1"]))
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            quote = stripped.lstrip(">").strip()
            story.append(Paragraph(md_inline_to_rl(quote, theme["link"]), styles["blockquote"]))
            continue

        ul_match = re.match(r"^\s*[-*+]\s+(.+)$", line)
        if ul_match:
            flush_paragraph()
            text = md_inline_to_rl(ul_match.group(1), theme["link"])
            story.append(Paragraph(f"&#8226; {text}", styles["list"]))
            continue

        ol_match = re.match(r"^\s*(\d+)\.\s+(.+)$", line)
        if ol_match:
            flush_paragraph()
            idx = ol_match.group(1)
            text = md_inline_to_rl(ol_match.group(2), theme["link"])
            story.append(Paragraph(f"{idx}. {text}", styles["list"]))
            continue

        paragraph_buffer.append(line)

    flush_paragraph()

    if in_code and code_buffer:
        story.append(code_block_flowable("\n".join(code_buffer), styles["code"], theme))

    return story, doc_title


def make_page_decorator(header_text: str, theme: dict[str, str]):
    def decorate(canvas, doc):
        canvas.saveState()
        width, height = A4

        canvas.setStrokeColor(colors.HexColor(theme["rule"]))
        canvas.setLineWidth(0.6)
        canvas.line(20 * mm, height - 16 * mm, width - 20 * mm, height - 16 * mm)

        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor(theme["header_text"]))
        canvas.drawString(20 * mm, height - 12.5 * mm, header_text[:85])

        canvas.line(20 * mm, 14 * mm, width - 20 * mm, 14 * mm)
        canvas.drawRightString(width - 20 * mm, 9.5 * mm, f"Page {doc.page}")
        canvas.restoreState()

    return decorate


def convert_markdown_file(md_path: Path, pdf_path: Path, theme_name: str) -> None:
    theme = THEMES[theme_name]
    styles = build_styles(theme)
    markdown_text = md_path.read_text(encoding="utf-8", errors="replace")
    story, title = markdown_to_story(markdown_text, md_path.name, styles, theme)

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
        title=title,
        author="timemachine",
    )
    page_fn = make_page_decorator(md_path.name, theme)
    doc.build(story, onFirstPage=page_fn, onLaterPages=page_fn)


def main() -> int:
    args = parse_args()
    md_files = find_markdown_files(args.inputs, recursive=args.recursive)

    if not md_files:
        print("No Markdown files found.")
        return 1

    if args.output and len(md_files) != 1:
        print("--output can only be used when converting a single Markdown file.")
        return 2

    out_dir = Path(args.output_dir).resolve() if args.output_dir else Path("pdfs").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    converted = 0
    for md_path in md_files:
        if args.output:
            pdf_path = Path(args.output).resolve()
        elif out_dir:
            pdf_path = out_dir / f"{md_path.stem}.pdf"
        else:
            pdf_path = md_path.with_suffix(".pdf")

        convert_markdown_file(md_path, pdf_path, args.theme)
        converted += 1
        print(f"[ok] {md_path} -> {pdf_path} (theme: {args.theme})")

    print(f"Converted {converted} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
