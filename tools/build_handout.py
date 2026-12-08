"""Select reviewed content stages, retaining vector pages and PDF navigation."""
from bisect import bisect_left
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STAGING = ROOT / 'build' / 'handout'
OUT = ROOT / 'output' / 'pdf'


def figure_hash():
    import method_figures
    return hashlib.sha256((method_figures.source_hash() +
        hashlib.sha256(Path(__file__).read_bytes()).hexdigest()).encode()).hexdigest()


def ensure_assets():
    folder = STAGING / 'methods'
    marker = folder / 'handout-build.json'
    if marker.exists():
        record = json.loads(marker.read_text())
        if record['source_sha256'] == figure_hash() and all(
            (folder/n).exists() and hashlib.sha256((folder/n).read_bytes()).hexdigest() == sha
            for n,sha in record['outputs'].items()):
            print('Handout method figures: up to date', flush=True)
            return
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    str(Path(__file__).resolve()), '--figures'], cwd=ROOT, check=True)


def generate_assets():
    # Reuse the editable generator in an isolated process; never alter talk assets.
    import method_figures
    method_figures.OUT = STAGING / 'methods'
    method_figures.METHOD_PALETTE.update(muted=method_figures.BLUE,
        inactive_fill=method_figures.PALETTE['cool_tint'], inactive_arrow=method_figures.BLUE)
    method_figures.generate()
    (method_figures.OUT/'handout-build.json').write_text(json.dumps({
        'source_sha256': figure_hash(),
        'outputs': {n:hashlib.sha256((method_figures.OUT/n).read_bytes()).hexdigest()
                    for n in method_figures.NAMES}}, indent=2)+'\n')


def normalise(text):
    return ' '.join(text.split())


def export():
    import pymupdf

    source = STAGING / 'defence-handout.pdf'
    nav = STAGING / 'latex' / 'defence-handout.nav'
    policy_path = ROOT / 'tools' / 'handout-stages.json'
    policy = json.loads(policy_path.read_text(encoding='utf-8'))
    document = pymupdf.open(source)
    ranges = [(int(a), int(b)) for a, b in re.findall(
        r'\\beamer@framepages\s*\{(\d+)\}\s*\{(\d+)\}', nav.read_text(encoding='utf-8'))]
    assert ranges and ranges[0][0] == 1 and ranges[-1][1] == len(document)
    assert all(a[1] + 1 == b[0] for a, b in zip(ranges, ranges[1:]))
    selected, records, seen, contents_seen = [], [], set(), False
    for first, last in ranges:
        text = normalise(document[first - 1].get_text())
        matches = [r for r in policy['frames'] if normalise(r['title']) in text]
        if len(matches) > 1:
            raise ValueError(f'Ambiguous frame at source page {first}')
        if 'Table of contents' in text:
            keep = [] if contents_seen else [1]
            contents_seen = True
            title = 'Table of contents'
        elif matches:
            rule = matches[0]
            title = rule['title']
            assert title not in seen, f'Duplicate frame: {title}'
            seen.add(title)
            assert last - first + 1 == rule['overlays'], f'Overlay count changed: {title}'
            keep = rule['keep']
        else:
            assert first == last, f'New multi-overlay frame needs review: {first}--{last}'
            title = normalise(document[first - 1].get_text(sort=True).splitlines()[0])
            keep = [1]
        assert keep == sorted(set(keep))
        assert all(1 <= k <= last - first + 1 for k in keep)
        pages = [first + k - 2 for k in keep]
        records.append({'title': title, 'source_pages': [first, last],
                        'retained_overlays': keep,
                        'handout_pages': list(range(len(selected)+1, len(selected)+len(pages)+1))})
        selected.extend(pages)
    assert seen == {r['title'] for r in policy['frames']}, 'Handout policy contains missing frames'

    # Remap internal destinations to the next retained state; preserve external links.
    output = pymupdf.open()
    for old in selected:
        output.insert_pdf(document, from_page=old, to_page=old, links=False)
    def destination(old):
        return min(bisect_left(selected, old), len(selected)-1)
    for new, old in enumerate(selected):
        for link in document[old].get_links():
            link = {k:v for k,v in link.items() if k not in {'xref', 'id'}}
            if link['kind'] == pymupdf.LINK_GOTO:
                if link.get('page', -1) < 0:
                    continue
                link['page'] = destination(link['page'])
            output[new].insert_link(link)
    bookmarks = document.get_toc()
    if bookmarks:
        output.set_toc([[level, title, destination(page-1)+1]
                        for level, title, page in bookmarks if page > 0])
    metadata = document.metadata.copy()
    metadata.update(subject='Jury handout: cumulative reveals collapsed; replacement content retained')
    output.set_metadata(metadata)
    target = OUT / 'defence-handout.pdf'
    output.save(target, garbage=4, deflate=True)
    output.close()
    with pymupdf.open(target) as verified:
        assert len(verified) == len(selected)
        assert all(link.get('page', 0) < len(verified) for page in verified for link in page.get_links()
                   if link['kind'] == pymupdf.LINK_GOTO)
    manifest = {'source_pages': len(document), 'handout_pages': len(selected),
                'staging_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                'policy_sha256': hashlib.sha256(policy_path.read_bytes()).hexdigest(),
                'frames': records}
    (STAGING / 'selection.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    print(f'Handout: {len(document)} stage pages -> {len(selected)} pages', flush=True)
    return manifest


if __name__ == '__main__':
    if sys.argv[1:] == ['--figures']:
        generate_assets()
    else:
        raise SystemExit('Use python tools/build.py handout')
