"""Build the polished 16-slide Pemrograman Mobile 2 (Flutter) presentation dynamically
from docs/presentasi/Template_Presentasi.pptx with:
- Guaranteed 1..16 slide ordering (Cover -> Slides 2..15 -> Closing at Slide 16)
- Zero duplicate member names & clean anti-overlap layout on Cover & Closing
- Smart 9:20 top-cropping for long phone screenshots on Slide 3
- textwrap.dedent() & valid complete code blocks (300 DPI Pygments Monokai PNGs)
- Compact real JSON response + fromJson on Slide 9, readable core YAML on Slide 13
- Rich, flowing 1.5-2 sentence explanations per point (~50/47% balanced 2-column layout)
- Natural Indonesian Speaker Notes (3-5 sentences) on ALL 16 slides

Output:
  docs/presentasi/Presentasi_Pemrograman_Mobile_2_DermaScanAI.pptx
"""

from __future__ import annotations

import copy
import textwrap
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from pygments import lex
from pygments.lexers import DartLexer, JsonLexer, TextLexer, YamlLexer
from pygments.styles import get_style_by_name


REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = REPO_ROOT / "docs" / "presentasi" / "Template_Presentasi.pptx"
OUT_PPTX_PATH = REPO_ROOT / "docs" / "presentasi" / "Presentasi_Pemrograman_Mobile_2_DermaScanAI.pptx"
CODE_IMG_DIR = REPO_ROOT / "docs" / "presentasi" / "_rendered_code"
SCREENSHOT_DIR = REPO_ROOT / "docs" / "screenshots" / "testing manual"
CICD_IMG_DIR = REPO_ROOT / "docs" / "screenshots" / "cicd"

# Exact Template_Presentasi.pptx Palette
C_CREAM = RGBColor(0xFF, 0xFB, 0xF2)
C_VIOLET = RGBColor(0x79, 0x00, 0xFF)
C_VIOLET_SOFT = RGBColor(0xF3, 0xE8, 0xFF)
C_GREEN = RGBColor(0x43, 0xB2, 0x62)
C_GREEN_SOFT = RGBColor(0xE8, 0xF7, 0xEC)
C_DARK = RGBColor(0x1E, 0x29, 0x3B)
C_BLACK = RGBColor(0x00, 0x00, 0x00)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_CARD = RGBColor(0xFF, 0xFF, 0xFF)
C_TEAL = RGBColor(0x0D, 0x94, 0x88)

FONT_HEAD = "Poppins"
FONT_BODY = "Open Sans"

GITHUB_REPO_URL = "https://github.com/irwanafandi8/dermascan-ai"


def read_lines_dedented(rel_path: str, start: int, end: int) -> str:
    """Read 1-indexed inclusive line range from an actual repository file and dedent cleanly."""
    full = REPO_ROOT / rel_path
    lines = full.read_text(encoding="utf-8").splitlines()
    raw = "\n".join(lines[start - 1 : end])
    return textwrap.dedent(raw).strip("\n")


def load_mono_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/cour.ttf"]
    )
    for fp in candidates:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def hex_to_rgb(hex_str: str | None, fallback=(226, 232, 240)) -> Tuple[int, int, int]:
    if not hex_str:
        return fallback
    h = hex_str.lstrip("#")
    if len(h) == 6:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    return fallback


