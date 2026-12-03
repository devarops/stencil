# Design: stencil

`stencil` turns one photograph into a flat, palette-limited SVG poster for a slide deck. The SVG is
the deliverable: a person opens it in Inkscape, recolors it, tidies it, adds text, and exports a PNG
by hand. The tool owns everything up to that hand-off and nothing after it.

`DESIGN.md` owns the mechanism and ordering. The caller's view belongs to `DOCS.md`, and the
observable criteria live in the BDD acceptance tests under `tests/test_acceptance_*.py`, which are not
written yet; there are no spec files. The development loop is `.opencode/local-loop.md` with the
`local-*` commands. The status table below is the index: every row is a block of this document, and
every block is planned because no implementation artifact exists.

## Status

| Block | Status | Evidence |
| --- | --- | --- |
| Command surface | planned | no artifact yet |
| Palette | planned | no artifact yet |
| Image intake | planned | no artifact yet |
| Segmentation and region merging | planned | no artifact yet |
| Color assignment | planned | no artifact yet |
| Outline extraction and paths | planned | no artifact yet |
| SVG structure and determinism | planned | no artifact yet |
| Verification and approval | planned | no artifact yet |
| Packaging and modules | planned | no artifact yet |

## Command surface

One invocation converts one image. The positional argument is the input path; `--output` names the
SVG, `--shapes` sets the region budget, and `--force` permits replacing an existing output.

```text
stencil in.png
stencil in.png --output out.svg --shapes 30 --force
```

`--output` defaults to the input path with its suffix replaced by `.svg`, in the input's directory.
`--shapes` defaults to 30 and must be a positive integer. The input must be PNG, JPEG, or BMP;
Pillow's decoder is the authority on whether the file is readable.

The output is a working document, not a build artifact: a re-run would erase hand edits. The tool
therefore refuses to write over an existing file unless `--force` is present. Errors go to standard
error as one line, and the exit status separates an input or output failure (1) from a usage mistake
(2). Success is 0.

Why: a single image per run keeps the command composable, and the overwrite guard is the only
protection the hand-edited SVG has. A folder of images is a shell loop, not a second mode.

## Palette

The palette is one packaged data file, `stencil/palette.toml`, read and validated at startup. It is
shipped inside the package, has no user-level counterpart, and has no command-line override. Every
image is reduced to this vocabulary, which is what makes a deck look like one series.

The file is a flat table whose keys are the layer names and whose values are `#rrggbb` strings:

```toml
[palette]
white = "#ffffff"
black = "#111111"
gray-light = "#d9d9d9"
gray-medium = "#8c8c8c"
gray-dark = "#4d4d4d"
red-light = "#f2a3a0"
# ...
```

There are 29 entries: `white`, `black`, `gray-{light,medium,dark}`, and the light, medium, and dark
shade of each of `red`, `green`, `yellow`, `blue`, `brown`, `orange`, `pink`, and `purple`. Keys are
lowercase and hyphenated; the key is also the SVG layer name, so the palette file is the single
source of both color and structure.

Values come from a systematic HSL ladder: each hue has a medium value at a fixed saturation and
lightness, and light and dark are fixed lightness steps away. The ladder is seeded once and then
hand-adjusted where it degenerates — light yellow approaches white, dark yellow turns olive, and
brown needs a lower saturation to stay distinct from orange. Once approved, the table is frozen; it
is data, so a later change is a visible, reviewable diff.

Why: one file, one vocabulary, one artifact. A per-run palette would make the series inconsistent,
and a user-level file would let machines drift apart.

## Image intake

The intake stage converts every accepted input into one analysis image and one coordinate record.

1. Open with Pillow and apply `ImageOps.exif_transpose`, so camera orientation is honored before any
   geometry is computed.
2. Convert to RGB. A transparent image is composited over white, because the palette has a white and
   the output is opaque; the alpha channel is not carried into the SVG.
