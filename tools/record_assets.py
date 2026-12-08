"""Record figure provenance without changing source repositories or authored notes."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT.parent
files = [ROOT/'defence.tex', *sorted((ROOT/'slides').rglob('*.tex'))]
tex = '\n'.join(p.read_text(encoding='utf-8') for p in files)
used = set(re.findall(r'\{(assets/[^{}]+)\}', tex))
for name in re.findall(r'\\focusfigure(?:<[^>]*>)?\{([^{}]+)\}', tex):
    used.update(f'assets/authored/opening/{name}{suffix}.pdf' for suffix in ('', '-muted'))
if r'\shapeexamplefigure' in tex:
    used.add('assets/optimisation/sodium_opti.png')
for name in re.findall(r'\\uncertaintyfigure\{([^{}]+)\}', tex):
    used.add(f'assets/authored/sensitivity/{name}.pdf')
mapping = {'loop':'msr1D', 'cavity':'benchmark', 'adjoint':'adjoint_freefem', 'optimisation':'optimisation'}
records = []
authored = 0
external = 0
external_manifest = ROOT/'assets/external/provenance.json'
external_records = {r['asset']: r for r in json.loads(external_manifest.read_text(encoding='utf-8'))['figures']} if external_manifest.exists() else {}
for relative in sorted(used):
    asset = ROOT/relative
    if not asset.suffix:
        asset=asset.with_suffix('.pdf')
    parts=asset.relative_to(ROOT).parts
    if parts[1]=='external':
        assert hashlib.sha256(asset.read_bytes()).hexdigest()==external_records[relative]['sha256'],relative
        external += 1
        continue
    if parts[1]=='authored':
        # Generated originals have their own manifest, not an upstream clone.
        manifest=json.loads((asset.parent/'build.json').read_text(encoding='utf-8'))
        assert hashlib.sha256(asset.read_bytes()).hexdigest()==manifest['outputs'][asset.name],relative
        authored += 1
        continue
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
print(f'{len(records)} reused figures verified byte-for-byte; {authored} authored and {external} external figures verified against their manifests.')
