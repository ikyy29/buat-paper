#!/usr/bin/env python3
"""
Build script untuk menyusun paper VoxCampus ke format resmi J-Cosine (.docx)
berbasis salinan template paper/MSW_A4_Jcosine_format.docx (read-only).

Penggunaan:
    python paper/build/build_paper.py            # default BLIND = False
    python paper/build/build_paper.py --blind    # mode blind (tanpa nama/afiliasi/email/author metadata)
"""

import argparse
import copy
import os
import pathlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from PIL import Image

# ==================== PENGATURAN UTAMA ====================
BLIND = False  # Default: NON-BLIND (ubah True atau pakai --blind untuk versi blind)

ROOT = pathlib.Path(__file__).resolve().parents[2]
TEMPLATE_DOCX = ROOT / "paper" / "MSW_A4_Jcosine_format.docx"
BAGIAN_DIR = ROOT / "paper" / "bagian"
GAMBAR_DIR = ROOT / "paper" / "gambar"
OUTPUT_DIR = ROOT / "paper" / "output"
DEFAULT_OUTPUT = OUTPUT_DIR / "Paper_VoxCampus_JCosine.docx"
DEFAULT_BLIND_OUTPUT = OUTPUT_DIR / "Paper_VoxCampus_JCosine_BLIND.docx"
DEFAULT_SOLO_OUTPUT = OUTPUT_DIR / "Paper_VoxCampus_JCosine_F1D02410018_Muhammad_Rizky_Hisyam.docx"
GITHUB_URL_RE = re.compile(r"https?://github\.com/ikyy29/ProjekBC_FrontEnd", re.I)
BLIND_LINK_TEXT = "[link dihapus untuk review buta]"

# Semua tabel memakai 1 kolom (82 mm), tanpa section break kontinu
WIDE_TABLES = set()
# Tabel pendek yang dijaga utuh (keepNext pada tiap baris kecuali baris terakhir)
KEEP_TOGETHER_TABLES = {1, 2, 4, 5}
# Lebar kolom eksplisit per tabel (satuan mm, total tepat 82.0 mm)
TABLE_COL_WIDTHS_MM = {
    1: [16.5, 16.0, 28.0, 21.5],   # Table I: Kriteria | Terpusat | Penelitian Terkait | VoxCampus
    2: [25.5, 14.0, 42.5],         # Table II: Fungsi ABI | Jenis / Akses | Validasi, Revert, Efek
    3: [7.0, 27.0, 35.0, 13.0],    # Table III: No | Skenario | Hasil Diharapkan | Status
    4: [34.0, 25.0, 23.0],         # Table IV: Jenis Transaksi | Akun Pengirim | Hash
    5: [18.0, 31.0, 33.0],         # Table V: Aspek | Jalur Baca | Jalur Tulis
}
# Ukuran font tabel (half-pt: 15 = 7.5 pt, 16 = 8.0 pt)
TABLE_FONT_HALF_PT = {1: 15, 2: 15, 3: 15, 4: 16, 5: 15}

# Dimensi halaman template J-Cosine (A4, twips; 1 mm = 56.6929 twips)
PAGE_W = 11906
PAGE_H = 16838
MAR_TOP = 1701     # 3.0 cm
MAR_RIGHT = 851    # 1.5 cm
MAR_BOTTOM = 1588  # 2.8 cm
MAR_LEFT = 1418    # 2.5 cm
MAR_HEADER = 720   # 1.27 cm
MAR_FOOTER = 720   # 1.27 cm
COL_SPACE = 340    # 6.0 mm
FULL_W_TWIPS = PAGE_W - MAR_LEFT - MAR_RIGHT           # 9637 twips (~170 mm)
COL_W_TWIPS = (FULL_W_TWIPS - COL_SPACE) // 2          # 4648 twips (~82 mm)
MAX_IMG_WIDTH_MM = 80.0                                # muat rapi dalam kolom 82 mm
EMU_PER_MM = 36000

# XML Namespaces
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "dc": "http://purl.org/dc/elements/1.1/",
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "dcterms": "http://purl.org/dc/terms/",
    "xsi": "http://www.w3.org/2001/XMLSchema-instance",
}
for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)

W = f"{{{NS['w']}}}"
R = f"{{{NS['r']}}}"
WP = f"{{{NS['wp']}}}"
A = f"{{{NS['a']}}}"
PIC = f"{{{NS['pic']}}}"


