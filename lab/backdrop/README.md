# Backdrop prototype

Treespeak's drawing as the window backdrop of the Claude desktop app (Code tab, local sessions), as a mod, drawn with no browser.

## The pipeline

Each session refreshes the scene of the repository it runs in:

1. `scene.py snap <cwd>` reads the repository and prints `{root, id, dir, page_sha, placement, snapshot}`: the snapshot is what `Tree.snapshot()` gives the page with its files sorted by path (the product lists them in a set's order, new in every process, and the draw list follows that order: measured 2026-11-27 on this repository, three orders gave three draw lists at most 0.064% of inked pixels apart, and the sorted list gives one), `dir` is `~/.treespeak/<repo-id>/backdrop`, `placement` is what the last draw kept there. It writes nothing anywhere: a growth start is taken from the config, `.treespeak.json`, or the `start` file the viewer already remembered, else the current time, which is written nowhere; git takes no optional lock. It exits 3, printing nothing, outside a git repository and for a repository named `serilog` or with a `serilog` remote.
2. The drawn list is made by `hooks/page.gen.ts`: the product page's script run whole and unchanged against an inert stand-in for the browser, then `drawBase` into the `SvgCtx` recorder, the same sequence `capture.py` runs in Chromium (`receive`, which lays out, then `drawBase`). The layout's placement (the fan order cache, the kept scale and, since 1.0.0, the trunk's kept horizontal place `OX_KEPT`, which live only in page memory in the viewer; a `placement.json` without the last draws as if it were unset) is handed in before `receive` and read back after it, so a day's work moves the backdrop as little as it moves the live page. Where deno answers (`deno`, then `/opt/homebrew/bin/deno`, `/usr/local/bin/deno`, `~/.deno/bin/deno`), the mod runs `deno run draw.mjs - -`, no permission flag needed, and hands its output to `store` as it is; otherwise, or when that step fails or prints nothing, it calls `scene()` in its own engine. deno comes first because its V8 drew every snapshot measured exactly as Chromium does and the app's engine did not (below).
3. `scene.py store <dir>` packs the drawn list with `capture.py`'s own functions at `--center 0.9`, as one layer, runs its `check`, and writes `scene.svg` and `placement.json` atomically only when the scene passes, fits the app's 131,072 escaped characters, and differs from the one there.

Python is looked for as `python3`, then `/opt/homebrew/bin/python3`, `/usr/local/bin/python3`, `/usr/bin/python3`; with none there is one toast and nothing to draw. A `snap` that exits 3 draws nothing silently; any other failure toasts once and is not retried that session.

The mod shows the scene of this session once its refresh lands; until then it shows the scene the previous session of the same folder left, and the app's own backdrop before any exists. A prompt starts another refresh when the last one finished more than ten minutes ago. Nothing on the session's start or the prompt's path waits for a refresh.

`mod/scene.svg` is the scene the mod on `main` before 0.2.0 read; this version never reads it.

## Files

- `svg_ctx.js` is a recording `CanvasRenderingContext2D`. It turns the product's own `drawBase` calls into a draw list and SVG, so the page is never changed. A draw under a rotation keeps its transform, because Chromium rasterises a thin stroke under a rotation heavier than the same stroke in device coordinates. Colours are normalised as Chromium's canvas serialises them, through a canvas where there is a document and by the same rules without one.
- `build.py` writes `mod/hooks/page.gen.ts` from `plugin/server/tree_watch.html` and `svg_ctx.js`; the page's colour tokens are read from its own CSS, light from `:root`, dark from the `prefers-color-scheme: dark` block. `Path2D` is stood in for by the recorder's `SvgPath`, as `capture.py` swaps it in, and the inert context the page's own canvas gets answers gradients and `measureText`. The file carries the page's sha1, and the mod refuses to draw (one toast) when `scene.py` reports another. `--check` fails when the committed file is not what a fresh build makes; `--globals` runs the page under node and lists every name it reaches outside itself, which must all be stood in for.
- `draw.mjs` runs the draw under deno (the mod's drawer, stdin to stdout) or node (files, with timings).
- `engine.py` draws snapshots with `scene()` inside the app's own engine, through `claude plugin test` on a temporary copy of the mod, for the tests and the table below.
- `capture.py` loads the page in headless Chromium, records the drawing and packs it without loss: one class per style in a single `<style>`, single-quoted attributes, a fill and the stroke of the same path in one element, relative path data, rotated draws inside their own transform groups. The limit is 131,072 characters, counted as the escaped string the app receives (quotes count twice). A scene over 90,000 (`--budget`) is split into contiguous runs in paint order, `scene-1.svg`, `scene-2.svg`, ..., each a full SVG with the same viewBox; a path too long for any layer is cut at its subpath starts. It reports how far the packed layers, composited in order, are from the canvas, on alpha alone and on alpha or premultiplied colour. It takes a repository, a corpus name, or a snapshot file.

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

Measured at 1.0.2 (2026-12-19, headless): each scene packed as `store` packs it, dark, `--center 0.9`, budget 131,072, in escaped characters and layers: django 7,514,690 in 58, express 250,616 in 2, flask 274,817 in 3, gin 157,095 in 2, react 7,088,574 in 55, requests 141,021 in 2, this repository 230,116 in 2. None fits one `Svg`, so the browser-free `store` refuses every one of them, this repository included, writes no `scene.svg`, and for a refused scene the mod draws nothing, silently: a repository with no earlier scene keeps the app's own backdrop, and one with a scene stored by an earlier version keeps that stale scene.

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
