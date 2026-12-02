"""Convert the 3 DermaScan AI Markdown reports to styled A4 Word (.docx) documents.

Uses pypandoc (pandoc) for Markdown -> DOCX structural conversion (headings, tables,
lists, math, embedded images) and python-docx for strict Indonesian academic formatting:
- A4 (21 x 29.7 cm), margins: Left 4 cm, Top/Right/Bottom 3 cm
- Font: Times New Roman, black (#000000) throughout
- Heading 1 (BAB): 16 pt Bold, centered, page_break_before (except page 1)
- Heading 2 & 3: 12 pt Bold, left-aligned
- Body & lists: 12 pt, 1.5 line spacing, justified
- Tables: Table Grid, Bold #EAEAEA header, Times New Roman 10 pt
- Images: Embedded from ai_pipeline/outputs/figures/ & docs/screenshots/testing manual/,
  max width 13.5 cm (6.0 cm for portrait phone screenshots), centered + caption
- Mermaid diagrams: Rendered to PNG via https://mermaid.ink/img/ (fallback to code block)
- Footer: Automatic Arabic page numbers (1, 2, 3, ...) centered
"""

from __future__ import annotations

import base64
import hashlib
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Tuple

import pypandoc
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor


REPO_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = REPO_ROOT / "docs" / "laporan"
OUT_DIR = REPORTS_DIR / "docx"
MERMAID_CACHE_DIR = OUT_DIR / "_mermaid_cache"

REPORT_JOBS = [
    (
        REPORTS_DIR / "laporan_pemrograman_mobile_2.md",
        OUT_DIR / "Laporan_Pemrograman_Mobile_2_Kelompok9.docx",
    ),
    (
        REPORTS_DIR / "laporan_kecerdasan_buatan.md",
        OUT_DIR / "Laporan_Kecerdasan_Buatan_Kelompok9.docx",
    ),
    (
        REPORTS_DIR / "laporan_visi_komputer.md",
        OUT_DIR / "Laporan_Visi_Komputer_Kelompok9.docx",
    ),
]


def render_mermaid_to_png(mermaid_code: str, diagram_idx: int) -> Path | None:
    """Render a Mermaid diagram via https://mermaid.ink/img/ and cache as PNG."""
    MERMAID_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(mermaid_code.encode("utf-8")).hexdigest()[:12]
    out_path = MERMAID_CACHE_DIR / f"mermaid_{diagram_idx}_{digest}.png"

    if out_path.exists() and out_path.stat().st_size > 1000:
        return out_path

    # mermaid.ink accepts standard base64 or urlsafe base64 of the graph definition
    encoded = base64.urlsafe_b64encode(mermaid_code.encode("utf-8")).decode("ascii")
    url = f"https://mermaid.ink/img/{encoded}?type=png&bgColor=white"

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (DermaScan-AI-Docx-Builder/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
        if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 500:
            out_path.write_bytes(data)
            return out_path
        return None
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def preprocess_markdown(md_path: Path) -> Tuple[str, Dict[str, object]]:
    """Normalize headings, resolve image paths, and render Mermaid blocks."""
    raw_text = md_path.read_text(encoding="utf-8")
    stats: Dict[str, object] = {
        "images_found": 0,
        "images_missing": [],
        "mermaid_total": 0,
        "mermaid_rendered": 0,
        "mermaid_fallback": 0,
    }

    # 1. Remove horizontal rule lines `---` that create clutter in Word
    lines = raw_text.splitlines()
    normalized_lines: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # Combine `## BAB X` + `## TITLE` into a single Heading 1 `# BAB X\nTITLE` -> `# BAB X: TITLE`
        if re.match(r"^##\s+BAB\s+[IVX]+\s*$", line.strip()):
            bab_num = line.strip()[3:].strip()
            if i + 1 < len(lines) and lines[i + 1].strip().startswith("## "):
                bab_title = lines[i + 1].strip()[3:].strip()
                normalized_lines.append(f"# {bab_num} — {bab_title}")
                i += 2
                continue
            normalized_lines.append(f"# {bab_num}")
            i += 1
            continue
        if line.strip() == "## DAFTAR PUSTAKA":
            normalized_lines.append("# DAFTAR PUSTAKA")
            i += 1
            continue
        # Promote ### -> ## and #### -> ### so BAB = H1, Subjudul = H2/H3
        if line.startswith("#### "):
            normalized_lines.append("### " + line[5:])
            i += 1
            continue
        if line.startswith("### "):
            normalized_lines.append("## " + line[4:])
            i += 1
            continue
        if line.strip() == "---":
            i += 1
            continue
        normalized_lines.append(line)
        i += 1

    text = "\n".join(normalized_lines)

    # 2. Render Mermaid code blocks to PNG if reachable
    mermaid_pattern = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)
    mermaid_counter = 0

    def _replace_mermaid(match: re.Match) -> str:
        nonlocal mermaid_counter
        mermaid_counter += 1
        stats["mermaid_total"] = int(stats["mermaid_total"]) + 1
        code = match.group(1).strip()
        png_path = render_mermaid_to_png(code, mermaid_counter)
        if png_path is not None:
            stats["mermaid_rendered"] = int(stats["mermaid_rendered"]) + 1
            abs_str = png_path.resolve().as_posix()
            return f"![Diagram Alur Sistem / Penelitian {mermaid_counter}](<{abs_str}>)"
        stats["mermaid_fallback"] = int(stats["mermaid_fallback"]) + 1
        return (
            f"> **[Catatan Diagram Mermaid #{mermaid_counter}]:** Render otomatis `mermaid.ink` "
            f"tidak tersedia pada sesi ini. Salin kode berikut ke https://mermaid.live untuk "
            f"mengekspor gambar PNG dan menyisipkannya di sini.\n\n```text\n{code}\n```"
        )

    text = mermaid_pattern.sub(_replace_mermaid, text)

    # 3. Resolve all Markdown image paths ![caption](path) to absolute <posix_path>
    #    so Pandoc handles spaces and parentheses (e.g. `(1).jpeg`) reliably.
    img_pattern = re.compile(r"^!\[([^\]]*)\]\((.+)\)\s*$", re.MULTILINE)

    def _replace_image(match: re.Match) -> str:
        caption = match.group(1).strip()
        raw_target = match.group(2).strip().strip("<>")
        target_path = Path(raw_target)
        if not target_path.is_absolute():
            target_path = (md_path.parent / target_path).resolve()
        if target_path.exists():
            stats["images_found"] = int(stats["images_found"]) + 1
            return f"![{caption}](<{target_path.as_posix()}>)"
        missing_list = stats["images_missing"]
        assert isinstance(missing_list, list)
        missing_list.append(str(raw_target))
        return f"**[GAMBAR TIDAK DITEMUKAN: {raw_target}]**"

    text = img_pattern.sub(_replace_image, text)

    # Replace `<br>` inside Markdown tables with `; ` for clean Pandoc table rendering
    text = text.replace("<br>", "; ")

    return text, stats


