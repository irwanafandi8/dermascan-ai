"""Convert the 3 DermaScan AI Markdown reports to publication-ready A4 Word (.docx).

Features:
- Official Polindra Cover Page (Page 1, no page number via different_first_page_header_footer)
  with auto-detected logo (docs/assets/logo_polindra.*) or 4.5 x 4.5 cm placeholder box
- Automatic Table of Contents (Page 2: DAFTAR ISI + Word TOC field + updateFields=true)
- A4 (21.0 x 29.7 cm), margins: Left 4.0 cm, Top/Right/Bottom 3.0 cm
- Times New Roman #000000 throughout body/headings/tables; 1.5 line spacing, Justify
- Heading 1 (BAB / DAFTAR PUSTAKA / LAMPIRAN): 16 pt Bold, Center, Page Break Before
- Heading 2 & 3: 12 pt Bold, Left, keep_with_next=True
- ISO/ANSI Mermaid flowcharts rendered via https://mermaid.ink/img/ -> embedded PNG
- IDE-style Code Cards (2-row table: #1E293B header bar + #F8FAFC body, #0D9488 left accent,
  Consolas 9 pt, line numbers #94A3B8, preserved indentation via \\u00A0, Pygments friendly
  syntax highlighting) & Output Boxes (#475569 header bar, #F1F5F9 body, no line numbers)
- Data Tables: Table Grid OOXML borders, #EAEAEA bold repeating header (tblHeader),
  cantSplit on all rows, bold summary rows (Total / Agregat / Mean ± Std), TNR 10 pt
- Embedded PNG/JPEG figures (max 13.5 cm landscape, 6.0 cm portrait) centered + italic caption
"""

from __future__ import annotations

import base64
import hashlib
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import pypandoc
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

try:
    from pygments import lex
    from pygments.lexers import get_lexer_by_name, TextLexer
    from pygments.styles import get_style_by_name

    HAS_PYGMENTS = True
except ImportError:
    HAS_PYGMENTS = False


REPO_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = REPO_ROOT / "docs" / "laporan"
OUT_DIR = REPORTS_DIR / "docx"
MERMAID_CACHE_DIR = OUT_DIR / "_mermaid_cache"
ASSETS_DIR = REPO_ROOT / "docs" / "assets"


@dataclass
class ReportSpec:
    md_path: Path
    out_path: Path
    course_name: str
    title: str
    lecturer: str


REPORT_SPECS = [
    ReportSpec(
        md_path=REPORTS_DIR / "laporan_pemrograman_mobile_2.md",
        out_path=OUT_DIR / "Laporan_Pemrograman_Mobile_2_Kelompok9.docx",
        course_name="Pemrograman Mobile 2",
        title=(
            "PENGEMBANGAN APLIKASI MOBILE SKRINING AWAL PENYAKIT KULIT (DERMASCAN AI) "
            "BERBASIS KLASIFIKASI CITRA (CNN) DAN DATA GEJALA KLINIS (LIGHTGBM) "
            "MENGGUNAKAN FLUTTER"
        ),
        lecturer="Ahmad Rifa'i, S.Kom., M.Kom.",
    ),
    ReportSpec(
        md_path=REPORTS_DIR / "laporan_kecerdasan_buatan.md",
        out_path=OUT_DIR / "Laporan_Kecerdasan_Buatan_Kelompok9.docx",
        course_name="Kecerdasan Buatan",
        title=(
            "IMPLEMENTASI ALGORITMA LIGHTGBM PADA SISTEM SKRINING AWAL PENYAKIT KULIT "
            "(DERMASCAN AI) BERBASIS DATA GEJALA KLINIS TABULAR DATASET PAD-UFES-20"
        ),
        lecturer="Vera Wati, M.Kom.",
    ),
    ReportSpec(
        md_path=REPORTS_DIR / "laporan_visi_komputer.md",
        out_path=OUT_DIR / "Laporan_Visi_Komputer_Kelompok9.docx",
        course_name="Visi Komputer",
        title=(
            "KLASIFIKASI CITRA PENYAKIT KULIT MENGGUNAKAN CONVOLUTIONAL NEURAL NETWORK "
            "(MOBILENETV2) DENGAN TWO-STAGE TRANSFER LEARNING DAN INTEGRASI MULTIMODAL "
            "PADA APLIKASI DERMASCAN AI"
        ),
        lecturer="Rosena Shintabella, S.T., M.Kom.",
    ),
]