def w_el(tag, attrib=None, text=None):
    el = ET.Element(W + tag, {W + k: str(v) for k, v in (attrib or {}).items()})
    if text is not None:
        el.text = text
    return el


def add_run(p, text, bold=False, italic=False, superscript=False, size_half_pt=None, color=None):
    if text == "":
        return
    r = w_el("r")
    rPr = w_el("rPr")
    has_rpr = False
    if bold:
        rPr.append(w_el("b"))
        rPr.append(w_el("bCs"))
        has_rpr = True
    if italic:
        rPr.append(w_el("i"))
        rPr.append(w_el("iCs"))
        has_rpr = True
    if superscript:
        rPr.append(w_el("vertAlign", {"val": "superscript"}))
        has_rpr = True
    if size_half_pt is not None:
        rPr.append(w_el("sz", {"val": size_half_pt}))
        rPr.append(w_el("szCs", {"val": size_half_pt}))
        has_rpr = True
    if color is not None:
        rPr.append(w_el("color", {"val": color}))
        has_rpr = True
    if has_rpr:
        r.append(rPr)
    t = w_el("t", text=text)
    if text.startswith(" ") or text.endswith(" ") or "  " in text:
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    p.append(r)


def parse_inline_md(text):
    """Parse **bold** dan *italic* (termasuk nested *italic* di dalam **bold**) ke daftar token (str, bold, italic)."""
    # Hapus backtick bila ada yang tersisa
    text = text.replace("`", "")
    tokens = []
    # Split berdasarkan **...** terlebih dahulu
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) >= 4:
            inner = part[2:-2]
            subparts = re.split(r"(\*[^*]+?\*)", inner)
            for sp in subparts:
                if not sp:
                    continue
                if sp.startswith("*") and sp.endswith("*") and len(sp) >= 2:
                    tokens.append((sp[1:-1], True, True))
                else:
                    tokens.append((sp, True, False))
        else:
            subparts = re.split(r"(\*[^*]+?\*)", part)
            for sp in subparts:
                if not sp:
                    continue
                if sp.startswith("*") and sp.endswith("*") and len(sp) >= 2:
                    tokens.append((sp[1:-1], False, True))
                else:
                    tokens.append((sp, False, False))
    return tokens


def insert_zwsp(text):
    """Sisipkan zero-width space pada URL panjang (kecuali localhost) dan alamat hex 0x agar terpecah rapi di kolom 82 mm."""
    zw = "\u200b"
    def break_url(m):
        u = m.group(0)
        if "localhost:5173" in u:
            return u
        core, tail = (u[:-1], u[-1]) if u.endswith((".", ",", ";")) else (u, "")
        broken = re.sub(r"([/\.\-_])(?=\S)", r"\1" + zw, core)
        return broken + tail
    def break_hex(m):
        h = m.group(0)
        return zw.join(h[i:i + 8] for i in range(0, len(h), 8))
    text = re.sub(r"https?://[^\s,);]+", break_url, text)
    text = re.sub(r"0x[0-9a-fA-F]{20,}", break_hex, text)
    text = re.sub(r"(kirimLaporan|ubahStatus)\(", r"\1(" + zw, text)
    return text


def add_md_runs(p, text, base_bold=False, base_italic=False, size_half_pt=None, blind=False):
    if blind:
        text = GITHUB_URL_RE.sub(BLIND_LINK_TEXT, text)
    text = insert_zwsp(text)
    for chunk, b, i in parse_inline_md(text):
        add_run(p, chunk, bold=(b or base_bold), italic=(i or base_italic), size_half_pt=size_half_pt)


