# Backdrop prototype

Treespeak's drawing as the window backdrop of the Claude desktop app (Code tab, local sessions), as a mod, drawn with no browser.

## The pipeline

Each session refreshes the scene of the repository it runs in:

1. `scene.py snap <cwd>` reads the repository and prints `{root, id, dir, page_sha, placement, snapshot}`: the snapshot is what `Tree.snapshot()` gives the page with its files sorted by path (the product lists them in a set's order, new in every process, and the draw list follows that order: measured 2026-11-27 on this repository, three orders gave three draw lists at most 0.064% of inked pixels apart, and the sorted list gives one), `dir` is `~/.treespeak/<repo-id>/backdrop`, `placement` is what the last draw kept there. It writes nothing anywhere: a growth start is taken from the config, `.treespeak.json`, or the `start` file the viewer already remembered, else the current time, which is written nowhere; git takes no optional lock. It exits 3, printing nothing, outside a git repository and for a repository named `serilog` or with a `serilog` remote.
2. The drawn list is made by `hooks/page.gen.ts`: the product page's script run whole and unchanged against an inert stand-in for the browser, then `drawBase` into the `SvgCtx` recorder, the same sequence `capture.py` runs in Chromium (`receive`, which lays out, then `drawBase`). The layout's placement (the fan order cache, the kept scale and, since 1.0.0, the trunk's kept horizontal place `OX_KEPT`, which live only in page memory in the viewer; a `placement.json` without the last draws as if it were unset) is handed in before `receive` and read back after it, so a day's work moves the backdrop as little as it moves the live page. Where deno answers (`deno`, then `/opt/homebrew/bin/deno`, `/usr/local/bin/deno`, `~/.deno/bin/deno`), the mod runs `deno run draw.mjs - -`, no permission flag needed, and hands its output to `store` as it is; otherwise, or when that step fails or prints nothing, it calls `scene()` in its own engine. deno comes first because its V8 drew every snapshot measured exactly as Chromium does and the app's engine did not (below).
3. `scene.py store <dir>` packs the drawn list with `capture.py`'s own functions at `--center 0.9`, as one layer reduced without loss, runs its `check`, and writes `scene.svg` and `placement.json` atomically only when the scene passes, fits (below), and differs from the one there. A scene that does not fit lossless is packed again lean (`lean_drops`: the lines inside an organ go, visibly: leaf veins disappear); one that does not fit lean either goes on to the coarser tiers (below, Tiers), and one that fits none is refused, with the limit it breaks and the count. The printed report carries `"lean": true` when the written scene is lean (not `placement.json`, which is handed back to the drawer). `--no-lean` refuses instead of going lean or coarser. `capture.py --install FILE` writes the same bytes in the same order for a scene that fits at `full`; it has no coarser tier and refuses the rest.

Python is looked for as `python3`, then `/opt/homebrew/bin/python3`, `/usr/local/bin/python3`, `/usr/bin/python3`; with none there is one toast and nothing to draw. A `snap` that exits 3 draws nothing silently; any other failure toasts once and is not retried that session.

The mod shows the scene of this session once its refresh lands; until then it shows the scene the previous session of the same folder left, and the app's own backdrop before any exists. A prompt starts another refresh when the last one finished more than ten minutes ago. Nothing on the session's start or the prompt's path waits for a refresh.

`mod/scene.svg` is the scene the mod on `main` before 0.2.0 read; this version never reads it.

## Tiers

A scene too large for the app is not given up at once. `store` tries three tiers in order and writes the first that passes `capture.check`, by the same count and the same 131,072 limit; a coarser tier is tried only for a scene refused for being over the app's limits and nothing else; the report names it in `"tier"`. The tiers are in `tiers.py`.

- `full`: the drawing as drawn, lossless, else lean, as described above. Used whenever it fits.
- `pixel`: the lean drawing with every path coordinate and every translation rounded to a whole pixel, rotations to whole degrees and the rest of a matrix to 3 decimals. Leaves and limbs can shift by up to half a pixel and turn by up to half a degree; no item is dropped. Used when `full` does not fit.
- `coarse`: `pixel`, and inside each leaf that carries no letters the parts drawn under a clip are left out: the second colour of a two-coloured brand and the veil over a leaf. A leaf with letters is left whole. Leaves keep their outline, body and state marks. Used when `pixel` does not fit.

`coarse` was chosen on 2026-12-19 from five levels shown side by side; `pixel` is the step before it, so a scene that fits with nothing left out keeps both colours. A repository of 504 files measured 209,683 characters at `full`, 139,819 at `pixel` and 120,403 at `coarse`, so it draws at `coarse`; this repository with 12 files marked modified measured 131,300, 99,868 and 76,882, so it draws at `pixel`. A repository over the limit even at `coarse` still draws nothing new, as before; django and react are that size. `--no-lean` tries `full` only. The tier is chosen afresh on every refresh, so a repository near a boundary can change look as it is edited.

## Files

- `svg_ctx.js` is a recording `CanvasRenderingContext2D`. It turns the product's own `drawBase` calls into a draw list and SVG, so the page is never changed. A draw under a rotation keeps its transform, because Chromium rasterises a thin stroke under a rotation heavier than the same stroke in device coordinates. Colours are normalised as Chromium's canvas serialises them, through a canvas where there is a document and by the same rules without one.
- `build.py` writes `mod/hooks/page.gen.ts` from `plugin/server/tree_watch.html` and `svg_ctx.js`; the page's colour tokens are read from its own CSS, light from `:root`, dark from the `prefers-color-scheme: dark` block. `Path2D` is stood in for by the recorder's `SvgPath`, as `capture.py` swaps it in, and the inert context the page's own canvas gets answers gradients and `measureText`. The file carries the page's sha1, and the mod refuses to draw (one toast) when `scene.py` reports another. `--check` fails when the committed file is not what a fresh build makes; `--globals` runs the page under node and lists every name it reaches outside itself, which must all be stood in for.
- `draw.mjs` runs the draw under deno (the mod's drawer, stdin to stdout) or node (files, with timings).
- `engine.py` draws snapshots with `scene()` inside the app's own engine, through `claude plugin test` on a temporary copy of the mod, for the tests and the table below.
- `capture.py` loads the page in headless Chromium, records the drawing and packs it without loss: one class per style in a single `<style>`, single-quoted attributes, a fill and the stroke of the same path in one element, relative path data, rotated draws inside their own transform groups. The limit is 131,072 characters, counted as the escaped string the app receives (quotes count twice). A scene over 90,000 (`--budget`) is split into contiguous runs in paint order, `scene-1.svg`, `scene-2.svg`, ..., each a full SVG with the same viewBox; a path too long for any layer is cut at its subpath starts. Each layer is then reduced without loss by the steps in `capture.LOSSLESS`, in order: identical clipPaths written once, a rim stroke and the fill of the same path as one path with `paint-order: stroke`, identical leaf transform-groups defined once and drawn through `<use transform>`, path data written twice or more defined once and drawn through `<use>` (inside clipPaths too), shorter numbers and colours, base-36 ids, and `centered()`'s wrapper folded into one `<g>` (tag depth 7 to 5) where the drawing fills the stage, so the outer `<svg>` clips what the inner one did; a drawing whose trunk is kept off the centre keeps the wrapper. `noprefix` (class `z-a` as `a`) is built and left out of `LOSSLESS`. It reports how far the packed layers, composited in order, are from the canvas, on alpha alone and on alpha or premultiplied colour. It takes a repository, a corpus name, or a snapshot file.

## Rebuild

After any change to `plugin/server/tree_watch.html` or `svg_ctx.js`:

    python3 lab/backdrop/build.py
    python3 -m pytest -q tests/test_backdrop.py

Try it:

    claude --plugin-dir lab/backdrop/mod

The scene is drawn in the dark scheme, as `capture.py` draws it by default and as the mod always drew it.

## Measured in the desktop app

2026-11-27, Claude Code 2.1.331, with a probe since removed from the mod:

- One `Svg` as the whole answer draws, at device resolution (0.5-unit hairlines stay apart).
- Two `Svg`s in one answer, in a `Box` with an absolute `Box`, in a `Box` in flow, or as a bare fragment, draw nothing, with no reason shown in a `CLAUDE_CODE_PLUGIN_DIRS` session; `claude plugin test` accepts all of them, so only the app tells. Layers are out: a repository whose packed scene exceeds 131,072 escaped characters has no full-fidelity backdrop.
- The packed scene draws: classes in `<style>` and hyphenated ids are accepted. This repository at 0.9.0 (`--light --center 0.9 --budget 131072`): 112,421 escaped characters, 0.96% of inked pixels differ from the canvas on alpha or colour, no path dropped (0.8.0 was 86,487 escaped characters, 0.81%).
- A split pane does not ask for a backdrop; a session shown full-size does.

Measured at 1.0.0 (2026-12-06, headless, not yet in the app): the page now paints organs from `Path2D` objects and lights the bark with gradients, so the recorder carries a `SvgPath` that `capture.py` swaps in for `Path2D`, and flattens a gradient to its middle stop. This repository, light: 240,000 escaped characters in three layers, 3.3% of inked pixels differ on alpha or colour (the flattened bark). It no longer fits one `Svg`. `--lean` drops the lines inside an organ and the halo round an untouched one: 184,000, still over. `--focus <directory>` draws one directory: `plugin` is 18,000 at 2.1%, `lab` with `--lean` 103,000 at 10%.

### The app's limits for one `Svg`

From the app's mod-authoring notes, Claude Code 2.1.349:

- L1. The source is at most 131,072 characters.
- L2. Where the scene shows still, the desktop app writes the markup out again and leaves the scene out if that passes 131,072 characters: tags spelled out (`<rect/>` as `<rect></rect>`), CSS spelled out (`#f00` as `rgb(255, 0, 0)`).
- L3. Not drawn past 128 levels of tags, or past 256 patterns, masks, clip paths and markers together.
- L4. Tag depth times links cannot pass 4,096, links being those four plus `<use>` tags, or the ids if there are fewer.
- L5. Every attribute value quoted; `url()` and `href` only to a local `#fragment`.

Measured 2026-12-19 with headless `claude plugin test`, Claude Code 2.1.353: the engine counts the raw source, 131,072 characters drew and 131,073 were refused, and a scene of 119,990 raw characters (about 141,000 escaped) drew. How the desktop app counts its rewritten copy, raw or escaped, rests on one sighting (below). `capture.check` still asks the most conservative of the plausible counts: the source escaped (`capture.escaped`, quotes and backslashes counted twice) at most 131,072, and the rewritten copy escaped at most 131,072. The rewritten copy is `capture.rewritten`, a model in the standard library of what Chromium gives (DOMParser as `image/svg+xml`, imported into an HTML document, each `<style>` text replaced by its rules' `cssText` joined with nothing, `outerHTML`); it equals Chromium's text character for character on all seven scenes below, lossless and lean. Switching the rewritten count to raw is the one line `REWRITTEN_COUNT = len`. The same headless engine drew every construct the reduction writes (`<use>` of a path, `<use>` inside a clipPath, a `<g id>` used through `<use transform>`, `paint-order: stroke` in a class rule, `#rgb` colours, the folded wrapper, a class name without a hyphen), and it drew a scene with 257 clipPaths and one with depth times links over 4,096: it does not enforce L3 and L4, so `check` is their only guard.

`<use>`, `paint-order` and the folded wrapper are measured in Chromium (0 differing pixels against the unreduced scene, every scene below) and by the app's stated rules; and they were seen drawn in the desktop app on 2026-12-19 (Claude.app 19.46022.0, each scene copied over the installed 0.1.0 mod's `scene.svg` and looked at): this repository's lean scene at `0647168`, with all three in it (rewritten 128,022 escaped, 122,372 raw), and express's lossless scene (rewritten 131,494 escaped, 125,889 raw). The second is over 131,072 on the escaped count and under it on the raw one, so the app does not hold the rewritten copy to 131,072 escaped characters. That is one scene, 422 characters over; `REWRITTEN_COUNT` stays `escaped` until a scene further over is seen drawn.

### Sizes at 1.0.2

Measured 2026-12-19, headless, each scene drawn by deno and packed as `store` packs it, dark, `--center 0.9`, one layer. Characters are escaped unless marked raw; "rewritten" is the copy L2 counts, for the lossless or lean scene the store picks (for a refused scene, the lean one).

    scene      unreduced   lossless    lean        rewritten   rewritten raw   store picks   fits   binding limit
    django     7,442,296   2,336,568   2,125,858   2,381,236   2,272,650       refused       no     L1 (and L2, L3: 916 clip paths, L4: 17,210)
    express      249,328     116,856     106,459     118,782     113,933       lean          yes    L2 for lossless: 131,494 escaped (125,889 raw)
    flask        272,230     136,588     122,544     139,146     132,640       pixel         yes    L2 for lean: 139,146 escaped; 105,067 at pixel
    gin          155,769      80,803      73,132      91,142      87,402       lossless      yes    none
    react      7,012,680   1,733,534   1,627,910   1,839,359   1,745,566       refused       no     L1 (and L2, L3: 1,088 clip paths, L4: 16,375)
    requests     139,964      69,257      62,658      79,832      76,119       lossless      yes    none
    this-repo    229,516     121,103     112,103     127,772     122,148       lean          yes    L2 for lossless: 138,786 escaped (132,606 raw)

Every scene that fits has tag depth 5, or 7 where the wrapper is kept (express, one pixel off the centre), and depth times links at most 1,505. Express would fit lossless if the desktop counts its rewritten copy raw; this repository would not either way. With `noprefix` added, express fits lossless on the conservative count (129,590), and this repository's lossless scene rewrites to 136,218 escaped and 130,038 raw: it would fit a raw count only, with 1,034 characters to spare. Flask, react and django do not fit at `full`, lossless or lean. Flask measures 105,067 at `pixel` and is stored there. React and django fit no tier (1,311,894 and 1,513,273 at `coarse`), so the store writes no `scene.svg` for them, and the mod draws nothing new: a repository with no earlier scene keeps the app's own backdrop, one with a scene stored by an earlier version keeps that stale scene. At `0647168` this repository (262 files) measures a little above its row: lean 112,314, rewritten 128,022 escaped and 122,372 raw, which leaves 3,050 characters on the escaped count. With 11 more files marked modified the lean scene still fits (130,865) and with 12 it does not (131,300); on a raw count 20 fit (127,911) and 40 do not (133,094). Rounding coordinates further would shrink every scene, but integer coordinates move 14 to 30% of inked pixels; they are used only at the `pixel` and `coarse` tiers, for a scene that does not fit otherwise.

## Where the draw differs from Chromium's

The layout runs on `Math.sin`, `Math.cos` and their kin, whose last bit is the engine's own, and the layout amplifies a last bit into a visible move. `tests/test_backdrop.py` holds deno (2.7, V8 14.6) to Chromium 145's draw list on all six corpus snapshots and this repository's, cold and warm, and reports node (25, V8 14.1), which differs on django and react and on others depending on the snapshot. `python3 lab/backdrop/engine.py` draws the same snapshots in the app's engine and gives, 2026-12-19, Claude Code 2.1.353, product 1.0.2, with the share of inked pixels differing on alpha or colour from Chromium's canvas where the list differs; no snapshot is drawn as Chromium draws it:

    snapshot   cold                     warm
    django     not equal 5.60%          not equal 4.08%
    express    not equal 16.22%         not equal 22.92%
    flask      not equal 13.45%         not equal 13.67%
    gin        not equal 82.43%         not equal 83.12%
    react      not equal 12.38%         not equal 13.60%
    requests   not equal 17.10%         not equal 16.60%
    this-repo  not equal 13.46%         not equal 13.51%
