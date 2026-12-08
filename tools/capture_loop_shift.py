"""Capture the earlier shift equation as a vector flashback inset.

Run against a compiled deck before rebuilding: python tools/capture_loop_shift.py
The committed excerpt is a static build input, avoiding a PDF self-dependency.
"""
import hashlib
import json
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'output/pdf/defence.pdf'
tex = ROOT / 'slides/loop/06-iterative-solution-scheme-for-the-coupled-adjoint.tex'
out = ROOT / 'assets/authored/cavity/loop-shift-recall.pdf'
doc = pymupdf.open(source)
pages = [i for i, p in enumerate(doc)
         if 'Iterative solution scheme for the coupled adjoint' in p.get_text()
         and 'Split fission production between the two iterates' in p.get_text()]
if not pages:
    raise SystemExit('Build the deck with the 1D shift equation first.')
page = pages[0]
# Tight equation-only crop of the established 160 x 90 mm slide layout.
clip = pymupdf.Rect(138, 124, 317, 158)
excerpt = pymupdf.open()
target = excerpt.new_page(width=clip.width, height=clip.height)
target.show_pdf_page(target.rect, doc, page, clip=clip)
excerpt.set_metadata({'title': 'Recall: the 1D shifted adjoint equation'})
excerpt.save(out, garbage=4, deflate=True)
out.with_suffix('.json').write_text(json.dumps({
    'source_pdf': source.relative_to(ROOT).as_posix(),
    'source_pdf_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'source_tex': tex.relative_to(ROOT).as_posix(),
    'source_tex_sha256': hashlib.sha256(tex.read_bytes()).hexdigest(),
    'physical_page': page + 1, 'crop_points': list(clip),
    'command': 'python tools/capture_loop_shift.py',
    'output_sha256': hashlib.sha256(out.read_bytes()).hexdigest(),
}, indent=2) + '\n', encoding='utf-8')
print(out)