def find_polindra_logo() -> Path | None:
    if not ASSETS_DIR.exists():
        return None
    for ext in ("png", "jpg", "jpeg", "webp"):
        cand = ASSETS_DIR / f"logo_polindra.{ext}"
        if cand.exists():
            return cand
    return None


def render_mermaid_to_png(mermaid_code: str, diagram_idx: int) -> Path | None:
    """Render an ISO/ANSI Mermaid diagram via https://mermaid.ink/img/ and cache as PNG."""
    MERMAID_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(mermaid_code.encode("utf-8")).hexdigest()[:14]
    out_path = MERMAID_CACHE_DIR / f"mermaid_iso_{diagram_idx}_{digest}.png"

    if out_path.exists() and out_path.stat().st_size > 1000:
        return out_path

    encoded = base64.urlsafe_b64encode(mermaid_code.encode("utf-8")).decode("ascii")
    url = f"https://mermaid.ink/img/{encoded}?type=png&bgColor=white"

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (DermaScan-AI-Docx-Builder/2.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = resp.read()
        if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 500:
            out_path.write_bytes(data)
            return out_path
        return None
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def strip_frontmatter_header(raw_text: str) -> str:
    """Remove Markdown title & metadata table before BAB I (replaced by official Polindra Cover)."""
    match = re.search(r"(?m)^##\s+BAB\s+I\b", raw_text)
    if match:
        return raw_text[match.start():]
    return raw_text


def preprocess_markdown(md_path: Path) -> Tuple[str, List[Tuple[str, str]], Dict[str, object]]:
    """Strip cover metadata, normalize headings, render Mermaid, extract code blocks & resolve images."""
    raw_text = strip_frontmatter_header(md_path.read_text(encoding="utf-8"))
    stats: Dict[str, object] = {
        "images_found": 0,
        "images_missing": [],
        "mermaid_total": 0,
        "mermaid_rendered": 0,
        "mermaid_fallback": 0,
        "code_cards": 0,
        "output_boxes": 0,
    }
    code_blocks: List[Tuple[str, str]] = []

    # 1. Extract Mermaid & Code fenced blocks FIRST so heading normalization never touches code comments (`# ...`)
    fence_pattern = re.compile(r"```([a-zA-Z0-9_+-]*)\s*\n(.*?)```", re.DOTALL)
    mermaid_counter = 0

    def _replace_fence(match: re.Match) -> str:
        nonlocal mermaid_counter
        lang = (match.group(1) or "text").strip().lower()
        code = match.group(2).rstrip("\n")

        if lang == "mermaid":
            mermaid_counter += 1
            stats["mermaid_total"] = int(stats["mermaid_total"]) + 1
            png_path = render_mermaid_to_png(code.strip(), mermaid_counter)
            if png_path is not None:
                stats["mermaid_rendered"] = int(stats["mermaid_rendered"]) + 1
                abs_str = png_path.resolve().as_posix()
                return f"\n\n![](<{abs_str}>)\n\n"
            stats["mermaid_fallback"] = int(stats["mermaid_fallback"]) + 1
            idx = len(code_blocks)
            code_blocks.append(("text", code))
            return f"\n\n[[CODE_BLOCK_{idx}]]\n\n"

        idx = len(code_blocks)
        code_blocks.append((lang, code))
        return f"\n\n[[CODE_BLOCK_{idx}]]\n\n"

    text = fence_pattern.sub(_replace_fence, raw_text)

    # 2. Normalize headings: BAB I..V, DAFTAR PUSTAKA, LAMPIRAN -> H1; ### -> H2; #### -> H3
    lines = text.splitlines()
    normalized_lines: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if re.match(r"^##\s+BAB\s+[IVX]+\s*$", stripped):
            bab_num = stripped[3:].strip()
            j = i + 1
            while j < len(lines) and lines[j].strip() == "":
                j += 1
            if j < len(lines) and lines[j].strip().startswith("## "):
                bab_title = lines[j].strip()[3:].strip()
                normalized_lines.extend(["", f"# {bab_num} — {bab_title}", ""])
                i = j + 1
                continue
            normalized_lines.extend(["", f"# {bab_num}", ""])
            i += 1
            continue

        if stripped in ("## DAFTAR PUSTAKA", "## LAMPIRAN"):
            normalized_lines.extend(["", "# " + stripped[3:], ""])
            i += 1
            continue

        if line.startswith("#### "):
            normalized_lines.extend(["", "### " + line[5:], ""])
            i += 1
            continue

        if line.startswith("### "):
            normalized_lines.extend(["", "## " + line[4:], ""])
            i += 1
            continue

        if stripped == "---":
            i += 1
            continue

        normalized_lines.append(line)
        i += 1

    text = "\n".join(normalized_lines)

    # 3. Resolve all Markdown image paths ![caption](path) -> ![](<abs_posix_path>)
    #    (We strip alt text so Pandoc doesn't duplicate captions; explicit *Gambar X.Y ...* follows below.)
    img_pattern = re.compile(r"^!\[([^\]]*)\]\((.+)\)\s*$", re.MULTILINE)

    def _replace_image(match: re.Match) -> str:
        raw_target = match.group(2).strip().strip("<>")
        target_path = Path(raw_target)
        if not target_path.is_absolute():
            target_path = (md_path.parent / target_path).resolve()
        if target_path.exists():
            stats["images_found"] = int(stats["images_found"]) + 1
            return f"\n\n![](<{target_path.as_posix()}>)\n\n"
        missing_list = stats["images_missing"]
        assert isinstance(missing_list, list)
        missing_list.append(str(raw_target))
        return f"\n\n**[GAMBAR TIDAK DITEMUKAN: {raw_target}]**\n\n"

    text = img_pattern.sub(_replace_image, text)
    text = text.replace("<br>", "; ")
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text, code_blocks, stats


def set_run_font(
    run,
    font_name: str = "Times New Roman",
    size_pt: float | None = None,
    bold: bool | None = None,
    italic: bool | None = None,
    color_rgb: Tuple[int, int, int] = (0x00, 0x00, 0x00),
):
    run.font.name = font_name
    run.font.color.rgb = RGBColor(*color_rgb)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), font_name)


