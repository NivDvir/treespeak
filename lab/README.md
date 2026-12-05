# lab/ — the Treespeak laboratory

## What the lab is

`lab/` is where the tree's look gets tuned before anything reaches the product page. Its front
door is the **workbench**: the regular viewer's main box (the tree drawing with the file-tree
panel, live from a repo) in the centre, wrapped by toolbars. Each toolbar is one realm of visual
preference; each control in it is one orthogonal argument; moving a control redraws the tree
immediately. The aim: find the most natural, smooth, instinctive way to symbolize a repo of code
as a tree by adjusting independent arguments and watching the impact live.

## The two zones

- `plugin/` is the product: what the marketplace ships (`source: ./plugin`), whole, to any
  repository that installs it. Stdlib Python + git only.
- `lab/` is the laboratory: the workbench and the recorder that compares recipes drawn from it.
  Never shipped, never imported by the product; free to depend on playwright and pytest.

## The workbench

`lab/workbench.py` builds the workbench page from `plugin/server/tree_watch.html` at run time.
It never edits that file. Three changes turn the product page into the workbench:

- the numeric drawing constants' `const` declarations become `let`, so they can be assigned live;
- colours, already CSS tokens, are set on `:root`;
- three functions with buried parameters (`leafJitter`, `drawLeaf`, `fitBox`) get parameterized
  replacements.