def make_p(style=None, text=None, md=True, disable_num=False, jc=None,
           space_before=None, space_after=None, keep_next=False, indent_left=None, indent_hanging=None, blind=False):
    p = w_el("p")
    pPr = w_el("pPr")
    has_ppr = False
    if style:
        pPr.append(w_el("pStyle", {"val": style}))
        has_ppr = True
    if keep_next:
        pPr.append(w_el("keepNext"))
        has_ppr = True
    if disable_num:
        numPr = w_el("numPr")
        numPr.append(w_el("ilvl", {"val": "0"}))
        numPr.append(w_el("numId", {"val": "0"}))
        pPr.append(numPr)
        has_ppr = True
    if space_before is not None or space_after is not None:
        sp = {}
        if space_before is not None:
            sp["before"] = space_before
        if space_after is not None:
            sp["after"] = space_after
        pPr.append(w_el("spacing", sp))
        has_ppr = True
    if indent_left is not None or indent_hanging is not None:
        ind = {}
        if indent_left is not None:
            ind["left"] = indent_left
        if indent_hanging is not None:
            ind["hanging"] = indent_hanging
        pPr.append(w_el("ind", ind))
        has_ppr = True
    if jc:
        pPr.append(w_el("jc", {"val": jc}))
        has_ppr = True
    if has_ppr:
        p.append(pPr)
    if text:
        if md:
            add_md_runs(p, text, blind=blind)
        else:
            t_out = GITHUB_URL_RE.sub(BLIND_LINK_TEXT, text) if blind else text
            add_run(p, insert_zwsp(t_out))
    return p


def make_sect_pr(cols=2, continuous=True, header_footer_refs=None):
    sect = w_el("sectPr")
    if header_footer_refs:
        for ref in header_footer_refs:
            sect.append(copy.deepcopy(ref))
    if continuous:
        sect.append(w_el("type", {"val": "continuous"}))
    sect.append(w_el("pgSz", {"w": PAGE_W, "h": PAGE_H, "code": 9}))
    sect.append(w_el("pgMar", {
        "top": MAR_TOP, "right": MAR_RIGHT, "bottom": MAR_BOTTOM, "left": MAR_LEFT,
        "header": MAR_HEADER, "footer": MAR_FOOTER, "gutter": 0
    }))
    if cols == 2:
        sect.append(w_el("cols", {"num": 2, "space": COL_SPACE}))
    else:
        sect.append(w_el("cols", {"space": COL_SPACE}))
    sect.append(w_el("docGrid", {"linePitch": 360}))
    return sect


def make_section_break_p(cols=2, header_footer_refs=None):
    """Paragraf kosong kecil pembawa sectPr kontinu untuk menutup section sebelumnya."""
    p = w_el("p")
    pPr = w_el("pPr")
    pPr.append(w_el("spacing", {"before": 0, "after": 0, "line": 20, "lineRule": "exact"}))
    rPr = w_el("rPr")
    rPr.append(w_el("sz", {"val": 2}))
    rPr.append(w_el("szCs", {"val": 2}))
    pPr.append(rPr)
    pPr.append(make_sect_pr(cols=cols, continuous=True, header_footer_refs=header_footer_refs))
    p.append(pPr)
    return p


def make_image_p(rel_id, img_path, doc_pr_id, max_w_mm=MAX_IMG_WIDTH_MM):
    im = Image.open(img_path)
    w_px, h_px = im.size
    dpi = im.info.get("dpi", (300, 300))
    dpi_x = dpi[0] if dpi and dpi[0] and dpi[0] > 10 else 300.0
    dpi_y = dpi[1] if dpi and dpi[1] and dpi[1] > 10 else dpi_x
    nat_w_mm = w_px / dpi_x * 25.4
    nat_h_mm = h_px / dpi_y * 25.4
    if nat_w_mm > max_w_mm:
        scale = max_w_mm / nat_w_mm
        w_mm = max_w_mm
        h_mm = nat_h_mm * scale
    else:
        w_mm = nat_w_mm
        h_mm = nat_h_mm

    cx = int(round(w_mm * EMU_PER_MM))
    cy = int(round(h_mm * EMU_PER_MM))

    p = make_p(jc="center", space_before=120, space_after=40, keep_next=True)
    r = w_el("r")
    drawing = w_el("drawing")
    inline = ET.SubElement(drawing, WP + "inline", {"distT": "0", "distB": "0", "distL": "0", "distR": "0"})
    ET.SubElement(inline, WP + "extent", {"cx": str(cx), "cy": str(cy)})
    ET.SubElement(inline, WP + "effectExtent", {"l": "0", "t": "0", "r": "0", "b": "0"})
    ET.SubElement(inline, WP + "docPr", {"id": str(doc_pr_id), "name": img_path.name})
    cNvGraphicFramePr = ET.SubElement(inline, WP + "cNvGraphicFramePr")
    ET.SubElement(cNvGraphicFramePr, A + "graphicFrameLocks", {"noChangeAspect": "1"})

    graphic = ET.SubElement(inline, A + "graphic")
    graphicData = ET.SubElement(graphic, A + "graphicData", {"uri": NS["pic"]})
    pic = ET.SubElement(graphicData, PIC + "pic")
    nvPicPr = ET.SubElement(pic, PIC + "nvPicPr")
    ET.SubElement(nvPicPr, PIC + "cNvPr", {"id": str(doc_pr_id), "name": img_path.name})
    ET.SubElement(nvPicPr, PIC + "cNvPicPr")

    blipFill = ET.SubElement(pic, PIC + "blipFill")
    ET.SubElement(blipFill, A + "blip", {R + "embed": rel_id})
    stretch = ET.SubElement(blipFill, A + "stretch")
    ET.SubElement(stretch, A + "fillRect")

    spPr = ET.SubElement(pic, PIC + "spPr")
    xfrm = ET.SubElement(spPr, A + "xfrm")
    ET.SubElement(xfrm, A + "off", {"x": "0", "y": "0"})
    ET.SubElement(xfrm, A + "ext", {"cx": str(cx), "cy": str(cy)})
    prstGeom = ET.SubElement(spPr, A + "prstGeom", {"prst": "rect"})
    ET.SubElement(prstGeom, A + "avLst")

    r.append(drawing)
    p.append(r)
    return p, (w_mm, h_mm)


