# Material and locations

Inventory checked on 12 November 2026. Local paths are relative to the Defense repository root. Git revisions are recorded in [sources.lock.json](../sources.lock.json).

| Repository | Location | Role |
| --- | --- | --- |
| `Defense` | `.` | Defense argument, subsequent presentation and selected assets; private GitHub repository |
| `adjoint-msr-thesis` | `../adjoint-msr-thesis` | Primary scientific and numerical source |
| `beamercea` | `../beamercea` | CEA Beamer structure, theme and institutional graphics |
| `GT_SELTICS_26` | `../GT_SELTICS_26` | Existing presentation, including sensitivity plots in its appendix |
| `SINET_26` | `../SINET_26` | Existing presentation and poster material |
| `PHYSOR_2026` | `../PHYSOR_2026` | Cavity paper, posters and an additional SINET source version |
| `adjoint-msr-thesis` | `fisso:~/studies/adjoint-msr-thesis` | Existing thesis checkout; clean and at the same commit as the new local clone |
| `Cavity_FreeFEM` | `fisso:~/studies/Cavity_FreeFEM` | Calculation environment; existing uncommitted work left untouched |

The cavity checkout uses branch `reform/repository-simplification-20260907`. It contains modified and untracked files relating to convergence, finite differences and solver updates. These are ongoing work, separate from the committed thesis evidence used in the first narrative.

`MSR_1D` and `MSR_1D_time` are calculation sources available on GitHub. They have not been cloned for this preparation. A runtime checkout belongs on `fisso` if a specific calculation becomes necessary. The thesis already provides the stationary 1D results needed for narrative planning.

The separate article repositories (`mc2025-article`, `mc2025-extended`, `physor-2024-article`) have not been cloned. They can be consulted for a specific missing explanation or asset; they are not prerequisites for the initial argument.

## Source precedence

The active manuscript is defined by `adjoint-msr-thesis/main.tex`. Its `drafts/` directory is exploratory material excluded from that build. The active manuscript takes precedence over earlier presentation wording and numerical exports.

The presentations provide candidate explanations and assets. Their existing order does not determine the defense order. In particular, their cavity-heavy structure and brief treatment of the 1D work reflect the purposes of those talks.

The PHYSOR paper and the thesis describe different scalar discretisations: the paper reports the earlier unstabilised P2 results, whereas the thesis discusses P1 with SUPG. Figures and tables must retain that distinction when reused.

## Beamer structure

The upstream theme entry point is `beamercea/beamerthemeCEA23.sty`, with supporting files under `graphics/` and usage examples in `slides_example.tex`. The theme contains relative `graphics/` paths. Its integration must preserve those paths or explicitly adapt them.

The local build uses pdfLaTeX, matching GT SELTICS. Theme fixes preserve package-level `@` command names, close the subtitle conditional before author metadata, remove stray semicolons after PGF text commands, and use Beamer's native appendix counters. The original theme README remains available in the sibling `beamercea` checkout. Local title-page adaptations are described in the project README.
