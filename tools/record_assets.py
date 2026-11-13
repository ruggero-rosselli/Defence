"""Record figure provenance and refresh notes without changing source repositories."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT.parent/'Defense-sources'
files = [ROOT/'defense.tex', *sorted((ROOT/'slides').glob('*.tex'))]
tex = '\n'.join(p.read_text(encoding='utf-8') for p in files)
used = set(re.findall(r'\{(assets/[^{}]+)\}', tex))
mapping = {'loop':'msr1D', 'cavity':'benchmark', 'adjoint':'adjoint_freefem'}
records = []
for relative in sorted(used):
    asset = ROOT/relative
    if not asset.suffix:
        asset=asset.with_suffix('.pdf')
    parts=asset.relative_to(ROOT).parts
    if parts[1]=='gt':
        repository='GT_SELTICS_26'
        revision='3467da68dfe88f923528aca007d5f9906d5cc40b'
        source_path=Path('Figures')/Path(*parts[2:])
    elif parts[1]=='background':
        repository='adjoint-msr-thesis'
        revision='908ad274f0b8bc67385f776739121b214c4cdda9'
        source_path=Path('figures/background')/Path(*parts[2:])
    else:
        repository='adjoint-msr-thesis'
        revision='908ad274f0b8bc67385f776739121b214c4cdda9'
        source_path=Path('figures')/mapping[parts[1]]/Path(*parts[2:]) if parts[1] in mapping else Path('figures/background')/parts[1]
    upstream=SOURCES/repository/source_path
    digest=hashlib.sha256(asset.read_bytes()).hexdigest()
    assert digest==hashlib.sha256(upstream.read_bytes()).hexdigest(),relative
    records.append({'asset':asset.relative_to(ROOT).as_posix(),'repository':'ruggero-rosselli/'+repository,
                    'source_revision':revision,'source_path':source_path.as_posix(),'sha256':digest})
(ROOT/'assets/provenance.json').write_text(json.dumps({'figures':records},indent=2)+'\n',encoding='utf-8')
notes=['# Speaking notes for draft v0.3', '',
       'The deck retains GT SELTICS slides and their progressive reveals. These notes are preparation material, hidden from the audience PDF.', '',
       'Working pacing: introduction 11 minutes, 1D application 10 minutes, direct cavity model 13 minutes, spatial adjoint 18 minutes, conclusion 5 minutes. This is a 57-minute planning allocation, subject to rehearsal. The first four scientific slides allocate exactly 5 minutes to the public-facing explanation (75 + 90 + 70 + 65 seconds). The two coupling slides then take about 2 minutes, leaving 4 minutes for sensitivity methods and the thesis objectives. Roadmaps update at every subsection and are outside those speaking allocations. Backup slides are outside the main allocation.', '']
for file in sorted((ROOT/'slides').glob('*.tex')):
    for frame in re.findall(r'\\begin\{frame\}(.*?)\\end\{frame\}',file.read_text(encoding='utf-8'),re.S):
        title=re.match(r'(?:\[[^]]*\])?\{([^}]+)\}',frame)
        notes += ['## '+(title.group(1) if title else 'Closing page'), '']
        note=re.search(r'\\note\{([^{}]*)\}',frame,re.S)
        notes += [note.group(1) if note else 'Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.', '']
(ROOT/'docs/speaker-notes.md').write_text('\n'.join(notes),encoding='utf-8')
print(f'{len(records)} reused figures verified byte-for-byte; notes refreshed.')