At default values the workbench canvas is byte-identical to the product's. `tests/test_workbench.py`
enforces it. Since 0.5.13 the product places each leaf by its technology's habit (and since 0.5.14 draws it as its branded blade), so the jitter
knobs are deltas on the habit's own angle and spread, and `width ratio` reaches only the broad
habit of a technology without a brand. The `lens` blade is the product's own `drawLeaf`, which
measures, with `lab/stability.py`, what a day's work does: one file added to the busiest
directory, the share of leaves moved and limbs turned, and whether relayout is a fixed point. It
draws a known technology as its branded blade (the lens at twice the half-width, in the brand's
colours, with its mark, or the brand's own polygon where it has one) and the rest as the lens; the other seven blades are lab shapes drawn
for every leaf, roles and brands aside.

Two organising layers sit on top of that:

1. Arguments are orthogonal: each control changes one independent thing, with the product's value
   as its default.
2. Controls are grouped into toolbars by the sort of visual preference they belong to (a "realm").

## Realms and arguments

The registry (`lab/workbench/registry.js`) is data, not code — it lists every argument and the
toolbar renders itself from it.

| Realm | Toolbar slot | Arguments |
|---|---|---|
| Habit | left | habit (by technology, broad, needle, paired, frond, scale, droop): the product's own foliage habit, or one habit forced on every leaf for a look |
| Leaf | left | blade (lens, ellipse, needle, drop, oak, heart, maple, serrate), blade by (one, language), length min, length max, width ratio, petiole, gap, jitter base °, jitter spread ° |
| Wood | left | trunk width, branch angle °, tip angle °, tip zone, strand lo, strand hi, strand passes, leaf zone start, leaf zone cap, scale seed |
| Growth | right | written only, leaf cap, warn lines, hotspot dashes, stale dimming |
| Palette | right | theme (system, light, dark) and one colour per token: wood, added, mod, ren, del, flight, frozen, orange, bg, surface, ink, muted, line. The technologies' brand colours live in the page's `BRAND` table, not in tokens |
| Tissue | right | code as tissue, pigment (state, brand), fibres in the wood, cells at close range |
| Merge | right | shift tree past list (on by default, matching the product), leaf in each row, spotlight on hover, tether row to leaf, search |
| Frame | top | fit (right, centre, left), pad, box height vh, panel width %, file tree |
| Touch | top | finger reach px, tap drift px, tip position |

A bottom bar (Recipe) holds Reset, Copy recipe, Apply recipe, Hide toolbars (bare mode shows the
box exactly as the product does), and a count of changed arguments.

## Merge

Five arguments in the Merge realm: `shift tree past list` (`listShift`, default `true`) exposes the
product's `LIST_SHIFT` (0.9.0), which shifts `ox` into the open canvas right of `#treelist` when
mounted without changing `s` or `SCALE_KEPT` (the product also mounts its own `#hi` overlay to
light hover above `--wm`). The other four in `lab/workbench/merge.js` are lab-only, off by default,
each a working hypothesis. At defaults, they add no element and draw nothing, so the bare bench is
still the product byte for byte.

| Argument | What it does |
|---|---|
| `shift tree past list` | The product's `LIST_SHIFT` (on by default): translates `ox` into the open space right of `#treelist` when mounted, leaving scale untouched; turning it off restores the unshifted frame fit. |
| `leaf in each row` | A file row's dot becomes its technology's own leaf, the one the Made-of card draws, faded when the leaf in the drawing is faded and ringed in the git state's colour when it is not frozen; a directory row gets a chip in its limb's wood colour. |
| `spotlight on hover` | Copies the hovered leaf, twig or curved limb (`g.bz`), and the limbs down to the trunk, at full strength onto `#wbm-over` above the watermark. |
| `tether row to leaf` | A thin accent curve from the lit row to the leaf or limb it names, on the same overlay. |
| `search` | A `find` box beside the file-tree button. Typing filters the list to the matching paths, opens their directories (the earlier disclosure state comes back when the box is cleared), drops the canvas to `--wm` and lights the matching leaves at full strength; Enter lights the first match, Escape clears. |

`lab/strategies/merged_list/` records the four together. Known gaps: the tip can sit on the tether's
far end when a row is hovered, and nothing here has been measured against a reader.

## Touch

Touch support graduated into the product, on Niv's word, in `plugin/server/tree_watch.html`
(0.5.9). On any pointer whose type is not `mouse`, the product now does on its own what this realm
used to supply: a tap does what a hover does, showing the tip for the leaf, branch or twig under
the finger; a second tap on the same branch or twig focuses it, the way a click does with a mouse;
a tap on empty ground clears. The bug the lab found is fixed the same way it was diagnosed: the
finger's lift fires `pointerleave` on the canvas, and the product's handler for it used to call
`hover(null)`, wiping the tap before anything was drawn — that handler no longer clears on touch.

What the lab still holds — three arguments, both constants now the product's own:

| Argument | Kind | Default | What it does |
|---|---|---|---|
| `finger reach px` | `global` (`TAP_REACH`) | 12 | The product's own constant, tunable live |
| `tap drift px` | `global` (`TAP_DRIFT`) | 18 | The product's own constant, tunable live |
| `tip position` | `wb` | pointer | Lab-only. `bottom` docks the tip across the foot of the drawing box, out from under the hand. The product always places it beside the pointer, clamped. |

## Argument kinds and adding one

Each argument reaches the drawing one of four ways:

| Kind | Meaning |
|---|---|
| `global` | a numeric drawing constant of the page, assigned directly |
| `css` | a colour token on `:root` |
| `wb` | a workbench value read by a replacement function or applied to the DOM |
| `fn` | a choice among replacement functions (blade shapes) |

Adding an argument is one entry in `registry.js`: `{id, label, kind, min, max, step, def}` (or
`options` / `type:'bool'`), placed in a realm; the toolbar is generated from it.

## Running

```
python3 lab/workbench.py --repo <path>            live, on http://127.0.0.1:<port>  (default port: the repo's viewer port + 10)
python3 lab/workbench.py --repo <path> --static > wb.html     a self-contained page: same knobs, frozen snapshot; opens anywhere, publishable as a Claude artifact for a phone
```

Prerequisite for the live mode: none beyond the product (stdlib). Tests need
`pip install playwright pytest` (`lab/requirements.txt`).

## Recipes and the recorder

Copy recipe gives a JSON of the non-default arguments:

```json
{"constants": {...}, "colors": {"light": {...}, "dark": {...}}, "wb": {...}}
```

Apply recipe takes the same JSON back.

To keep a recipe as a comparison for the record, save it as `lab/strategies/<name>/strategy.json`
with `title`, `hypothesis` and a `"recipe": {...}` key, and run `python3 lab/trial.py` (the
recorder): it renders baseline and every strategy side by side into
`lab/outcomes/<UTC stamp>/index.html` (self-contained; outcomes are gitignored). The older
strategy keys (`constants`, `colors`, `override`) still work.

## The gates

`PLAN.md` holds the stages and their gates; these are the instruments. None of them needs a
browser unless it says so, and none of them touches the product.

| Tool | What it answers |
|---|---|
| `lab/channels.py` | the structural and change channels over the manifests; `--e1`, `--e2`, `--g3 NAME`, `--gatea`, `--gateb`, `--gatec` |
| `lab/ladder.py` | the Stage C ladder: one hue, fixed lightness, chroma steps measured in dE2000; `--recipes`, `--write` |
| `lab/gate_d.py` | the three absence markers by rules written before the run, over the 110 manifests |
| `lab/gate_e.py` | the eight blades rendered and compared at the corpus's canopy scale; `--scale PX`, `--scan` (browser) |
| `lab/gate_f.py` | the scrambled control: `--build DIR` for a sitting, `--dry` to check the harness, `--score FILE` (browser for `--dry`) |
| `lab/gate0.py`, `lab/gate0_web.py` | Gate 0, retired in the form it was sat; kept with its record in `lab/runs/` |
| `lab/bench.py` | what `relayout` costs, phase by phase (browser) |
| `lab/pixeldiff.py` | proof that a page change left the drawing alone, every corpus canvas at three ratios (browser) |
| `lab/browser.py` | what the browser tools share: the corpus, the static page, the launch |
| `lab/fetch_corpus2.py`, `lab/fetch_history.py`, `lab/global_corpus.txt` | the 110 gzipped manifests under `lab/corpus2/` and the dates behind them |

Every gate carries its prediction in its docstring, written before the first run, and the
measured figure goes beside it in `PLAN.md`. Pages and answers land under `lab/outcomes/`,
which git ignores; a sitting worth keeping is saved by hand under `lab/runs/`.

## Graduation

A workbench setting stays a comparison until Niv says otherwise. Graduating means porting the
values (or the replacement function) into `plugin/server/tree_watch.html` as an ordinary product
change with a version bump in `plugin/.claude-plugin/plugin.json` — never wiring `lab/` into the
product.

## Tissue

A working hypothesis (`lab/strategies/tissue/strategy.json`), off by default: the code is the plant's material
instead of a label on it. Nothing is written on the drawing.

| Plant | Code | Law |
|---|---|---|
| Secondary vein | a block: a line with deeper-indented lines under it | where it leaves the midrib is where the block starts in the file; its reach and weight grow with the block's length; sides alternate in file order |
| Veinlet | a block inside a block, two levels down | same law, on its parent vein |
| Cell | a line | the blade holds as many cells as the file has lines (capped at 2,500), drawn from 150 px of leaf |
| Fibre | a file | a limb shows as many fibres as it carries files, as far as its width resolves |
| Coloured fibre | a file changed since the start date | in its state's colour, in every limb from its leaf to the trunk |
| Vein, petiole and wood colour | the technology's brand colour | one colour runs from the limb into the leaf |
| Blade pigment | the technology's brand | the product's own brand colours, two-tone brands split along the midrib; `state` paints the blade by git state, pulled halfway to chlorophyll, instead |
| Variegation | the brand's letters or mark | the product's own mark at its own size and threshold, sampled cell by cell: a cell inside the mark takes its pigment, so the mark is made of the blade's cells, under the veins and the light |
| Margin | git state | the product's outline, in the state's colour |
| Blade shape | role and brand | the product's own: half leaf for a header, toothed for a test, the brand's polygon where it has one |
| Pale blade | untouched, or stale | the product's fade, over an opaque ground so the limb does not show through |
| Browned outer rim | over `warn lines` | replaces the red rim |
| Root | a dependency manifest (`package.json`, `requirements*.txt`, `pyproject.toml`, `go.mod`, `Cargo.toml` and the like) | one root per manifest, up to eight, sides alternating in path order; reach grows with its lines; a changed one carries its state's colour along its spine |
| Beaded outer rim | hotspot | replaces the orange dashes |

`lab/workbench.py` reads the nesting from the working tree (`blocks`, indentation only, any language) and serves it
at `/outline`, or inlines it with `--static`. A corpus snapshot has no text, so its veins are a function of the line
count alone. The tree's build is drawn, not laid out: every limb keeps the two ends the layout gave it and bends between them,
leaving its parent along the parent's line; a limb narrows to its widest child, the trunk flares at the base, and
the leaves on a limb move with its bend. `segd` follows the bend so a limb is hit where it is drawn. The stability
measured by `lab/stability.py` holds, since the ends are the layout's. The strategy's recipe adds a wider trunk
(`trunk width` 30), which is a layout argument like any other on the bench. Light comes from the upper left; one blurred pass casts the shadow.

Not done: the hover's accent line still runs straight between a limb's ends, a root cannot be hovered, and nothing
here is measured against a reader.