def enable_update_fields_on_open(doc: Document):
    """Add <w:updateFields w:val='true'/> so Word auto-refreshes TOC on open."""
    settings = doc.settings.element
    existing = settings.find(qn("w:updateFields"))
    if existing is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def add_field(paragraph, field_instr: str, size_pt: float = 11, font_name: str = "Times New Roman"):
    run_begin = paragraph.add_run()
    set_run_font(run_begin, font_name=font_name, size_pt=size_pt)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_begin)

    run_instr = paragraph.add_run()
    set_run_font(run_instr, font_name=font_name, size_pt=size_pt)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_instr} "
    run_instr._r.append(instr)

    run_sep = paragraph.add_run()
    set_run_font(run_sep, font_name=font_name, size_pt=size_pt)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    run_end = paragraph.add_run()
    set_run_font(run_end, font_name=font_name, size_pt=size_pt)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def configure_page_numbering(section):
    """Hide page number on Cover (page 1); show centered Arabic page numbers starting page 2."""
    section.different_first_page_header_footer = True
    # Ensure first-page footer is empty
    fp_footer = section.first_page_footer
    fp_footer.is_linked_to_previous = False
    for p in fp_footer.paragraphs:
        p.text = ""

    # Subsequent pages footer: centered Arabic page number
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    add_field(p, "PAGE", size_pt=11)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top: int = 70, bottom: int = 70, left: int = 110, right: int = 110):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:cantSplit")) is None:
        trPr.append(OxmlElement("w:cantSplit"))


def set_table_grid_borders(table, color: str = "000000", sz: str = "4"):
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


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    existing = tcPr.find(qn("w:tcBorders"))
    if existing is not None:
        tcPr.remove(existing)
    parts = [f'<w:tcBorders {nsdecls("w")}>']
    for side, spec in [("top", top), ("left", left), ("bottom", bottom), ("right", right)]:
        if spec is None:
            parts.append(f'<w:{side} w:val="none"/>')
        else:
            sz, color = spec
            parts.append(f'<w:{side} w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>')
    parts.append("</w:tcBorders>")
    tcPr.append(parse_xml("".join(parts)))