def set_run_font(run, font_name: str = "Times New Roman", size_pt: float | None = None, bold: bool | None = None):
    """Apply Times New Roman & black color to a run, including XML rFonts."""
    run.font.name = font_name
    run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)


def add_page_number_footer(section):
    """Add centered automatic Arabic page numbering (1, 2, 3, ...) to section footer."""
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    run_begin = p.add_run()
    set_run_font(run_begin, size_pt=11)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_begin)

    run_instr = p.add_run()
    set_run_font(run_instr, size_pt=11)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    run_instr._r.append(instr)

    run_sep = p.add_run()
    set_run_font(run_sep, size_pt=11)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    run_end = p.add_run()
    set_run_font(run_end, size_pt=11)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def set_cell_shading(cell, fill_hex: str):
    """Apply background shading to a Word table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top: int = 60, bottom: int = 60, left: int = 90, right: int = 90):
    """Set compact padding inside table cells (in dxa / twentieths of a point)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_grid_borders(table, color: str = "000000", sz: str = "4"):
    """Apply crisp single-line Table Grid borders directly via OOXML."""
    tblPr = table._tbl.tblPr
    existing = tblPr.find(qn("w:tblBorders"))
    if existing is not None:
        tblPr.remove(existing)
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders_xml)


def style_docx(docx_path: Path) -> int:
    """Apply required A4, Times New Roman, heading, table, image, and footer styling."""
    doc = Document(str(docx_path))

    # 1. Page Setup: A4 (21 x 29.7 cm), Margins: Left 4 cm, Top/Right/Bottom 3 cm
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.left_margin = Cm(4.0)
        section.top_margin = Cm(3.0)
        section.right_margin = Cm(3.0)
        section.bottom_margin = Cm(3.0)
        add_page_number_footer(section)

    # 2. Base Styles: Times New Roman black
    for style_name in [
        "Normal",
        "Body Text",
        "First Paragraph",
        "Compact",
        "List Paragraph",
        "Heading 1",
        "Heading 2",
        "Heading 3",
        "Caption",
        "Image Caption",
    ]:
        if style_name in doc.styles:
            st = doc.styles[style_name]
            if hasattr(st, "font") and st.font is not None:
                st.font.name = "Times New Roman"
                st.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
                rPr = st.element.get_or_add_rPr()
                rFonts = rPr.find(qn("w:rFonts"))
                if rFonts is None:
                    rFonts = OxmlElement("w:rFonts")
                    rPr.insert(0, rFonts)
                for attr in ["ascii", "hAnsi", "cs", "eastAsia"]:
                    rFonts.set(qn(f"w:{attr}"), "Times New Roman")

    # 3. Paragraphs & Headings
    first_h1_seen = False
    for p in doc.paragraphs:
        style_name = (p.style.name if p.style else "").lower()
        has_drawing = bool(p._p.findall(".//" + qn("w:drawing")))

        if style_name == "heading 1":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_before = Pt(0 if first_h1_seen else 0)
            p.paragraph_format.space_after = Pt(12)
            p.paragraph_format.keep_with_next = True
            if first_h1_seen:
                p.paragraph_format.page_break_before = True
            else:
                p.paragraph_format.page_break_before = False
                first_h1_seen = True
            for run in p.runs:
                set_run_font(run, size_pt=16, bold=True)

        elif style_name in ("heading 2", "heading 3", "heading 4"):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            for run in p.runs:
                set_run_font(run, size_pt=12, bold=True)

        elif has_drawing:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            for run in p.runs:
                set_run_font(run, size_pt=11)

        elif "caption" in style_name or p.text.strip().startswith(("Gambar ", "Diagram ")):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(10)
            for run in p.runs:
                set_run_font(run, size_pt=10)
                run.italic = True

        elif p.text.strip().startswith("Tabel "):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            for run in p.runs:
                set_run_font(run, size_pt=11, bold=True)

        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(6)
            for run in p.runs:
                set_run_font(run, size_pt=12)

    # 4. Tables: Table Grid borders, Bold #EAEAEA header, Times New Roman 10 pt
    for table in doc.tables:
        if "Table Grid" in [s.name for s in doc.styles]:
            table.style = "Table Grid"
        set_table_grid_borders(table)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        for row_idx, row in enumerate(table.rows):
            # Repeat header row on page break
            if row_idx == 0:
                trPr = row._tr.get_or_add_trPr()
                trPr.append(OxmlElement("w:tblHeader"))
            for cell in row.cells:
                set_cell_margins(cell)
                if row_idx == 0:
                    set_cell_shading(cell, "EAEAEA")
                for p in cell.paragraphs:
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    for run in p.runs:
                        set_run_font(run, size_pt=10, bold=(True if row_idx == 0 else None))

    # 5. Resize embedded images: 6.0 cm for portrait phone screenshots, 13.5 cm for charts/diagrams
    max_landscape_w = Cm(13.5)
    max_portrait_w = Cm(6.0)
    max_h = Cm(17.5)

    for shape in doc.inline_shapes:
        orig_w = shape.width
        orig_h = shape.height
        if orig_w <= 0 or orig_h <= 0:
            continue
        aspect = orig_h / orig_w
        if aspect > 1.15:
            # Portrait (mobile screenshot)
            target_w = max_portrait_w
            target_h = int(target_w * aspect)
            if target_h > max_h:
                target_h = max_h
                target_w = int(target_h / aspect)
        else:
            # Landscape or square (charts, confusion matrices, flowcharts)
            target_w = max_landscape_w
            target_h = int(target_w * aspect)
            if target_h > max_h:
                target_h = max_h
                target_w = int(target_h / aspect)
        shape.width = int(target_w)
        shape.height = int(target_h)

    doc.save(str(docx_path))
    return len(doc.inline_shapes)


