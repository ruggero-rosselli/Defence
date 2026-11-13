"""Build the self-contained CEA Beamer defense from the repository root."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build' / 'latex'
OUT = ROOT / 'output' / 'pdf'
BUILD.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
command = ['pdflatex', '-interaction=nonstopmode', '-halt-on-error',
           '-file-line-error', f'-output-directory={BUILD}', 'defense.tex']
for step in range(3):
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (BUILD / 'console.txt').write_bytes(result.stdout)
    if result.returncode:
        print(result.stdout.decode(errors='replace')[-6000:])
        sys.exit(result.returncode)
    if step == 0:
        bibliography = subprocess.run(['biber', '--input-directory', str(BUILD),
                                       '--output-directory', str(BUILD), 'defense'],
                                      cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (BUILD/'biber-console.txt').write_bytes(bibliography.stdout)
        if bibliography.returncode:
            print(bibliography.stdout.decode(errors='replace'))
            sys.exit(bibliography.returncode)
target = OUT / 'phd-defense-draft-v0.3.pdf'
shutil.copy2(BUILD / 'defense.pdf', target)
checksum = hashlib.sha256(target.read_bytes()).hexdigest()
(OUT / 'SHA256SUMS').write_text(''.join(
    f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in sorted(OUT.glob('*.pdf'))), encoding='utf-8')
metadata = {
    'engine': subprocess.check_output(['pdflatex', '--version'], text=True).splitlines()[0],
    'language': 'English',
    'sha256': checksum,
    'source_files': {
        str(p.relative_to(ROOT)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [ROOT/'defense.tex', ROOT/'preamble.tex', ROOT/'references.bib', ROOT/'beamerthemeCEA23.sty', *sorted((ROOT/'slides').glob('*.tex'))]
    },
}
(OUT / 'build-info.json').write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
print(target)
print(f'SHA-256: {checksum}')