def make_placeholder_box(text, width_twips=COL_W_TWIPS - 100):
    tbl = w_el("tbl")
    tblPr = w_el("tblPr")
    tblPr.append(w_el("tblW", {"w": width_twips, "type": "dxa"}))
    tblPr.append(w_el("jc", {"val": "center"}))
    tblPr.append(w_el("tblLayout", {"type": "fixed"}))
    tbl.append(tblPr)
    tblGrid = w_el("tblGrid")
    tblGrid.append(w_el("gridCol", {"w": width_twips}))
    tbl.append(tblGrid)

    tr = w_el("tr")
    trPr = w_el("trPr")
    trPr.append(w_el("cantSplit"))
    trPr.append(w_el("trHeight", {"val": 1800, "hRule": "atLeast"}))
    tr.append(trPr)

    tc = w_el("tc")
    tcPr = w_el("tcPr")
    tcPr.append(w_el("tcW", {"w": width_twips, "type": "dxa"}))
    borders = w_el("tcBorders")
    for side in ("top", "left", "bottom", "right"):
        borders.append(w_el(side, {"val": "dashed", "sz": 6, "space": 0, "color": "555555"}))
    tcPr.append(borders)
    tcPr.append(w_el("shd", {"val": "clear", "color": "auto", "fill": "F2F2F2"}))
    tcPr.append(w_el("vAlign", {"val": "center"}))
    tc.append(tcPr)

    p = make_p(style="figurecaption", disable_num=True, jc="center", space_before=60, space_after=60)
    add_run(p, text, bold=True, size_half_pt=16, color="333333")
    tc.append(p)
    tr.append(tc)
    tbl.append(tr)
    return tbl


def compute_col_widths(rows, total_w, table_idx=None):
    """Hitung lebar kolom eksplisit (jumlah tepat = total_w, yaitu 82 mm untuk 1 kolom)."""
    ncols = len(rows[0])
    if table_idx in TABLE_COL_WIDTHS_MM and len(TABLE_COL_WIDTHS_MM[table_idx]) == ncols:
        mm_list = TABLE_COL_WIDTHS_MM[table_idx]
        mm_sum = sum(mm_list)
        widths = [int(round(total_w * (m / mm_sum))) for m in mm_list]
        widths[-1] = total_w - sum(widths[:-1])
        return widths
    max_lens = [max(len(r[c]) for r in rows) for c in range(ncols)]
    s = sum(max_lens) or 1
    ratios = [max(0.10, m / s) for m in max_lens]
    rs = sum(ratios)
    widths = [int(round(total_w * (x / rs))) for x in ratios]
    widths[-1] = total_w - sum(widths[:-1])
    return widths


