# Speaking notes for draft v0.1

Working language: English. The notes and pacing estimates are preparation material, not audience-facing slide text.

The title and date follow the thesis cover metadata. Main material targets approximately 50–55 minutes before questions. Rehearsal determines the final pacing.

## 1. Circulating liquid fuel

About 1.5 minutes. Explain the circuit without a history of reactor concepts. Distinguish circulating fuel from solid fuel cooled by salt. Precursors are fission products that emit delayed neutrons. Source: thesis figures/background/fuel_circuit.pdf.

## 2. Coupled fields and a response

About 1.5 minutes. Follow one feedback path: flux changes heating, temperature changes nuclear properties and buoyancy, flow changes transport. The diagram's relative coupling strengths concern the modeled configurations. Introduce reactivity without suggesting that peak temperatures were calculated as sensitivity responses.

## 3. A sensitivity at prescribed power

About 1.5 minutes. The power condition is part of the question, not a numerical afterthought. If power itself is the perturbed input, it is prescribed at its new value in the perturbed solve. Do not confuse stationary eigenvalue calculations with time evolution at noncritical conditions.

## 4. Many inputs, few responses

About 1 minute. Recycle the method comparison from the earlier talks in a more readable table. FD is also our verification tool. One adjoint means one coupled problem, which may itself require block iterations. Postprocessing and parameter differentiation remain necessary.

## 5. Scope of the contribution

About 1.5 minutes. Acknowledge the established adjoint principle. The particular advance concerns the differentiated coupled model, especially flow response in the spatial system. Announce the logical sequence rather than listing thesis chapters.

## 6. The unknown variation of the state

About 2 minutes. Use y for the full state so u remains velocity later. Subscripts denote partial derivatives at the reference state. This is the chain rule in compact operator notation. Pairings in the next frame also cover weak PDE residuals.

## 7. The Lagrangian removes the state variation

About 2.5 minutes. Derive the cancellation aloud. The adjoint weights the residual contribution to the selected response. All direct and adjoint fields are fixed when taking the explicit parameter derivative. The star denotes an adjoint operator, not complex conjugation here. Source: thesis optimisation/sections/sensitivity.tex.

## 8. The power constraint enters the adjoint

About 2.5 minutes. Rn includes flux and precursor balances. TH collects flow and heat. Explain why the isolated critical neutronics operator has a kernel. The scalar conditions come from the same construction, so normalisation is not chosen independently of the response. Full compatibility algebra is in reserve.

## 9. Continuous formulation and numerical verification

About 2 minutes. Continuous equations make coupling terms and boundaries explicit and support different discretisations. Their discretisation need not reproduce the derivative of the numerical response exactly. This point will matter for SUPG and the remaining discrepancies.

## 10. A periodic loop with prescribed circulation

About 1.5 minutes. The loop isolates the coupled sensitivity construction before a momentum adjoint is introduced. Fission is restricted to the active region, cooling to the exchanger. Periodic boundary conditions close the circuit.

## 11. Heat production, transport and removal

About 1.5 minutes. Orient the audience on the spatial coordinate, then explain each change in temperature. Nuclear data depend on temperature, closing the neutronic feedback. The plot is the committed thesis figure, not a new calculation.

## 12. Sixteen sensitivities checked against finite differences

About 2 minutes. Values are scaled derivatives, not response changes for a 100 percent perturbation. FD perturbations were selected from plateaus. Signs of power, exchanger temperature and heat transfer illustrate negative temperature feedback. The full set also includes six delayed-neutron and three delayed-heat fractions. FD required 32 perturbed direct solves.

## 13. A geometric sensitivity: moving the core outlet

About 2 minutes. This is a worked example of differentiating explicit parameter dependence, not a claim of general shape optimisation. The finite difference moves the outlet by three cells in each direction. End by identifying the next question: how to include a velocity field that changes with the parameter.

## 14. A laminar cavity with solved flow

About 1.5 minutes. Reference forced flow Reynolds number is 40. This is a benchmark core domain, not a primary circuit. Relative to the loop, velocity and pressure are now unknowns, while separate decay-heat inventories are omitted and fission heat is deposited locally.

## 15. The direct coupled problem

About 1.5 minutes. Define stress as viscous stress minus pressure; k in the heat equation is conductivity. The compound neutron field includes precursors. Boussinesq buoyancy and density-only nuclear feedback follow the benchmark. Avoid expanding all group equations.

## 16. Verification through successive coupling stages

About 1 minute. Emphasise the logic of progressive coupling, rather than walking through every case. The thesis uses P1 scalar fields with SUPG and P2/P1 velocity-pressure. The original paper's unstabilised P2 scalar results are earlier numerical material.

## 17. Direct-model comparison

