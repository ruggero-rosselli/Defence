# CEA Beamer template -- official 2023 edition!

This is the official Beamer LaTeX port of CEA slidedeck template. Feel free to use and distribute it as widely as you like
within the CEA community. The template is indeed defined in the `beamerthemeCEA23.sty` and an example of its usage is
available in the `slides_exemples.tex`. All the needed inputs graphics are in the folder `graphics/`.

## Availability
 * Through the IRESNE gitlab repository with a simple `git clone` command as follows `git clone
   https://www-git-cad.intra.cea.fr/DEC/beamercea`. You need to use your INTRA account to access this repository with your
   INTRA password. If you don't even know what your INTRA account, you might consider the second solution.
 * Though the standalone archives `beamercea2023_vX.Y.tar.gz` or `beamercea2023_vX.Y.zip` available on the CEA communication intra webpage.

## Usage

 * First solution is to put `beamerthemeCEA23.sty` in your current LaTeX project, as well as the `graphics/` directory containing the
   associated images (logos & backgrounds).
 * As a beamer theme, simply put the `beamercea` folder in the LaTeX shared folder (usually defined through $TEXMFHOME, which in linux points at $HOME/texmf/tex/latex)
 * If you want to put the theme in another location, for example in `<your location>/tex/theme/cea-beamer-template-2023`, you have to export `export TEXMFHOME=<your location>`

## Example

 * An example source file `slides_example.tex` is provided and can be compiled with pdflatex, lualatex or XeLaTeX
 * This example contains various introduction pages and many comments to describe options.

## Dependencies

 * The official template uses Arial or Poppins fonts. To ease the use of these exotic fonts, it is now mandatory to compile with XeLaTeX. Please note that `pdflatex` has not really be maintained for some years and the community seems to push towards XeTeX & LuaTeX anyway.
 * Since these fonts are not always available on your system (using GNU/Linux), you can find them in `dependencies/fonts`. You should copy the content of `fonts/` to your local `$HOME/.fonts`. Once this is done, XeLaTeX will detect automatically the fonts.

### Subsidiaries theme

Some institutes have decided to put their name on their logo in addition to CEA itself on the front page. This can be enabled
by passing a subsidiary option to the theme (`\usetheme[subsidiary=xxx]{CEA23}`). Currently, the option recognized the
following values:

- `list-sac`, for CEA List at Saclay
- `list-gre`, for CEA List at Grenoble
- `list-all`, for CEA List at both sites (i.e. with both UGA and UPSac logos)

PR are accepted for new subsidiaries ;-)

## Authors

Jean-Baptiste BLANCHARD <jean-baptiste.blanchard@cea.fr>  
Émilien CHAPON <emilien.chapon@cea.fr>  
Marc JOOS <marc.joos@cea.fr>  