def make_table(rows, table_idx=None, wide=False):
    total_w = FULL_W_TWIPS if wide else COL_W_TWIPS
    col_widths = compute_col_widths(rows, total_w, table_idx=table_idx)
    font_hp = TABLE_FONT_HALF_PT.get(table_idx, 15)
    keep_whole = (table_idx in KEEP_TOGETHER_TABLES)

    tbl = w_el("tbl")
    tblPr = w_el("tblPr")
    tblPr.append(w_el("tblW", {"w": total_w, "type": "dxa"}))
    tblPr.append(w_el("jc", {"val": "center"}))
    tblBorders = w_el("tblBorders")
    for side in ("top", "bottom", "left", "right", "insideH", "insideV"):
        tblBorders.append(w_el(side, {"val": "single", "sz": 4, "space": 0, "color": "000000"}))
    tblPr.append(tblBorders)
    tblPr.append(w_el("tblLayout", {"type": "fixed"}))
    cellMar = w_el("tblCellMar")
    for side, val in (("top", 35), ("bottom", 35), ("left", 42), ("right", 42)):
        cellMar.append(w_el(side, {"w": val, "type": "dxa"}))
    tblPr.append(cellMar)
    tbl.append(tblPr)

    tblGrid = w_el("tblGrid")
    for cw in col_widths:
        tblGrid.append(w_el("gridCol", {"w": cw}))
    tbl.append(tblGrid)

    for r_idx, row in enumerate(rows):
        tr = w_el("tr")
        trPr = w_el("trPr")
        trPr.append(w_el("cantSplit"))
        if r_idx == 0:
            trPr.append(w_el("tblHeader"))
        tr.append(trPr)

        for c_idx, cell_text in enumerate(row):
            tc = w_el("tc")
            tcPr = w_el("tcPr")
            tcPr.append(w_el("tcW", {"w": col_widths[c_idx], "type": "dxa"}))
            if r_idx == 0:
                tcPr.append(w_el("shd", {"val": "clear", "color": "auto", "fill": "EAEAEA"}))
            tcPr.append(w_el("vAlign", {"val": "center"}))
            tc.append(tcPr)

            keep_row = (keep_whole and r_idx < len(rows) - 1)
            if r_idx == 0:
                p = make_p(style="tablecolhead", jc="center", space_before=0, space_after=0, keep_next=keep_row)
                add_md_runs(p, cell_text, base_bold=True, size_half_pt=font_hp)
            else:
                align = "center" if (len(row) == 4 and rows[0][0].strip().lower() == "no" and c_idx in (0, 3)) else "left"
                p = make_p(style="tablecopy", jc=align, space_before=0, space_after=0, keep_next=keep_row)
                add_md_runs(p, cell_text, size_half_pt=font_hp)
            tc.append(p)
            tr.append(tc)
        tbl.append(tr)
    return tbl


def parse_front_matter(path):
    txt = path.read_text(encoding="utf-8")
    data = {}
    for line in txt.splitlines():
        if line.startswith("**Judul (Indonesia):**"):
            data["title_id"] = line.split("**Judul (Indonesia):**", 1)[1].strip()
        elif line.startswith("**Subjudul (Inggris):**"):
            data["title_en"] = line.split("**Subjudul (Inggris):**", 1)[1].strip()
        elif line.startswith("**Email:**"):
            data["email"] = line.split("**Email:**", 1)[1].strip()
        elif line.startswith("**Key words:**"):
            data["keywords"] = line.split("**Key words:**", 1)[1].strip()
    m_abs = re.search(r"## Abstract\s*\n+(.+?)\n+\*\*Key words:\*\*", txt, re.S)
    if m_abs:
        data["abstract"] = " ".join(m_abs.group(1).split())
    return data


def parse_md_blocks(path):
    """Ubah berkas markdown bagian menjadi daftar blok terstruktur."""
    lines = path.read_text(encoding="utf-8").splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith("# "):
            blocks.append(("h1", line[2:].strip()))
            i += 1
        elif line.startswith("## "):
            blocks.append(("h2", line[3:].strip()))
            i += 1
        elif line.startswith("### "):
            blocks.append(("h3", line[4:].strip()))
            i += 1
        elif line.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", line)
            if m:
                blocks.append(("img", (m.group(1), m.group(2))))
            i += 1
        elif line.startswith("[PERLU DIISI:"):
            blocks.append(("placeholder", line))
            i += 1
        elif re.match(r"^\*\*Fig\.\s*\d+\.\*\*", line):
            cap = re.sub(r"^\*\*Fig\.\s*\d+\.\*\*\s*", "", line)
            blocks.append(("figcap", cap))
            i += 1
        elif re.match(r"^\*\*Table\s+[IVX]+\.\*\*", line):
            cap = re.sub(r"^\*\*Table\s+[IVX]+\.\*\*\s*", "", line)
            blocks.append(("tblcap", cap))
            i += 1
        elif line.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(re.match(r"^:?-+:?$", c) for c in cells):
                    continue
                rows.append(cells)
            blocks.append(("table", rows))
        elif line.startswith("- "):
            blocks.append(("bullet", line[2:].strip()))
            i += 1
        elif re.match(r"^\d+\.\s+", line):
            m = re.match(r"^(\d+\.)\s+(.*)$", line)
            blocks.append(("ol", (m.group(1), m.group(2))))
            i += 1
        elif re.match(r"^\[\d+\]\s+", line):
            ref_txt = re.sub(r"^\[\d+\]\s+", "", line)
            blocks.append(("ref", ref_txt))
            i += 1
        else:
            blocks.append(("p", line))
            i += 1
    return blocks


