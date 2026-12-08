"""Format changed authored TeX sources using the editor's latexindent settings."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
AUTHORED = [ROOT / 'defense.tex', ROOT / 'script.tex', ROOT / 'preamble.tex',
            ROOT / 'defense-handout.tex', ROOT / 'defensehandout.sty',
            ROOT / 'defensestyle.sty', ROOT / 'defensefonts.sty',
            *sorted((ROOT / 'slides').rglob('*.tex'))]


def changed_sources():
    """Include staged, unstaged and new sources; support exported source trees too."""
    try:
        commands = [
            ['git', 'diff', '--name-only', '--diff-filter=ACMR', '-z', 'HEAD'],
            ['git', 'ls-files', '--others', '--exclude-standard', '-z'],
        ]
        names = set()
        for command in commands:
            result = subprocess.run(command, cwd=ROOT, check=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            names.update(result.stdout.decode('utf-8').split('\0'))
        return [p for p in AUTHORED if p.relative_to(ROOT).as_posix() in names]
    except (FileNotFoundError, subprocess.CalledProcessError):
        return AUTHORED


def format_sources(paths=None):
    paths = changed_sources() if paths is None else paths
    scratch = ROOT / 'build' / 'format'
    scratch.mkdir(parents=True, exist_ok=True)
    changed = []
    for path in paths:
        path = Path(path).resolve()
        if path not in AUTHORED:
            raise ValueError(f'Not an authored project TeX source: {path}')
        result = subprocess.run(
            ['latexindent', f'-l={ROOT / ".latexindent.yaml"}',
             f'-c={scratch.as_posix()}/', str(path)],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        # Preserve UTF-8 and stable newlines; write only when formatting changed.
        formatted = result.stdout.decode('utf-8').replace('\r\n', '\n')
        if not formatted.strip():
            raise RuntimeError(f'Formatter returned empty output for {path}')
        if formatted != path.read_text(encoding='utf-8'):
            path.write_text(formatted, encoding='utf-8', newline='\n')
            changed.append(path.relative_to(ROOT).as_posix())
    print('Formatted: ' + (', '.join(changed) if changed else 'no changes'), flush=True)
    return changed


if __name__ == '__main__':
    format_sources([Path(p) for p in sys.argv[1:]] if len(sys.argv) > 1 else None)
