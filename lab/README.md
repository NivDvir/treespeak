# lab/ — the-growing-tree laboratory

## What this is

`lab/` is where different ways of drawing the tree get tried: colours, figure
properties (leaf width, trunk width, branch lengths, ...), and drawing
functions. Each attempt is a strategy; `trial.py` renders every strategy
against the same repo, side by side, so the results can be compared before
anything reaches the product page. `lab/` is never shipped and never imported
by the product.

## The two zones

- `plugin/` is the product: what the local marketplace ships, whole, to any
  repository that installs it. Stdlib Python + git only.
- `lab/` is the laboratory: strategies and the trials that render them, free
  to depend on playwright and pytest. A strategy never edits
  `plugin/server/tree_watch.html` — `trial.py` overlays it on a copy.

## Layout

```
lab/
  README.md
  requirements.txt          playwright and pytest, the lab's own dependencies
  trial.py                  the runner
  strategies/<name>/strategy.json      one folder per strategy
  strategies/<name>/override.js        optional, when the strategy replaces a drawing function
  outcomes/<UTC stamp>/     generated: <name>.html pages, <name>__<W>x<H>__<theme>.png renders, index.html outcome view
```

## Running a trial

```
python3 lab/trial.py [--repo PATH] [--strategy NAME ...] [--viewports 1280x900,412x915] [--themes light,dark] [--out DIR]
```

| Flag | Default |
|---|---|
| `--repo` | the current repo |
| `--strategy` | every strategy |
| `--viewports` | `1280x900,412x915` |
| `--themes` | `light,dark` |
| `--out` | `lab/outcomes/<UTC YYYYMMDD-HHMMSS>/` |

`baseline` (the untouched product drawing) is always rendered first, alongside
whichever strategies were asked for.

Outcomes land under `lab/outcomes/<stamp>/`: one `<name>.html` page and one
`<name>__<W>x<H>__<theme>.png` render per strategy/viewport/theme, plus an
`index.html` outcome view. **`index.html` is the thing to look at** — it is
self-contained (images embedded), so it can be opened anywhere or published
as a Claude artifact to view on a phone.

Prerequisite: `pip install playwright` and a Chromium Playwright can launch.

## Adding a strategy

A strategy is a folder under `lab/strategies/<name>/`:

```
lab/strategies/<name>/strategy.json      required
lab/strategies/<name>/override.js        optional
```

`strategy.json` fields:

| Field | Required | Meaning |
|---|---|---|
| `title` | yes | short name for the strategy |
| `hypothesis` | yes | what the change is expected to do to the reading of the tree |
| `constants` | no | numeric drawing constants to replace, by text substitution |
| `colors` | no | CSS custom properties to override, per theme |
| `override` | no | path to a JS file appended after the page script |

Example:

```json
{"title": "Broad leaves",
 "hypothesis": "Wider leaves read as foliage rather than needles, so a repo looks lush instead of bare.",
 "constants": {"LEAF_WID_RATIO": 0.6, "LEAF_LEN_MAX": 40},
 "colors": {"light": {"wood": "#7a5a3a"}, "dark": {"wood": "#c49a6c"}},
 "override": "override.js"}
```

There are three kinds of override, and a strategy can combine any of them:

| Kind | Changes | How |
|---|---|---|
| `constants` | numeric drawing constants declared in `tree_watch.html` | replaced by text substitution before the page loads; a name that is not a numeric literal in the page fails the trial loudly |
| `colors` | palette | appended as `:root` overrides, per theme |
| `override.js` | drawing functions themselves | a JS file appended after the page script; may reassign top-level drawing functions; **must end with `relayout();`** |

Overridable constants — 16 names, each must appear in `tree_watch.html` as a
numeric literal:

`GOLDEN_DEG`, `LEAF_CAP`, `WARN_LINES`, `LEAF_LEN_MIN`, `LEAF_LEN_MAX`,
`LEAF_WID_RATIO`, `LEAF_GAP_MIN`, `LEAF_ZONE_START`, `LEAF_ZONE_CAP`,
`PETIOLE_LEN`, `SCALE_SEED`, `LEN_LO`, `LEN_HI`, `LEN_PASSES`, `TIP_ZONE`,
`TRUNK_W`.

Colour keys are CSS custom property names without the `--` prefix: `bg`,
`surface`, `ink`, `muted`, `line`, `wood`, `orange`, `frozen`, `added`, `mod`,
`ren`, `del`, `flight`.

Seed strategies shipped: `broad_leaves`, `slender_trunk`, `warm_palette`,
`round_leaves` (the last one uses `override.js`).

## How a strategy graduates into the product

A strategy stays a comparison until Niv says otherwise. Graduating one means
hand-porting its constants, colours, or drawing functions into
`plugin/server/tree_watch.html` as an ordinary product change — with a
version bump in `plugin/.claude-plugin/plugin.json` — never wiring `lab/`
into the product itself.
