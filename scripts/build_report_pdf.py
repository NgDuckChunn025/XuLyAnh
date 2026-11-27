"""Build the Vietnamese report from source and measured demo evidence."""
import html
import json
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'results/report_20261120'
OUT = ROOT / 'output/pdf/BAO_CAO_ISODATA_20261120.pdf'


def measured_table(case):
    lines = ['| Giá trị | Khởi tạo | Cụm cuối | Vòng | Hội tụ | MAE RGB | ARI |',
             '| --- | --- | --- | --- | --- | --- | --- |']
    for row in case['rows']:
        status = 'Có' if row['converged'] else ('Không' if row['converged'] is False else '—')
        lines.append(f"| {row['value']:g} | {row['init_k']} | {row['k_final']} | {row['iterations']} | {status} | {row['rgb_mae']:.2f} | {row['ari']:.4f} |")
    return '\n'.join(lines)


def inline(value):
    value = html.escape(value.replace('₀', '_0'))
    value = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<link href="\2" color="#136A58">\1</link>', value)
    value = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', value)
    value = re.sub(r'`([^`]+)`', r'<font color="#245A50">\1</font>', value)
    return value


def main():
    cases = {c['id']: c for c in json.loads((EVIDENCE/'evidence.json').read_text(encoding='utf-8'))['cases']}
    source = (ROOT/'docs/report_20261120_source.md').read_text(encoding='utf-8')
    source = source.replace('trang 7–10', 'trang 8–11').replace('trang 11,', 'trang 12,').replace('trang 12–13', 'trang 13–14').replace('trang 14 trước', 'trang 15 trước')
    source = re.sub(r'\{\{table:(\w+)\}\}', lambda m: measured_table(cases[m[1]]), source)
    source = re.sub(r'\{\{image:(\w+)\}\}', lambda m: f'![Kết quả khảo sát](../results/report_20261120/{m[1]}.png)', source)
    (ROOT/'docs/BAO_CAO_VAN_DAP_DEMO_20261120.md').write_text(source, encoding='utf-8')
    pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
    pdfmetrics.registerFont(TTFont('ArialBold', 'C:/Windows/Fonts/arialbd.ttf'))
    pdfmetrics.registerFontFamily('Arial', normal='Arial', bold='ArialBold', italic='Arial', boldItalic='ArialBold')
    body = ParagraphStyle('body', fontName='Arial', fontSize=10.3, leading=14, spaceAfter=7, alignment=TA_LEFT)
    styles = {1: ParagraphStyle('h1', parent=body, fontName='ArialBold', fontSize=19, leading=24, spaceAfter=16, textColor=colors.HexColor('#155C4D')),
              2: ParagraphStyle('h2', parent=body, fontName='ArialBold', fontSize=12.5, leading=17, spaceBefore=8, spaceAfter=8),
              3: ParagraphStyle('h3', parent=body, fontName='ArialBold', fontSize=10.8, leading=15, spaceBefore=5)}
    cell = ParagraphStyle('cell', parent=body, fontSize=8.6, leading=11.5, spaceAfter=0)
    code = ParagraphStyle('code', parent=body, fontSize=8.5, leading=12, backColor=colors.HexColor('#EFF5F1'), borderPadding=6)
    content = []
    lines = source.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        if line == '<!-- pagebreak -->':
            content.append(PageBreak())
        elif line.startswith('```'):
            block = []
            while i < len(lines) and not lines[i].startswith('```'):
                block.append(html.escape(lines[i])); i += 1
            i += 1
            content.append(Paragraph('<br/>'.join(block), code))
        elif line.startswith('|'):
            table_lines = [line]
            while i < len(lines) and lines[i].strip().startswith('|'):
                table_lines.append(lines[i].strip()); i += 1
            rows = [[part.strip() for part in row.strip('|').split('|')] for row in table_lines]
            rows = [r for r in rows if not all(re.fullmatch(r'[:\- ]+', x) for x in r)]
            n = len(rows[0])
            widths = [505/n]*n
            if n == 3:
                widths = [105, 200, 200]
            data = [[Paragraph(inline('**'+v+'**' if ri == 0 else v), cell) for v in row] for ri, row in enumerate(rows)]
            tab = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
            tab.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#DDECE4')),
                                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F7F5')]),
                                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6), ('TOPPADDING', (0, 0), (-1, -1), 6),
                                    ('LINEBELOW', (0, 0), (-1, 0), .5, colors.HexColor('#7A9D8C'))]))
            content.extend([tab, Spacer(1, 9)])
        elif line.startswith('!['):
            path = re.search(r'\]\((.+)\)', line)[1]
            img = Image(str((ROOT/'docs'/path).resolve()))
            img.drawHeight *= 465/img.drawWidth; img.drawWidth = 465
            content.extend([img, Spacer(1, 7)])
        elif line.startswith('#'):
            level = len(line)-len(line.lstrip('#'))
            content.append(Paragraph(inline(line[level:].strip()), styles[min(level, 3)]))
        else:
            if line.startswith('- '):
                line = '• ' + line[2:]
            if line.startswith('> '):
                line = line[2:]
            content.append(Paragraph(inline(line), body))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    def footer(canvas, doc):
        canvas.setFont('Arial', 8)
        canvas.setFillColor(colors.HexColor('#61756D'))
        canvas.drawString(45, 23, 'ISODATA · Hướng dẫn báo cáo, vấn đáp và demo · 20/11/2026')
        canvas.drawRightString(A4[0]-45, 23, str(doc.page))
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=45, rightMargin=45,
                           topMargin=39, bottomMargin=43, title='ISODATA – Báo cáo, vấn đáp và demo', author='Nhóm BTL ISODATA')
    doc.build(content, onFirstPage=footer, onLaterPages=footer)
    import pymupdf
    pdf = pymupdf.open(OUT)
    render_dir = ROOT/'tmp/pdfs/report_20261120'
    render_dir.mkdir(parents=True, exist_ok=True)
    for number, page in enumerate(pdf, 1):
        page.get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25)).save(render_dir/f'page-{number:02}.png')
    print(f'PDF: {OUT} ({len(pdf)} pages)')


if __name__ == '__main__':
    main()