About 1.5 minutes. Different methods and meshes prevent treating another code as an exact reference. Stated exceptions include fission-rate change up to 3.42 percent and selected velocity and precursor profiles above 2 percent. The comparisons verify the implementation, not a physical reactor against experiments.

## 18. The reference state for the adjoint

About 1 minute. Point out how the temperature and flow coexist in the reference solution. The adjoint is a linear system evaluated at this fixed converged state. The 103 sensitivities concern this point, not all 30 sweep states.

## 19. The momentum response in the adjoint

About 2 minutes. Interpret each term physically before discussing algorithms. The flow adjoint is driven even though the chosen response is explicitly a function of keff only. The coupling reaches it through the other equations. These terms distinguish the formulation from freezing velocity in sensitivity analysis.

## 20. A partitioned adjoint solve

About 2 minutes. Reuses the solution-sequence explanation in the older talks, updated to the thesis implementation. One preliminary homogeneous adjoint eigenproblem initialises the iteration. The source iteration contains no auxiliary eigenvalue shift. Do not imply that the entire coupled Jacobian is singular.

## 21. Convergence of the coupled adjoint

About 1 minute. Direct and adjoint iteration counts are not wall-clock measurements. Explain that Pstar and thermal updates are linked by the compatibility relation. The adjoint is linear but the partitioned solution still iterates.

## 22. Spatial adjoint fields

About 1.5 minutes. These are response weights, not physical flow and temperature. Their signs depend on the residual convention. The positive thermal multiplier corresponds to a decrease in reactivity when a heating source is added under this convention. Avoid a tour of all groups.

## 23. Gravity tests the flow contribution

About 2 minutes. This gives concrete evidence for a differentiated momentum path. It is not a paired measurement of the error caused by freezing flow. The finite difference uses a relative parameter perturbation of 1e-4. Source scaled values are 0.000125888131 and 0.000125732186 in dimensionless reactivity.

## 24. Sensitivity to nuclear data

About 1.5 minutes. These plots show dimensional derivatives, while the gravity frame uses scaled sensitivities. State explicitly that the maximum is for the listed families. It does not apply to all 103 comparisons. Other nuclear-data families are available in backup.

## 25. Operating and thermophysical inputs

About 1.5 minutes. Explain signs through heating and cooling. Power and expansion have nearly identical scaled sensitivities at this reference state; the thesis interprets this through their combined feedback scale. This is not a universal equality. Move directly to the lid exception.

## 26. The lid-velocity discrepancy

About 2 minutes. Present the issue candidly. Persistence in an uncoupled flow calculation narrows the investigation but does not establish a unique cause. The boundary multiplier recovers the traction needed when imposed velocity data vary. Do not bring uncommitted cavity developments into this result.

## 27. Interpreting the remaining discrepancies

About 1.5 minutes. Distinguish a relative difference on a weak derivative from a large physical response error. Neither dismiss all differences as small-sensitivity noise nor attribute them all to SUPG. The omitted derivatives and corner treatment deserve separate investigations.

## 28. One adjoint for 103 input sensitivities

About 1 minute. No wall-clock speedup factor is claimed. Each new response requires its own adjoint. Large parameter changes also require re-evaluating the state and potentially the adjoint. This is the final result before conclusions.

## 29. Contributions and demonstrated scope

About 2 minutes. Return to the original question: which dependencies belong in the derivative? Distinguish formulation, implementation and numerical evidence. The applications remain simplified and stationary. Do not call this industrial validation or completed reactor optimisation.

## 30. Additional responses and reactor applications

About 2 minutes. These are perspectives, not completed response-sensitivity results. New verified results may replace or precede this frame near the end without altering the earlier method and verification narrative. For a general state-dependent response, the homogeneous-rescaling solution procedure must be adapted to enforce the scalar side condition.

## 31. Coupled derivatives alongside the reactor state

About 1 minute. Finish on the purpose, then invite questions. Total target is approximately 50--55 minutes before discussion, to be calibrated by rehearsal.

## Backup. Neutronics compatibility and normalisation

Additional technical material for questions; no main-talk time allocated.

## Backup. Neutron-flux adjoints

Additional technical material for questions; no main-talk time allocated.

## Backup. Precursor adjoints

Additional technical material for questions; no main-talk time allocated.

## Backup. Further nuclear-data comparisons

Additional technical material for questions; no main-talk time allocated.

## Backup. Delayed-neutron data

Additional technical material for questions; no main-talk time allocated.

## Backup. The fully coupled direct parameter sweep

Additional technical material for questions; no main-talk time allocated.

## Backup. Loop transport of delayed neutrons

Additional technical material for questions; no main-talk time allocated.

## Backup. Selected references

Additional technical material for questions; no main-talk time allocated.