def convert_one(md_path: Path, out_path: Path) -> Dict[str, object]:
    """Convert a single Markdown report into a styled .docx file."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    processed_md, stats = preprocess_markdown(md_path)

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", encoding="utf-8", delete=False
    ) as tmp:
        tmp.write(processed_md)
        tmp_md_path = Path(tmp.name)

    try:
        pypandoc.convert_file(
            str(tmp_md_path),
            to="docx",
            format="markdown+tex_math_dollars+pipe_tables+fenced_code_blocks+implicit_figures",
            outputfile=str(out_path),
            extra_args=["--standalone"],
        )
    finally:
        if tmp_md_path.exists():
            tmp_md_path.unlink()

    embedded_count = style_docx(out_path)
    stats["embedded_shapes"] = embedded_count
    stats["size_bytes"] = out_path.stat().st_size
    stats["output_path"] = str(out_path)
    return stats


def main() -> int:
    print("=== DermaScan AI: Konversi Laporan Markdown -> Word (.docx) ===")
    any_missing = False
    for md_path, out_path in REPORT_JOBS:
        if not md_path.exists():
            print(f"[ERROR] File sumber tidak ditemukan: {md_path}")
            return 1
        stats = convert_one(md_path, out_path)
        size_kb = stats["size_bytes"] / 1024.0
        size_mb = size_kb / 1024.0
        missing = stats["images_missing"]
        if missing:
            any_missing = True
        print(f"\n[OK] {out_path.name}")
        print(f"     Ukuran            : {size_kb:.1f} KB ({size_mb:.2f} MB)")
        print(f"     Gambar terdeteksi : {stats['images_found']} | Tertanam di DOCX: {stats['embedded_shapes']}")
        print(
            f"     Mermaid flowchart : {stats['mermaid_rendered']}/{stats['mermaid_total']} dirender PNG"
            f" (fallback teks: {stats['mermaid_fallback']})"
        )
        print(f"     Gambar gagal      : {len(missing)} {missing if missing else ''}")
    return 1 if any_missing else 0


if __name__ == "__main__":
    sys.exit(main())
