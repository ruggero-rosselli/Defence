# Defense project conventions

- Use British English throughout the presentation and speaking notes: modelling, behaviour, analyse, normalise, stabilise, and dates such as 7 December 2026. Preserve official names and exact publication titles.
- Use the shared latexindent configuration in `.latexindent.yaml`. `python tools/build.py` formats changed authored TeX files before compiling. VS Code also formats LaTeX on save.
- Keep the single current PDF at `output/pdf/defense.pdf`. For every slide creation or edit, compile, render all affected pages (including overlay states), and inspect the rendered images with vision before presenting or checkpointing the result. Check readability, hierarchy, spacing, clipping and overlaps; correct defects and repeat. Compilation success or text-bound checks alone do not satisfy this rule.
- Develop the spoken argument in `script.tex` before adapting slides. Compile the authored rehearsal script to `output/pdf/script.pdf` with `python tools/build.py script`. Keep preparation notes in that source, rather than creating parallel Markdown scripts or draft reports.
- Automatically use the git-checkpoint skill and a lighter agent to commit and push substantial, coherent changes after validation. Batch minor visual experiments rather than checkpointing every tweak. Honour explicit requests to keep a particular experiment local.
