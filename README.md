# PhD defence

Public repository: [ruggero-rosselli/Defence](https://github.com/ruggero-rosselli/Defence).
The live local checkout is `Documents/Projects/PhD/Defence`. Exact historical run commands, captured-input provenance and archived reproduction records retain their original spelling; current project names and references use British English.

Preparation of Ruggero Rosselli's 45–60 minute doctoral defence on adjoint sensitivity methods for coupled molten-salt-reactor models.

The current draft uses GT SELTICS as its presentation base, with a five-minute general introduction drawn from the thesis, a dedicated 1D section and updating contents pages at every subsection transition.

- [Review PDF](output/pdf/defence.pdf)
- [Jury handout PDF](output/pdf/defence-handout.pdf): cumulative reveals and focus changes collapsed; distinct replacement equations, plots and cases retained.
- [Slide source](defence.tex) and the section files under `slides/`
- [Rehearsal script PDF](output/pdf/script.pdf) and [LaTeX source](script.tex): the spoken argument, developed before the accompanying slides, with preparation notes and the remaining outline.
- [Slide reuse map](docs/reuse-map.json)

- [Evidence and source notes](docs/evidence.md): supporting results, numerical qualifications and reuse decisions.
- [Repository inventory](docs/sources.md): what belongs locally and what stays on `fisso`.
- [Source revisions](sources.lock.json): exact Git revisions used for this first reading.

`docs/` contains only the scientific evidence record, source inventory and slide reuse map. The script holds the current narrative and preparation notes. Superseded draft reports and Markdown notes remain available in Git history. Slide-specific cues also remain embedded in the Beamer sources.

The `\note{...}` commands inside frames contain short delivery cues, timings and technical reminders. Read or edit them alongside the slide source; the full rehearsal text belongs in `script.tex`. The normal build remains slide-only. For a future presenter PDF, `pgfpages` is loaded and `\setbeameroption{show notes on second screen=right}` is retained, commented out, in `preamble.tex`. Uncomment that option and rebuild to pair slides on the left with notes on the right. Suitable presenter software must split the halves between displays; a regular PDF viewer shows the combined page. Beamer also supports interleaved note pages (`\setbeameroption{show notes}`) or notes only (`\setbeameroption{show only notes}`).

## Workspace

```text
Documents/
  Projects/
    PhD/
      Defence/                     # This repository
      adjoint-msr-thesis/
      beamercea/
      GT_SELTICS_26/
      PHYSOR_2026/
      SINET_26/
```

The source clones retain their own histories and remotes. They are not nested repositories or submodules of `Defence`. The defence repository will contain its own authored material and the source assets actually used, with their provenance recorded.

The CEA Beamer structure comes from `beamercea`. The English draft retains the original progressive reveals and ten backup slides. Its five sections cover the introduction, 1D loop, spatial direct model, spatial adjoint and conclusion. It is intended for 45--60 minutes before questions, with timing subject to rehearsal. Additional response sensitivities can be incorporated near the end when results are available.

## Build the slides

Slide sources are modular: the top-level files in `slides/` list the presentation order and declare sections, subsections and shared style environments. Each frame lives in its own descriptive `.tex` file under `slides/introduction/`, `methodology/`, `loop/`, `cavity/`, `adjoint/`, `conclusions/` or `backup/`. Edit a slide in its child file; reorder it or insert a new slide through the corresponding top-level file. The title page stays in `slides/titlepage.tex`.

Every child file declares `defence.tex` as its LaTeX root, so LaTeX Workshop builds the complete deck from an open slide file. Formatting, source hashes and asset-source lookup include nested slide files recursively. The rehearsal script remains in `script.tex`.

The title, subtitle, author, date and venue (`\defenceplace`) are set in `defence.tex`. The cover layout and full jury list are in `slides/titlepage.tex`, following the English title and jury membership recorded in the thesis's `frontmatter/covers/metadata.tex`. The cover retains the CEA theme's background and original CEA/ISAS logo placement. The square IPP emblem sits beside CEA/ISAS at the top, at the same 24 mm height. It is a vector-preserving extraction from the official IP Paris print artwork; source and crop details are in `graphics/branding/provenance.json`. The title spans the available width, with the jury below in two compact columns and shortened affiliations. The presentation labels Grégoire Allaire as thesis director and Maria-Adela Puscas, Cyril Patricot and François Madiot as supervisors. The CEA theme itself has no dedicated venue field.

The single current PDF is `output/pdf/defence.pdf`. Every build updates that file. Earlier draft PDFs remain in Git history.

From the repository root, run:

```powershell
python tools/build.py
```

The build wrapper first runs `latexindent` on changed authored TeX sources, using the shared two-space configuration in `.latexindent.yaml`. VS Code uses the same configuration and formats LaTeX on save. Run `python tools/format_tex.py` to format changed sources separately, or pass specific source paths. Formatter logs stay in `build/format/`. British English is the project convention, saved in `AGENTS.md`.

The versioned `latexmkrc` selects pdfLaTeX, enables SyncTeX and lets latexmk run Biber and repeat LaTeX until references and the contents converge. Auxiliary files go to `build/latex/`. The PDF and SyncTeX file go to `output/pdf/`. The wrapper also refreshes `SHA256SUMS` and `build-info.json`. Requirements: Python 3 and a TeX installation providing latexmk, latexindent, pdfLaTeX and Biber (tested with TeX Live 2026).

For the rehearsal script, run `python tools/build.py script`. This compiles `script.tex` to the stable `output/pdf/script.pdf`, using the same formatter and latexmk configuration. Its source hashes are recorded in `output/pdf/script-build-info.json`; `SHA256SUMS` covers both PDFs. The opening is drafted, while the rest is a provisional outline in the preparation section.

For distribution to the jury, run `python tools/build.py handout` (requires PyMuPDF and the Matplotlib figure environment described below). This produces `output/pdf/defence-handout.pdf`, retaining the original slide numbers and the backups. `defence-handout.tex` reuses the talk sources with `defencehandout.sty` removing transient highlighting and focus fading. The reviewed overlay policy in `tools/handout-stages.json` collapses additive reveals, keeps distinct replacement content and retains only the initial complete contents page. A changed overlay count or a new animated frame stops the export for review. The intermediate stage PDF, unfaded method figures and selection map stay under `build/handout/`; source hashes and the selected stages are recorded in `output/pdf/handout-build-info.json`. The normal presentation PDF is unaffected. Open `defence-handout.tex` to use the same LaTeX Workshop recipe for this export.

In VS Code, open this repository folder, then `defence.tex` or `script.tex`. Use **LaTeX Workshop: Build LaTeX project** (`Ctrl+Alt+B`). The workspace recipe **Defence or script (current LaTeX root)** passes the current document root to the same Python entry point. **View LaTeX PDF** (`Ctrl+Alt+V`) opens that document's stable PDF in an editor tab and supports SyncTeX. The extension is recommended in `.vscode/extensions.json`.

The underlying command is `latexmk -norc -r latexmkrc defence.tex`. `-norc` excludes machine-specific rc files. Running that directly builds the same PDF but does not refresh the wrapper's checksum/build metadata. The sibling source clones are not needed to compile. Git tracks source and recipe revisions, so PDF filenames no longer need version numbers.

Calculation repositories stay on `fisso`. Changes in working calculation trees do not automatically become defence results: results used in the talk must be identified and checked separately.

## Source checkout

On another machine, clone the five repositories as siblings of `Defence`. Use the clone URLs in `sources.lock.json`. The local paths are relative to the directory containing the lock file. The lock records the revisions used for the initial narrative; later source updates should be recorded when they affect the argument or results.

## Authored opening figures

The first two content slides use vector PDFs generated by `tools/opening_figures.py`, with Matplotlib and LaTeX-rendered Latin Modern labels matching the thesis and deck. Edit the labelled Python sections to change the schematics. The deck build regenerates figures only when their generator or requirements change, an output is missing, or its checksum differs. The committed PDFs allow ordinary deck builds without Matplotlib when the figures are current.

For figure development, create a local environment with `python -m venv .venv`, then run `.venv/Scripts/python -m pip install -r requirements-figures.txt` on Windows. Run `python tools/opening_figures.py --force` to regenerate explicitly. The same TeX installation used for the deck is required. Generated figures and their hashes are in `assets/authored/opening/`.

The Python used for `tools/build.py` also needs PyMuPDF (`python -m pip install PyMuPDF`) when regenerating the vector cavity coupling adaptation. Its committed PDF can be reused without that package while the source and palette are unchanged.

Reusable presentation settings live in `defencestyle.sty`; opening slide sources contain content and semantic layout commands. The current font trial uses Latin Modern Roman and its mathematics throughout the authored slides, preserving the CEA branding and graphics. The `openingstyle` environment applies lighter CEA blocks locally. Physics headings reuse the four tints of the thesis coupling diagram. The guided model frame uses a fixed 10 pt equation font; indices and underbrace labels use normal mathematical script sizes, without rescaling equations.

`defencefonts.sty` keeps small text proportional to the normal 10 pt Latin Modern text design, scaled to the requested size. It avoids the wider small optical designs in the jury, navigation, footline and underbrace labels. Larger title faces and mathematical italics retain their original designs. The same policy is used by the authored figure generator and the imported coupling figure; the build refreshes those figures if the font policy changes. The footline uses 7 pt text.

The open-cavity gallery includes credited ARAMIS-A and Stellarium images from ENDURANCE D1.1 (2025) and the IAEA SMR catalogue (2024). Native images were extracted without resampling; `assets/external/provenance.json` records source URLs, document checksums, pages, image references and asset checksums. The source reports remain in the ignored build area. `python tools/record_assets.py` verifies both imported figures and the Python-generated figure manifests.

The sensitivity introduction uses `tools/sensitivity_figures.py` and `assets/authored/sensitivity/` for a conceptual nuclear-data uncertainty schematic: six-entry diffusion/total/fission coefficient vectors and a six-by-six scattering matrix, a coupled reactor and one reactivity response. Small bell curves show schematic marginal uncertainties for the coefficient entries; their widths are not numerical data and independence is not assumed. The output density is also schematic, not a numerical UQ result. The first-order variance combines adjoint-derived sensitivities with separately supplied input covariances. The earlier analytic heat-removal illustration remains generated as `uncertainty-input.pdf` and `uncertainty-propagation.pdf`, outside the main slide sequence. Its manifest retains the illustrative assumptions. The standard build checks and refreshes both pairs of vector PDFs. Run `python tools/sensitivity_figures.py --force` to regenerate explicitly. The Schmitt optimisation image in `assets/optimisation/` is copied unchanged from the thesis and credited on the slide.

The graphical sensitivity-method reveals are generated by `tools/method_figures.py` in `assets/authored/methods/`. Edit the Python source; the shared deck build refreshes its cached LaTeX-rendered vector PDFs and hashes.
