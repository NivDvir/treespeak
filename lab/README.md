# lab/ — the-growing-tree laboratory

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
enforces it.

Two organising layers sit on top of that:

1. Arguments are orthogonal: each control changes one independent thing, with the product's value
   as its default.
2. Controls are grouped into toolbars by the sort of visual preference they belong to (a "realm").

## Realms and arguments

The registry (`lab/workbench/registry.js`) is data, not code — it lists every argument and the
toolbar renders itself from it.

| Realm | Toolbar slot | Arguments |
|---|---|---|
| Leaf | left | blade (lens, ellipse, needle, drop), length min, length max, width ratio, petiole, gap, jitter base °, jitter spread ° |
| Wood | left | trunk width, branch angle °, tip angle °, tip zone, strand lo, strand hi, strand passes, leaf zone start, leaf zone cap, scale seed |
| Growth | right | written only, leaf cap, warn lines, hotspot dashes, stale dimming |
| Palette | right | theme (system, light, dark) and one colour per token: wood, added, mod, ren, del, flight, frozen, orange, bg, surface, ink, muted, line |
| Frame | top | fit (right, centre, left), pad, box height vh, panel width %, file tree |
| Touch | top | tap reveals, tip position, finger reach px |

A bottom bar (Recipe) holds Reset, Copy recipe, Apply recipe, Hide toolbars (bare mode shows the
box exactly as the product does), and a count of changed arguments.

## Touch

The product's drawing is unusable on a phone: hover is the only way to see a file name or focus a
directory, and touch has no hover. Measured on a 412x915 touch viewport against the product page:
tapping a leaf shows nothing (no tooltip, no name) and tapping a branch shows nothing (no focus).
The root cause, verified by instrumenting the page: a tap does reach the canvas and `hitTest` does
return the right leaf, but the moment the finger lifts the browser fires `pointerleave` on the
canvas, and the product's handler for it calls `hover(null)`, which wipes the result — on touch
there is no meaningful "leaving" the element.

Touch is the one realm whose defaults are not the product's. On a phone the product's behaviour is
that nothing happens at all, so a lab that opens that way cannot be used on the device the question
is about. `tap reveals` therefore starts on; turn it off to compare against the product. None of
this touches the canvas, so the drawing is still byte-identical.

| Argument | Values | Default | What it does |
|---|---|---|---|
| `tap reveals` | on / off | **on** | A tap does what a hover does: shows the tip for the leaf, branch or twig under the finger. A second tap on the same branch or twig focuses it, the way a click does with a mouse. A tap on empty ground clears. While it is on, `pointerleave` no longer clears the tip. |
| `tip position` | pointer / bottom | pointer |
| `tip opacity` | 0.5 to 1 | 0.88 | How solid the tip's background is, over a blur. At 1 it is the product's opaque surface. The tip is also clamped inside the drawing box and capped to its width: the product flips it to the pointer's left when it would overrun the right edge but never clamps, so on a phone a 300px tip walked off the left. |
| `tap drift px` | 4 to 40 | 18 | How far the finger may roll between touch and lift and still count as a tap. The product calls anything over 4px a drag, which is a mouse's steadiness, not a pressed fingertip's. | Where the tip sits after a tap. `bottom` docks it across the foot of the drawing box, out from under the hand; `pointer` leaves the product's placement, beside the finger. |
| `finger reach px` | 0 to 24 | 12 | Extra hit radius, applied only while resolving a tap. The product's hit test reaches 6 css pixels, which is a mouse cursor's precision; a fingertip needs more. Mouse hovering is never affected. |

Verified on a 412x915 touch viewport: with `tap reveals` on, tapping a leaf shows its name, tapping
a branch shows it and tapping again focuses it, tapping empty ground clears, and mouse hovering
still behaves exactly as before.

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

## Graduation

A workbench setting stays a comparison until Niv says otherwise. Graduating means porting the
values (or the replacement function) into `plugin/server/tree_watch.html` as an ordinary product
change with a version bump in `plugin/.claude-plugin/plugin.json` — never wiring `lab/` into the
product.
