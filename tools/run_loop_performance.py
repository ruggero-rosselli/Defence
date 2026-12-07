"""Time the periodic loop on a read-only MSR_1D source snapshot."""

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import inspect
import json
import os
from pathlib import Path
import platform
import sys
import textwrap
from time import perf_counter

THREAD_ENV = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
)
if any(os.environ.get(key) != "1" for key in THREAD_ENV):
    raise SystemExit(f"Set each thread control to 1: {THREAD_ENV}")

import numpy as np
import scipy
import solvers.continuous_adjoint as adjoint_module
import solvers.model as model_module
from solvers.continuous_adjoint import continuous_sensitivity, solve_continuous_adjoint
from solvers.model import Model
from solvers.sensitivity import DEFAULT_PARAMETERS, finite_difference, parameter_value
from solvers.shape_sensitivity import core_length_sensitivity
from utilities import load_direct, source_hash

COMMIT = "cf54c794945dd5cc2bdd797c28062d2819364e99"
SOURCE_HASH = "b1c9fa173746eb621cb18d324d912053498e5f7c03d3038188d57f405f05185f"
MESHES = (600, 6000, 19200, 60000)
SHIFT = 1e-3
NEUTRON_ITERATIONS = 1
ORIGINAL_SOLVE = Model.solve


@dataclass(frozen=True)
class Controls:
    direct_residual: float = 3e-8
    direct_update: float = 1e-10
    direct_min_iterations: int = 1
    direct_max_iterations: int = 10
    adjoint_tolerance: float = 1e-10
    adjoint_min_iterations: int = 1
    adjoint_max_iterations: int = 100


class FactorisationCounter:
    def __init__(self, module):
        self.module = module
        self.original = module.splu
        self.calls = []

    def __enter__(self):
        self.module.splu = self.count
        return self.calls

    def __exit__(self, *exc):
        self.module.splu = self.original

    def count(self, matrix, *args, **kwargs):
        self.calls.append({"order": matrix.shape[0], "nnz": matrix.nnz})
        return self.original(matrix, *args, **kwargs)


def emit(kind, **row):
    print(json.dumps({"kind": kind, **row}, allow_nan=False, default=lambda x: x.item()),
          flush=True)


def patch_stopping_conditions(controls):
    direct_source = textwrap.dedent(inspect.getsource(ORIGINAL_SOLVE))
    direct_gate = "if max(change, residual) < tolerance:"
    assert direct_source.count(direct_gate) == 1
    separate_gate = (
        f"if iteration >= {controls.direct_min_iterations} "
        f"and change < {controls.direct_update!r} and residual < tolerance:"
    )
    patch = direct_source.replace(direct_gate, separate_gate)
    namespace = vars(model_module).copy()
    exec(compile("from __future__ import annotations\n" + patch,
                 inspect.getsourcefile(ORIGINAL_SOLVE), "exec"), namespace)
    Model.solve = namespace["solve"]

    if controls.adjoint_min_iterations == 1:
        return solve_continuous_adjoint
    adjoint_source = textwrap.dedent(inspect.getsource(solve_continuous_adjoint))
    adjoint_gate = "max(*changes, residual_norm, normalisation_error, compatibility_error)"
    assert adjoint_source.count(adjoint_gate) == 1
    patch = adjoint_source.replace(
        adjoint_gate, f"iteration >= {controls.adjoint_min_iterations}\n"
        f"            and {adjoint_gate}"
    )
    namespace = vars(adjoint_module).copy()
    exec(compile("from __future__ import annotations\n" + patch,
                 inspect.getsourcefile(solve_continuous_adjoint), "exec"), namespace)
    # Its copied namespace needs the live counter installed at the timed call.
    return namespace["solve_continuous_adjoint"]


def direct_summary(model, direct):
    _, _, _, temperature, varrho = model.unpack(direct["state"])
    return {
        **{key: value for key, value in direct.items() if key not in {"state", "history"}},
        "history": direct["history"].tolist(),
        "state_update": float(direct["history"][-1, 2]),
        "reactivity_pcm": 1e5 * varrho,
        "max_temperature_K": float(temperature.max()),
        "peak_cell_centre_cm": float(model.fvm.centers[np.argmax(temperature)]),
    }


