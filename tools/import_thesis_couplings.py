"""Reuse thesis Fig. 2.9, reflowing its native source for a widescreen slide.

Keep the coupling paths and use verbal labels for the opening discussion.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
source = ROOT.parent / 'adjoint-msr-thesis/figures/background/coupled_physics.tex'
asset = ROOT / 'assets/external/thesis-coupled-physics.pdf'
manifest = ROOT / 'assets/external/provenance.json'
font_policy = ROOT / 'defensefonts.sty'
relative = asset.relative_to(ROOT).as_posix()
generator_sha256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
if '--if-stale' in sys.argv and manifest.exists() and asset.exists():
    figures = json.loads(manifest.read_text(encoding='utf-8'))['figures']
    previous = next((r for r in figures if r['asset'] == relative), {})
    expected = {'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                'generator_sha256': generator_sha256,
                'font_policy_sha256': hashlib.sha256(font_policy.read_bytes()).hexdigest(),
                'sha256': hashlib.sha256(asset.read_bytes()).hexdigest()}
    if all(previous.get(key) == value for key, value in expected.items()):
        print('Thesis coupling figure: up to date')
        sys.exit(0)
work = ROOT / 'build/thesis-couplings'
work.mkdir(parents=True, exist_ok=True)
original = source.read_text(encoding='utf-8')
assert original.count('minimum height=1.35cm') == 1
diagram = original.replace('x=\\linewidth,', 'x=\\linewidth, yscale=0.48,')
diagram = diagram.replace('minimum height=1.35cm', 'minimum height=0.8cm')
diagram = diagram.replace('inner sep=6pt', 'inner sep=3pt').replace('[3pt]', '[1pt]')
diagram = diagram.replace('-10.25', '-11.2')
# Keep the lower transport edge clear of both boxes. The original corner radius
# is too large for the short vertical legs after compressing the diagram.
diagram = diagram.replace(
    r'\draw[coupling,strong] (flow.south)',
    r'\draw[coupling,strong,rounded corners=3pt] (flow.south)')
diagram = diagram.replace('-9.1', '-9.4')
diagram = diagram.replace(r'\acs*{DNP}', 'DNP').replace(r'\acs*{DHP}', 'DHP')
diagram = re.sub(r'\\\\(?:\[1pt\])?\$[^$]*\$', '', diagram)
diagram = re.sub(r', \$[^$]*\$', '', diagram)
diagram = diagram.replace('Temperature' + r'\\' + 'feedback', 'Temperature feedback')
diagram = diagram.replace('DNP transport', 'Neutron precursor transport')
diagram = diagram.replace('DHP production', 'Decay precursor production')
diagram = diagram.replace('DHP transport', 'Decay precursor transport')
diagram = diagram.replace('[coupling,weak]', '[coupling,strong]').replace('[coupling,weaker]', '[coupling,strong]')
legend_start = diagram.index(r'\node[anchor=west,inner sep=0pt]')
legend_end = diagram.index('% Reserve exactly', legend_start)
diagram = diagram[:legend_start] + diagram[legend_end:]
driver = (r'\documentclass[10pt,border=3pt]{standalone}' '\n'
          r'\usepackage[T1]{fontenc}\usepackage{defensefonts,physics,tikz}' '\n'
          r'\usetikzlibrary{arrows.meta}' '\n'
          r'\begin{document}\begin{minipage}{15cm}' '\n' + diagram + '\n'
          r'\end{minipage}\end{document}' '\n')
(work / 'couplings.tex').write_text(driver, encoding='utf-8')
result = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error',
                         'couplings.tex'], cwd=work, capture_output=True,
                        env={**os.environ, 'TEXINPUTS': ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')})
if result.returncode:
    raise RuntimeError(result.stdout.decode(errors='replace')[-3000:])
shutil.copyfile(work / 'couplings.pdf', asset)
record = json.loads(manifest.read_text(encoding='utf-8'))
record['figures'] = [r for r in record['figures'] if r['asset'] != relative]
record['figures'].append({
    'asset': relative, 'credit': 'Ruggero Rosselli',
    'source_title': 'PhD thesis, Figure 2.9: Neutronic - thermal hydraulic couplings',
    'source_path': '../adjoint-msr-thesis/figures/background/coupled_physics.tex',
    'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'generator_sha256': generator_sha256,
    'figure': '2.9',
    'adaptation': 'Compact layout with verbal labels, uniform arrow styles and the original coupling directions.',
    'build_command': 'python tools/import_thesis_couplings.py',
    'font_policy': 'defensefonts.sty',
    'font_policy_sha256': hashlib.sha256(font_policy.read_bytes()).hexdigest(),
    'sha256': hashlib.sha256(asset.read_bytes()).hexdigest(),
})
manifest.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
print(relative)