def build_docx(blind=BLIND, solo=False, out_path=DEFAULT_OUTPUT):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    warnings = []
    placeholders_found = []

    with zipfile.ZipFile(TEMPLATE_DOCX, "r") as zin:
        template_files = {name: zin.read(name) for name in zin.namelist()}

    # 1. Ambil headerReference & footerReference asli dari section 1 template (EL 9)
    tpl_doc = ET.fromstring(template_files["word/document.xml"])
    tpl_body = tpl_doc.find("w:body", NS)
    hf_refs = []
    for el in tpl_body:
        sect = el.find(".//w:sectPr", NS)
        if sect is not None:
            for child in sect:
                if child.tag in (W + "headerReference", W + "footerReference"):
                    hf_refs.append(child)
            if hf_refs:
                break

    # 2. Ubah numbering.xml di salinan secara bedah (pertahankan semua namespace asli)
    #    agar Heading1 (abstractNumId=0, ilvl=0) bernomor "1." (decimal) bukan Romawi
    num_xml_str = template_files["word/numbering.xml"].decode("utf-8")
    m_abs0 = re.search(r'(<w:abstractNum\b[^>]*w:abstractNumId="0"[^>]*>.*?</w:abstractNum>)', num_xml_str, re.S)
    if m_abs0:
        abs0_orig = m_abs0.group(1)
        abs0_new = re.sub(
            r'(<w:lvl\b[^>]*w:ilvl="0"[^>]*>.*?<w:numFmt\b[^>]*w:val=")upperRoman(")',
            r'\1decimal\2',
            abs0_orig,
            count=1,
            flags=re.S,
        )
        num_xml_str = num_xml_str.replace(abs0_orig, abs0_new, 1)

    # 3. Siapkan rels dokumen untuk menyisipkan gambar baru (pertahankan default xmlns asli)
    rels_xml_str = template_files["word/_rels/document.xml.rels"].decode("utf-8")
    existing_rids = [int(x) for x in re.findall(r'Id="rId(\d+)"', rels_xml_str)]
    next_rid = max(existing_rids, default=20) + 1
    next_docpr_id = 100
    added_media = {}
    added_rels_xml = []

    def register_image(img_path):
        nonlocal next_rid
        rid = f"rId{next_rid}"
        next_rid += 1
        media_name = f"media/paper_{img_path.name}"
        added_media[f"word/{media_name}"] = img_path.read_bytes()
        added_rels_xml.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{media_name}"/>'
        )
        return rid

    # 4. Bangun document.xml baru bersih tanpa mc:Ignorable yang merujuk prefix hilang
    new_doc = ET.Element(W + "document")
    body = ET.SubElement(new_doc, W + "body")

    front = parse_front_matter(BAGIAN_DIR / "01_abstrak.md")

    # --- SECTION 1 (1 kolom): Judul, Subjudul, Penulis/Afiliasi/Email (jika non-blind) ---
    body.append(make_p(style="papertitle", text=front["title_id"], md=False))
    body.append(make_p(style="papersubtitle", text=front["title_en"], md=False))

    if not blind:
        p_auth = make_p(style="Author", space_before=160)
        add_run(p_auth, "Muhammad Rizky Hisyam")
        add_run(p_auth, "[1]", superscript=True)
        if not solo:
            add_run(p_auth, ", Heri Wijayanto")
            add_run(p_auth, "[1]", superscript=True)
        body.append(p_auth)

        p_aff1 = make_p(style="Affiliation")
        add_run(p_aff1, "[1]", superscript=True)
        add_run(p_aff1, "Dept. Informatics Engineering, Mataram University")
        body.append(p_aff1)

        body.append(make_p(style="Affiliation", text="Jl. Majapahit 62, Mataram, Lombok NTB, INDONESIA", md=False))

        p_email = make_p(style="Affiliation")
        add_run(p_email, "Email: ", italic=True)
        add_run(p_email, front["email"])
        body.append(p_email)
        if "[PERLU DIISI" in front["email"]:
            placeholders_found.append("Email Penulis 2 pada bagian depan (01_abstrak.md)")
    # Pada mode blind, baris penulis, afiliasi, dan email dihilangkan sepenuhnya (aturan blind manuscript J-Cosine)

    # Tutup Section 1 (1 kolom) -> masuk Section 2 (2 kolom)
    body.append(make_section_break_p(cols=1, header_footer_refs=hf_refs))

    # --- SECTION 2 (2 kolom): Abstract & Key words ---
    p_abs = make_p(style="Abstract")
    add_run(p_abs, "Abstract—", bold=True, italic=True)
    add_md_runs(p_abs, front["abstract"], base_bold=True)
    body.append(p_abs)

    p_kw = make_p(style="keywords", space_after=120)
    add_run(p_kw, "Key words: ", bold=True, italic=True)
    add_md_runs(p_kw, front["keywords"], base_bold=True)
    body.append(p_kw)

    # --- ISI PAPER (02..07) ---
    part_files = [
        BAGIAN_DIR / "02_pendahuluan.md",
        BAGIAN_DIR / "03_tinjauan_pustaka.md",
        BAGIAN_DIR / "04_desain_implementasi.md",
        BAGIAN_DIR / "05_hasil_pembahasan.md",
        BAGIAN_DIR / "06_kesimpulan.md",
        BAGIAN_DIR / "07_daftar_pustaka.md",
    ]

    table_counter = 0
    pending_tblcap = None
    in_wide_section = False

    for pf in part_files:
        blocks = parse_md_blocks(pf)
        for btype, bval in blocks:
            if btype == "h1":
                clean = re.sub(r"^\d+\.\s*", "", bval)
                unnumbered = clean.lower() in ("daftar pustaka", "references", "ucapan terima kasih", "acknowledgment")
                body.append(make_p(style="Heading1", text=clean, md=False, disable_num=unnumbered, keep_next=True))
            elif btype == "h2":
                clean = re.sub(r"^[A-Z]\.\s*", "", bval)
                body.append(make_p(style="Heading2", text=clean, md=False, keep_next=True))
            elif btype == "h3":
                clean = re.sub(r"^\d+\)\s*", "", bval)
                body.append(make_p(style="Heading3", text=clean, md=False, keep_next=True))
            elif btype == "p":
                body.append(make_p(style="BodyText", text=bval, md=True, blind=blind))
            elif btype == "bullet":
                body.append(make_p(style="bulletlist", text=bval, md=True, blind=blind))
            elif btype == "ol":
                num_lbl, rest = bval
                p = make_p(style="BodyText", indent_left=360, indent_hanging=240)
                add_run(p, f"{num_lbl} ")
                add_md_runs(p, rest, blind=blind)
                body.append(p)
            elif btype == "img":
                alt, rel_src = bval
                img_path = (pf.parent / rel_src).resolve()
                if img_path.exists():
                    rid = register_image(img_path)
                    next_docpr_id += 1
                    p_img, (w_mm, h_mm) = make_image_p(rid, img_path, next_docpr_id)
                    body.append(p_img)
                else:
                    msg = f"[PERLU DIISI: berkas gambar tidak ditemukan ({rel_src})]"
                    placeholders_found.append(msg)
                    body.append(make_placeholder_box(msg))
            elif btype == "placeholder":
                # Cek khusus bila fig3_antarmuka.png sudah tersedia saat rebuild
                fig3_path = GAMBAR_DIR / "fig3_antarmuka.png"
                if "fig3_antarmuka.png" in bval and fig3_path.exists():
                    rid = register_image(fig3_path)
                    next_docpr_id += 1
                    p_img, _ = make_image_p(rid, fig3_path, next_docpr_id)
                    body.append(p_img)
                else:
                    placeholders_found.append(bval)
                    body.append(make_placeholder_box(bval))
            elif btype == "figcap":
                body.append(make_p(style="figurecaption", text=bval, md=True, space_after=100))
            elif btype == "tblcap":
                pending_tblcap = bval
            elif btype == "table":
                table_counter += 1
                is_wide = table_counter in WIDE_TABLES
                if is_wide:
                    # Tutup section 2-kolom, buka blok 1-kolom kontinu untuk tabel lebar
                    body.append(make_section_break_p(cols=2))
                    in_wide_section = True
                if pending_tblcap is not None:
                    body.append(make_p(style="tablehead", text=pending_tblcap, md=True, keep_next=True, space_before=100, space_after=40))
                    pending_tblcap = None
                body.append(make_table(bval, table_idx=table_counter, wide=is_wide))
                if is_wide:
                    # Tutup blok 1-kolom kontinu, kembali ke 2-kolom
                    body.append(make_section_break_p(cols=1))
                    in_wide_section = False
                else:
                    body.append(make_p(space_before=0, space_after=60))
            elif btype == "ref":
                body.append(make_p(style="references", text=bval, md=True, blind=blind))

    # Tutup body dengan sectPr final 2 kolom (A4, margin template)
    body.append(make_sect_pr(cols=2, continuous=True))

    # 5. Sanitasi metadata docProps/core.xml dan docProps/app.xml
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    author_meta = "" if blind else ("Muhammad Rizky Hisyam" if solo else "Muhammad Rizky Hisyam; Heri Wijayanto")
    core_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>{front["title_id"]}</dc:title>
  <dc:subject>{front["title_en"]}</dc:subject>
  <dc:creator>{author_meta}</dc:creator>
  <cp:keywords>{front["keywords"]}</cp:keywords>
  <cp:lastModifiedBy></cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now_iso}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now_iso}</dcterms:modified>
