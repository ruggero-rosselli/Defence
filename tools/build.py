"""Build the defence deck or rehearsal script using the shared LaTeX recipe."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from format_tex import format_sources
from opening_figures import ensure_figures
from sensitivity_figures import ensure_figures as ensure_sensitivity_figures
from method_figures import ensure_figures as ensure_method_figures
from cavity_figures import ensure_figures as ensure_cavity_figures
from cavity_coupling_figure import ensure_figure as ensure_cavity_coupling
from loop_figures import ensure_adjoint_sweep, ensure_loop_verification, ensure_loop_coupling
from loop_adjoint_figures import ensure_figures as ensure_loop_adjoint_figures
from poisson_figure import ensure_figure as ensure_poisson_figure
from adjoint_pressure_figure import ensure_figure as ensure_adjoint_pressure
from supg_figures import ensure_figure as ensure_supg_figures
from sensitivity_validation_figures import ensure_figures as ensure_sensitivity_validation
from mesh_performance_figures import ensure_figures as ensure_mesh_performance
from cavity_reduction_figures import ensure_figure as ensure_cavity_reduction

ROOT = Path(__file__).resolve().parents[1]
name = Path(sys.argv[1]).stem if len(sys.argv) == 2 else 'defence'
if name == 'handout':
    name = 'defence-handout'
if len(sys.argv) > 2 or name not in {'defence', 'script', 'defence-handout'}:
    sys.exit('Usage: python tools/build.py [defence|script|handout|path-to-root.tex]')
BUILD = ROOT / 'build' / 'latex'
OUT = ROOT / 'output' / 'pdf'
BUILD.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
format_sources()
if name != 'script':
    subprocess.run([sys.executable, str(ROOT/'tools/import_thesis_couplings.py'),
                    '--if-stale'], cwd=ROOT, check=True)
    ensure_figures()
    ensure_sensitivity_figures()
    ensure_method_figures()
    ensure_cavity_figures()
    ensure_cavity_coupling()
    ensure_adjoint_sweep()
    ensure_loop_coupling()
    ensure_loop_verification()
    ensure_loop_adjoint_figures()
    ensure_poisson_figure()
    ensure_adjoint_pressure()
    ensure_supg_figures()
    ensure_sensitivity_validation()
    ensure_mesh_performance()
    ensure_cavity_reduction()
    if name == 'defence-handout':
        from build_handout import ensure_assets
        ensure_assets()
command = ['latexmk', '-norc', '-r', 'latexmkrc', f'{name}.tex']
if name == 'defence-handout':
    # Keep the distribution export and its auxiliary files separate from the talk.
    command[4:4] = ['-outdir=build/handout', '-auxdir=build/handout/latex']
result = subprocess.run(command, cwd=ROOT)
if result.returncode:
    sys.exit(result.returncode)
target = OUT / f'{name}.pdf'
selection = None
if name == 'defence-handout':
    from build_handout import export
    selection = export()
checksum = hashlib.sha256(target.read_bytes()).hexdigest()
(OUT / 'SHA256SUMS').write_text(''.join(
    f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
    for p in [OUT / f'{stem}.pdf' for stem in ('defence', 'script', 'defence-handout')]
    if p.exists()), encoding='utf-8')
sources = [ROOT/f'{name}.tex', ROOT/'latexmkrc', ROOT/'tools/build.py',
           ROOT/'tools/format_tex.py', ROOT/'.latexindent.yaml',
           ROOT/'AGENTS.md', ROOT/'.vscode/settings.json']
if name != 'script':
    if name == 'defence-handout':
        sources += [ROOT/'defence.tex', ROOT/'defencehandout.sty',
                    ROOT/'tools/build_handout.py', ROOT/'tools/handout-stages.json']
    sources += [ROOT/'preamble.tex', ROOT/'references.bib',
                ROOT/'beamerthemeCEA23.sty', ROOT/'defencestyle.sty', ROOT/'defencefonts.sty', ROOT/'tools/opening_figures.py',
                ROOT/'tools/import_thesis_couplings.py', ROOT/'tools/sensitivity_figures.py', ROOT/'tools/method_figures.py',
                ROOT/'requirements-figures.txt',
                *sorted((ROOT/'assets/authored/opening').glob('*')),
                *sorted((ROOT/'assets/authored/sensitivity').glob('*')),
                *sorted((ROOT/'assets/authored/methods').glob('*')),
                ROOT/'tools/cavity_figures.py',
                ROOT/'tools/cavity_coupling_figure.py',
                ROOT/'tools/capture_loop_shift.py',
                *sorted((ROOT/'assets/authored/cavity').glob('*')),
                ROOT/'tools/loop_figures.py', ROOT/'tools/loop_adjoint_figures.py', ROOT/'tools/physics_palette.py',
                ROOT/'tools/poisson_figure.py', ROOT/'tools/run_poisson_example.py',
                ROOT/'tools/adjoint_pressure_figure.py',
                ROOT/'tools/supg_figures.py', ROOT/'tools/import_supg_profiles.py',
                ROOT/'tools/sensitivity_validation_figures.py',
                ROOT/'tools/mesh_performance_figures.py', ROOT/'tools/run_loop_performance.py',
                *sorted((ROOT/'assets/authored/loop-performance').glob('*')),
                ROOT/'tools/cavity_reduction_figures.py',
                *sorted((ROOT/'assets/authored/cavity-reduction').glob('*')),
                *sorted((ROOT/'assets/authored/sensitivity-validation').glob('*')),
                *sorted((ROOT/'assets/authored/supg').glob('*')),
                *sorted((ROOT/'assets/authored/adjoint-pressure').glob('*')),
                *sorted((ROOT/'assets/authored/poisson').glob('*')),
                *sorted((ROOT/'assets/authored/loop-adjoint').glob('*')),
                *sorted((ROOT/'assets/authored/loop').glob('*')),
                *sorted((ROOT/'assets/optimisation').glob('*')),
                *sorted((ROOT/'assets/external').glob('*')),
                *sorted((ROOT/'examples').glob('*.edp')),
                *sorted((ROOT/'slides').rglob('*.tex'))]
metadata = {
    'engine': subprocess.check_output(['pdflatex', '--version'], text=True).splitlines()[0],
    'language': 'British English',
    'build_command': command,
    'latexmk': subprocess.check_output(['latexmk', '-v'], text=True).strip(),
    'sha256': checksum,
    'source_files': {
        str(p.relative_to(ROOT)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sources
    },
}
info = 'build-info.json' if name == 'defence' else 'script-build-info.json'
if name == 'defence-handout':
    info = 'handout-build-info.json'
    metadata['selection'] = selection
(OUT / info).write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
print(target)
print(f'SHA-256: {checksum}')