3. Downscale with Lanczos so the long side is at most 1024 px, and record the scale factor.
4. Keep the original pixel dimensions for the output coordinate space.

Why: the analysis is bounded in cost while the output is vector and therefore independent of the
analysis resolution. Normalizing orientation, color mode, and alpha before segmentation removes
three sources of nondeterminism from every later stage.

## Segmentation and region merging

The analysis image is cut into regions, and the regions are merged until the budget holds.

1. SLIC produces superpixels at roughly eight times the budget, with connectivity enforced and a
   fixed random seed.
2. Each region gets the mean color of its pixels in CIELAB, weighted by pixel count, and an area.
3. Adjacency is the set of label pairs that touch on a four-neighborhood.
4. Regions below an internal area floor are merged into their most similar neighbor first.
5. The remaining regions are merged pairwise, always the adjacent pair with the smallest CIEDE2000
   distance between their mean colors, until at most `--shapes` remain. Ties break on the pair of
   label ids, so the merge order is deterministic.
6. A merged region's mean and area are recomputed from its pixels, and its adjacency list is folded
   into its neighbors.

The area floor is 0.05% of the canvas and the superpixel multiplier and compactness are constants in
the module; none is exposed on the command line.

Why: superpixels respect local edges better than a global color quantization, and the merge step
makes the shape budget explicit. Merging by color distance spends the budget where the image is
smooth and keeps it where the detail is. The floor is what prevents the remaining sliver paths.

## Color assignment

Each surviving region takes one palette color:

1. Compute the region's mean color in LAB from the reference pixels.
2. Choose the palette entry with the smallest CIEDE2000 distance.
3. Rewrite every pixel of the region to its palette key.

The result is a label map keyed by palette entry, not by region. Adjacent regions that chose the same
entry therefore become one connected area by construction, with no second merge pass and no extra
paths.

Why: averaging and then snapping keeps one flat fill per area and never emits an off-palette color.
Doing the snap after the merge, rather than quantizing pixels first, is what keeps smooth gradients
from turning into bands and speckle.

## Outline extraction and paths

The vector stage works on one binary mask per used palette entry, not on one mask per region.

1. The mask is every pixel whose label is that entry.
2. `skimage.measure.find_contours` at 0.5 yields its rings. Rings are grouped by containment: an even
   depth starts a polygon, an odd depth is a hole of the polygon that contains it, and a ring inside
   a hole starts a new polygon.
3. Each polygon is simplified with shapely at a tolerance of 0.2% of the long side, preserving
   topology, and made valid if the simplification produced a self-intersection.
4. Rings are written as subpaths of one path, so a shape with holes is one editable object and
   `fill-rule="evenodd"` cuts the holes. Because each color is traced independently, no layer depends
   on the paint order of another.
5. Coordinates are divided by the intake scale factor, so paths land in the original pixel space, and
   rounded to two decimals.
6. Polygons are sorted by area descending, ties broken by centroid, and numbered `key-001`, `key-002`.

Why: per-color masks merge same-color neighbors for free and make holes explicit, which removes any
layer-order rule from the contract. Topology-preserving simplification bounds the number of nodes a
person must edit without deleting small shapes. Sorting by area gives stable ids and puts large forms
first in the layer.

## SVG structure and determinism

The document is a small, predictable tree:

- The root declares `xmlns`, `xmlns:inkscape`, and a `viewBox` plus `width` and `height` in the
  original pixel dimensions.
- One `g` per used palette entry carries `inkscape:groupmode="layer"`, an `inkscape:label` and `id`
  equal to the key, `fill` set to the entry's hex, `fill-rule="evenodd"`, and `stroke="none"`.
- Layers appear in palette-file order. Paths carry only `id` and `d`; they inherit fill and rule from
  the layer, so recoloring an ink is one property edit.
- No timestamps, metadata, fonts, filters, or linked images; UTF-8, LF, two-decimal coordinates, and
  a fixed attribute order.

