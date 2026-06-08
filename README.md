# Markdown to PDF

Convert one or more Markdown files into professional PDF documents using Python and ReportLab.

Current style profile:
- No cover page
- Sans-serif typography
- Clean, formal visual hierarchy
- A4 layout with header/footer and page numbers

## Features

- Convert a single Markdown file, multiple files, globs, or directories
- Optional recursive directory scan
- Theme selection (`classic`, `purple`)
- Professional default theme (`classic`)
- Automatic output folder (`pdfs/`) unless overridden
- Support for common Markdown elements:
  - Headings (`#`, `##`, `###`)
  - Paragraphs
  - Bullet and numbered lists
  - Blockquotes
  - Code fences
  - Horizontal rules
  - Inline bold, italic, code, and HTTP/HTTPS links

## Project Structure

- `md_to_pdf.py`: main conversion script
- `inputs/`: optional source Markdown files
- `pdfs/`: generated PDF files (default output)

## Requirements

- Python 3.9+
- Dependencies listed in `requirements.txt`

## Quick Start

Create a virtual environment and install dependencies in one command (macOS/Linux):

```bash
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
```

Then run a conversion:

```bash
./.venv/bin/python md_to_pdf.py inputs/coverLetter1.md
```

Alternative install (if you already manage your own environment):

```bash
pip install reportlab
```

## Usage

Basic:

```bash
python md_to_pdf.py your_file.md
```

With theme:

```bash
python md_to_pdf.py your_file.md --theme classic
```

Multiple files:

```bash
python md_to_pdf.py file1.md file2.md
```

Using glob:

```bash
python md_to_pdf.py "inputs/*.md"
```

Directory scan:

```bash
python md_to_pdf.py inputs
```

Recursive directory scan:

```bash
python md_to_pdf.py inputs --recursive
```

Custom output directory:

```bash
python md_to_pdf.py inputs --recursive --output-dir exported_pdfs
```

Single-file custom output path:

```bash
python md_to_pdf.py inputs/coverLetter1.md --output cover_letter.pdf
```

## CLI Options

- `inputs` (required): Markdown files, globs, or directories
- `-o`, `--output`: output PDF path (only valid for a single input file)
- `--output-dir`: directory where PDFs are written (default: `pdfs/`)
- `--recursive`: recursively search directories for `.md` files
- `--theme`: visual theme (`classic` or `purple`, default: `classic`)

## Notes

- If no Markdown files are found, the script exits with code 1.
- If `--output` is used with multiple input files, the script exits with code 2.
- Frontmatter blocks delimited by `---` are ignored at the top of a file.

## Example Workflow

1. Put Markdown files in `inputs/`.
2. Run:

```bash
python md_to_pdf.py inputs --recursive --theme classic
```

3. Collect generated PDFs from `pdfs/`.
