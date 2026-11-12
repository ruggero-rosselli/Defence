# PhD defense

Preparation of Ruggero Rosselli's 45–60 minute doctoral defense on adjoint sensitivity methods for coupled molten-salt-reactor models.

The first slide draft follows the agreed scientific argument. It uses the CEA Beamer theme, thesis figures and adapted explanations from earlier presentations.

- [Review PDF](output/pdf/phd-defense-draft-v0.1.pdf)
- [Slide source](defense.tex) and the section files under `slides/`
- [Speaking notes](docs/speaker-notes.md)
- [Draft provenance and build information](docs/draft-v0.1.md)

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

The CEA Beamer structure comes from `beamercea`. The current draft is in English, with 31 main content slides, a title page and eight backup slides. It targets approximately 50–55 minutes before questions, subject to rehearsal. Additional response sensitivities can be incorporated near the end when results are available.

## Build the slides

Run `python tools/build.py`. XeLaTeX produces a self-contained PDF under `output/pdf/`, alongside `SHA256SUMS`. The sibling source clones are not needed to build the deck.

Calculation repositories stay on `fisso`. Changes in working calculation trees do not automatically become defense results: results used in the talk must be identified and checked separately.

## Source checkout

On another machine, create a sibling `Defense-sources` directory and clone the five repositories listed in `sources.lock.json` from `https://github.com/ruggero-rosselli/<repository>.git`. The lock records the revisions used for the initial narrative; later source updates should be recorded when they affect the argument or results.
