# PhD defense

Preparation of Ruggero Rosselli's 45–60 minute doctoral defense on adjoint sensitivity methods for coupled molten-salt-reactor models.

The current stage is the scientific argument and its sequence. Slide content follows the agreed narrative.

- [Proposed narrative](docs/narrative.md): message, logical progression, timing and omissions.
- [Evidence and source notes](docs/evidence.md): supporting results, numerical qualifications and reuse decisions.
- [Repository inventory](docs/sources.md): what belongs locally and what stays on `fisso`.
- [Source revisions](sources.lock.json): exact Git revisions used for this first reading.

## Workspace

```text
Documents/
  Defense/                         # This repository
  Defense-sources/                 # Independent source clones
    adjoint-msr-thesis/
    beamercea/
    GT_SELTICS_26/
    SINET_26/
    PHYSOR_2026/
```

The source clones retain their own histories and remotes. They are not nested repositories or submodules of `Defense`. The defense repository will contain its own authored material and the source assets actually used, with their provenance recorded.

The CEA Beamer structure comes from `beamercea`. Theme integration and slide authoring follow discussion of the narrative. No slide count, slide sequence or presentation language has been fixed.

Calculation repositories stay on `fisso`. Changes in working calculation trees do not automatically become defense results: results used in the talk must be identified and checked separately.

## Source checkout

On another machine, create a sibling `Defense-sources` directory and clone the five repositories listed in `sources.lock.json` from `https://github.com/ruggero-rosselli/<repository>.git`. The lock records the revisions used for the initial narrative; later source updates should be recorded when they affect the argument or results.