</cp:coreProperties>'''.encode("utf-8")

    app_xml = b'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Microsoft Office Word</Application>
  <Company></Company>
</Properties>'''

    # 6. Tulis berkas .docx akhir
    if added_rels_xml:
        rels_xml_str = rels_xml_str.replace("</Relationships>", "".join(added_rels_xml) + "</Relationships>", 1)

    template_files["word/document.xml"] = ET.tostring(new_doc, encoding="utf-8", xml_declaration=True)
    template_files["word/numbering.xml"] = num_xml_str.encode("utf-8")
    template_files["word/_rels/document.xml.rels"] = rels_xml_str.encode("utf-8")
    template_files["docProps/core.xml"] = core_xml
    template_files["docProps/app.xml"] = app_xml
    template_files.update(added_media)

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in template_files.items():
            zout.writestr(name, data)

    # 7. Audit pasca-build: pastikan tidak ada bintang markdown/backtick tertinggal di document.xml
    all_text = "".join(t.text or "" for t in new_doc.findall(".//w:t", NS))
    if "`" in all_text:
        warnings.append("Ditemukan karakter backtick tertinggal pada hasil docx.")
    if "*" in all_text:
        warnings.append("Ditemukan tanda bintang (*) tertinggal pada hasil docx.")

    print(f"DOCX tersimpan : {out_path}")
    print(f"Mode BLIND     : {blind}")
    print(f"Total tabel    : {table_counter} (wide 2-kolom: {sorted(WIDE_TABLES)})")
    print(f"Gambar disisip : {len(added_media)} ({list(added_media.keys())})")
    print(f"Peringatan     : {warnings if warnings else 'Tidak ada'}")
    print(f"Placeholder    : {placeholders_found if placeholders_found else 'Tidak ada'}")
    return out_path, warnings, placeholders_found


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Build Paper VoxCampus J-Cosine DOCX")
    ap.add_argument("--blind", action="store_true", help="Aktifkan mode blind manuscript")
    ap.add_argument("--solo", action="store_true", help="Hanya satu penulis (Muhammad Rizky Hisyam)")
    ap.add_argument("--out", type=pathlib.Path, default=None, help="Path berkas .docx keluaran")
    args = ap.parse_args()
    use_blind = bool(args.blind or BLIND)
    use_solo = bool(args.solo and not use_blind)
    if args.out is not None:
        out_file = args.out
    elif use_blind:
        out_file = DEFAULT_BLIND_OUTPUT
    elif use_solo:
        out_file = DEFAULT_SOLO_OUTPUT
    else:
        out_file = DEFAULT_OUTPUT
    build_docx(blind=use_blind, solo=use_solo, out_path=out_file)