def render_code_png(
    code: str,
    header_title: str,
    out_name: str,
    lang: str = "dart",
    start_line: int = 1,
    font_size: int = 23,
) -> Path:
    """Render a crisp 300 DPI dark-IDE code screenshot PNG using Pygments + Pillow."""
    CODE_IMG_DIR.mkdir(parents=True, exist_ok=True)
    out_path = CODE_IMG_DIR / out_name

    dedented = textwrap.dedent(code).strip("\n")
    lines = dedented.splitlines()
    font = load_mono_font(font_size, bold=False)
    font_bold = load_mono_font(font_size, bold=True)
    header_font = load_mono_font(max(19, font_size - 2), bold=True)

    char_w = font.getlength("M")
    line_h = int(font_size * 1.40)
    pad_x = 26
    pad_y = 20
    header_h = 54
    gutter_w = int(char_w * 4.4)

    max_chars = max([len(ln) for ln in lines] + [len(header_title) + 8, 48])
    img_w = max(920, int(pad_x * 2 + gutter_w + max_chars * char_w + 28))
    img_h = header_h + pad_y * 2 + len(lines) * line_h + 10

    bg_color = (15, 23, 42)
    hdr_color = (30, 41, 59)
    border_color = (51, 65, 85)
    gutter_color = (100, 116, 139)

    img = Image.new("RGB", (img_w, img_h), bg_color)
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, img_w, header_h], fill=hdr_color)
    draw.line([(0, header_h), (img_w, header_h)], fill=border_color, width=2)
    for idx, col in enumerate([(239, 68, 68), (245, 158, 11), (34, 197, 94)]):
        cx = 24 + idx * 24
        cy = header_h // 2
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=col)

    draw.text((104, (header_h - (font_size - 2)) // 2 - 2), header_title, fill=(241, 245, 249), font=header_font)
    draw.rectangle([0, 0, img_w - 1, img_h - 1], outline=border_color, width=3)

    lexer_map = {
        "dart": DartLexer(),
        "yaml": YamlLexer(),
        "json": JsonLexer(),
        "text": TextLexer(),
    }
    lexer = lexer_map.get(lang, TextLexer())
    style = get_style_by_name("monokai")

    y = header_h + pad_y
    for i, raw_line in enumerate(lines):
        ln_num = f"{start_line + i:02d}"
        draw.text((pad_x, y), ln_num, fill=gutter_color, font=font)
        x = pad_x + gutter_w

        if lang == "text":
            draw.text((x, y), raw_line, fill=(226, 232, 240), font=font)
        else:
            for ttype, tval in lex(raw_line, lexer):
                tval = tval.rstrip("\r\n")
                if not tval:
                    continue
                cur_t = ttype
                st = {}
                while cur_t is not None:
                    try:
                        st = style.style_for_token(cur_t)
                        break
                    except KeyError:
                        cur_t = cur_t.parent
                rgb = hex_to_rgb(st.get("color"), fallback=(241, 245, 249))
                f_use = font_bold if st.get("bold") else font
                draw.text((x, y), tval, fill=rgb, font=f_use)
                x += f_use.getlength(tval)
        y += line_h

    img.save(out_path, dpi=(300, 300))
    return out_path


def smart_crop_phone_9_20(src_path: Path, out_name: str) -> Path:
    """Top-crop tall scrolling screenshots to a uniform 9:20 portrait phone aspect ratio."""
    CODE_IMG_DIR.mkdir(parents=True, exist_ok=True)
    out_path = CODE_IMG_DIR / out_name
    with Image.open(src_path) as im:
        w, h = im.size
        target_h = int(round(w * (20.0 / 9.0)))
        if h > target_h + 20:
            cropped = im.crop((0, 0, w, target_h))
        else:
            cropped = im.copy()
        cropped.save(out_path, quality=95)
    return out_path


def generate_all_assets() -> dict[str, Path]:
    """Generate all 300 DPI code PNGs (dedented & complete) + smart-cropped Slide 3 screenshot."""
    imgs: dict[str, Path] = {}

    # Smart-crop long screenshot #4 (Hasil Skrining) to 9:20 matching the other 4 UI shots
    imgs["ui_hasil_cropped"] = smart_crop_phone_9_20(
        SCREENSHOT_DIR / "13_Hasil Skrining Awal untuk gambar dari galeri.jpeg",
        "ui_hasil_9x20.jpeg",
    )

    # 1. Clean Architecture folder tree
    tree_txt = "\n".join([
        "mobile_app/lib/",
        "├── main.dart                         # Entrypoint & MultiBlocProvider",
        "├── injection_container.dart          # Service Locator (get_it)",
        "├── core/",
        "│   ├── constants/api_constants.dart  # Base URL (--dart-define)",
        "│   ├── database/app_database.dart    # SQLite 5 Tabel 3NF (sqflite)",
        "│   ├── network/dio_client.dart       # Dio + ApiErrorInterceptor",
        "│   ├── storage/local_image_storage.dart # Foto privat lokal",
        "│   └── utils/image_compressor.dart   # Kompresi < 5 MB (JPEG q85)",
        "└── features/",
        "    ├── profile/    (domain -> data -> presentation/ProfileCubit)",
        "    ├── history/    (domain -> data -> presentation/HistoryCubit)",
        "    └── screening/",
        "        ├── domain/ (entities, repositories, screening_usecases.dart)",
        "        ├── data/   (models, screening_repository_impl.dart, datasources)",
        "        └── presentation/ (bloc/ScreeningBloc, pages/Scan,Form,Result)",
    ])
    imgs["tree"] = render_code_png(tree_txt, "Struktur Folder Aktual — mobile_app/lib/ (Clean Architecture)", "01_tree.png", lang="text", font_size=22)

    # 2. Clean Architecture cross-layer call
    s5_code = (
        "// 1) Domain Layer — screening_usecases.dart\n"
        + read_lines_dedented("mobile_app/lib/features/screening/domain/usecases/screening_usecases.dart", 22, 36)
        + "\n\n// 2) Data Layer — screening_repository_impl.dart\n"
        + read_lines_dedented("mobile_app/lib/features/screening/data/repositories/screening_repository_impl.dart", 19, 43)
    )
    imgs["clean_flow"] = render_code_png(s5_code, "Domain -> Data -> DataSource (screening_usecases & repository_impl.dart)", "02_clean_flow.png", lang="dart", font_size=21)

    # 3. State Management — ScreeningState
    s6_code = read_lines_dedented("mobile_app/lib/features/screening/presentation/bloc/screening_state.dart", 7, 48)
    imgs["bloc_state"] = render_code_png(s6_code, "features/screening/presentation/bloc/screening_state.dart", "03_bloc_state.png", lang="dart", start_line=7, font_size=21)

    # 4. State Management — Trigger UI (dedented!) & BLoC Handler
    s7_code = (
        "// 1) UI Trigger — symptom_form_page.dart (ChoiceChip -> add Event)\n"
        + read_lines_dedented("mobile_app/lib/features/screening/presentation/pages/symptom_form_page.dart", 154, 162)
        + "\n\n// 2) BLoC Handler — screening_bloc.dart (_executeSubmission)\n"
        + read_lines_dedented("mobile_app/lib/features/screening/presentation/bloc/screening_bloc.dart", 122, 138)
    )
    imgs["bloc_trigger"] = render_code_png(s7_code, "Trigger UI (symptom_form_page.dart) -> ScreeningBloc._executeSubmission()", "04_bloc_trigger.png", lang="dart", font_size=22)

    # 5. Dio Configuration & Base URL
    s8_code = (
        "// api_constants.dart — Konfigurasi Base URL Dinamis\n"
        + read_lines_dedented("mobile_app/lib/core/constants/api_constants.dart", 5, 23)
        + "\n\n// dio_client.dart — Wrapper HTTP Multipart + Error Interceptor\n"
        + read_lines_dedented("mobile_app/lib/core/network/dio_client.dart", 27, 53)
    )
    imgs["dio_config"] = render_code_png(s8_code, "core/constants/api_constants.dart & core/network/dio_client.dart", "05_dio_config.png", lang="dart", font_size=20)

    # 6a. Real JSON Response Sample (Slide 9 top-left)
    s9_json = """{
  "inference_time_ms": 1081,
  "fusion_weights": {"cnn": 0.50, "lgbm": 0.50},
  "primary_prediction": {
    "disease_code": "BCC", "severity_level": "TINGGI",
    "cnn_confidence": 58.17, "lgbm_confidence": 37.26, "final_confidence": 47.72
  },
  "top_predictions": [
    {"rank_order": 1, "disease_code": "BCC", "fusion_prob": 47.72},
    {"rank_order": 2, "disease_code": "SCC", "fusion_prob": 36.36},
    {"rank_order": 3, "disease_code": "NEV", "fusion_prob": 10.98}
  ],
  "medical_disclaimer": "Hasil ini merupakan skrining awal berbasis AI..."
}"""
    imgs["json_sample"] = render_code_png(s9_json, "Contoh Response JSON Aktual — POST /api/v1/screenings/analyze (HTTP 200)", "06a_json_sample.png", lang="json", font_size=21)

    # 6b. JSON Parsing Model (Slide 9 bottom-left — complete try/catch through closing brace!)
    s9_code = read_lines_dedented("mobile_app/lib/features/screening/data/models/analyze_response_model.dart", 74, 101)
    imgs["json_parse"] = render_code_png(s9_code, "data/models/analyze_response_model.dart — AnalyzeResponseModel.fromJson()", "06b_json_parse.png", lang="dart", start_line=74, font_size=19)

    # 7. AI LightGBM Integration (9 Clinical Symptoms Payload)
    s10_code = read_lines_dedented("mobile_app/lib/features/screening/data/datasources/screening_remote_data_source.dart", 25, 56)
    imgs["ai_lgbm"] = render_code_png(s10_code, "screening_remote_data_source.dart — Kirim 9 Gejala Klinis ke FastAPI", "07_ai_lgbm.png", lang="dart", start_line=25, font_size=21)

    # 8. CV CNN Integration (Complete _captureFromCamera + Multipart Upload — NO cut-off braces!)
    s11_code = (
        "// 1) scan_photo_page.dart — Ambil Foto Kamera (package:camera)\n"
        + read_lines_dedented("mobile_app/lib/features/screening/presentation/pages/scan_photo_page.dart", 129, 152)
        + "\n\n// 2) screening_remote_data_source.dart — Upload MultipartFile\n"
        + "final fields = <String, dynamic>{\n"
        + "  'image': await MultipartFile.fromFile(imagePath, filename: p.basename(imagePath)),\n"
        + "  // ...9 field gejala klinis lainnya\n"
        + "};\n"
        + "final json = await dioClient.postMultipart(ApiConstants.analyzePath, FormData.fromMap(fields));"
    )
    imgs["cv_cnn"] = render_code_png(s11_code, "scan_photo_page.dart (_captureFromCamera) & Multipart Upload (CV CNN)", "08_cv_cnn.png", lang="dart", font_size=20)

    # 9. CI/CD GitHub Actions Core Workflow (~32 lines, crisp projector font!)
    s13_core_yml = """name: Flutter Android CI/CD & Release

on:
  push: { branches: [main], tags: ["v*"] }
  pull_request: { branches: [main] }
  workflow_dispatch:

permissions:
  contents: write

jobs:
  build-android:
    runs-on: ubuntu-latest
    defaults:
      run: { working-directory: mobile_app }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: "17" }
      - uses: subosito/flutter-action@v2
        with: { channel: stable, cache: true }
      - run: flutter pub get
      - run: flutter analyze --no-fatal-infos
      - run: flutter test
      - run: flutter build apk --release
      - uses: actions/upload-artifact@v4
        with:
          name: DermaScan-AI-release-apk
          path: mobile_app/build/app/outputs/flutter-apk/app-release.apk
      - if: startsWith(github.ref, 'refs/tags/v')
        uses: softprops/action-gh-release@v2
        with:
          files: mobile_app/build/app/outputs/flutter-apk/DermaScan-AI-release.apk"""
    imgs["cicd_yml"] = render_code_png(s13_core_yml, ".github/workflows/build.yml (Inti Pipeline CI/CD & Release APK)", "09_cicd_yml.png", lang="yaml", start_line=1, font_size=21)

    return imgs


def set_slide_bg_cream(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = C_CREAM


def set_speaker_notes(slide, notes_text: str):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = notes_text.strip()


R_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def clone_shape_with_rels(src_slide, dest_slide, sh, shift_top_inches: float | None = None):
    """Deep-copy a shape XML element and migrate ALL r:embed / r:link / r:id relationships
    (including both <a:blip> and <asvg:svgBlip>) into dest_slide.part.rels so PowerPoint
    never shows 'The picture can't be displayed.'."""
    new_el = copy.deepcopy(sh._element)
    for el in new_el.iter():
        for attr in ("embed", "link", "id"):
            r_attr = R_NS + attr
            old_rid = el.attrib.get(r_attr)
            if old_rid and old_rid in src_slide.part.rels:
                src_rel = src_slide.part.rels[old_rid]
                if src_rel.is_external:
                    new_rid = dest_slide.part.rels.get_or_add_ext_rel(src_rel.reltype, src_rel.target_ref)
                else:
                    new_rid = dest_slide.part.relate_to(src_rel.target_part, src_rel.reltype)
                el.set(r_attr, new_rid)

    dest_slide.shapes._spTree.append(new_el)
    if shift_top_inches is not None:
        # Adjust top position of the newly appended shape
        added_shape = dest_slide.shapes[-1]
        added_shape.top = Inches(shift_top_inches)


def clone_content_chrome(prs: Presentation, template_slide2) -> object:
    """Clone background + decorative corner ornaments + header/footer pills onto a fresh slide
    at the lowest z-order (behind all cards and titles) with valid image relationships."""
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg_cream(slide)

    # 1. Decorative corner ornaments FIRST (lowest z-order, tucked neatly at edges so they never clash with titles/cards)
    for sh in template_slide2.shapes:
        if sh.shape_type == 5:
            # Top wave (orig top=-0.33) -> tuck higher to -1.55 in so only subtle edge wave shows behind header
            new_top = -1.55 if sh.top.inches < 1.0 else sh.top.inches
            clone_shape_with_rels(template_slide2, slide, sh, shift_top_inches=new_top)

    # 2. Top-right & bottom-left pill badge groups (still behind content cards)
    for sh in template_slide2.shapes:
        if sh.shape_type == 6 and (sh.top.inches < 2.5 or sh.top.inches > 8.8):
            clone_shape_with_rels(template_slide2, slide, sh)

    add_text(slide, 16.35, 1.38, 2.45, 0.38, "Kelompok 9 — D4RPL.C", size=14, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, 2.08, 9.50, 5.05, 0.38, "Politeknik Negeri Indramayu • PM2 Flutter", size=14, bold=True, color=C_WHITE, align=PP_ALIGN.LEFT)
    return slide


def add_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size: float = 15,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = C_DARK,
    font_name: str = FONT_BODY,
    align=PP_ALIGN.LEFT,
    line_spacing: float = 1.18,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = line
        r.font.name = font_name
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_slide_header(slide, slide_num: int, title: str, subtitle: str):
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(0.60), Inches(1.40), Inches(0.42))
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_VIOLET_SOFT
    badge.line.color.rgb = C_VIOLET
    badge.line.width = Pt(1.2)
    tf = badge.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f"SLIDE {slide_num:02d}/16"
    r.font.name = FONT_HEAD
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = C_VIOLET

    add_text(slide, 0.95, 1.08, 14.8, 0.68, title, size=30, bold=True, color=C_BLACK, font_name=FONT_HEAD)
    add_text(slide, 0.95, 1.78, 15.0, 0.42, subtitle, size=15.5, bold=True, color=C_VIOLET, font_name=FONT_BODY)


def add_card(slide, left: float, top: float, width: float, height: float, fill_color=C_CARD, border_color=C_BORDER, accent_left: RGBColor | None = None):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.2)
    if accent_left is not None:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.08), Inches(0.10), Inches(height - 0.16))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_left
        bar.line.fill.background()
    return card


