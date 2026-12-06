"""Split the combined neutronics fill in the original vector cavity diagram.

Preserve the original geometry and arrows; adapt the combined node fill and labels.
"""
import hashlib
import json
from pathlib import Path
import re
import os
import subprocess

from physics_palette import PHYSICS

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'assets/external/thesis-cavity-coupling.pdf'
OUT = ROOT / 'assets/authored/cavity/physics-coupling.pdf'


def ensure_figure():
    key = hashlib.sha256(SOURCE.read_bytes() + Path(__file__).read_bytes()
                         + (ROOT / 'defensefonts.sty').read_bytes()
                         + json.dumps(PHYSICS, sort_keys=True).encode()).hexdigest()
    manifest = OUT.with_suffix('.json')
    if manifest.exists() and OUT.exists():
        record = json.loads(manifest.read_text())
        if record['source_sha256'] == key and record['output_sha256'] == hashlib.sha256(OUT.read_bytes()).hexdigest():
            print('Cavity coupling colours: up to date', flush=True)
            return
    import pymupdf
    doc = pymupdf.open(SOURCE)
    page = doc[0]
    # Identify the original PDF's fixed blue, independently of the output palette.
    blue = (233/255, 240/255, 246/255)
    candidates = [p for p in page.get_drawings() if p['fill'] and
                  all(abs(a-b) < 1e-6 for a, b in zip(p['fill'], blue))]
    if len(candidates) != 1:
        raise ValueError('Expected exactly one blue combined neutronics node.')
    box = candidates[0]['rect']
    midpoint = (box.x0 + box.x1)/2
    pattern = r'0\.9137254902\s+0\.9411764706\s+0\.9647058824\s+rg'
    changed = 0
    for xref in page.get_contents():
        stream = doc.xref_stream(xref).decode('latin1')
        matches = list(re.finditer(pattern, stream))
        if not matches:
            continue
        start = matches[-1].end()
        end = stream.index('\nB', start)
        path = stream[start:end]
        colours = [PHYSICS['neutronics'], PHYSICS['dnp']]
        widths = [(0, midpoint), (midpoint, page.rect.width-midpoint)]
        fill = ''
        for colour, (x, width) in zip(colours, widths):
            rgb = ' '.join(f'{int(colour[i:i+2],16)/255:.9f}' for i in (1,3,5))
            fill += f'{rgb} rg {x} 0 {width} {page.rect.height} re f\n'
        # Clip both fill rectangles to the original rounded path, then redraw its border.
        replacement = '\nq\n' + path + ' W n\n' + fill + 'Q\n' + path + '\nS'
        stream = stream[:start] + replacement + stream[end+2:]
        doc.update_stream(xref, stream.encode('latin1'))
        changed += 1
    if changed != 1:
        raise ValueError('Original vector fill layout changed; inspect before adapting.')
    # Replace just the original tuple's text object with the agreed ordering.
    removed = 0
    headings_removed = 0
    for xref in page.get_contents():
        stream = doc.xref_stream(xref).decode('latin1')
        def reorder(match):
            nonlocal removed, headings_removed
            if '(Neutronics) Tj' in match[0]:
                headings_removed += 1
                return ''
            if '(\x1e;)' in match[0] and '(k)' in match[0]:
                removed += 1
                return ''
            return match[0]
        stream = re.sub(r'BT\b.*?\bET', reorder, stream, flags=re.S)
        doc.update_stream(xref, stream.encode('latin1'))
    if removed != 1 or headings_removed != 1:
        raise ValueError('Expected exactly one original flux/precursor/eigenvalue tuple.')
    work = ROOT / 'build/cavity-coupling-colours'
    work.mkdir(parents=True, exist_ok=True)
    labels = [
        ('tuple', r'\((k_{\mathrm{eff}},\phi,c)\)', 170. + 1.018975, 74.847765),
        ('heading', 'Neutronics + DNPs', (box.x0+box.x1)/2, (42.395424+59.216343)/2),
    ]
    for name, text, centre_x, centre_y in labels:
        (work / f'{name}.tex').write_text(
            r'\documentclass[12pt,border=0pt]{standalone}' '\n'
            r'\usepackage[T1]{fontenc}\usepackage{defensefonts}' '\n'
            r'\begin{document}' + text + r'\end{document}' '\n')
        result = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', f'{name}.tex'],
            cwd=work, capture_output=True,
            env={**os.environ, 'TEXINPUTS': ROOT.as_posix()+os.pathsep+os.environ.get('TEXINPUTS','')})
        if result.returncode:
            raise RuntimeError(result.stdout.decode(errors='replace')[-2000:])
        label = pymupdf.open(work / f'{name}.pdf')
        width, height = label[0].rect.width, label[0].rect.height
        page.show_pdf_page(pymupdf.Rect(centre_x-width/2, centre_y-height/2,
                                      centre_x+width/2, centre_y+height/2), label, 0)
    doc.save(OUT, garbage=4, deflate=True)
    manifest.write_text(json.dumps({'source_sha256': key,
        'source_pdf': SOURCE.relative_to(ROOT).as_posix(),
        'adaptation': 'Half flux-blue, half DNP-lilac fill; combined label names Neutronics + DNPs; tuple reordered to (keff,phi,c); other paths and text preserved.',
        'output_sha256': hashlib.sha256(OUT.read_bytes()).hexdigest()}, indent=2)+'\n')
    print('Cavity coupling colours: generated', flush=True)


if __name__ == '__main__':
    ensure_figure()
