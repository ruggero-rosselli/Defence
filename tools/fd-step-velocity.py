"""Centred velocity finite-difference step sweep on the saved 1D upwind state."""
from pathlib import Path
from time import perf_counter
import json
import subprocess
import sys

import numpy as np
import scipy
from solvers.continuous_adjoint import continuous_sensitivity, solve_continuous_adjoint
from solvers.sensitivity import finite_difference, parameter_value
from utilities import load_direct, source_hash

def emit(row):
    print(json.dumps(row, allow_nan=False, default=lambda x: x.item()), flush=True)

model, direct, saved = load_direct(Path("results/reference"))
state = direct["state"]
parameter = "velocity"
nominal = parameter_value(model.parameters, parameter)
steps = [.5,.2,.1,.03,.01,.003,.001,.0003,.0001,1e-5,1e-6,1e-7,1e-8,1e-9,1e-10,1e-11,1e-12,1e-13,1e-14]
tolerance = saved["tolerance"]
adjoint = solve_continuous_adjoint(model,state,shift=.001,tolerance=1e-12,neutron_iterations=1,max_iterations=20)
scaled_adjoint = 1e5 * nominal * continuous_sensitivity(model,state,adjoint["adjoint"],parameter)
emit({"kind":"metadata", "git_commit":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
      "source_sha256":source_hash(),"direct_id":saved["direct_id"], "cells":model.n,"scheme":saved["scheme"],
      "direct_tolerance":tolerance,"direct_max_iterations":20,"start":"same saved nominal direct state for both perturbed solves",
      "parameter":parameter,"relative_steps":steps,"nominal_value":nominal,"scaled_adjoint_pcm":scaled_adjoint,
      "adjoint_shift":.001,"adjoint_tolerance":1e-12,"neutron_updates":1,
      "python":sys.version.split()[0],"numpy":np.__version__,"scipy":scipy.__version__})
for h in steps:
    t0=perf_counter()
    try:
        row=finite_difference(model,state,parameter,h*abs(nominal),tolerance=tolerance,max_iterations=20)
    except RuntimeError as error:
        emit({"event":"failure","relative_step":h,"error":str(error)})
    else:
        emit({"event":"fd","seconds":perf_counter()-t0,**row})
