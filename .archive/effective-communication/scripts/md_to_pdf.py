#!/usr/bin/env python3
"""Convert markdown to PDF using fpdf with Chinese support.

USAGE: python md_to_pdf.py

Generates PDFs from 3 report files in the workspace:
- 武汉出发暑假家庭游目的地对比分析.md -> PDF
- travel_crowd_constraint_model.md -> PDF
- 武汉出发6人家庭游交通预算报告.md -> PDF

Requires: pip install fpdf2
Font: C:\Windows\Fonts\simhei.ttf (Windows SimHei)

Note: WeasyPrint is NOT viable on Windows (requires Pango/GObject which
cannot be installed). fpdf2 is the working solution.
"""
import os
import re
from fpdf import FPDF

FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"

class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("CN", "", FONT_PATH, uni=True)
        self.add_font("CN", "B", FONT_PATH, uni=True)
        self.set_auto_page_break(auto=True, margin=18)
        self._in_table = False
        self._table_headers = None
        self._table_rows = []

    def header(self):
        pass

    def footer(self):
        self.set_y(-15)
        self.set_font("CN", "", 7)
        self.set_text_color(150,150,150)
        self.cell(0, 10, f"第 {self.page_no()} 页", align="C")
        self.set_text_color(0,0,0)

    def _add_h1(self, text):
        self.ln(4)
        self.set_font("CN", "B", 16)
        self.set_text_color(26, 82, 118)
        self.multi_cell(0, 9, text)
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def _add_h2(self, text):
        self.ln(3)
        self.set_font("CN", "B", 13)
        self.set_text_color(33, 97, 140)
        self.multi_cell(0, 7, text)
        self.ln(2)
        self.set_text_color(0, 0, 0)

    def _add_h3(self, text):
        self.ln(2)
        self.set_font("CN", "B", 11)
        self.set_text_color(41, 128, 185)
        self.multi_cell(0, 6, text)
        self.ln(2)
        self.set_text_color(0, 0, 0)

    def _add_para(self, text):
        self.set_font("CN", "", 10)
        self.set_text_color(51, 51, 51)
        self.multi_cell(0, 6, text)
        self.ln(1)
        self.set_text_color(0, 0, 0)

    def _add_blockquote(self, text):
        self.set_font("CN", "", 9)
        self.set_text_color(100, 100, 100)
        self.set_fill_color(240, 244, 248)
        self.multi_cell(0, 5.5, text, fill=True)
        self.ln(2)
        self.set_text_color(0, 0, 0)
        self.set_fill_color(255, 255, 255)

    def _add_hr(self):
        self.set_draw_color(210, 210, 210)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def _add_list(self, text):
        self.set_font("CN", "", 10)
        self.set_text_color(51, 51, 51)
        self.multi_cell(0, 5.5, text)
        self.set_text_color(0, 0, 0)

    def _add_table(self, rows, headers):
        n_cols = len(headers)
        avail_w = self.w - self.l_margin - self.r_margin
        col_w = avail_w / n_cols

        self.set_font("CN", "B", 8)
        self.set_fill_color(52, 152, 219)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_w, 6, " " + h, border=1, fill=True, align='L')
        self.ln()
        self.set_text_color(0, 0, 0)
        self.set_font("CN", "", 8)

        for idx, row in enumerate(rows):
            self.set_fill_color(245, 248, 255) if idx % 2 == 0 else self.set_fill_color(255, 255, 255)
            for i, cell in enumerate(row):
                self.cell(col_w, 6, " " + cell[:40], border=1, fill=True, align='L')
            self.ln()
        self.ln(4)
        self.set_fill_color(255, 255, 255)

    def _render_inline(self, text):
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        text = re.sub(r'`(.+?)`', r'\1', text)
        return text

    def _flush_table(self):
        if self._table_headers and self._table_rows:
            self._add_table(self._table_rows, self._table_headers)
            self._table_headers = None
            self._table_rows = []


def md_to_pdf(md_path, pdf_path):
    pdf = PDF()
    pdf.add_page()

    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split("\n")
    i = 0

    while i < len(lines):
        line = lines[i]

        if line.strip().startswith("```"):
            pdf._flush_table()
            i += 1
            continue

        if line.startswith("### "):
            pdf._flush_table()
            pdf._add_h3(pdf._render_inline(line[4:].strip()))
            i += 1
            continue
        if line.startswith("## "):
            pdf._flush_table()
            pdf._add_h2(pdf._render_inline(line[3:].strip()))
            i += 1
            continue
        if line.startswith("# "):
            pdf._flush_table()
            pdf._add_h1(pdf._render_inline(line[2:].strip()))
            i += 1
            continue

        if re.match(r'^---+$', line):
            pdf._flush_table()
            pdf._add_hr()
            i += 1
            continue

        if line.startswith("|"):
            cols = [c.strip() for c in line.strip("|").split("|")]
            is_sep = len(cols) > 0 and all(re.match(r'^[:\-]*$', c) for c in cols)
            if is_sep:
                i += 1
                continue
            if pdf._table_headers is None:
                pdf._table_headers = [pdf._render_inline(c) for c in cols]
                i += 1
                continue
            pdf._table_rows.append([pdf._render_inline(c) for c in cols])
            i += 1
            continue

        if pdf._table_headers and not line.startswith("|"):
            pdf._flush_table()

        if not line.strip():
            i += 1
            continue

        if line.startswith("> "):
            pdf._flush_table()
            pdf._add_blockquote(pdf._render_inline(line[2:].strip()))
            i += 1
            continue

        if re.match(r'^[-*] ', line):
            pdf._flush_table()
            pdf._add_list(pdf._render_inline(line[2:].strip()))
            i += 1
            continue

        if re.match(r'^\d+\. ', line):
            pdf._flush_table()
            pdf._add_list(pdf._render_inline(line.strip()))
            i += 1
            continue

        pdf._flush_table()
        pdf._add_para(pdf._render_inline(line.strip()))
        i += 1

    pdf._flush_table()
    pdf.output(pdf_path)
    return pdf_path


if __name__ == "__main__":
    base = r"C:\Users\Administrator\workspace"
    files = [
        ("武汉出发暑假家庭游目的地对比分析.md", "武汉出发暑假家庭游目的地对比分析.pdf"),
        ("travel_crowd_constraint_model.md", "武汉出发家庭游人群约束模型.pdf"),
        ("武汉出发6人家庭游交通预算报告.md", "武汉出发6人家庭游交通预算报告.pdf"),
    ]
    for md_name, pdf_name in files:
        md_path = os.path.join(base, md_name)
        pdf_path = os.path.join(base, pdf_name)
        if os.path.exists(md_path):
            try:
                path = md_to_pdf(md_path, pdf_path)
                print(f"OK: {path}")
            except Exception as e:
                print(f"ERR: {md_name}: {e}")
        else:
            print(f"MISSING: {md_path}")