def set_table_fixed_width(table, width_cm: float):
    tblPr = table._tbl.tblPr
    existing = tblPr.find(qn("w:tblW"))
    if existing is not None:
        tblPr.remove(existing)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(int(width_cm * 567)))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)


def parse_hex_color(hex_str: str | None) -> Tuple[int, int, int]:
    if not hex_str:
        return (0x0F, 0x17, 0x2A)
    h = hex_str.lstrip("#")
    if len(h) == 6:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    return (0x0F, 0x17, 0x2A)


def detect_code_header(lang: str, code: str) -> str:
    first_line = code.splitlines()[0].strip() if code.splitlines() else ""
    lang_label = lang.upper() if lang else "CODE"
    # Match `# Colab: Tahap X | Repo: <path>` or `// ...`
    m_colab = re.match(r"^(?:#|//)\s*(Colab:.+)$", first_line)
    if m_colab:
        return f"{lang_label} — {m_colab.group(1).strip()}"
    m_file = re.match(r"^(?:#|//)\s*([a-zA-Z0-9_./\\-]+\.[a-zA-Z0-9]+)\s*$", first_line)
    if m_file:
        return f"{lang_label} — {m_file.group(1)}"
    return f"KODE IMPLEMENTASI ({lang_label})"


def preserve_leading_spaces(s: str) -> str:
    """Replace leading spaces with non-breaking spaces so Word never collapses indentation."""
    leading = len(s) - len(s.lstrip(" "))
    if leading > 0:
        return ("\u00A0" * leading) + s[leading:]
    return s


def build_code_card_table(doc: Document, lang: str, code: str, is_output: bool):
    """Create a 1-column, 2-row IDE-style Code Card or Output Box table."""
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_width(tbl, 14.0)

    # Row 1: Header Bar (tblHeader + cantSplit so header repeats cleanly across page breaks)
    hdr_row = tbl.rows[0]
    set_row_cant_split(hdr_row)
    hdr_trPr = hdr_row._tr.get_or_add_trPr()
    if hdr_trPr.find(qn("w:tblHeader")) is None:
        hdr_trPr.append(OxmlElement("w:tblHeader"))
    hdr_cell = hdr_row.cells[0]
    hdr_bg = "475569" if is_output else "1E293B"
    set_cell_shading(hdr_cell, hdr_bg)
    set_cell_margins(hdr_cell, top=65, bottom=65, left=140, right=140)
    set_cell_borders(
        hdr_cell,
        top=("4", hdr_bg),
        bottom=("4", hdr_bg),
        left=("18" if not is_output else "4", "0D9488" if not is_output else hdr_bg),
        right=("4", hdr_bg),
    )
    hp = hdr_cell.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hp.paragraph_format.line_spacing = 1.0
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    hp.paragraph_format.keep_with_next = True
    hrun = hp.add_run("OUTPUT EKSEKUSI" if is_output else detect_code_header(lang, code))
    set_run_font(hrun, font_name="Consolas", size_pt=8.5, bold=True, color_rgb=(0xFF, 0xFF, 0xFF))

    # Row 2: Code / Output Body
    body_row = tbl.rows[1]
    body_cell = body_row.cells[0]
    body_bg = "F1F5F9" if is_output else "F8FAFC"
    set_cell_shading(body_cell, body_bg)
    set_cell_margins(body_cell, top=90, bottom=90, left=140, right=120)
    set_cell_borders(
        body_cell,
        top=("4", "CBD5E1"),
        bottom=("4", "CBD5E1"),
        left=("18" if not is_output else "4", "0D9488" if not is_output else "CBD5E1"),
        right=("4", "CBD5E1"),
    )

    code_lines = code.splitlines() or [""]
    if len(code_lines) <= 20:
        set_row_cant_split(body_row)
    style_obj = get_style_by_name("friendly") if (HAS_PYGMENTS and not is_output) else None
    lexer = None
    if HAS_PYGMENTS and not is_output:
        try:
            lexer = get_lexer_by_name(lang)
        except Exception:
            lexer = TextLexer()

    for idx, raw_line in enumerate(code_lines, start=1):
        p = body_cell.paragraphs[0] if idx == 1 else body_cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1.5)

        if not is_output:
            ln_run = p.add_run(f"{idx:02d}\u00A0\u00A0")
            set_run_font(ln_run, font_name="Consolas", size_pt=9.0, color_rgb=(0x94, 0xA3, 0xB8))

        if is_output or not HAS_PYGMENTS or lexer is None or style_obj is None:
            r = p.add_run(preserve_leading_spaces(raw_line))
            set_run_font(r, font_name="Consolas", size_pt=9.0, color_rgb=(0x0F, 0x17, 0x2A))
        else:
            # Tokenize single line with Pygments friendly (light print-safe colors)
            line_started = False
            for ttype, tval in lex(raw_line, lexer):
                tval = tval.rstrip("\r\n")
                if not tval:
                    continue
                if not line_started:
                    tval = preserve_leading_spaces(tval)
                    line_started = True
                st_dict = style_obj.style_for_token(ttype)
                rgb = parse_hex_color(st_dict.get("color"))
                r = p.add_run(tval)
                set_run_font(
                    r,
                    font_name="Consolas",
                    size_pt=9.0,
                    bold=bool(st_dict.get("bold")),
                    italic=bool(st_dict.get("italic")),
                    color_rgb=rgb,
                )
            if not line_started:
                r = p.add_run("\u00A0")
                set_run_font(r, font_name="Consolas", size_pt=9.0, color_rgb=(0x0F, 0x17, 0x2A))

    return tbl