def nominal_direct(parameters, scheme, cells, controls):
    with FactorisationCounter(model_module) as factorizations:
        Model.solve.__globals__["splu"] = model_module.splu
        start = perf_counter()
        model = Model(parameters, cells, scheme)
        built = perf_counter()
        direct = model.solve(tolerance=controls.direct_residual,
                             max_iterations=controls.direct_max_iterations)
        stopped = perf_counter()
    return model, direct, {
        "seconds": stopped - start,
        "construction_seconds": built - start,
        "solve_seconds": stopped - built,
        "factorisation_count": len(factorizations),
        "factorisations": factorizations,
        **direct_summary(model, direct),
    }


def nominal_run(parameters, scheme, cells, repeat, controls, solver):
    model, direct, direct_result = nominal_direct(parameters, scheme, cells, controls)
    with FactorisationCounter(adjoint_module) as factorizations:
        solver.__globals__["splu"] = adjoint_module.splu
        start = perf_counter()
        adjoint = solver(
            model, direct["state"], tolerance=controls.adjoint_tolerance,
            max_iterations=controls.adjoint_max_iterations, shift=SHIFT,
            neutron_iterations=NEUTRON_ITERATIONS,
        )
        adjoint_seconds = perf_counter() - start

    start = perf_counter()
    derivatives = {}
    for parameter in DEFAULT_PARAMETERS:
        if parameter == "core_length":
            derivative = core_length_sensitivity(model, direct["state"], adjoint["adjoint"])
        else:
            derivative = continuous_sensitivity(
                model, direct["state"], adjoint["adjoint"], parameter,
            )
        derivatives[parameter] = {
            "derivative": derivative,
            "scaled_pcm": 1e5 * parameter_value(parameters, parameter) * derivative,
        }
    sensitivity_seconds = perf_counter() - start
    emit("nominal", n_cells=cells, repeat=repeat, dx_cm=float(model.fvm.dxs[0]),
         direct=direct_result, adjoint={
             **{k: v for k, v in adjoint.items() if k not in {"adjoint", "history"}},
             "history": adjoint["history"].tolist(),
             "state_update": float(max(adjoint["history"][-1, 1:5])),
             "seconds": adjoint_seconds, "factorisations": factorizations,
             "factorisation_count": len(factorizations),
         }, sensitivity_seconds=sensitivity_seconds, sensitivities=derivatives,
         total_seconds=direct_result["seconds"] + adjoint_seconds + sensitivity_seconds)


def fd_run(parameters, scheme, controls, selection_path):
    fd_inputs = json.loads(selection_path.read_bytes())
    assert fd_inputs["source_sha256"] == SOURCE_HASH
    assert set(fd_inputs["steps"]) == set(DEFAULT_PARAMETERS)
    cells = 6000
    model, direct, direct_result = nominal_direct(parameters, scheme, cells, controls)
    dx = float(model.fvm.dxs[0])
    emit("fd_nominal", n_cells=cells, dx_cm=dx, direct=direct_result,
         step_provenance=fd_inputs)
    solve = Model.solve
    endpoint_metrics = []
    current_factorizations = []

    def timed_solve(perturbed, **kwargs):
        start = perf_counter()
        count_before = len(current_factorizations)
        solved = solve(perturbed, **kwargs)
        seconds = perf_counter() - start
        endpoint_metrics.append({
            "seconds": seconds,
            "factorisation_count": len(current_factorizations) - count_before,
            **direct_summary(perturbed, solved),
        })
        return solved

    Model.solve = timed_solve
    paired_seconds = []
    total_factorisations = 0
    try:
        for parameter, extra_check in (
            *((parameter, False) for parameter in DEFAULT_PARAMETERS),
            ("core_length", True),
        ):
            thesis_step = fd_inputs["steps"][parameter]
            step = (2 * dx if extra_check else dx) if parameter == "core_length" else thesis_step
            endpoint_metrics.clear()
            with FactorisationCounter(model_module) as current_factorizations:
                solve.__globals__["splu"] = model_module.splu
                start = perf_counter()
                row = finite_difference(model, direct["state"], parameter, step,
                                        tolerance=controls.direct_residual,
                                        max_iterations=controls.direct_max_iterations)
                seconds = perf_counter() - start
            fd_method = row.pop("kind")
            factorisation_count = len(current_factorizations)
            if not extra_check:
                paired_seconds.append(seconds)
                total_factorisations += factorisation_count
            emit("fd_step_check" if extra_check else "fd_pair",
                 n_cells=cells, seconds=seconds, thesis_step=thesis_step, fd_method=fd_method,
                 minus=endpoint_metrics[0], plus=endpoint_metrics[1],
                 factorisation_count=factorisation_count,
                 factorisations=current_factorizations, **row)
    finally:
        Model.solve = solve

    emit("fd_batch", n_cells=cells, n_parameters=len(paired_seconds),
         perturbation_seconds=sum(paired_seconds),
         nominal_seconds=direct_result["seconds"],
         total_seconds=direct_result["seconds"] + sum(paired_seconds),
         perturbation_factorisation_count=total_factorisations,
         nominal_factorisation_count=direct_result["factorisation_count"])