Why: the layer is the recolor unit and the path is the cleanup unit, which matches the two edits the
tool is built for. Keeping fill on the layer means one edit recolors every shape of that ink. Stable
ids, ordered layers, and fixed formatting make two runs on the same input byte-identical, which is
the property the tests lean on.

## Verification and approval

Verification has two layers because structure and appearance fail differently.

Ten fixtures live under `tests/data/`: a portrait against a simple background, a portrait against a
busy background, an animal, a plant, a landscape, an object, a grayscale image, a transparent PNG, a
BMP input, and a small low-resolution image. Three of them are real images from the intended deck
material — the portrait, the animal, and the object — and the rest are license-clean samples,
synthetic images, or both.

The pytest suite has two layers. The BDD acceptance tests under `tests/test_acceptance_*.py` drive the
Typer application through `CliRunner` and are the contract: each names one scenario with a `Given:` /
`When:` / `Then:` docstring. The lower-level tests under `tests/test_*.py` pin the module behavior that
mutation testing needs and check the structural invariants: well-formed XML, closed paths,
palette-only fills, the layer and id scheme, the shape ceiling, a stable viewBox, determinism across
two runs, and the error paths for an unreadable input, an unsupported format, and an existing output
without `--force`.

Visual approval follows the team's printer pattern, adapted to a vector artifact. `tests/printer/print.py`
runs the CLI over the ten fixtures at `--shapes 30` into `tests/printer/received/`;
`tests/printer/approved/` holds the canonical SVG bytes, and the review page renders before and after
PNGs with `rsvg-convert` for the human. `make print-check` fails on any byte difference,
`make review` publishes the page, and `make approve` copies the accepted files. There are no specs, so
the review has no spec-gap classification; the scenario docstring and the `Scenario and fixtures:`
paragraph in the Red commit are the record. The three real images pass an eyeball gate once before the
baseline is frozen.

The loop that drives these layers is in `.opencode/local-loop.md`: Red, Fail, Green, Approve, Mutation,
Refactor, with skipped acceptance tests as the backlog and no completeness gate. Mutation is
tests-only and scoped to the modules the Green commit changed; Refactor does not re-run it.

Why: invariants catch structural regressions cheaply and deterministically, and the approval baseline
catches the thing the tool exists for — whether the result looks good. A snapshot alone would fail on
every tuning change without saying what broke, and a property test alone cannot notice an ugly
portrait; the BDD docstring keeps the intended behavior readable without a second spec file.

## Packaging and modules

The package is Python 3.10+ with a flit build and a `stencil` console script installed by pipx. The
runtime dependencies are Typer, Pillow, numpy, scikit-image, and shapely; the development
dependencies are pytest, mutmut, `rsvg-convert`, and black. The repository follows the team's
container pattern: a `Dockerfile.dev` that carries the test tools and the SVG rasterizer, a `Makefile`
with `tests`, `acceptance`, `print`, `print-check`, `review`, `approve`, `mutants`, and `format`, and
fixtures under `tests/data/`. The development loop is `.opencode/local-loop.md`; the acceptance tests
live in `tests/test_acceptance_*.py` and the lower-level tests in `tests/test_*.py`.

The modules separate the stages:

- `stencil/cli.py`: parse the invocation, validate the input, run the pipeline, report errors.
- `stencil/palette.py`: load and validate `palette.toml`, expose entry names, hex values, and CIEDE2000
  lookup.
- `stencil/intake.py`: decode, orient, flatten alpha, downscale, and record the scale and dimensions.
- `stencil/segment.py`: SLIC, adjacency, the area floor, and the merge to the budget.
- `stencil/colorize.py`: mean colors and the snap to the palette.
- `stencil/vector.py`: masks, rings, containment, simplification, and coordinate scaling.
- `stencil/svg.py`: the layers, paths, and deterministic serialization.

`cli.py` composes the stages and owns no geometry; every geometry decision is testable without the
command line.