def replace_code_markers(doc: Document, code_blocks: List[Tuple[str, str]], stats: Dict[str, object]):
    """Replace [[CODE_BLOCK_N]] paragraphs in-place with styled Code Card / Output Box tables."""
    marker_re = re.compile(r"^\[\[CODE_BLOCK_(\d+)\]\]$")
    targets = []
    for p in doc.paragraphs:
        m = marker_re.match(p.text.strip())
        if m:
            targets.append((p, int(m.group(1))))

    for p, idx in targets:
        lang, code = code_blocks[idx]
        is_output = lang in ("text", "output", "log", "console")
        if is_output:
            stats["output_boxes"] = int(stats["output_boxes"]) + 1
        else:
            stats["code_cards"] = int(stats["code_cards"]) + 1
        tbl = build_code_card_table(doc, lang, code, is_output=is_output)
        p._p.addnext(tbl._tbl)
        # Add small breathing paragraph after table
        spacer = doc.add_paragraph()
        spacer.paragraph_format.space_before = Pt(0)
        spacer.paragraph_format.space_after = Pt(6)
        spacer.paragraph_format.line_spacing = 1.0
        tbl._tbl.addnext(spacer._p)
        # Remove marker paragraph
        p._p.getparent().remove(p._p)


def prepend_cover_and_toc(doc: Document, spec: ReportSpec):
    """Build Official Polindra Cover Page (Page 1) + Automatic TOC (Page 2) and move to top."""
    created_elements = []

    def add_centered_p(text: str, size_pt: float, bold: bool = False, space_before: float = 0, space_after: float = 6, line_spacing: float = 1.5, page_break_before: bool = False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = line_spacing
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.page_break_before = page_break_before
        if text:
            r = p.add_run(text)
            set_run_font(r, size_pt=size_pt, bold=bold)
        created_elements.append(p._p)
        return p

    # --- PAGE 1: COVER RESMI POLINDRA ---
    add_centered_p("LAPORAN TUGAS AKHIR", size_pt=16, bold=True, space_before=6, space_after=8, line_spacing=1.3)
    add_centered_p(spec.title, size_pt=14, bold=True, space_before=0, space_after=14, line_spacing=1.4)
    add_centered_p(
        f"Laporan Tugas Akhir Disusun untuk Memenuhi Tugas Mata Kuliah {spec.course_name}",
        size_pt=12,
        bold=False,
        space_before=0,
        space_after=22,
        line_spacing=1.5,
    )

    # Logo Polindra (auto-detect or neat 4.5 x 4.5 cm placeholder box)
    logo_path = find_polindra_logo()
    if logo_path is not None:
        lp = doc.add_paragraph()
        lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        lp.paragraph_format.space_before = Pt(6)
        lp.paragraph_format.space_after = Pt(22)
        run = lp.add_run()
        run.add_picture(str(logo_path), width=Cm(4.5))
        created_elements.append(lp._p)
    else:
        logo_tbl = doc.add_table(rows=1, cols=1)
        logo_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_fixed_width(logo_tbl, 4.5)
        row = logo_tbl.rows[0]
        row.height = Cm(4.5)
        set_row_cant_split(row)
        cell = row.cells[0]
        set_cell_shading(cell, "F8FAFC")
        set_cell_borders(cell, top=("6", "94A3B8"), bottom=("6", "94A3B8"), left=("6", "94A3B8"), right=("6", "94A3B8"))
        # Vertical center alignment
        tcPr = cell._tc.get_or_add_tcPr()
        vAlign = OxmlElement("w:vAlign")
        vAlign.set(qn("w:val"), "center")
        tcPr.append(vAlign)
        cp = cell.paragraphs[0]
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.line_spacing = 1.2
        cr = cp.add_run("[Sisipkan Logo\nPoliteknik Negeri Indramayu\n4,5 x 4,5 cm]")
        set_run_font(cr, size_pt=9.5, italic=True, color_rgb=(0x47, 0x55, 0x69))
        created_elements.append(logo_tbl._tbl)

        sp_after_logo = doc.add_paragraph()
        sp_after_logo.paragraph_format.space_before = Pt(0)
        sp_after_logo.paragraph_format.space_after = Pt(18)
        created_elements.append(sp_after_logo._p)

    # Blok Identitas Rapi
    add_centered_p("Disusun Oleh:", size_pt=12, bold=True, space_before=4, space_after=4, line_spacing=1.3)
    add_centered_p("Kelompok 9 — Kelas D4RPL.C", size_pt=12, bold=True, space_before=0, space_after=6, line_spacing=1.3)
    add_centered_p("1. Irwan Afandi (2305066)", size_pt=12, bold=False, space_before=0, space_after=2, line_spacing=1.3)
    add_centered_p("2. Nurmala Rahmawati (2305077)", size_pt=12, bold=False, space_before=0, space_after=2, line_spacing=1.3)
    add_centered_p("3. Tiara Sifani (2305084)", size_pt=12, bold=False, space_before=0, space_after=16, line_spacing=1.3)

    add_centered_p("Dosen Pengampu:", size_pt=12, bold=True, space_before=0, space_after=2, line_spacing=1.3)
    add_centered_p(spec.lecturer, size_pt=12, bold=False, space_before=0, space_after=36, line_spacing=1.3)

    # Blok Bawah Institusi (Capital Bold 14 pt)
    add_centered_p("PROGRAM STUDI D4 REKAYASA PERANGKAT LUNAK", size_pt=14, bold=True, space_before=12, space_after=2, line_spacing=1.25)
    add_centered_p("JURUSAN TEKNIK INFORMATIKA", size_pt=14, bold=True, space_before=0, space_after=2, line_spacing=1.25)
    add_centered_p("POLITEKNIK NEGERI INDRAMAYU", size_pt=14, bold=True, space_before=0, space_after=2, line_spacing=1.25)
    add_centered_p("2026", size_pt=14, bold=True, space_before=0, space_after=0, line_spacing=1.25)

    # --- PAGE 2: DAFTAR ISI OTOMATIS ---
    add_centered_p("DAFTAR ISI", size_pt=16, bold=True, space_before=0, space_after=14, line_spacing=1.5, page_break_before=True)

    toc_p = doc.add_paragraph()
    toc_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    toc_p.paragraph_format.line_spacing = 1.5
    toc_p.paragraph_format.space_before = Pt(0)
    toc_p.paragraph_format.space_after = Pt(8)
    add_field(toc_p, 'TOC \\o "1-3" \\h \\z \\u', size_pt=12)
    created_elements.append(toc_p._p)

    hint_p = doc.add_paragraph()
    hint_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hint_p.paragraph_format.space_before = Pt(4)
    hint_p.paragraph_format.space_after = Pt(0)
    hr = hint_p.add_run(
        "(Klik kanan pada area Daftar Isi di Microsoft Word lalu pilih 'Update Field' -> 'Update entire table' "
        "apabila halaman belum otomatis diperbarui saat pertama kali dibuka.)"
    )
    set_run_font(hr, size_pt=9.5, italic=True, color_rgb=(0x64, 0x74, 0x8B))
    created_elements.append(hint_p._p)

    # Move all created Cover + TOC elements to the very beginning of document body in exact order
    body = doc.element.body
    for idx, el in enumerate(created_elements):
        body.insert(idx, el)


def style_docx(docx_path: Path, spec: ReportSpec, code_blocks: List[Tuple[str, str]], stats: Dict[str, object]) -> int:
    doc = Document(str(docx_path))
    enable_update_fields_on_open(doc)

    # 1. Page Setup: A4 (21.0 x 29.7 cm), Margins: Left 4.0 cm, Top/Right/Bottom 3.0 cm
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.left_margin = Cm(4.0)
        section.top_margin = Cm(3.0)
        section.right_margin = Cm(3.0)
        section.bottom_margin = Cm(3.0)
        configure_page_numbering(section)

    # 2. Base Styles: Times New Roman #000000
    for style_name in [
        "Normal", "Body Text", "First Paragraph", "Compact", "List Paragraph",
        "Heading 1", "Heading 2", "Heading 3", "Caption", "Image Caption",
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
                for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
                    rFonts.set(qn(f"w:{attr}"), "Times New Roman")

    # 3. Style Data Tables FIRST (before inserting Code Cards so data-table styling doesn't overwrite Code Cards!)
    for table in doc.tables:
        if "Table Grid" in [s.name for s in doc.styles]:
            table.style = "Table Grid"
        set_table_grid_borders(table, color="000000", sz="4")
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True

        for row_idx, row in enumerate(table.rows):
            set_row_cant_split(row)
            row_text_joined = " ".join(c.text.strip() for c in row.cells)
            is_summary_row = row_idx > 0 and any(
                kw in row_text_joined for kw in ("Total", "Agregat", "Mean ± Std")
            )
            if row_idx == 0:
                trPr = row._tr.get_or_add_trPr()
                if trPr.find(qn("w:tblHeader")) is None:
                    trPr.append(OxmlElement("w:tblHeader"))
            for cell in row.cells:
                set_cell_margins(cell, top=55, bottom=55, left=85, right=85)
                if row_idx == 0:
                    set_cell_shading(cell, "EAEAEA")
                elif is_summary_row:
                    set_cell_shading(cell, "F8FAFC")
                for p in cell.paragraphs:
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    for run in p.runs:
                        set_run_font(
                            run,
                            size_pt=10,
                            bold=(True if (row_idx == 0 or is_summary_row) else None),
                        )

    # 4. Style Body Paragraphs, Headings, Images & Captions
    for p in doc.paragraphs:
        style_name = (p.style.name if p.style else "").lower()
        has_drawing = bool(p._p.findall(".//" + qn("w:drawing")))
        txt = p.text.strip()

        if style_name == "heading 1":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(12)
            p.paragraph_format.page_break_before = True
            p.paragraph_format.keep_with_next = True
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

        elif "caption" in style_name or txt.startswith(("Gambar ", "Diagram ")):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(10)
            for run in p.runs:
                set_run_font(run, size_pt=10, italic=True)

        elif txt.startswith("Tabel "):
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

    # 5. Resize embedded images (6.0 cm portrait phone screenshots, 13.5 cm charts/flowcharts)
    max_landscape_w = Cm(13.5)
    max_portrait_w = Cm(6.0)
    max_h = Cm(17.5)

    for shape in doc.inline_shapes:
        orig_w = shape.width
        orig_h = shape.height
        if orig_w <= 0 or orig_h <= 0:
            continue
        aspect = orig_h / orig_w
        if aspect > 1.35:
            # Portrait screenshot or tall vertical flowchart
            # Phone screenshots typically have aspect >= 1.7; tall flowcharts ~1.35-1.6
            target_w = max_portrait_w if aspect >= 1.65 else Cm(11.5)
            target_h = int(target_w * aspect)
            if target_h > max_h:
                target_h = max_h
                target_w = int(target_h / aspect)
        else:
            target_w = max_landscape_w
            target_h = int(target_w * aspect)
            if target_h > max_h:
                target_h = max_h
                target_w = int(target_h / aspect)
        shape.width = int(target_w)
        shape.height = int(target_h)

    # 6. Replace [[CODE_BLOCK_N]] markers with IDE-style Code Cards & Output Boxes
    replace_code_markers(doc, code_blocks, stats)

    # 7. Prepend Official Polindra Cover Page (Page 1) & Automatic TOC (Page 2)
    prepend_cover_and_toc(doc, spec)

    doc.save(str(docx_path))
    return len(doc.inline_shapes)


def convert_one(spec: ReportSpec) -> Dict[str, object]:
    spec.out_path.parent.mkdir(parents=True, exist_ok=True)
    processed_md, code_blocks, stats = preprocess_markdown(spec.md_path)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", encoding="utf-8", delete=False) as tmp:
        tmp.write(processed_md)
        tmp_md_path = Path(tmp.name)

    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp_docx:
        tmp_docx_path = Path(tmp_docx.name)

    try:
        pypandoc.convert_file(
            str(tmp_md_path),
            to="docx",
            format="markdown+tex_math_dollars+pipe_tables+fenced_code_blocks-implicit_figures",
            outputfile=str(tmp_docx_path),
            extra_args=["--standalone"],
        )
        embedded_count = style_docx(tmp_docx_path, spec, code_blocks, stats)
        final_path = spec.out_path
        locked = False
        try:
            shutil.move(str(tmp_docx_path), str(final_path))
        except PermissionError:
            locked = True
            final_path = spec.out_path.with_name(spec.out_path.stem + "_v2.docx")
            shutil.move(str(tmp_docx_path), str(final_path))
    finally:
        if tmp_md_path.exists():
            tmp_md_path.unlink()
        if tmp_docx_path.exists():
            tmp_docx_path.unlink()

    stats["embedded_shapes"] = embedded_count
    stats["size_bytes"] = final_path.stat().st_size
    stats["output_path"] = str(final_path)
    stats["locked_fallback"] = locked
    return stats


def main() -> int:
    print("=== DermaScan AI: Konversi Laporan v2 (Cover Polindra + TOC + ISO Flowchart + Code Cards) ===")
    print(f"Pygments syntax highlighting: {'AKTIF (friendly)' if HAS_PYGMENTS else 'NONAKTIF'}")
    any_error = False
    for spec in REPORT_SPECS:
        if not spec.md_path.exists():
            print(f"[ERROR] File sumber tidak ditemukan: {spec.md_path}")
            return 1
        stats = convert_one(spec)
        size_kb = stats["size_bytes"] / 1024.0
        size_mb = size_kb / 1024.0
        missing = stats["images_missing"]
        if missing or int(stats["mermaid_fallback"]) > 0:
            any_error = True
        out_name = Path(str(stats["output_path"])).name
        lock_note = " [LOCKED -> disimpan sebagai _v2.docx; tutup Word lalu ganti]" if stats.get("locked_fallback") else ""
        print(f"\n[OK] {out_name}{lock_note}")
        print(f"     Ukuran            : {size_kb:.1f} KB ({size_mb:.2f} MB)")
        print(f"     Gambar tertanam   : {stats['embedded_shapes']} (dari {stats['images_found']} gambar + {stats['mermaid_rendered']} Mermaid PNG)")
        print(f"     Mermaid ISO/ANSI  : {stats['mermaid_rendered']}/{stats['mermaid_total']} dirender PNG (fallback: {stats['mermaid_fallback']})")
        print(f"     Kartu Kode / Out  : {stats['code_cards']} kartu kode | {stats['output_boxes']} kotak output")
        print(f"     Gambar gagal      : {len(missing)} {missing if missing else ''}")
    return 1 if any_error else 0


if __name__ == "__main__":
    sys.exit(main())