def provenance(args, reference, parameters, controls):
    root = Path(model_module.__file__).resolve().parents[1]
    snapshot_commit = (root / ".snapshot-commit").read_text().strip()
    if snapshot_commit != COMMIT or source_hash() != SOURCE_HASH:
        raise SystemExit(f"Unexpected source snapshot {snapshot_commit} {source_hash()}")
    cpu_info = Path("/proc/cpuinfo").read_text().splitlines()
    cpu = next(line.split(":", 1)[1].strip() for line in cpu_info if line.startswith("model name"))
    threads = len(tuple(Path("/proc/self/task").iterdir()))
    if threads != 1:
        raise SystemExit(f"Expected a single operating-system thread, found {threads}")
    emit("provenance", started_utc=datetime.now(timezone.utc).isoformat(),
         mode=args.mode, n_cells=args.cells, repeat=args.repeat,
         source_commit=snapshot_commit, source_sha256=source_hash(),
         run_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         reference_direct_id=reference["direct_id"], reference_cells=reference["n_cells"],
         scheme=reference["scheme"], physical_parameters=parameters.to_dict(),
         cpu=cpu, logical_cpus=os.cpu_count(), cpu_affinity=sorted(os.sched_getaffinity(0)),
         threads={k: os.environ[k] for k in THREAD_ENV},
         os_threads_after_imports=threads,
         ram=Path("/proc/meminfo").read_text().splitlines()[0],
         platform=platform.platform(), host=platform.node(), load_average=os.getloadavg(),
         os_release=platform.freedesktop_os_release().get("PRETTY_NAME"),
         python=sys.version, python_executable=sys.executable,
         numpy=np.__version__, scipy=scipy.__version__,
         blas_build={"numpy": np.show_config(mode="dicts"), "scipy": scipy.show_config(mode="dicts")},
         controls=vars(controls), shift=SHIFT, neutron_iterations=NEUTRON_ITERATIONS,
         direct_start="cold defaults, unless FD endpoint uses same-mesh converged nominal state",
         adjoint_start="original homogeneous eigenadjoint on corresponding direct state",
         timing="wall clock, excludes imports and JSON output; independent fresh process per nominal repeat")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("nominal", "quality", "fd"))
    parser.add_argument("--cells", type=int, choices=MESHES)
    parser.add_argument("--repeat", type=int)
    parser.add_argument("--fd-steps", type=Path)
    args = parser.parse_args()
    if args.mode == "fd" and args.fd_steps is None:
        parser.error("--fd-steps required in fd mode")
    if args.mode != "fd" and args.cells is None:
        parser.error("--cells is required in nominal and quality modes")

    reference_model, _, reference = load_direct(Path("results/reference"))
    parameters, scheme = reference_model.parameters, reference["scheme"]
    controls = Controls()
    if args.mode == "quality":
        controls = Controls(direct_residual=1e-9 if args.cells == 6000 else 3e-8,
                            direct_update=1e-12, direct_min_iterations=8,
                            direct_max_iterations=12, adjoint_tolerance=1e-11,
                            adjoint_min_iterations=8)
    provenance(args, reference, parameters, controls)
    solver = patch_stopping_conditions(controls)
    if args.mode == "fd":
        fd_run(parameters, scheme, controls, args.fd_steps)
    else:
        nominal_run(parameters, scheme, args.cells, args.repeat, controls, solver)


if __name__ == "__main__":
    main()
