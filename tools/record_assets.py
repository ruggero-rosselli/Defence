"""Record reused assets and retain only figures referenced by the deck."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT.parent / 'Defense-sources'
tex = '\n'.join(p.read_text(encoding='utf-8') for p in [ROOT/'defense.tex', *sorted((ROOT/'slides').glob('*.tex'))])
used = set(re.findall(r'\{(assets/[^{}]+)\}', tex))
mapping = {'loop': 'msr1D', 'cavity': 'benchmark', 'adjoint': 'adjoint_freefem'}
records = []
for relative in sorted(used):
    asset = ROOT / relative
    parts = Path(relative).parts
    source_path = Path('figures') / mapping[parts[1]] / Path(*parts[2:]) if parts[1] in mapping else Path('figures/background') / parts[1]
    upstream = SOURCES/'adjoint-msr-thesis'/source_path
    digest = hashlib.sha256(asset.read_bytes()).hexdigest()
    assert digest == hashlib.sha256(upstream.read_bytes()).hexdigest(), relative
    records.append({'asset':relative, 'repository':'ruggero-rosselli/adjoint-msr-thesis', 'source_path':source_path.as_posix(), 'sha256':digest})
# This affects only copies made for the defense, never the source repositories.
for file in (ROOT/'assets').rglob('*'):
    if file.is_file() and file.relative_to(ROOT).as_posix() not in used:
        assert file.resolve().is_relative_to((ROOT/'assets').resolve())
        file.unlink()
(ROOT/'assets'/'provenance.json').write_text(json.dumps({'source_revision':'908ad274f0b8bc67385f776739121b214c4cdda9','figures':records},indent=2)+'\n',encoding='utf-8')
notes = ['# Speaking notes for draft v0.1', '', 'Working language: English. The notes and pacing estimates are preparation material, not audience-facing slide text.', '', 'The title and date follow the thesis cover metadata. Main material targets approximately 50–55 minutes before questions. Rehearsal determines the final pacing.', '']
number = 0
for file in sorted((ROOT/'slides').glob('*.tex')):
    backup = file.stem == 'backup'
    for frame in re.findall(r'\\begin\{frame\}(.*?)\\end\{frame\}',file.read_text(encoding='utf-8'),re.S):
        title = re.match(r'(?:\[[^]]*\])?\{([^}]+)\}', frame)
        number += 1
        notes += [f"## {'Backup' if backup else str(number)}. {title.group(1) if title else 'Untitled'}", '']
        note = re.search(r'\\note\{([^{}]*)\}',frame,re.S)
        notes += [note.group(1) if note else 'Additional technical material for questions; no main-talk time allocated.', '']
(ROOT/'docs'/'speaker-notes.md').write_text('\n'.join(notes),encoding='utf-8')
print(f'{len(records)} reused figures verified byte-for-byte; speaking notes extracted.')
