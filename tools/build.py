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
command = ['xelatex', '-interaction=nonstopmode', '-halt-on-error',
           '-file-line-error', f'-output-directory={BUILD}', 'defense.tex']
for _ in range(2):
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (BUILD / 'console.txt').write_bytes(result.stdout)
    if result.returncode:
        print(result.stdout.decode(errors='replace')[-6000:])
        sys.exit(result.returncode)
target = OUT / 'phd-defense-draft-v0.1.pdf'
shutil.copy2(BUILD / 'defense.pdf', target)
checksum = hashlib.sha256(target.read_bytes()).hexdigest()
(OUT / 'SHA256SUMS').write_text(f'{checksum}  {target.name}\n', encoding='utf-8')
metadata = {
    'engine': subprocess.check_output(['xelatex', '--version'], text=True).splitlines()[0],
    'language': 'English',
    'sha256': checksum,
    'source_files': {
        str(p.relative_to(ROOT)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [ROOT/'defense.tex', ROOT/'beamerthemeCEA23.sty', *sorted((ROOT/'slides').glob('*.tex'))]
    },
}
(OUT / 'build-info.json').write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
print(target)
print(f'SHA-256: {checksum}')
