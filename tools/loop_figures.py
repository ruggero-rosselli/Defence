"""Build the loop schematics and verification plot with the defence fonts."""
import json
import hashlib
from math import log10
import os
from pathlib import Path
import subprocess
import sys

from opening_figures import BLUE, INK, PALETTE, RED
from physics_palette import PHYSICS, split_fill

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/authored/loop'
SWEEP_NAMES = ('adjoint-sweep.pdf', 'adjoint-sweep-neutronics.pdf')
VERIFICATION_SOURCE = ROOT.parent/'adjoint-msr-thesis/figures/msr1D/data/sensitivity_comparison_20261006.json'
LOOP_PALETTE = {**PALETTE, 'inactive': '#8a8a8a', 'inactive_fill': '#f1f1f1',
                'energy': PHYSICS['energy'], 'decay_heat': PHYSICS['decay_heat']}


def source_hash():
    # Sweep figures depend only on shared setup and their own drawing code.
    source = Path(__file__).read_text(encoding='utf-8').split('\n    def log_grid(axis):', 1)[0]
    inputs = [ROOT / 'tools/physics_palette.py', ROOT / 'requirements-figures.txt',
              ROOT / 'defencefonts.sty', ROOT / 'tools/opening_figures.py']
    content = source + ''.join(path.read_text(encoding='utf-8') for path in inputs) + json.dumps(PHYSICS, sort_keys=True)
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def verification_source_hash():
    paths = [Path(__file__), ROOT / 'tools/physics_palette.py', ROOT / 'requirements-figures.txt', ROOT / 'defencefonts.sty',
             ROOT / 'tools/opening_figures.py', VERIFICATION_SOURCE]
    return hashlib.sha256(''.join(p.read_text(encoding='utf-8') for p in paths).encode('utf-8')).hexdigest()


def ensure_adjoint_sweep(force=False):
    manifest = OUT / 'adjoint-sweep-build.json'
    if not force and manifest.exists():
        record = json.loads(manifest.read_text(encoding='utf-8'))
        if record.get('source_sha256') == source_hash() and all(
            (OUT / name).exists() and hashlib.sha256((OUT / name).read_bytes()).hexdigest()
            == record.get('outputs', {}).get(name) for name in SWEEP_NAMES
        ):
            print('Adjoint sweep figures: up to date', flush=True)
            return
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    str(Path(__file__).resolve()), '--adjoint-sweep-only'], cwd=ROOT, check=True)


def ensure_loop_verification(force=False):
    manifest = OUT / 'verification-build.json'
    target = OUT / 'verification.pdf'
    if not force and manifest.exists():
        record = json.loads(manifest.read_text(encoding='utf-8'))
        if (record.get('source_sha256') == verification_source_hash() and target.exists()
                and hashlib.sha256(target.read_bytes()).hexdigest()
                == record.get('output_sha256')):
            print('Loop verification figure: up to date', flush=True)
            return
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    str(Path(__file__).resolve()), '--verification-only'], cwd=ROOT, check=True)


def coupling_source_hash():
    return hashlib.sha256(Path(__file__).read_bytes() +
                          (ROOT / 'tools/physics_palette.py').read_bytes() +
                          json.dumps(PHYSICS, sort_keys=True).encode()).hexdigest()


def ensure_loop_coupling():
    manifest = OUT / 'coupling-build.json'
    target = OUT / 'coupling.pdf'
    if manifest.exists() and target.exists():
        record = json.loads(manifest.read_text())
        if (record['source_sha256'] == coupling_source_hash() and
            record['output_sha256'] == hashlib.sha256(target.read_bytes()).hexdigest()):
            print('Loop coupling colours: up to date', flush=True)
            return
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python), __file__, '--coupling-only'], cwd=ROOT, check=True)


