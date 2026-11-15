# Proposed defense argument

## Opening revision — 15 November 2026

Develop the talk from the spoken script in `talk-script.md`; the slides accompany that message. The opening now proceeds through what a nuclear reactor does, what a molten salt reactor is, why these concepts attract interest, and why this thesis concerns open fuel cavities represented by the MSFR. Allow about five minutes for this public-facing explanation, including a gentle transition to the physical interactions. Agree it before developing the sensitivity-analysis introduction. This replaces the earlier instruction below to begin immediately with circulating liquid fuel. The remaining narrative and timing allocations are provisional until the script is developed further.

Version 0.1 — 12 November 2026

## Central message

A stationary circulating-fuel reactor response depends on the coupled neutron, precursor, temperature and flow fields, together with the operating constraints. A continuous Lagrangian formulation provides sensitivities that account for these dependencies. The thesis develops and implements this formulation, first for a loop with prescribed circulation and then for a cavity in which velocity and pressure are part of the differentiated state. Numerical comparisons establish what the implementations reproduce and identify where accuracy still needs improvement.

The audience should leave understanding why these coupled derivatives are needed, how the power constraint enters their definition, what the inclusion of the flow response adds, and which numerical evidence supports the method.

## 1. The physical question and the derivative we want

Begin with circulating liquid fuel. Fission heats the salt, temperature changes the nuclear properties, and motion transports both heat and delayed-neutron precursors. Buoyancy also allows temperature changes to alter the flow. These mechanisms explain why a change in one input can reach the neutron balance through several paths.

Then introduce the practical question: how does a chosen response change when a material datum, operating input or dimension changes? Use reactivity as the response carried through the talk. Other responses motivate the broader purpose, but the numerical demonstrations concern reactivity.

Specify the family of states before introducing a method: stationary calculations at prescribed fission power, with the multiplication factor and coupled fields solved together. Holding power fixed and allowing it to change would define different derivatives. This condition is therefore part of the scientific question.

Finite differences make the question tangible: change an input, solve again and compare. Their repeated coupled solves then motivate an adjoint when there are many inputs and few responses. Briefly acknowledge the relevant coupled-adjoint precedents. The specific development to emphasise is the inclusion of momentum and incompressibility in the spatial sensitivity system, beyond a sensitivity calculation with frozen velocity.

**Transition:** Once the desired derivative includes all these dependencies and constraints, we need a systematic way to derive it.

## 2. The common construction

Introduce the state equations and response in compact form. Differentiating the response introduces the unknown variation of the state. A Lagrangian combines the response with the governing equations and constraints. Choosing its multipliers to cancel the state-variation terms defines the adjoint. The remaining explicit parameter derivative gives the response sensitivity.

Explain this cancellation once, with enough mathematical detail to make the method credible. Then interpret its consequence: at one reference state, one coupled adjoint for the chosen response can serve many input sensitivities. Each input still requires differentiating its explicit occurrences in the model and evaluating the resulting expressions.

The prescribed-power condition deserves specific attention. It fixes the neutron amplitude and participates in the coupled adjoint through a scalar multiplier and compatibility condition. The isolated neutronics operator is singular at the solved eigenvalue, so its source solve requires care. Establish that issue here without presenting the full functional-analytic derivation.

State the continuous route at this point: differentiate the model, then discretise. Numerical agreement with finite differences must consequently be checked; exact equality at a finite mesh is not guaranteed.

**Transition:** The first application tests this construction in a setting where the circulation is prescribed and the coupling can be examined clearly.

## 3. A controlled first application: the periodic loop

Present the loop as a complete circulating circuit with an active core and an exchanger. Identify the fields actually solved: neutron flux, delayed-neutron and decay-heat inventories, and temperature. Velocity is prescribed. The model is deliberately simplified, and its MSFR-based inputs do not make it a resolved reactor calculation.

Use the temperature and transported inventories to connect the model to physical mechanisms. Then show that the common adjoint construction produces consistent derivatives. All sixteen tested sensitivities agree with centred finite differences to within 0.01% at the chosen discretisation.

Select examples that teach something. The signs of the power and exchanger-temperature sensitivities illustrate negative thermal feedback. Moving the core outlet illustrates a geometric input, with the inlet, total loop length, exchanger and prescribed power held fixed. This is a specific interface displacement, rather than a demonstrated general shape-optimisation method.

The 1D result establishes a working coupled formulation and implementation. It also makes the next limitation precise: changing a parameter cannot induce a newly solved flow response because the loop velocity is an input.

**Transition:** To include the response of the flow, introduce a spatial model with momentum and incompressibility equations and first check its direct solution.

## 4. A spatial direct model that can support the adjoint

Introduce the two-dimensional CNRS cavity and the role of FreeFEM. A laminar cavity provides a manageable common configuration for comparisons between independent solvers and for testing successive coupling stages. FreeFEM allows the weak forms and their derivatives to be implemented directly.

Explain the model changes as well as the added dimension. Velocity and pressure are now solved. Heat and precursor transport interact with flow, nuclear feedback and buoyancy. The cavity omits the loop's separate decay-heat inventories and uses volumetric cooling and the benchmark's density feedback. It is not a complete primary circuit.

The direct benchmark is the basis for the sensitivity calculation. Summarise how separate physics and progressively coupled cases check the solver, then present a small amount of representative comparison evidence. The thesis's updated P1–SUPG solution is the numerical reference for the defense. Code-to-code discrepancies support implementation verification, with the limits imposed by differing approximations and the absence of an exact solution.

