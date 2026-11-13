"""Render all pages for visual review and check page bounds (PyMuPDF, Pillow)."""
from pathlib import Path
import json
import pymupdf
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
pdf = root/'output/pdf/phd-defense-draft-v0.3.pdf'
out = root/'build/qa-v0.3'
out.mkdir(parents=True, exist_ok=True)
doc = pymupdf.open(pdf)
outside = []
for i, page in enumerate(doc):
    page.get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(out/f'slide-{i+1:02d}.png')
    for block in page.get_text('dict')['blocks']:
        if block['type'] != 0:
            continue
        for line in block['lines']:
            for span in line['spans']:
                box = pymupdf.Rect(span['bbox'])
                if box.x0 < -1 or box.y0 < -1 or box.x1 > page.rect.width+1 or box.y1 > page.rect.height+1:
                    outside.append({'page':i+1, 'text':span['text'], 'bbox':list(box)})
for start in range(0, len(doc), 9):
    sheet = Image.new('RGB', (1800, 1080), '#dddddd')
    draw = ImageDraw.Draw(sheet)
    for i in range(start, min(start+9,len(doc))):
        im = Image.open(out/f'slide-{i+1:02d}.png').convert('RGB')
        im.thumbnail((600,337))
        x,y=((i-start)%3)*600,((i-start)//3)*360
        sheet.paste(im,(x,y+20))
        draw.text((x+8,y+3),str(i+1),fill='black')
    sheet.save(out/f'contact-{start//9+1}.jpg')
report = {'pages':len(doc), 'text_outside_page':outside}
(out/'bounds.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