def add_6point_panel(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: List[Tuple[str, str]],
    title: str = "Alur Kerja & Penjelasan Teknis (HOW IT WORKS)",
    font_pt: float = 11.8,
):
    add_card(slide, left, top, width, height, fill_color=C_CARD, border_color=C_BORDER, accent_left=C_VIOLET)
    add_text(slide, left + 0.24, top + 0.12, width - 0.36, 0.40, title, size=15, bold=True, color=C_VIOLET, font_name=FONT_HEAD)

    tb = slide.shapes.add_textbox(Inches(left + 0.24), Inches(top + 0.54), Inches(width - 0.38), Inches(height - 0.62))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    for idx, (label, val) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(6.5)
        p.line_spacing = 1.15
        r1 = p.add_run()
        r1.text = f"{idx + 1}. {label}: "
        r1.font.name = FONT_BODY
        r1.font.size = Pt(font_pt)
        r1.font.bold = True
        r1.font.color.rgb = C_BLACK
        r2 = p.add_run()
        r2.text = val
        r2.font.name = FONT_BODY
        r2.font.size = Pt(font_pt)
        r2.font.color.rgb = C_DARK


def add_picture_fitted(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float):
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    box_aspect = max_w / max_h
    if aspect >= box_aspect:
        w = max_w
        h = w / aspect
    else:
        h = max_h
        w = h * aspect
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def remove_slide(prs: Presentation, slide_index: int):
    xml_slides = prs.slides._sldIdLst
    slides = list(xml_slides)
    rId = slides[slide_index].rId
    prs.part.drop_rel(rId)
    xml_slides.remove(slides[slide_index])


def format_green_pill_single_box(slide, pill_left: float, pill_top: float, line1: str, line2: str):
    """Create ONE clean 2-line textbox centered inside the green pill badge (4.13 x 1.37 in)."""
    tb = slide.shapes.add_textbox(Inches(pill_left + 0.28), Inches(pill_top + 0.18), Inches(3.60), Inches(1.02))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.LEFT
    p1.space_after = Pt(2)
    r1 = p1.add_run()
    r1.text = line1
    r1.font.name = FONT_BODY
    r1.font.size = Pt(13)
    r1.font.bold = True
    r1.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.LEFT
    r2 = p2.add_run()
    r2.text = line2
    r2.font.name = FONT_BODY
    r2.font.size = Pt(19.5)
    r2.font.bold = True
    r2.font.color.rgb = C_WHITE


def update_cover_slide(slide1):
    """Customize Template Slide 1 (Cover) cleanly with ONE textbox in the green pill (no overlap!)."""
    to_remove = []
    replacements = {
        "PENGEMBANGAN APLIKASI MOBILE": "DERMASCAN AI",
        "Membangun Ekosistem Digital yang Inovatif": (
            "Aplikasi Mobile Skrining Awal Penyakit Kulit Berbasis Flutter\n"
            "Clean Architecture • flutter_bloc • FastAPI AI/CV • SQLite Offline-First"
        ),
        "Akademi Informatika Digital Nusa": "Politeknik Negeri Indramayu • 2026",
        "62-819-9977-3020": "Dosen Pengampu: Ahmad Rifa'i, S.Kom., M.Kom.",
        "halo@situssupercanggih.co.id": "Irwan (2305066) • Nurmala (2305077) • Tiara (2305084)",
        "www.situssupercanggih.co.id": "D4 Rekayasa Perangkat Lunak — Jurusan Teknik Informatika",
    }
    for sh in list(slide1.shapes):
        if not sh.has_text_frame:
            continue
        raw = sh.text.strip()
        # Remove the two overlapping narrow boxes inside the green pill (7.60, 6.27)
        if "Dibuat oleh:" in raw or "Calvin Tariga" in raw:
            to_remove.append(sh)
            continue
        for old_k, new_v in replacements.items():
            if old_k in raw:
                tf = sh.text_frame
                tf.word_wrap = True
                ref_run = tf.paragraphs[0].runs[0] if tf.paragraphs[0].runs else None
                fn = ref_run.font.name if ref_run and ref_run.font.name else FONT_BODY
                fs = ref_run.font.size if ref_run and ref_run.font.size else Pt(18)
                fc = None
                try:
                    fc = ref_run.font.color.rgb if ref_run else None
                except Exception:
                    fc = None
                if old_k == "PENGEMBANGAN APLIKASI MOBILE":
                    fs = Pt(62)
                    sh.top = Inches(2.50)
                    sh.width = Inches(8.6)
                elif old_k == "Membangun Ekosistem Digital yang Inovatif":
                    fs = Pt(16.5)
                    sh.top = Inches(4.45)
                    sh.width = Inches(6.3)
                    sh.height = Inches(1.45)
                elif old_k == "halo@situssupercanggih.co.id":
                    fs = Pt(14)
                    sh.width = Inches(7.2)
                elif old_k in ("www.situssupercanggih.co.id", "62-819-9977-3020"):
                    fs = Pt(14)
                    sh.width = Inches(7.2)
                elif old_k == "Akademi Informatika Digital Nusa":
                    fs = Pt(21)
                    sh.left = Inches(7.92)
                    sh.top = Inches(8.30)
                    sh.width = Inches(6.95)
                tf.clear()
                p = tf.paragraphs[0]
                p.line_spacing = 1.2
                r = p.add_run()
                r.text = new_v
                r.font.name = fn
                r.font.size = fs
                r.font.bold = True
                if fc is not None:
                    r.font.color.rgb = fc
                break

    for sh in to_remove:
        sh._element.getparent().remove(sh._element)

    # Insert ONE clean merged 2-line box inside Cover green pill at (7.60, 6.27)
    format_green_pill_single_box(slide1, 7.60, 6.27, "Kelompok 9 — D4RPL.C", "Proyek Besar PM2")

    set_speaker_notes(
        slide1,
        "Selamat pagi/siang Bapak Ahmad Rifa'i dan teman-teman semua. Kami dari Kelompok 9 kelas D4RPL.C "
        "yang beranggotakan Irwan Afandi, Nurmala Rahmawati, dan Tiara Sifani akan mempresentasikan "
        "proyek besar Pemrograman Mobile 2 berjudul DermaScan AI. Aplikasi ini adalah aplikasi mobile Android "
        "berbasis Flutter untuk skrining awal penyakit kulit yang menerapkan Clean Architecture, state management "
        "flutter_bloc, penyimpanan lokal SQLite offline-first, serta integrasi AI dan Computer Vision melalui FastAPI.",
    )