Why: the pipeline is a sequence of transforms over one image, and each transform has a failure mode
that deserves its own test. The packaging choices are the ones the team's other repositories already
use, so installation, tests, and approval feel the same here.

## Decisions and rejected alternatives

- **One fixed palette for every image.** Consistency across a deck is the point of the tool. Rejected:
  deriving colors per image, which drifts slide to slide; a palette flag, which invites inconsistency;
  a user-level palette file, which lets machines diverge.
- **Limit shapes, not colors.** The budget is the visual complexity a person must clean up. Rejected:
  a fixed tone count, which does not control the number of regions; quantizing all pixels to all 29
  entries, which produces bands and speckle.
- **Snap the mean color, then trace per color.** Rejected: quantizing first, which loses edge
  alignment; filling each region with its average, which leaves the palette.
- **Per-color layers with even-odd holes.** Rejected: painter's order by area, which breaks when a
  small region carries a frequently used color; one group per shape, which makes a global recolor a
  chore; a flat document, which loses the recolor unit.
- **Whole frame, no background segmentation.** Rejected: ML cutouts, which add a model and
  nondeterminism; border-connected background collapse, which can eat a full-bleed subject.
  Background tidying belongs to the Inkscape step.
- **Opaque output, alpha composited over white.** Rejected: carrying transparency into the SVG, which
  complicates rendering in PowerPoint and is not needed on a slide.
- **One pipeline, no style presets.** The five style names described one look at different detail
  levels. Rejected: named presets over the shape budget, which promise differences the engine does
  not make; separate algorithms per style, which is a larger project.
- **Superpixels plus region merging.** Rejected: color quantization with connected components, which
  follows palette cells instead of edges; watershed, which needs marker tuning and over-segments;
  OpenCV mean-shift, which needs the same merge pass with a larger dependency.
- **One input per run, derived output, `--force` to replace.** Rejected: batch mode, whose naming and
  error rules are a second interface; silent overwrite, which destroys hand edits; numbered copies,
  which clutter the folder.
- **Structural invariants plus visual approval.** Rejected: eyeball-only, which cannot regress; a
  snapshot-only gate, which is brittle and mute about what changed.
- **A packaged palette with no override.** Rejected: `--palette`, which weakens the single-vocabulary
  guarantee; a palette read from the working directory, which changes behavior by location.
- **Skipped acceptance tests are the backlog; there are no spec files and no completeness gate.** The
  BDD docstring is the contract, and the skipped list is the plan. Rejected: `specs/*.spec.toml`, which
  duplicates the test and needs a second verification tool; a TODO anchor, which adds a second state;
  a release or milestone completeness gate, which turns the backlog into debt and blocks the work it
  is meant to hold.
- **Canonical SVG bytes are the approval baseline; PNG is a derived review view.** Rejected: a PNG
  baseline, which churns with the rasterizer; storing both, which doubles the maintenance; a summary
  report, which is an assertion set by another name.
- **`rsvg-convert` renders the review; Playwright is not used.** Rejected: a browser screenshot, which
  ties a static SVG to a browser version and gains nothing.
- **Ten fixtures at `--shapes 30`.** The non-default budgets stay covered structurally by acceptance
  tests. Rejected: the full fixture-by-budget matrix, which triples the review; synthetic extremes,
  which teach little about the real images.
- **Mutation is tests-only, scoped to the modules the Green commit changed; one survivor per commit;
  Refactor does not re-run it.** Rejected: whole-package mutation per item, which repeats work;
  production fixes inside Mutation, which invalidate the approval; a re-run after Refactor, which
  doubles the slowest phase; survivors as backlog, which makes the claim false.
- **The loop is project-local `/local-*`.** The rules live in `.opencode/local-loop.md`. Rejected:
  global commands, which would leak project-specific rules; one state-driven command, whose state
  detection is brittle; a TODO-driven loop, which duplicates the skipped-test queue.