**Transition:** The direct fields now respond through the momentum equation. The corresponding adjoint must include those paths as well.

## 5. The coupled spatial adjoint and what the results establish

Apply the earlier construction to the spatial state. Focus on the extra coupling terms that arise when velocity and temperature vary. Explain the partitioned solution strategy at the level needed to understand that the mathematical formulation is usable: separate thermal-hydraulic, flux and precursor solves exchange adjoint information. Splitting flux and precursor updates avoids directly inverting the singular compound neutronics operator in the source solve.

Make the connection to the physics concrete with gravity. Gravity enters the momentum equation, so its nonzero reactivity sensitivity tests a path through changed flow and heat/precursor transport. The reported adjoint–finite-difference discrepancy is 0.124% at the reference state. This is evidence for the differentiated flow coupling. It does not quantify the error of a frozen-flow approximation, since the manuscript provides no such paired comparison.

Then broaden the evidence. One coupled adjoint provides 103 sensitivities through subsequent parameter-specific integrals. The finite-difference comparison required 103 additional direct calculations. For the neutron diffusion coefficients, total and fission cross-sections, and scattering transfers, the largest relative discrepancy is 0.0582%. This bound applies to those families, not to all 103 sensitivities.

Present the limits alongside that evidence. The imposed lid velocity has a discrepancy of about 5%. Its boundary sensitivity involves adjoint velocity gradients near discontinuous lid data at the corners. The discrepancy persists in refined uncoupled flow tests, but the source has not been uniquely isolated. Some weak sensitivities and delayed-neutron fractions also show larger relative discrepancies.

Explain the numerical qualification already introduced: the continuous adjoint is stabilised after derivation, and the sensitivity integrals omit explicit derivatives of SUPG contributions. This matters when comparing with derivatives of the discretised response. It is not a demonstrated explanation of every residual discrepancy.

The result is a coupled formulation with practical solution procedures and substantial numerical support, together with identified unresolved cases. The solve-count advantage is established here; a measured wall-clock speedup would require separate timing evidence.

**Transition:** These results define both the contribution and the work required to use it in broader reactor calculations.

## 6. Contribution, limits and next applications

Return to the original derivative. The thesis supplies a continuous constrained formulation, two implementations with different treatments of flow, and numerical comparisons for reactivity sensitivities. The spatial implementation includes the momentum response and can serve as a development tool for further coupled adjoints.

Close with the next steps directly supported by those limits: resolve the numerical discrepancies, extend to additional responses with their appropriate adjoint sources and scalar conditions, then adapt the method to more detailed reactor tools. Optimisation and uncertainty propagation are intended uses of the derivatives. They have not been demonstrated as completed applications in this work. Three-dimensional turbulent reactors and transient sensitivities require further developments.

## Time allocation

The central proposal is a 55-minute talk, with the same argument shortened or expanded as follows. These are speaking times, including transitions and the opening and closing. Jury questions are outside this allocation.

| Argument | 45 minutes | 55 minutes | 60 minutes |
| --- | ---: | ---: | ---: |
| Physical question and derivative | 6 | 7 | 8 |
| Common construction | 8 | 10 | 11 |
| Periodic loop | 6 | 8 | 9 |
| Spatial direct model and benchmark | 6 | 7 | 8 |
| Spatial adjoint, evidence and limits | 14 | 17 | 18 |
| Contribution and applications | 5 | 6 | 6 |
| **Total** | **45** | **55** | **60** |

At 45 minutes, retain the power constraint, the role of the 1D application, the gravity example and the lid discrepancy. Reduce background, derivation detail and benchmark examples. At 60 minutes, use the extra time to explain the same reasoning more fully, especially compatibility of the neutronics source problem and the physical meaning of selected sensitivities.

## Material to omit or reserve

| Material | Treatment and reason |
| --- | --- |
| MSR history, design catalogue and fuel-cycle comparison | Omit from the main argument beyond the context needed to define circulating fuel. They do not establish the sensitivity contribution. |
| Broad sensitivity-method taxonomy and full literature survey | Retain only the method choice and relevant precedents; keep detailed comparisons available for questions. |
| Sobolev spaces, optimisation taxonomy and complete proofs | Reserve. The talk needs the Lagrangian cancellation and the role of constraints, rather than a reconstruction of the theory chapter. |
| Standalone Stokes and neutronics derivations | Reserve as building blocks for technical questions. Repeating them interrupts the coupled argument. |
| Full group-by-group direct and adjoint field galleries | Reserve most fields. Use selected fields only when their structure explains a mechanism. |
| Every benchmark stage, profile and participant | Reserve the complete comparisons. The main talk needs enough evidence to justify using the direct solver. |
| All sixteen loop sensitivities and all 103 cavity sensitivities | Summarise coverage and select physically informative examples; retain the complete data for questions. |
| FreeFEM code listings and solver parameter catalogues | Reserve. Explain the partition and singularity treatment without a software tutorial. |
| Transient work, including internship work mentioned in older presentations | Exclude from the central claim. The active thesis demonstrations are stationary. |
| Completed optimisation, propagated uncertainties or industrial deployment | Do not claim these results. Discuss them as applications requiring further work. |

This sequence gives the loop a defined evidential role, keeps the direct benchmark proportional to its purpose, and reserves the largest part of the talk for the coupled spatial sensitivity contribution.