def update_closing_slide(slide_last):
    """Customize Template Slide 10 as Slide 16 (Penutup) with ONE clean box in green pill & zero overlap."""
    to_remove = []
    replacements = {
        "TERIMA KASIH ATAS PERHATIAN ANDA": "KESIMPULAN &\nTERIMA KASIH",
        "Membangun Ekosistem Digital yang Inovatif": (
            "1. Teknologi Berhasil: Clean Architecture 3-layer (0 pelanggaran layer), flutter_bloc (59/59 test lulus), "
            "Dio Multipart, SQLite 5 tabel 3NF offline-first, serta CI/CD GitHub Actions & Release APK.\n"
            "2. Kendala & Solusi: Perubahan IP jaringan lokal diatasi dengan --dart-define=API_BASE_URL; "
            "selisih prapemrosesan citra/gejala diatasi dengan parity test otomatis (< 1e-3).\n"
            "3. Saran Pengembangan: Inferensi on-device TensorFlow Lite, penambahan kelas kulit sehat, & HTTPS produksi."
        ),
        "Akademi Informatika Digital Nusa": "Politeknik Negeri Indramayu • 2026",
        "62-819-9977-3020": "Dosen Pengampu: Ahmad Rifa'i, S.Kom., M.Kom.",
        "halo@situssupercanggih.co.id": "Irwan (2305066) • Nurmala (2305077) • Tiara (2305084)",
        "www.situssupercanggih.co.id": "github.com/irwanafandi8/dermascan-ai",
    }
    for sh in list(slide_last.shapes):
        if not sh.has_text_frame:
            continue
        raw = sh.text.strip()
        if "Dibuat oleh:" in raw or "Calvin Tariga" in raw:
            to_remove.append(sh)
            continue
        for old_k, new_v in replacements.items():
            if old_k in raw:
                tf = sh.text_frame
                tf.word_wrap = True
                ref_run = tf.paragraphs[0].runs[0] if tf.paragraphs[0].runs else None
                fn = ref_run.font.name if ref_run and ref_run.font.name else FONT_BODY
                fs = ref_run.font.size if ref_run and ref_run.font.size else Pt(18)
                fc = None
                try:
                    fc = ref_run.font.color.rgb if ref_run else None
                except Exception:
                    fc = None
                if old_k == "TERIMA KASIH ATAS PERHATIAN ANDA":
                    fs = Pt(48)
                    sh.top = Inches(1.15)
                    sh.height = Inches(1.9)
                    sh.width = Inches(9.8)
                elif old_k == "Membangun Ekosistem Digital yang Inovatif":
                    fs = Pt(14)
                    sh.top = Inches(3.25)
                    sh.width = Inches(9.6)
                    sh.height = Inches(4.5)
                elif old_k in ("halo@situssupercanggih.co.id", "www.situssupercanggih.co.id", "62-819-9977-3020"):
                    fs = Pt(14)
                    sh.width = Inches(7.8)
                elif old_k == "Akademi Informatika Digital Nusa":
                    fs = Pt(21)
                    sh.left = Inches(11.60)
                    sh.top = Inches(9.20)
                    sh.width = Inches(6.95)
                tf.clear()
                for li, ln in enumerate(new_v.split("\n")):
                    p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                    p.line_spacing = 1.25
                    p.space_after = Pt(8 if old_k == "Membangun Ekosistem Digital yang Inovatif" else 2)
                    r = p.add_run()
                    r.text = ln
                    r.font.name = fn
                    r.font.size = fs
                    r.font.bold = (old_k != "Membangun Ekosistem Digital yang Inovatif")
                    if fc is not None:
                        r.font.color.rgb = fc
                break

    for sh in to_remove:
        sh._element.getparent().remove(sh._element)

    # Insert ONE clean merged 2-line box inside Closing green pill at (11.28, 7.17)
    format_green_pill_single_box(slide_last, 11.28, 7.17, "Kelompok 9 — D4RPL.C", "Proyek Besar PM2")

    set_speaker_notes(
        slide_last,
        "Sebagai penutup, seluruh arsitektur inti DermaScan AI—mulai dari Clean Architecture tiga lapis, "
        "state management flutter_bloc, komunikasi Dio multipart, basis data SQLite 3NF offline-first, "
        "hingga CI/CD GitHub Actions—telah berhasil diimplementasikan dan diuji langsung di Samsung Galaxy A25 5G. "
        "Kendala perubahan IP server saat demo berhasil kami atasi dengan --dart-define=API_BASE_URL, dan ke depannya "
        "aplikasi dapat ditingkatkan dengan inferensi on-device TensorFlow Lite. Terima kasih atas perhatian Bapak dan teman-teman.",
    )


