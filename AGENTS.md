# Defense project conventions

- Match the thesis notation: use `\varrho` for reactivity and `\rho` for mass density throughout authored slides, figures and speaking notes.

- Distinguish the response functional from the reduced functional: use ordinary `J(u)` (and `J(u_\alpha)` at the solved state), and `\mathcal{J}(\alpha)=J(u_\alpha)` for the reduced functional. Use `J_i'` for the state derivative and `\mathrm{d}\mathcal{J}_i/\mathrm{d}\alpha_k` for input sensitivities. Apply the same convention when the state is named `y`.

- Use British English throughout the presentation and speaking notes: modelling, behaviour, analyse, normalise, stabilise, and dates such as 7 December 2026. Preserve official names and exact publication titles.
- Use the shared latexindent configuration in `.latexindent.yaml`. `python tools/build.py` formats changed authored TeX files before compiling. VS Code also formats LaTeX on save.
- Keep slide sources lean: put reusable colours, typography, figure sizing and overlay styling in `defensestyle.sty` or the preamble, rather than repeating settings inline. Keep Python figure colours in the generator's shared palette.
- Distinguish fluxes (pale blue, `defenseNeutronics`) from delayed-neutron precursors (pale lilac, `defenseDNP`). Use half-and-half fills for combined flux/DNP boxes, and likewise for other combined physics blocks. Keep these physics identities separate from plot-series colours and the production/decay emphasis colours.
- When listing the neutronics unknowns together, use the order \((k_{\mathrm{eff}},\phi,c)\).
- Keep one frame per file in the topic folders under `slides/`. The top-level section files hold the presentation order, section/subsection declarations and shared style environments. Add new slides through those ordering files; retain the LaTeX root hint in each child file.
- Centre the main slide content vertically in the usable area between the title and footer. Keep its position stable across overlay reveals and check the balance in the rendered PDF.
- Use available vertical space for readable figures and balanced spacing. Increase plot canvas height when needed, preserve image proportions, and keep captions close to their associated figures. Avoid crowding content at the top or against the footer.
- Keep the single current PDF at `output/pdf/defense.pdf`. For every slide creation or edit, compile, render all affected pages (including overlay states), and inspect the rendered images with vision before presenting or checkpointing the result. Check readability, hierarchy, spacing, clipping and overlaps; correct defects and repeat. Compilation success or text-bound checks alone do not satisfy this rule.
- Before creating or editing slides, consult the sibling `beamercea/slides_example.tex` and its compiled `slides_example.pdf` for available CEA template features. Prefer suitable native layouts, blocks, emphasis, colours and navigation commands over custom substitutes, while preserving the agreed branding and narrative. Visually validate the result as above.
- For new plots and schematics, prefer editable Python/Matplotlib generators with LaTeX-rendered labels and vector PDF output. Reuse the style and build pattern in `tools/opening_figures.py`. Keep existing figures elsewhere unchanged unless that part of the presentation is explicitly in scope.
- Develop the spoken argument in `script.tex` before adapting slides. Compile the authored rehearsal script to `output/pdf/script.pdf` with `python tools/build.py script`. Keep preparation notes in that source, rather than creating parallel Markdown scripts or draft reports.
- Compile the rehearsal script after edits, but do not routinely render or visually inspect its PDF pages. Visual inspection is required for slides; inspect script pages only when the user requests it.
- Automatically use the git-checkpoint skill and a lighter agent to commit and push substantial, coherent changes after validation. Batch minor visual experiments rather than checkpointing every tweak. Honour explicit requests to keep a particular experiment local.

- Number overlays by content. Keep one number for cumulative reveals. Use `\slidesplit{1,...}` inside a frame to list overlays that introduce a new content stage. The sensitivity-method frame has one number per top navigation box. Replacement result plots and new cases get new numbers.

## Delegation and repetitive work

- Use a selective mix of lighter agents and scripts by default. Delegate bounded, independent tasks when the benefit exceeds the coordination overhead; handle tiny tweaks directly. Do not assume delegation reduces total tokens or usage.
- Good lighter-agent tasks include precise thesis/source/figure lookup, contextual notation or language checks, and routine Git checkpoints. Delegate execution, monitoring and collection of an agreed calculation study (including on `fisso`) separately from scientific interpretation; choose a model appropriate to the task's complexity.
- Keep scientific reasoning, derivations, presentation narrative, slide composition and final visual approval with the main agent. An independent reviewer may supplement review for a substantial batch.
- Give delegates a short brief with the necessary paths, scope, permitted edits, validation requirements and expected output. Avoid copying the whole conversation. Request concise findings with file locations and evidence instead of raw logs.
- Prefer independent, read-only work in parallel. Give editing agents non-overlapping file ownership. Allow only one build/formatting process at a time in the shared LaTeX checkout; do not edit sources while it is running.
- Automate deterministic repetition (formatting, compilation, affected-overlay rendering, warning collection, exact convention checks and build metadata) with scripts. Use skills for repeatable workflows requiring judgement. Scripted checks and rendering do not replace the required visual inspection by the main agent.