def generate(only_adjoint_sweep=False, only_verification=False, only_coupling=False):
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
    from matplotlib.ticker import FuncFormatter, LogFormatterMathtext, LogLocator, NullFormatter

    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False, 'text.usetex': True,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defencefonts}\usepackage{amsmath}',
        'font.family': 'serif', 'font.size': 10, 'text.color': INK,
    })
    OUT.mkdir(parents=True, exist_ok=True)
    heat = LOOP_PALETTE['decay_heat']
    energy = LOOP_PALETTE['energy']

    def canvas(height=3.9):
        figure = plt.figure(figsize=(14/2.54, height/2.54))
        axis = figure.add_axes([0, 0, 1, 1], xlim=(0, 14), ylim=(0, height))
        axis.axis('off')
        return figure, axis

    def label(axis, x, y, value, **kwargs):
        axis.text(x, y, value, ha='center', va='center', **kwargs)

    def box(axis, x, y, title, detail, colour, fill, width=3, text_colour=INK, paired=False):
        panel = FancyBboxPatch((x-width/2, y-.41), width, .82,
                       boxstyle='round,pad=.03,rounding_size=.08',
                       ec=colour, fc=fill, lw=.8)
        axis.add_patch(panel)
        if paired:
            split_fill(axis, panel, PHYSICS['dnp'])
        label(axis, x, y+.15, title, color=text_colour)
        label(axis, x, y-.19, detail, fontsize=9, color=text_colour)

    def arrow(axis, start, end, colour=INK, connection='arc3'):
        axis.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>',
                       connectionstyle=connection, mutation_scale=9,
                       color=colour, lw=.85, shrinkA=0, shrinkB=0))

    def save(figure, name):
        figure.savefig(OUT / f'{name}.pdf')
        plt.close(figure)

    def draw_adjoint_sweep():
        for neutronics_only in (False, True):
            figure, axis = canvas(2.2)
            energy_colour = LOOP_PALETTE['inactive'] if neutronics_only else RED
            energy_fill = LOOP_PALETTE['inactive_fill'] if neutronics_only else energy
            decay_colour = LOOP_PALETTE['inactive'] if neutronics_only else INK
            decay_fill = LOOP_PALETTE['inactive_fill'] if neutronics_only else heat
            neutronics_colour = BLUE
            neutronics_fill = PHYSICS['neutronics']
            box(axis, 2, 1.5, 'Energy balance', r'Update $T^*$',
                energy_colour, energy_fill, text_colour=energy_colour)
            box(axis, 7, 1.5, 'Decay heat', r'Find $d^*$ and $P^*$',
                decay_colour, decay_fill, text_colour=decay_colour)
            box(axis, 12, 1.5, 'Neutronics + DNPs', r'Find $\varphi^*$',
                neutronics_colour, neutronics_fill, width=3.5, text_colour=INK, paired=True)
            arrow_colour = LOOP_PALETTE['inactive'] if neutronics_only else INK
            arrow(axis, (3.57, 1.5), (5.43, 1.5), arrow_colour)
            arrow(axis, (8.57, 1.5), (10.18, 1.5), arrow_colour)
            cycle_colour = LOOP_PALETTE['inactive'] if neutronics_only else BLUE
            axis.plot([12, 12, 2], [1.05, .25, .25], color=cycle_colour, lw=.85)
            arrow(axis, (2, .25), (2, 1.04), cycle_colour)
            label(axis, 7, .55, 'Normalise and repeat', color=cycle_colour)
            save(figure, 'adjoint-sweep-neutronics' if neutronics_only else 'adjoint-sweep')

    def log_grid(axis):
        def label_alternate_decades(value, _):
            exponent = round(log10(value))
            return rf'$10^{{{exponent}}}$' if exponent % 2 == 0 else ''

        axis.yaxis.set_major_locator(LogLocator(base=10, numticks=100))
        axis.yaxis.set_major_formatter(FuncFormatter(label_alternate_decades))
        axis.yaxis.set_minor_locator(LogLocator(base=10, subs=range(2, 10), numticks=100))
        axis.yaxis.set_minor_formatter(NullFormatter())
        axis.tick_params(axis='y', which='major', length=4)
        axis.tick_params(axis='y', which='minor', length=2, width=.45)
        axis.grid(axis='y', which='major', linewidth=.65, alpha=.28)
        axis.grid(axis='y', which='minor', linewidth=.30, alpha=.14)

    def draw_verification():
        rows = json.loads(VERIFICATION_SOURCE.read_text(encoding='utf-8'))['rows']
        figure, axis = plt.subplots(figsize=(14/2.54, 5.0/2.54), layout='constrained')
        families = [('Global inputs', [row for row in rows if not row['parameter'].startswith('beta_')]),
                    ('Delayed-neutron fractions', [row for row in rows if row['parameter'].startswith('beta_') and not row['parameter'].startswith('beta_heat_')]),
                    ('Decay-heat fractions', [row for row in rows if row['parameter'].startswith('beta_heat_')])]
        maximum = max(rows, key=lambda row: row['relative_gap_percent'])
        for i, (_, group) in enumerate(families):
            offsets = [(j-(len(group)-1)/2)*.058 for j in range(len(group))]
            for offset, row in zip(offsets, group):
                core = row['parameter'] == 'core_length'
                highlighted = core or row is maximum
                axis.scatter(i + offset, row['relative_gap_percent'], s=23, color=RED if highlighted else BLUE)
                if highlighted:
                    name = {'core_length': 'Core length', 'precursor_diffusion': 'Precursor diffusivity'}
                    label_text = name.get(row['parameter'], row['parameter'].replace('_', ' ').capitalize())
                    axis.annotate(label_text, (i+offset, row['relative_gap_percent']),
                                  xytext=(11, 0 if core else -6), textcoords='offset points',
                                  va='center', color=RED, fontsize=8)
        axis.axhline(.01, color=INK, lw=.7, ls='--')
        axis.set(yscale='log', ylim=(3e-6, .027), xlim=(-.45, 2.45),
                 ylabel=r'Rel. difference (\%)', xticks=range(len(families)),
                 xticklabels=[label for label, _ in families])
        axis.grid(axis='y', alpha=.18)
        axis.spines[['top', 'right']].set_visible(False)
        figure.savefig(OUT / 'verification.pdf')
        plt.close(figure)
        record = {'source_sha256': verification_source_hash(),
                  'output_sha256': hashlib.sha256((OUT/'verification.pdf').read_bytes()).hexdigest()}
        (OUT/'verification-build.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')

    if only_verification:
        draw_verification()
        print('Loop verification figure: generated vector PDF', flush=True)
        return

    if not only_coupling:
        draw_adjoint_sweep()
        record = {'source_sha256': source_hash(), 'outputs': {
            name: hashlib.sha256((OUT / name).read_bytes()).hexdigest()
            for name in SWEEP_NAMES}}
        (OUT / 'adjoint-sweep-build.json').write_text(
            json.dumps(record, indent=2) + '\n', encoding='utf-8')
        if only_adjoint_sweep:
            print('Adjoint sweep figures: generated 2 vector PDFs', flush=True)
            return

    figure, axis = canvas(5.65)
    box(axis, 6.05, 4.85, 'Neutronics + DNPs', r'$k_{\mathrm{eff}},\ \phi,\ c$', BLUE, PHYSICS['neutronics'], width=3.5, paired=True)
    box(axis, 2.05, .83, 'Decay heat', r'$d_i$', INK, heat, width=3.5)
    box(axis, 11.95, .83, 'Energy balance', r'$T$', RED, energy, width=3.5)
    arrow(axis, (5.12, 4.39), (2.28, 1.31))
    arrow(axis, (6.63, 4.39), (11.0, 1.31))
    arrow(axis, (3.88, .83), (10.12, .83))
    arrow(axis, (12.85, 1.31), (7.89, 4.65), connection='arc3,rad=.25')
    label(axis, 2.25, 3.35, 'Precursor production\n' r'$\beta_i^h p_{\mathrm{fis}}$')
    label(axis, 6.95, 2.9, 'Prompt heat\n' r'$\bigl(1-\sum\nolimits_i\beta_i^h\bigr)p_{\mathrm{fis}}$')
    label(axis, 7, .41, r'Delayed heating \quad $\sum\nolimits_i\lambda_i^h d_i$')
    label(axis, 10.97, 4.97, 'Temperature feedback\n'
          r'$\Sigma^g_r(T)=\Sigma^g_r(T_{\mathrm{ref}})\bigl[1-\alpha_V(T-T_{\mathrm{ref}})\bigr]$')
    save(figure, 'coupling')
    target = OUT / 'coupling.pdf'
    (OUT / 'coupling-build.json').write_text(json.dumps({
        'source_sha256': coupling_source_hash(),
        'output_sha256': hashlib.sha256(target.read_bytes()).hexdigest()
    }, indent=2)+'\n')
    if only_coupling:
        return

    study = [json.loads(line) for line in (OUT/'reference-probe.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    profiles = study[-1]['direct_profiles']
    data_dir = ROOT.parent/'adjoint-msr-thesis/figures/msr1D/data'
    parameters = json.loads((data_dir/'direct_updates_20261005.json').read_text(encoding='utf-8'))['parameters']
    direct = json.loads((OUT/'direct-convergence.json').read_text(encoding='utf-8-sig'))
    assert direct['direct_id'] == study[0]['direct_id']
    figure = plt.figure(figsize=(14/2.54, 7.1/2.54), layout='constrained')
    layout = figure.add_gridspec(2, 2, width_ratios=(1.23, 1))
    temperature = figure.add_subplot(layout[0, 0])
    precursors = figure.add_subplot(layout[1, 0], sharex=temperature)
    convergence = figure.add_subplot(layout[0, 1])
    residual = figure.add_subplot(layout[1, 1], sharex=convergence)
    for axis in (temperature, precursors):
        axis.axvspan(*profiles['core_cm'], color=PALETTE['cool_tint'])
        axis.axvspan(*profiles['exchanger_cm'], color=heat)
        axis.margins(x=0)
    for region, name in [('core_cm', 'Core'), ('exchanger_cm', 'Exchanger')]:
        temperature.text(sum(profiles[region])/2, .04, name, transform=temperature.get_xaxis_transform(),
                         ha='center', va='bottom', fontsize=8)
    temperature.plot(profiles['x_cm'], profiles['temperature_K'], color=RED, lw=1.4)
    temperature.margins(y=.26)
    temperature.set_title('Fuel temperature (K)', loc='left', fontsize=10)
    temperature.tick_params(labelbottom=False, bottom=False)
    for group, colour, style, name, label_height in [
        (1, BLUE, '-', 'Group 1: long-lived', 2.58),
        (6, INK, '--', 'Group 6: short-lived', 1.85),
    ]:
        decay_rate = parameters['lambda_d'][group-1]
        activity = [decay_rate*value/1e9 for value in profiles[f'precursor_{group}_cm3']]
        precursors.plot(profiles['x_cm'], activity, color=colour,
                        ls=style, lw=1.2)
        precursors.text(589, label_height, name, ha='right', fontsize=7.5, color=colour)
    precursors.set_title(r'Delayed-neutron emission $\lambda_i c_i$', loc='left', fontsize=10)
    precursors.set(xlabel='Distance along the loop (cm)', ylabel=r'$10^9\,\mathrm{cm}^{-3}\,\mathrm{s}^{-1}$',
                   ylim=(0, 4.85), yticks=[0, 2, 4], xticks=range(0, 601, 100))
    iterations = direct['iteration']
    convergence.semilogy(iterations[1:], direct['relative_change'][1:], color=BLUE, lw=1.3, marker='o', ms=3)
    convergence.axhline(direct['tolerance'], color=INK, ls=':', lw=.8)
    convergence.text(1.1, 1.8*direct['tolerance'], 'Stopping tolerance', fontsize=8)
    convergence.set_title('Relative field update', loc='left', fontsize=10)
    convergence.tick_params(labelbottom=False, bottom=False)
    residual.semilogy(iterations, direct['residual_norm'], color=RED, lw=1.3, marker='o', ms=3)
    residual.set_title('Scaled coupled residual', loc='left', fontsize=10)
    residual.set(xlabel='Coupled iteration', xticks=iterations)
    for axis in (convergence, residual):
        log_grid(axis)
    for axis in (temperature, precursors, convergence, residual):
        axis.spines[['top', 'right']].set_visible(False)
    save(figure, 'temperature')

    figure, (speed, floor) = plt.subplots(
        1, 2, figsize=(14/2.54, 4.85/2.54), layout='constrained')
    fixed = json.loads((OUT/'fixed-budget-adjoint-summary.json').read_text(encoding='utf-8-sig'))
    assert fixed['settings']['direct_id'] == direct['direct_id']
    shifts = [row['shift'] for row in fixed['summary']]
    crossing = [row['target_crossings']['1e-12']['sustained'][0] for row in fixed['summary']]
    tails = [row['tail_residual_pooled'] for row in fixed['summary']]
    median = [tail['median'] for tail in tails]
    spread = [[mid-tail['q1'] for mid, tail in zip(median, tails)],
              [tail['q3']-mid for mid, tail in zip(median, tails)]]
    speed.plot(shifts, crossing, color=BLUE, marker='o', ms=4, lw=1.2)
    speed.set_title(r'Iterations to stay below $10^{-12}$', loc='left', fontsize=10)
    floor.errorbar(shifts, median, yerr=spread, color=RED, marker='o', ms=4,
                   lw=1.2, capsize=2.5)
    floor.set_title('Scaled residual floor', loc='left', fontsize=10)
    for axis in (speed, floor):
        axis.set(xscale='log',
                 xticks=[1e-6, 1e-4, 1e-2, 1])
        axis.xaxis.set_minor_locator(LogLocator(base=10, subs=range(2, 10), numticks=100))
        axis.xaxis.set_minor_formatter(NullFormatter())
        axis.spines[['top', 'right']].set_visible(False)
    speed.set(yscale='log', ylim=(3, 145))
    floor.set(yscale='log', ylim=(1e-14, 1.1e-12))
    for axis in (speed, floor):
        log_grid(axis)
        axis.yaxis.set_major_formatter(LogFormatterMathtext())
        axis.set_xlabel(r'Eigenvalue shift $\varepsilon$')
        axis.tick_params(labelsize=8.5)
    save(figure, 'shift-convergence')

    figure, axis = canvas(2.8)
    for y, end, name in [(2.0, 6.1, 'Reference'), (.75, 7.55, 'Perturbed')]:
        axis.add_patch(Rectangle((2.6, y-.18), 10.6, .36, fc='#eeeeee', ec='none'))
        axis.add_patch(Rectangle((3.15, y-.18), end-3.15, .36, fc=PALETTE['cool_tint'], ec=BLUE, lw=.8))
        axis.add_patch(Rectangle((10.1, y-.18), 2, .36, fc=heat, ec=INK, lw=.8))
        label(axis, 1.28, y, name)
    axis.add_patch(Rectangle((6.1, .57), 1.45, .36, fc=RED, ec='none', alpha=.25))
    label(axis, 4.55, 2.44, 'Core')
    label(axis, 11.1, 2.44, 'Exchanger')
    arrow(axis, (6.1, 1.3), (7.55, 1.3), RED)
    label(axis, 6.83, 1.6, r'$\delta\ell_{\mathrm{core}}$', color=RED)
    save(figure, 'outlet')

    draw_verification()


if __name__ == '__main__':
    if '--adjoint-sweep-only' in sys.argv:
        generate(only_adjoint_sweep=True)
    elif '--coupling-only' in sys.argv:
        generate(only_coupling=True)
    elif '--verification-only' in sys.argv:
        generate(only_verification=True)
    else:
        generate()