def build_presentation():
    assets = generate_all_assets()
    prs = Presentation(str(TEMPLATE_PATH))

    # Template Slide 1 (Cover) -> Slide 1
    update_cover_slide(prs.slides[0])
    # Template Slide 2 -> master chrome for Slides 2..15
    tpl_content = prs.slides[1]
    # Template Slide 10 (index 9) -> Closing slide (will become Slide 16 at the very end)
    tpl_closing = prs.slides[9]
    update_closing_slide(tpl_closing)

    # ---------------- SLIDE 2: Permasalahan & Gambaran Umum ----------------
    s2 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s2, 2, "Permasalahan & Gambaran Umum DermaScan AI", "Aplikasi Mobile Skrining Awal Penyakit Kulit Berbasis Multimodal AI & Offline-First")
    cards_s2 = [
        (
            "Permasalahan Nyata",
            C_VIOLET,
            "Masyarakat sering menunda pemeriksaan awal kelainan kulit karena terbatasnya akses dokter spesialis kulit (Sp.KK/Sp.DVE) dan biaya konsultasi.\n\n"
            "Di sisi lain, aplikasi skrining yang hanya mengandalkan satu foto sangat rentan terhadap variasi cahaya kamera ponsel dan kemiripan visual antar-lesi.\n\n"
            "Pengguna juga membutuhkan pencatatan riwayat perkembangan lesi yang aman, privat, dan tetap bisa dibuka tanpa koneksi internet.",
        ),
        (
            "Solusi DermaScan AI",
            C_GREEN,
            "DermaScan AI hadir sebagai aplikasi Android Flutter yang menggabungkan analisis foto lesi kulit (CNN MobileNetV2) dan 9 gejala klinis (LightGBM) melalui FastAPI stateless.\n\n"
            "Hasil skrining disajikan lengkap dengan badge triase risiko (Rendah/Sedang/Tinggi), Top-3 kemungkinan penyakit, saran tindakan awal, dan disclaimer medis wajib.\n\n"
            "Seluruh profil, riwayat, catatan pribadi, dan linimasa lesi disimpan 100% lokal pada SQLite 3NF.",
        ),
        (
            "Alur Singkat Pengguna",
            C_TEAL,
            "1. Onboarding Profil: Pengguna cukup mengisi nama, jenis kelamin, dan tanggal lahir satu kali agar usia terhitung otomatis.\n\n"
            "2. Pindai Foto: Ambil foto langsung via kamera (kotak fokus ~15 cm + flash) atau pilih dari Galeri.\n\n"
            "3. Isi Gejala & Analisis: Pilih lokasi tubuh dan 6 gejala biner, kirim ke FastAPI (< 1,1 detik), lalu hasil otomatis tersimpan offline di tab Riwayat.",
        ),
    ]
    for idx, (ctitle, accent, body) in enumerate(cards_s2):
        cx = 0.95 + idx * 6.12
        add_card(s2, cx, 2.55, 5.86, 6.45, accent_left=accent)
        add_text(s2, cx + 0.28, 2.75, 5.3, 0.48, ctitle, size=19, bold=True, color=accent, font_name=FONT_HEAD)
        add_text(s2, cx + 0.28, 3.38, 5.3, 5.35, body, size=13.5, color=C_DARK, line_spacing=1.22)
    set_speaker_notes(
        s2,
        "Slide kedua menjelaskan latar belakang mengapa DermaScan AI dibangun. Banyak masyarakat menunda "
        "pemeriksaan kulit awal, sementara aplikasi berbasis foto saja sering keliru akibat pencahayaan kamera HP. "
        "Karena itu kami membangun aplikasi Flutter yang menggabungkan foto lesi dan sembilan gejala klinis melalui "
        "backend FastAPI stateless, lalu menyimpan seluruh riwayat secara offline-first di SQLite lokal agar privasi terjaga.",
    )

    # ---------------- SLIDE 3: Antarmuka Utama Aplikasi (Uniform 9:20!) ----------------
    s3 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s3, 3, "Antarmuka Utama Aplikasi (Samsung Galaxy A25 5G)", "Tangkapan Layar Aktual APK Release (v1.0.0+1) Terhubung ke Backend FastAPI Real")
    ui_shots = [
        ("1. Beranda", SCREENSHOT_DIR / "3_Beranda.jpeg"),
        ("2. Pindai Kamera", SCREENSHOT_DIR / "14_Pindai menggunakan kamera.jpeg"),
        ("3. Form Gejala", SCREENSHOT_DIR / "11_Form Gejala Klinis untuk gambar dari galeri(1).jpeg"),
        ("4. Hasil Skrining", assets["ui_hasil_cropped"]),  # Smart-cropped 9:20!
        ("5. Riwayat Offline", SCREENSHOT_DIR / "17_Cek Riwayat Skrining.jpeg"),
    ]
    for idx, (lbl, spath) in enumerate(ui_shots):
        bx = 0.90 + idx * 3.68
        add_card(s3, bx, 2.45, 3.46, 6.55, fill_color=C_WHITE, border_color=C_BORDER)
        add_picture_fitted(s3, spath, bx + 0.14, 2.58, 3.18, 5.75)
        add_text(s3, bx + 0.10, 8.42, 3.26, 0.45, lbl, size=14, bold=True, color=C_VIOLET, align=PP_ALIGN.CENTER, font_name=FONT_HEAD)
    set_speaker_notes(
        s3,
        "Berikut adalah lima tampilan antarmuka utama DermaScan AI yang dijalankan langsung pada perangkat "
        "Samsung Galaxy A25 5G. Desainnya mengusung tema Clinical Minimalist mulai dari Beranda dengan "
        "Profile Switcher, layar Pindai Kamera dengan kotak fokus, Formulir Gejala Klinis, Halaman Hasil "
        "yang menampilkan skor gabungan CNN dan LightGBM beserta disclaimer medis, hingga tab Riwayat offline.",
    )

    # ---------------- SLIDE 4: Clean Architecture (Struktur Folder & Layer) ----------------
    s4 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s4, 4, "Clean Architecture — Struktur Folder & 4 Layer", "Pemisahan Ketat Dependensi: 0 Impor Dio/Sqflite di Domain & Presentation")
    add_picture_fitted(s4, assets["tree"], 0.95, 2.45, 9.15, 6.50)

    tbl_shape = s4.shapes.add_table(5, 3, Inches(10.35), Inches(2.50), Inches(8.70), Inches(6.35))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.75)
    tbl.columns[1].width = Inches(3.25)
    tbl.columns[2].width = Inches(3.70)
    rows_s4 = [
        ("Layer", "File Aktual di Proyek", "Tanggung Jawab Utama"),
        ("Presentation", "screening_bloc.dart, symptom_form_page.dart, scan_photo_page.dart", "Menampilkan antarmuka Flutter dan mengelola state reaktif lewat BLoC/Cubit tanpa menyentuh HTTP atau SQLite."),
        ("Domain", "screening_usecases.dart, screening_repository.dart, screening_result.dart", "Mendefinisikan entitas bisnis murni, kontrak abstrak repositori, dan UseCase agar logika independen dari framework."),
        ("Data", "screening_repository_impl.dart, analyze_response_model.dart", "Mengimplementasikan kontrak Domain, memetakan JSON ke Model Dart, serta mengorkestrasi remote dan local source."),
        ("Data Source", "screening_remote_data_source.dart, screening_local_data_source.dart", "Menangani operasi I/O nyata: POST multipart Dio ke FastAPI dan transaksi atomik 3 tabel SQLite 3NF."),
    ]
    for r_i, row_vals in enumerate(rows_s4):
        for c_i, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_VIOLET if r_i == 0 else (C_WHITE if r_i % 2 == 1 else C_VIOLET_SOFT)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.line_spacing = 1.15
            r = p.add_run()
            r.text = val
            r.font.name = FONT_BODY
            r.font.size = Pt(12.5 if r_i == 0 else 11.5)
            r.font.bold = (r_i == 0 or c_i == 0)
            r.font.color.rgb = C_WHITE if r_i == 0 else C_DARK
    set_speaker_notes(
        s4,
        "Pada Slide 4 kita melihat struktur folder aktual mobile_app/lib yang menerapkan Clean Architecture "
        "berbasis fitur: profile, screening, dan history. Setiap fitur dibagi menjadi tiga lapisan utama dan "
        "data source, dengan aturan ketat nol impor Dio maupun Sqflite di lapisan Domain dan Presentation. "
        "Pemisahan ini membuat setiap lapisan mudah diuji secara terisolasi sehingga 59 unit test dapat lulus 100 persen.",
    )

    # ---------------- SLIDE 5: Clean Architecture (Hubungan Antar-Layer di Kode) ----------------
    s5 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s5, 5, "Clean Architecture — Hubungan Antar-Layer di Kode", "Pemanggilan Nyata: ScreeningBloc -> UseCase -> RepositoryImpl -> DataSource")
    add_picture_fitted(s5, assets["clean_flow"], 0.95, 2.45, 9.65, 6.50)
    add_6point_panel(s5, 10.85, 2.45, 8.20, 6.50, [
        ("Teknologi", "Pola Clean Architecture 3-layer dipadukan dengan Dependency Injection menggunakan package get_it di injection_container.dart."),
        ("Lokasi File", "Logika bisnis berada pada screening_usecases.dart (Domain) dan implementasinya di screening_repository_impl.dart (Data)."),
        ("Fungsi/Method", "AnalyzeAndSaveScreeningUseCase.call() meneruskan parameter ke ScreeningRepositoryImpl.analyzeAndSaveScreening()."),
        ("Kapan Dipanggil", "Dipanggil otomatis oleh ScreeningBloc setiap kali pengguna menekan tombol 'Analisis Sekarang' atau tombol 'Coba Lagi'."),
        ("Proses Kerja", "Repository meminta analisis ke RemoteDataSource via FastAPI, lalu menyimpan hasilnya secara atomik ke 3 tabel SQLite lewat LocalDataSource."),
        ("Hasil di UI", "Bila sukses mengembalikan Result.success(savedResult) yang membuka Halaman Hasil; bila gagal dibungkus Failure agar dialog ramah tampil."),
    ])
    set_speaker_notes(
        s5,
        "Slide 5 memperlihatkan bagaimana komunikasi antar-layer berjalan di dalam kode nyata. "
        "Lapisan Presentation tidak pernah memanggil Dio atau SQLite secara langsung, melainkan memanggil "
        "AnalyzeAndSaveScreeningUseCase di lapisan Domain. UseCase lalu meneruskan ke ScreeningRepositoryImpl "
        "yang mengorkestrasi pengiriman API ke FastAPI dan penyimpanan atomik SQLite dalam satu blok try-catch yang aman.",
    )

    # ---------------- SLIDE 6: State Management (Arsitektur & State) ----------------
    s6 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s6, 6, "State Management — Arsitektur flutter_bloc & State", "Sealed Class ScreeningState + Equatable Menjaga Draf Tetap Aman Saat Retry")
    add_picture_fitted(s6, assets["bloc_state"], 0.95, 2.45, 9.65, 6.50)
    add_6point_panel(s6, 10.85, 2.45, 8.20, 6.50, [
        ("Teknologi", "Menggunakan flutter_bloc (^9.1.0) dan equatable (^2.0.7), terdiri dari ScreeningBloc (Event-driven), ProfileCubit, dan HistoryCubit."),
        ("Alasan Pemilihan", "Alur skrining memiliki banyak transisi (draf, loading, sukses, gagal, retry) sehingga BLoC membuat perubahan state terprediksi dan mudah diuji."),
        ("Lokasi File", "Definisi seluruh state skrining disimpan dalam satu file sealed class di features/screening/presentation/bloc/screening_state.dart."),
        ("Jenis State", "Terdapat 4 turunan state: ScreeningDraftState (isi form), ScreeningLoadingState (proses API), ScreeningSuccessState, dan ScreeningFailureState."),
        ("Keunggulan Draf", "Keempat state mewarisi properti immutable ScreeningDraft sehingga foto, lesionGroupId, dan 9 gejala selalu terbawa di setiap transisi."),
        ("Hasil di UI", "Ketika server mati dan aplikasi masuk ke ScreeningFailureState, pengguna cukup menekan 'Coba Lagi' tanpa perlu mengisi ulang formulir."),
    ])
    set_speaker_notes(
        s6,
        "Untuk State Management, kami memilih flutter_bloc bersama equatable. Fitur skrining menggunakan BLoC "
        "karena alurnya kompleks dan membutuhkan mekanisme retry jaringan, sedangkan profil dan riwayat memakai Cubit. "
        "Seperti terlihat pada screening_state.dart, keempat state mewarisi objek ScreeningDraft sehingga saat koneksi "
        "terputus, foto dan seluruh isian gejala pengguna tetap utuh untuk dikirim ulang.",
    )

    # ---------------- SLIDE 7: State Management (Trigger & Update UI) ----------------
    s7 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s7, 7, "State Management — Trigger Interaksi & Update UI", "Alur Reaktif: Interaksi Widget -> Event BLoC -> Emit State -> UI Ter-update")
    add_picture_fitted(s7, assets["bloc_trigger"], 0.95, 2.45, 9.65, 6.50)
    add_6point_panel(s7, 10.85, 2.45, 8.20, 6.50, [
        ("Teknologi", "Widget BlocBuilder<ScreeningBloc, ScreeningState> dan BlocConsumer untuk membangun ulang UI secara reaktif dan efisien."),
        ("Lokasi File", "Interaksi pengguna ditangani di symptom_form_page.dart, sedangkan pemrosesan event dijalankan di screening_bloc.dart."),
        ("Fungsi/Method", "Widget memicu context.read<ScreeningBloc>().add(SymptomUpdatedEvent(...)), lalu _executeSubmission() mengeksekusi analisis."),
        ("Kapan Dipanggil", "Setiap kali pengguna memilih chip lokasi tubuh, mengubah toggle gejala Ya/Tidak, atau menekan tombol 'Analisis Sekarang'."),
        ("Proses Kerja", "BLoC memvalidasi draf, memancarkan ScreeningLoadingState, menjalankan UseCase, lalu memakai result.fold() untuk emit Success atau Failure."),
        ("Hasil di UI", "Chip lokasi langsung berubah warna saat diketuk, halaman loading muncul saat menunggu server, dan otomatis berpindah ke Halaman Hasil."),
    ])
    set_speaker_notes(
        s7,
        "Slide 7 menunjukkan mekanisme trigger hingga update UI di kode nyata. Ketika pengguna mengetuk "
        "salah satu ChoiceChip lokasi tubuh di symptom_form_page.dart, widget langsung mengirim SymptomUpdatedEvent "
        "ke ScreeningBloc. Saat tombol Analisis ditekan, method _executeSubmission memancarkan LoadingState, "
        "memanggil UseCase, lalu menggunakan result.fold untuk mengarahkan UI ke Halaman Hasil atau dialog error.",
    )

    # ---------------- SLIDE 8: Komunikasi Backend & REST API (Konfigurasi & Request) ----------------
    s8 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s8, 8, "Komunikasi Backend & REST API — Konfigurasi Dio", "Base URL Dinamis (--dart-define), Timeout Terukur, & ApiErrorInterceptor")
    add_picture_fitted(s8, assets["dio_config"], 0.95, 2.45, 9.65, 6.50)
    add_6point_panel(s8, 10.85, 2.45, 8.20, 6.50, [
        ("Teknologi", "Package HTTP dio (^5.8.0) yang mendukung FormData multipart/form-data, timeout terpisah, dan custom Interceptor."),
        ("Lokasi File", "Konfigurasi endpoint di core/constants/api_constants.dart dan wrapper HTTP klien pada core/network/dio_client.dart."),
        ("Fungsi/Method", "DioClient.postMultipart() untuk mengirim request analisis, serta ApiErrorInterceptor.onError() untuk menyeragamkan error."),
        ("Kapan Dipanggil", "Dipanggil oleh ScreeningRemoteDataSourceImpl setiap kali permintaan POST /api/v1/screenings/analyze dikirim ke FastAPI."),
        ("Proses Kerja", "Base URL dibaca dari --dart-define=API_BASE_URL (default 10.0.2.2:8000), dilengkapi timeout 10s/30s/30s tanpa body-logging demi privasi foto."),
        ("Hasil di UI", "Mengembalikan Map<String, dynamic> JSON jika HTTP 200, atau melempar NetworkException/ServerException yang ramah untuk ditampilkan ke pengguna."),
    ])
    set_speaker_notes(
        s8,
        "Pada Slide 8, komunikasi antara Flutter dan backend FastAPI ditangani oleh package Dio. "
        "Base URL tidak kami hardcode melainkan memakai String.fromEnvironment untuk API_BASE_URL sehingga "
        "bisa langsung disesuaikan saat build APK untuk IP LAN laptop maupun emulator. Kami juga memasang "
        "ApiErrorInterceptor tanpa logging body agar foto medis pengguna tidak pernah tercetak di log perangkat.",
    )

    # ---------------- SLIDE 9: Komunikasi Backend (Response JSON, Parsing & Error) ----------------
    s9 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s9, 9, "Komunikasi Backend — Response JSON, Parsing & Error", "Pemetaan JSON FastAPI ke AnalyzeResponseModel & Penanganan Loading/Retry")
    # Stacked left column: Top = real JSON response sample, Bottom = Dart fromJson code
    add_picture_fitted(s9, assets["json_sample"], 0.95, 2.42, 9.65, 2.95)
    add_picture_fitted(s9, assets["json_parse"], 0.95, 5.48, 9.65, 3.50)
    add_6point_panel(s9, 10.85, 2.45, 8.20, 6.50, [
        ("Teknologi", "Deserialisasi model Dart menggunakan factory constructor (.fromJson) dan pemeta kesalahan terpusat di ApiErrorParser."),
        ("Lokasi File", "Model berada di data/models/analyze_response_model.dart, sedangkan parser error HTTP/jaringan di core/network/api_error_parser.dart."),
        ("Fungsi/Method", "AnalyzeResponseModel.fromJson(json) mengurai seluruh struktur nested JSON, dibantu PrimaryPredictionModel dan TopPredictionModel."),
        ("Kapan Dipanggil", "Tepat setelah DioClient menerima respons HTTP 200 dari FastAPI, atau saat terjadi DioException seperti timeout dan server offline."),
        ("Proses Kerja", "Memvalidasi daftar top_predictions tidak kosong, mengonversi skor probabilitas (0–100%) ke double, serta menyertakan medical_disclaimer."),
        ("Hasil di UI", "Saat menunggu tampil halaman progres bertahap; bila gagal koneksi muncul dialog 'Analisis Belum Berhasil' dengan tombol Coba Lagi."),
    ])
    set_speaker_notes(
        s9,
        "Slide 9 memperlihatkan contoh response JSON aktual dari endpoint analyze di bagian kiri atas dan kode "
        "parsing Dart-nya di kiri bawah. Factory AnalyzeResponseModel.fromJson secara ketat memvalidasi bahwa "
        "top_predictions tidak kosong dan mengonversi seluruh skor CNN, LightGBM, serta skor gabungan ke tipe double. "
        "Jika server tidak terjangkau, ApiErrorParser menerjemahkan DioException menjadi pesan bahasa Indonesia yang ramah.",
    )

    # ---------------- SLIDE 10: Integrasi AI (LightGBM — Sisi Flutter) ----------------
    s10 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s10, 10, "Integrasi AI (LightGBM) — Sisi Aplikasi Flutter", "Pengiriman 9 Fitur Gejala Klinis via Cloud-Based REST API & Visualisasi Skor")
    add_picture_fitted(s10, assets["ai_lgbm"], 0.95, 2.45, 9.65, 6.50)
    add_6point_panel(s10, 10.85, 2.45, 8.20, 6.50, [
        ("Teknologi", "Integrasi Cloud-Based AI menggunakan Dio FormData yang mengirim data gejala klinis ke layanan LightGBM pada server FastAPI."),
        ("Lokasi File", "Seluruh pemetaan payload gejala berada di features/screening/data/datasources/screening_remote_data_source.dart."),
        ("Fungsi/Method", "ScreeningRemoteDataSourceImpl.analyzeScreening() menyusun Map fields dari entitas ClinicalSymptomsInput."),
        ("Kapan Dipanggil", "Dieksekusi saat pengguna menyelesaikan formulir gejala di SymptomFormPage dan menekan tombol 'Analisis Sekarang'."),
        ("Proses Kerja", "Mengirim 9 parameter klinis (age, gender L/P, body_location, serta 6 gejala biner bernilai 1/0) bersama duration_days opsional."),
        ("Hasil di UI", "Nilai lgbm_confidence dari JSON (misal 63,36%) dirender sebagai progress bar 'Analisis Gejala Klinis (LightGBM)' di ScreeningResultPage."),
    ])
    set_speaker_notes(
        s10,
        "Pada Slide 10 kita membahas bagaimana fitur AI LightGBM terintegrasi dari sisi Flutter tanpa membahas "
        "proses training modelnya. Di dalam ScreeningRemoteDataSourceImpl, sembilan field gejala klinis seperti usia, "
        "gender, lokasi tubuh, dan enam gejala biner diubah ke format integer 1 atau 0 lalu dikirim melalui FormData. "
        "Skor keyakinan LightGBM yang dikembalikan server kemudian ditampilkan langsung sebagai progress bar di Halaman Hasil.",
    )

    # ---------------- SLIDE 11: Integrasi Computer Vision (CNN — Sisi Flutter) ----------------
    s11 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s11, 11, "Integrasi Computer Vision (CNN) — Sisi Flutter", "Akuisisi Kamera/Galeri, Kompresi < 5 MB, & Upload MultipartFile ke FastAPI")
    add_picture_fitted(s11, assets["cv_cnn"], 0.95, 2.45, 9.65, 6.50)
    add_6point_panel(s11, 10.85, 2.45, 8.20, 6.50, [
        ("Teknologi", "Package camera (^0.11.1) untuk live preview + flash, image_picker (^1.1.2) untuk galeri, serta flutter_image_compress (^2.4.0)."),
        ("Lokasi File", "Pengambilan foto di scan_photo_page.dart, kompresi di image_compressor.dart, dan upload di screening_remote_data_source.dart."),
        ("Fungsi/Method", "_captureFromCamera() memanggil controller.takePicture(), lalu MultipartFile.fromFile() melampirkan foto pada key 'image'."),
        ("Kapan Dipanggil", "Ketika pengguna menekan tombol shutter kamera di dalam kotak fokus ~15 cm atau memilih gambar lesi dari Galeri."),
        ("Proses Kerja", "Foto dikompresi (sisi terpanjang <= 1280 px, JPEG q85, < 5 MB), dikirim multipart ke FastAPI untuk diprediksi CNN MobileNetV2 di RAM."),
        ("Hasil di UI", "Skor visual cnn_confidence (misal 58,17%) tampil pada progress bar 'Analisis Visual Citra (CNN)' dan digabung menjadi Skor Gabungan."),
    ])
    set_speaker_notes(
        s11,
        "Slide 11 menjelaskan integrasi Computer Vision dari sisi aplikasi Flutter. Pengguna dapat mengambil foto "
        "langsung menggunakan package camera melalui fungsi _captureFromCamera atau memilih dari galeri via image_picker. "
        "Sebelum dikirim ke FastAPI dengan MultipartFile.fromFile, foto dikompresi di bawah 5 megabita agar upload "
        "cepat dan ringan, lalu skor visual CNN dari server ditampilkan bersama thumbnail foto di Halaman Hasil.",
    )

    # ---------------- SLIDE 12: Integrasi Antar-Komponen (SLIDE WAJIB: Code Flow End-to-End) ----------------
    s12 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s12, 12, "Integrasi Antar-Komponen — Code Flow End-to-End", "Alur Eksekusi Kode Lengkap 1 Fitur Utama: Analisis Skrining Kulit")

    steps_flow = [
        ("1. UI (Scan & Form)", "scan_photo_page.dart\nsymptom_form_page.dart\nadd(SubmitScreeningEvent)", C_VIOLET),
        ("2. State (BLoC)", "screening_bloc.dart\n_executeSubmission()\nemit(LoadingState)", C_VIOLET),
        ("3. Domain (UseCase)", "screening_usecases.dart\nAnalyzeAndSaveUseCase\n.call(params)", C_TEAL),
        ("4. Data (Repository)", "screening_repository_impl\nanalyzeAndSaveScreening()\nOrkestrasi Remote+Local", C_TEAL),
        ("5. RemoteDataSource", "screening_remote_ds.dart\nanalyzeScreening()\nDioClient.postMultipart()", C_GREEN),
        ("6. FastAPI Server", "POST /screenings/analyze\ncnn_service + lgbm_service\nLate Fusion (50% / 50%)", C_DARK),
        ("7. Parse & SQLite 3NF", "AnalyzeResponseModel\nLocalDS.saveScreening()\ndb.transaction (3 tabel)", C_GREEN),
        ("8. Update State & UI", "emit(SuccessState)\nScreeningResultPage\nBadge, Top-3, Disclaimer", C_VIOLET),
    ]
    box_w, box_h = 4.20, 2.40
    gap_x = 0.42
    for idx, (st_title, st_body, st_col) in enumerate(steps_flow):
        row = 0 if idx < 4 else 1
        col = idx if idx < 4 else (7 - idx)
        bx = 0.95 + col * (box_w + gap_x)
        by = 2.68 if row == 0 else 5.88
        add_card(s12, bx, by, box_w, box_h, fill_color=C_WHITE, border_color=st_col)
        hdr = s12.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(bx), Inches(by), Inches(box_w), Inches(0.56))
        hdr.fill.solid(); hdr.fill.fore_color.rgb = st_col; hdr.line.fill.background()
        add_text(s12, bx + 0.10, by + 0.08, box_w - 0.20, 0.40, st_title, size=14.5, bold=True, color=C_WHITE, font_name=FONT_HEAD, align=PP_ALIGN.CENTER)
        add_text(s12, bx + 0.14, by + 0.68, box_w - 0.28, 1.58, st_body, size=12.5, color=C_DARK, align=PP_ALIGN.CENTER, line_spacing=1.22)

        if idx in (0, 1, 2):
            arr = s12.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(bx + box_w + 0.05), Inches(by + 1.02), Inches(0.32), Inches(0.36))
            arr.fill.solid(); arr.fill.fore_color.rgb = C_VIOLET; arr.line.fill.background()
        elif idx == 3:
            arr = s12.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(bx + box_w / 2 - 0.18), Inches(by + box_h + 0.14), Inches(0.36), Inches(0.48))
            arr.fill.solid(); arr.fill.fore_color.rgb = C_GREEN; arr.line.fill.background()
        elif idx in (4, 5, 6):
            arr = s12.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(bx - 0.37), Inches(by + 1.02), Inches(0.32), Inches(0.36))
            arr.fill.solid(); arr.fill.fore_color.rgb = C_GREEN; arr.line.fill.background()
    set_speaker_notes(
        s12,
        "Slide 12 adalah ringkasan Code Flow End-to-End untuk satu fitur utama yaitu Analisis Skrining. "
        "Alur dimulai dari kotak 1 di ScanPhotoPage dan SymptomFormPage yang mengirim SubmitScreeningEvent ke "
        "ScreeningBloc, dilanjutkan ke UseCase, RepositoryImpl, dan RemoteDataSource yang melakukan POST multipart "
        "ke FastAPI. Setelah FastAPI mengembalikan JSON hasil fusi CNN dan LightGBM, data diparsing ke Model, "
        "disimpan atomik ke tiga tabel SQLite, lalu BLoC memancarkan SuccessState untuk merender Halaman Hasil.",
    )

    # ---------------- SLIDE 13: Implementasi CI/CD (Workflow GitHub Actions) ----------------
    s13 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s13, 13, "Implementasi CI/CD — GitHub Actions & Release", "Otomatisasi Build, Static Analysis, Unit Test, Artifact, & GitHub Release APK")
    add_picture_fitted(s13, assets["cicd_yml"], 0.95, 2.45, 9.65, 6.50)
    add_6point_panel(s13, 10.85, 2.45, 8.20, 6.50, [
        ("Platform & Lokasi", "Menggunakan GitHub Actions pada file .github/workflows/build.yml dengan izin contents: write untuk publikasi rilis."),
        ("Trigger Otomatis", "Pipeline aktif otomatis setiap ada push atau pull request ke branch main, push tag rilis v* (misal v1.0.0), atau manual dispatch."),
        ("Setup Lingkungan", "Runner ubuntu-latest menjalankan checkout kode, setup Java 17 (Temurin), dan Flutter Stable dengan cache aktif agar build cepat."),
        ("Quality Gate", "Tahap flutter pub get dilanjutkan flutter analyze --no-fatal-infos (0 error) dan flutter test untuk menjaga kualitas kode."),
        ("Build & Artifact", "Membangun APK produksi lewat flutter build apk --release lalu mengunggah app-release.apk ke GitHub Artifact (retensi 30 hari)."),
        ("GitHub Release", "Khusus saat tag v* di-push, softprops/action-gh-release@v2 otomatis merilis DermaScan-AI-release.apk lengkap dengan release notes."),
    ], title="Tahapan Pipeline CI/CD (.github/workflows/build.yml)")
    set_speaker_notes(
        s13,
        "Untuk otomatisasi build dan rilis, kami mengimplementasikan CI/CD menggunakan GitHub Actions pada "
        ".github/workflows/build.yml. Setiap kali ada push ke branch main atau push tag versi seperti v1.0.0, "
        "GitHub secara otomatis menyiapkan Java 17 dan Flutter Stable, menjalankan flutter analyze dan flutter test, "
        "membangun APK release, mengunggahnya sebagai artifact, serta membuat halaman GitHub Release siap unduh.",
    )

    # ---------------- SLIDE 14: Bukti CI/CD & GitHub Release ----------------
    s14 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s14, 14, "Bukti CI/CD & Publikasi GitHub Release APK", f"Repositori GitHub Proyek: {GITHUB_REPO_URL}")
    cicd_slots = [
        ("Bukti 1: GitHub Actions Workflow Hijau (Passed)", CICD_IMG_DIR / "actions_success.png", "[Tempel Screenshot Bukti GitHub Actions Hijau]\n(Atau letakkan di docs/screenshots/cicd/actions_success.png)"),
        ("Bukti 2: Halaman GitHub Release & Unduh APK", CICD_IMG_DIR / "github_release.png", "[Tempel Screenshot Halaman GitHub Release & Unduh APK]\n(Atau letakkan di docs/screenshots/cicd/github_release.png)"),
    ]
    for idx, (stitle, ipath, ph_txt) in enumerate(cicd_slots):
        cx = 0.95 + idx * 9.20
        add_card(s14, cx, 2.55, 8.90, 5.75, fill_color=C_WHITE, border_color=C_VIOLET)
        add_text(s14, cx + 0.25, 2.70, 8.40, 0.45, stitle, size=16, bold=True, color=C_VIOLET, font_name=FONT_HEAD, align=PP_ALIGN.CENTER)
        if ipath.exists():
            add_picture_fitted(s14, ipath, cx + 0.25, 3.25, 8.40, 4.85)
        else:
            box = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx + 0.45), Inches(3.38), Inches(8.00), Inches(4.55))
            box.fill.solid(); box.fill.fore_color.rgb = C_VIOLET_SOFT
            box.line.color.rgb = C_VIOLET; box.line.width = Pt(1.5)
            tf = box.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = ph_txt; r.font.name = FONT_BODY; r.font.size = Pt(15.5); r.font.bold = True; r.font.color.rgb = C_VIOLET

    add_card(s14, 0.95, 8.48, 18.10, 0.58, fill_color=C_GREEN_SOFT, border_color=C_GREEN)
    add_text(s14, 1.15, 8.58, 17.7, 0.38, f"GitHub Repository: {GITHUB_REPO_URL}   |   Perintah Rilis: git tag v1.0.0 && git push origin v1.0.0", size=14, bold=True, color=C_DARK, align=PP_ALIGN.CENTER)
    set_speaker_notes(
        s14,
        "Slide 14 menampilkan bukti eksekusi CI/CD dan halaman GitHub Release tempat pengguna maupun penguji "
        "dapat langsung mengunduh file DermaScan-AI-release.apk. File workflow build.yml sudah tervalidasi secara "
        "lokal bersama flutter analyze tanpa satu pun error, sehingga begitu tag v1.0.0 di-push ke repositori "
        "irwanafandi8/dermascan-ai, proses build dan rilis otomatis berjalan hijau.",
    )

    # ---------------- SLIDE 15: Demonstrasi Aplikasi ----------------
    s15 = clone_content_chrome(prs, tpl_content)
    add_slide_header(s15, 15, "Skenario Demonstrasi Aplikasi (Live Demo)", "Pengujian Langsung pada Samsung Galaxy A25 5G (Android 16) via scrcpy / Rekaman")
    demo_steps = [
        ("1. Onboarding & Multi-Profil", "Menunjukkan pembuatan profil lokal di halaman Selamat Datang, perpindahan profil aktif lewat Profile Switcher, serta perhitungan usia otomatis dari tanggal lahir.", C_VIOLET),
        ("2. Akuisisi Foto Lesi (CV)", "Mendemonstrasikan pengambilan foto langsung melalui kamera dengan kotak fokus ~15 cm dan tombol flash, serta pemilihan foto dari Galeri dengan kompresi < 5 MB.", C_TEAL),
        ("3. Input 9 Gejala Klinis (AI)", "Menunjukkan pemilihan mode Skrining Baru atau Pantau Lesi Lama, 14 chip lokasi tubuh berbahasa Indonesia, dan 6 kartu toggle gejala klinis Ya/Tidak.", C_GREEN),
        ("4. Analisis Real-Time FastAPI", "Mengirim request ke FastAPI lokal (Port 8000 via LAN / adb reverse) untuk menampilkan Top-3 prediksi, kontribusi CNN vs LightGBM, serta disclaimer medis (< 1,1 detik).", C_VIOLET),
        ("5. Error Recovery & Offline", "Mematikan server untuk membuktikan dialog ramah tanpa kehilangan draf lalu tekan Coba Lagi hingga sukses; aktifkan Mode Pesawat untuk membuka Riwayat SQLite 100% offline.", C_TEAL),
    ]
    for idx, (dt, db, dc) in enumerate(demo_steps):
        dy = 2.48 + idx * 1.30
        add_card(s15, 0.95, dy, 18.10, 1.15, fill_color=C_WHITE, border_color=C_BORDER, accent_left=dc)
        add_text(s15, 1.28, dy + 0.14, 4.45, 0.85, dt, size=15.5, bold=True, color=dc, font_name=FONT_HEAD)
        add_text(s15, 5.80, dy + 0.14, 13.0, 0.88, db, size=13.5, color=C_DARK, line_spacing=1.18)
    set_speaker_notes(
        s15,
        "Sebelum masuk ke penutup, berikut adalah lima skenario yang kami tunjukkan pada sesi Live Demo "
        "menggunakan Samsung Galaxy A25 5G melalui scrcpy. Kita mulai dari pembuatan profil, pengambilan foto "
        "kamera dan galeri, pengisian sembilan gejala klinis, analisis real-time ke FastAPI lokal di port 8000, "
        "hingga simulasi server mati untuk membuktikan fitur Coba Lagi dan Mode Pesawat untuk riwayat offline SQLite.",
    )

    # ---------------- REORDER CLEANLY: [Slide 1 Cover, Slides 2..15, Slide 16 Closing] ----------------
    # Currently prs.slides has:
    #   [0] = Cover (Slide 1)
    #   [1..8] = Unused original template slides 2..9 (8 slides)
    #   [9] = Updated Closing slide (Slide 16)
    #   [10..23] = Newly created Slides 2..15 (14 slides)
    # Step A: Move original index 9 (Closing) to the very end (after index 23)
    xml_slides = prs.slides._sldIdLst
    closing_el = list(xml_slides)[9]
    xml_slides.remove(closing_el)
    xml_slides.append(closing_el)

    # Step B: Delete unused original slides at indices 1..8 (8 slides)
    for _ in range(8):
        remove_slide(prs, 1)

    # Step C: Defensive check — ensure Closing slide ("TERIMA KASIH") is strictly at index 15 (Slide 16)
    for idx, sl in enumerate(prs.slides):
        joined = " ".join(sh.text for sh in sl.shapes if sh.has_text_frame)
        if "TERIMA KASIH" in joined and idx != len(prs.slides) - 1:
            el = list(xml_slides)[idx]
            xml_slides.remove(el)
            xml_slides.append(el)
            break

    # Programmatic assertion of exact 16-slide ordering BEFORE saving!
    assert len(prs.slides) == 16, f"Expected 16 slides, got {len(prs.slides)}"
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    s2_txt = " ".join(sh.text for sh in prs.slides[1].shapes if sh.has_text_frame)
    s15_txt = " ".join(sh.text for sh in prs.slides[14].shapes if sh.has_text_frame)
    s16_txt = " ".join(sh.text for sh in prs.slides[15].shapes if sh.has_text_frame)
    assert "DERMASCAN AI" in s1_txt, "Slide 1 is not Cover!"
    assert "SLIDE 02/16" in s2_txt, "Slide 2 is not Permasalahan!"
    assert "SLIDE 15/16" in s15_txt, "Slide 15 is not Demonstrasi!"
    assert "TERIMA KASIH" in s16_txt, "Slide 16 is not Closing!"

    OUT_PPTX_PATH.parent.mkdir(parents=True, exist_ok=True)
    saved_path = OUT_PPTX_PATH
    try:
        prs.save(str(saved_path))
        print(f"[OK] Saved {saved_path} ({saved_path.stat().st_size / 1024:.1f} KB)")
    except PermissionError:
        saved_path = OUT_PPTX_PATH.with_name(OUT_PPTX_PATH.stem + "_v2.pptx")
        prs.save(str(saved_path))
        print(
            f"[OK] Target sedang terbuka di PowerPoint -> disimpan sebagai {saved_path.name} "
            f"({saved_path.stat().st_size / 1024:.1f} KB)"
        )
    verify_saved_pptx(saved_path)


