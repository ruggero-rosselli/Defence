"""Build the self-contained CEA Beamer defense from the repository root."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from format_tex import format_sources

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build' / 'latex'
OUT = ROOT / 'output' / 'pdf'
BUILD.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
format_sources()
command = ['latexmk', '-norc', '-r', 'latexmkrc', 'defense.tex']
result = subprocess.run(command, cwd=ROOT)
if result.returncode:
    sys.exit(result.returncode)
target = OUT / 'defense.pdf'
checksum = hashlib.sha256(target.read_bytes()).hexdigest()
(OUT / 'SHA256SUMS').write_text(''.join(
    f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in [target]), encoding='utf-8')
metadata = {
    'engine': subprocess.check_output(['pdflatex', '--version'], text=True).splitlines()[0],
    'language': 'British English',
    'build_command': command,
    'latexmk': subprocess.check_output(['latexmk', '-v'], text=True).strip(),
    'sha256': checksum,
    'source_files': {
        str(p.relative_to(ROOT)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [ROOT/'defense.tex', ROOT/'preamble.tex', ROOT/'references.bib', ROOT/'beamerthemeCEA23.sty', ROOT/'latexmkrc', ROOT/'tools/build.py', ROOT/'tools/format_tex.py', ROOT/'.latexindent.yaml', ROOT/'AGENTS.md', ROOT/'.vscode/settings.json', *sorted((ROOT/'slides').glob('*.tex'))]
    },
}
(OUT / 'build-info.json').write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
print(target)
print(f'SHA-256: {checksum}')