def verify_saved_pptx(pptx_path: Path):
    """Re-open saved PPTX and verify 100% of <a:blip> & <asvg:svgBlip> r:embed/r:link
    attributes resolve to valid image parts in slide.part.rels (0 broken images)."""
    check_prs = Presentation(str(pptx_path))
    assert len(check_prs.slides) == 16, f"Expected 16 slides, got {len(check_prs.slides)}"
    total_valid = 0
    total_broken = 0
    print("\n=== Verifikasi Relasi Gambar & Urutan 16 Slide ===")
    for idx, sl in enumerate(check_prs.slides):
        valid_refs = 0
        broken_refs = []
        for el in sl._element.iter():
            tag_local = el.tag.split("}")[-1]
            if tag_local in ("blip", "svgBlip"):
                for attr in ("embed", "link"):
                    rid = el.attrib.get(R_NS + attr)
                    if not rid:
                        continue
                    if rid not in sl.part.rels:
                        broken_refs.append((tag_local, attr, rid, "MISSING_REL"))
                    else:
                        rel = sl.part.rels[rid]
                        if not rel.is_external:
                            try:
                                blob = rel.target_part.blob
                                if not blob:
                                    broken_refs.append((tag_local, attr, rid, "EMPTY_BLOB"))
                                else:
                                    valid_refs += 1
                            except Exception as exc:
                                broken_refs.append((tag_local, attr, rid, str(exc)))
                        else:
                            valid_refs += 1
        total_valid += valid_refs
        total_broken += len(broken_refs)
        texts = [sh.text.strip().replace("\n", " ") for sh in sl.shapes if sh.has_text_frame and sh.text.strip()]
        title = next(
            (t for t in texts if "Kelompok 9" not in t and "Politeknik" not in t and "Proyek Besar" not in t),
            texts[0] if texts else "",
        )
        print(f"  Slide {idx + 1:02d} | valid_img_refs={valid_refs:2d} | broken={len(broken_refs)} | {title[:65]}")
        if broken_refs:
            print(f"    [BROKEN]: {broken_refs}")

    print(f"TOTAL -> valid_img_refs={total_valid} | broken_img_refs={total_broken}")
    assert total_broken == 0, f"Found {total_broken} broken image relationships!"


if __name__ == "__main__":
    build_presentation()
