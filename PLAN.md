<!-- The live plan. KNOWLEDGE_BASE.md holds the external evidence this project draws on;
     this holds the project's own measurements, its gates, and the decisions taken on them.
     Every gate verdict here was run in lab/, and a claim without a measurement behind it does
     not belong in the settled table. Started 2026-09-14, current as of 2026-12-05. -->

# Treespeak — strategy and staged plan (2026-09-14)

## Where things stand (2026-12-05)

The product moves to **0.9.0** (on top of 0.8.6 on `main`), lifting the 0.8.0 look freeze on Niv's
word for the six-part botanical-brand and list-shift hybridization (Stage E, ninth word) and
restarting the Gate F′ exposure clock at 0.9.0 once merged and installed.

2026-12-06: the product is **1.0.0**. On Niv's word the drawing was rewritten to
`docs/technobotanical_drawing_methodology.md`, which is its specification from here on (ruling in
`CLAUDE.md`). The look is frozen at 1.0.0, and the Gate F′ exposure clock restarts from zero once
1.0.0 is installed. The table below is the 0.9.0 state it was built on.

| item | state |
|---|---|
| product | 0.9.0: tangential curved limbs (`g.bz`), root flare and collar narrowing, living hierarchical bark, bowed polygon brand blades with midribs, marks under veins, opaque matte untouched leaves, curved forward-swept test serrations inside smooth warning/hotspot hulls, horizontal `ox` shift beside `#treelist` and a full-strength `#hi` hover overlay; on top of 0.8.6's halo-free PNG export and 0.8.0's `since` presets and compact `tree_snapshot` |
| PR 5, Merge | `listShift` (`shift tree past list`, default `true`) and `#hi` hover overlay now in the product (0.9.0), `tether` too (0.9.2); `rowLeaf`, `spotlight` and `search` stay in the lab, off by default, not yet measured against a reader |
| Tissue | lab only, merged 2026-11-24 (PR 6): the code as the plant's own material; reads `HITS.bent` from 0.9.0 without double-shifting leaves; not measured for drift or speed |
| Gates | 0 void and retired; A failed; B unfailable as written; C failed and needs a ruling; D passed in the lab; E resolved as habit and brand (re-verified at 0.9.0); **F′ built and dry-checked, clock restarted at 0.9.0** |
| tests | 248 tests total; `.github/workflows/tests.yml` runs the full suite (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers` + `~/.treespeak/venv`) and fails on any skipped test; on macOS, Playwright browser suites run via `lab.browser.CHROMIUM` |
| CI | `.github/workflows/tests.yml` runs the tests on push to `main`, on every pull request and by hand (`workflow_dispatch`); `.github/workflows/treespeak.yml` runs this repository's own action (`uses: ./`, `since: config`) on every pull request |

`python3 lab/gate_f.py --dry` ran on 0.7.0 before PR 4 merged: twelve answers, VOID by design, as
predicted. The scramble of this repository moves 86% of its 194 files' substance across a
directory.

## The look is frozen (Niv's word, 2026-11-25; restarted at 0.9.0 on 2026-12-05 and at 1.0.0 on 2026-12-06)

**Why.** Gate F′ asks whether a break in a drawing Niv has learned feels wrong. Learning needs
weeks against a drawing that holds still. Since 0.5.12 the look changed every few days, so the
learning clock never ran long enough. The freeze is what lets it run.

**When.** First set on 2026-11-25 at 0.8.0, lifted and re-frozen at **0.9.0** on 2026-12-05 on Niv's
word before Gate F′ had been sat. Exposure day 1 is the first working day after Niv installs 0.9.0
(`claude plugin marketplace update treespeak-marketplace && claude plugin update
treespeak@treespeak-marketplace`) with the recaptured 0.9.0 backdrop (`lab/backdrop/mod/scene.svg`).
The earliest sitting is three weeks after the new day 1 (and at least 15 logged days). Lifting the
freeze again before the sitting restarts the exposure clock from zero.

**What is frozen**, for this repository's drawing:

- `plugin/server/tree_watch.html`: layout, colours, geometry, marks, interaction.
- In `treespeak.py`: which files enter the drawing, how lines are counted, and how git state
  and growth are measured.
- This repository's `.treespeak.json` and its growth start or `since`, once set on day 0.

**The test.** A change is allowed under the freeze when `lab/pixeldiff.py` shows zero differing
pixels over its six repositories at three ratios, and when this repository's snapshot is the same
before and after. That admits CI, docs, the MCP tools, the launcher, and all lab work.

**Exceptions and resets.** A bug fix that changes pixels needs Niv's word, as always, and is
recorded here with its pixel diff on this repository. Over 5% of this repository's inked pixels
restarts the clock. PR 4 changed how growth is measured; it merged before exposure began, so 0.8.0
was the first baseline.

- 2026-11-26, 0.8.4, Niv's word (in the second Claude Desktop test session): "new since start"
  means absent from the start tree, not zero lines at start. Before, binary and empty files that
  existed at start counted as new (113 on this repository), and the line under the breadcrumb
  ("221 files · +115 files") disagreed with the "Since start" card ("added 0 · 219 files, was
  219"). A file entry now carries `nw` when it is absent from the start tree; `new_since_start`,
  the breadcrumb's "+N files", the card's "added" and branch tips read it, and the breadcrumb and
  the card's "tree" count the non-deleted files. This repository's snapshot changes (the `nw`
  field; `new_since_start` 113 to 3). Pixel diff on this repository, same snapshot drawn by the
  0.8.3 and 0.8.4 pages at 1600x1000, ratios 1 and 2: byte-identical PNGs, 0 pixels;
  `lab/pixeldiff.py`: every canvas identical. The clock does not restart.
- 2026-11-27, Niv's word: exposure day 1 is postponed before it began. Niv works inside Claude
  Desktop and rarely opens the viewer, so the daily exposure is to come from a chat backdrop
  drawn per project from the product's own `drawBase` (`lab/backdrop/`). It enters this
  repository only when it differs from the product canvas by at most 2.0% of inked pixels
  (alpha and colour), drops no path, and Niv rules it in; over 5% it is abandoned and the viewer
  stays the exposure. That day is the new day 0: the growth start is set then, once, and the
  earliest sitting is three weeks after the new day 1. `serilog` never gets a backdrop before
  the sitting. No pixel of the product changes.
  Ruled in the same day, Niv's word: the packed backdrop measured 0.81% (alpha or colour) on
  this repository, no path dropped, and drew in the app. Day 0 was 2026-11-27, day 1 was
  2026-11-28, the growth start was 2026-11-28 00:00, the earliest sitting was 2026-12-19. In "Every
  working day" below, the backdrop behind a full-size Code session stands for "the viewer" in
  step 1 and 3; step 2 looks at the backdrop first and checks by hovering in the viewer.
- 2026-12-05, 0.8.6, Niv's word: a still picture carries no halo (`tree_watch.still` zeroes `mt`
  on PNG export and the action); `tree_watch.html` and the live page are unchanged.
- 2026-12-05, 0.9.0, Niv's word: the freeze is lifted for the six-part botanical-brand and
  list-shift hybridization (Stage E, ninth word below) and re-established at 0.9.0. Against 0.8.6,
  `lab/pixeldiff.py` at dpr 1 differs on requests 4.7%, gin 5.6%, express 5.9%, flask 7.7%, react
  15.9%, django 16.6% of canvas pixels; the recaptured backdrop (`lab/backdrop/mod/scene.svg`)
  packs in 1 layer of 112,421 escaped characters at 0.96% of inked pixels from the 0.9.0 canvas
  (0 subpaths dropped). The exposure clock restarts from zero once 0.9.0 is installed.
  `lab/stability.py` at 0.9.0: `relayout` a fixed point on every snapshot, limbs turned 0% on all
  six; leaves moved >2 px django 0.9%, express 0.0%, flask 7.8%, gin 0.0%, react 1.0%, requests
  16.0% (0.5.17: 0.9, 0.0, 7.8, 15.4, 2.3, 10.4), median move under 0.6 px everywhere. Gate E′
  (`--habits`) and E″ (`--roles`) pass at the 0.25 bar; `lab/ladder.py --bark` unchanged, closest
  pair Python / TypeScript at 4.5 dE2000.
- 2026-12-05, 0.9.1, Niv's word: the 250 ms timer repaints only while a halo is live or something
  changed since the last paint, and `#hi` is redrawn on a change only. `lab/pixeldiff.py` against
  0.9.0: zero differing pixels on all six snapshots; the exposure clock is not restarted.
- 2026-12-05, 0.9.2, Niv's word: the tether (from the lab's Merge) goes into the product, a thin
  accent curve on `#hi` from the lit row to the hovered leaf or limb, drawn only while the file list
  is mounted and the row is in view; the list's scroll repaints it. The canvas itself is untouched.
- 2026-12-05, 0.9.3, Niv's word: a limb whose wood differs from its parent's starts in the
  parent's colour and reaches its own in two steps just past the parent's edge (`baseBand`), filled
  in the existing per-colour passes. Banded limbs: django 32 of 3281, express 2/69, flask 7/52, gin
  2/18, react 24/642, requests 8/24. `lab/pixeldiff.py` against 0.9.2 at dpr 1: django 2155,
  express 211, flask 1567, gin 257, react 1663, requests 1487 differing pixels, all at limb bases.
  `drawBase` on django, median of 30 runs taken twice: 175.8 and 176.0 ms on 0.9.1, 178.2 and
  176.7 ms here. Idle main-thread CPU over 30 s: 0.40% here, 0.41 to 0.46% on 0.9.1.
  `lab/stability.py` row for row as before. `lab/gate_e.py --habits` passes; `--roles` as before
  (the 16 px lens needle header still 0.15); `lab/ladder.py --bark` unchanged. The default canvas
  changes, so the exposure clock restarts when this release is installed.
- 2026-12-06, 0.9.4: the highlight layer `#hi` was laid out at its bitmap size, so on a 2x screen
  the hover ring and the tether were drawn at double scale and off their place since 0.9.0; it is
  now sized to the canvas's box. `lab/pixeldiff.py` against 0.9.3: zero differing pixels on all six
  snapshots at dpr 1, 2 and 3; the default canvas is untouched, so the exposure clock is not
  restarted by this release.
- 2026-12-06, 1.0.0, Niv's word: the freeze is lifted for the technobotanical rewrite and
  re-established at 1.0.0. Exposure day 1 is the first working day after Niv installs 1.0.0, and
  the earliest sitting is three weeks after that day 1 (and at least 15 logged days).
  `lab/stability.py`, one new file, leaves moved more than 2 px: django 0.6%, express 10.8%,
  flask 0%, gin 0%, react 4.9%, requests 6.4%; no limb turns; relayout is a fixed point.

**The lab keeps working**, on other repositories. Tissue, the four remaining Merge hypotheses and
any workbench setting that is not the default stay off this repository's drawing until the sitting,
because seeing this repository drawn another way is exposure to a different drawing.

## The vision

**Stop drawing what a repository *is*. Draw what is *happening* to it.**

Four rounds of a ten-expert think tank and four rounds of measurement were spent trying to
encode a repository's identity in a plant — a visual fingerprint you could recognise the way
you recognise a face. Every measurement said the same thing, and we kept not hearing it:

> On one developer's actual portfolio, the repositories separate — but only just, and the
> code dies on a single bin flip.

Twelve Django-ecosystem packages: the same language, the same build system, the same depth
band, the same fan-out. The five structural channels give twelve distinct codes with a
minimum pairwise distance of **one bin**.

**Corrected 2026-09-14, after an adversarial review.** This paragraph used to say hue carried
0.00 bits and that static structure was therefore degenerate. The 0.00 is the entropy of
*language* over twelve Python packages — it could not have been anything else, and it says
nothing about structure. The static channels on that same set give D 1.83, F 1.42, P1 1.33,
Δ 1.33, n 1.33 against a 2.00 ceiling, and the best change channel gives 1.89. The pivot's
whole measured margin is **0.06 bits over twelve repositories**. What is actually wrong with
structural identity is not that it carries nothing; it is that the margin is one bin, and
that a code which dies on one flip is not a face.

Meanwhile every property that *does* vary strongly across those same twelve repos is
dynamic: what changed, what has gone quiet, where the work concentrated, what is missing.
And the owner's own two stated goals were dynamic all along — **"feel the weight of a
library"** and **"see a bug as a deformity"**. Neither is a taxonomic fact. We spent four
rounds building a species key for a question about life.

### Why the tool exists at all (Niv, 2026-09-15)

Before any of the encoding questions, there is a need, and it is worth writing down because
every gate should be judged against it:

> Since I started working with AI I feel a distance from the code, a loss of confidence that
> never troubled me before.

That is a precise description of **chunks that no longer form**. Reading every line used to
build a felt structure of the codebase; code now arrives faster than it is read, and the
structure does not get built. The tool's job is not to answer questions about a repository. It
is to be the environment in which that felt structure forms without reading every line.

Niv's own analogy, which turns out to name a real and well-replicated literature: chess masters
reconstruct a real board far better than beginners, and the advantage nearly disappears on a
randomly arranged board. What they hold is not pieces but a lawful configuration — and the same
training makes a *break* in that lawfulness feel immediately wrong. It has been shown for
programmers too, on normal against scrambled programs. See KNOWLEDGE_BASE.md section G.

**This reframes what the drawing has to be good at.** Not extracting a datum quickly — that is
precisely the thing the chess effect is *not* about — but being lawful enough to be learned,
so that an anomaly in it is felt. Sections A to E of the knowledge base measure the first.
Nothing collected before 2026-09-15 measured the second.

Zheng and Meister's review (KNOWLEDGE_BASE G6, added 2026-10-16) puts the number on it: about
ten bits per second, whatever the task. The drawing cannot raise the rate; it can only change
the unit the rate is spent on.

### What the vision rests on now that Gate A has failed

Three claims survived the adversarial review, and none of them needs change to beat structure:

1. **Structure separates, but not robustly.** Twelve distinct codes at minimum pairwise
   distance **1**. One bin flip anywhere collapses a pair. A code that dies on one flip is not
   a face, and no amount of channel-adding makes it one.
2. **Structural identity duplicates what the page already says.** The mark names the
   repository and so does the window title. A channel that repeats the title is redundant by
   construction — which is exactly what Gate C's Redundancy Bar was written to catch.
3. **The overview task is the only one with a positive controlled result behind it.**
   CodeCity won on overview and lost to a spreadsheet on precise lookup (KNOWLEDGE_BASE C1).
   "Which of my repos has gone quiet" is an overview question. "Which repo is this" is the
   lookup question CodeCity lost.

The product still points at state. The reason is no longer that state carries more — it does
not — but that identity is **redundant** and overview is **evidenced**. That is a weaker and
truer argument, and it is the one the plan now runs on.

### Why this is a stronger product, not a retreat

A plant you keep is not recognised by species. It is recognised by its history with you:
this one you repotted, this one lost a limb, this one is flowering. The founding analogy was
faces — and you do not recognise a friend by measuring the nose. You recognise them because
you have watched them.

So the claim inverts. We are not encoding identity into the drawing and hoping it is
memorable. **We are letting history accumulate into form, and identity is what that leaves
behind.** The tree is a record of work, and the skeleton exists so that change has something
to be visible against. That is what a frozen norm is *for*, and it is why G3's ruling —
frozen global bin edges, 0 of 12 moved against 6 of 12 — was the right answer.

This also puts the separate identity mark in its proper place. It stops being an admission
of failure. **The mark names; the plant reports state.** Those are different jobs and the
mark was always going to be better at the first one.

### What it costs, stated plainly

Instant cold recognition of an *unfamiliar* repository is not achievable and this vision
gives it up. Nothing measured supports it: structure is degenerate on a homogeneous set, and
a legend-free colour convention cannot be built (see the colour ruling below). What is on
offer instead is recognition that grows with use, and an at-a-glance read of state that is
useful from the first day.

### The one thing that would make this surprise

If it works, a developer glancing at a panel of their own trees does not think "that is the
auth service" — they think **"that one has gone quiet, and that one has been hammered all
week"** — and only then notices they also knew which was which. Operational awareness first,
recognition as a by-product. No tool they have does the first thing at a glance.

---

## What is settled, and by what

Everything below is measured, not asserted.

| finding | evidence |
|---|---|
| `relayout` was 2,185 ms on django; now 417 ms | two O(n²) scans removed, 0 differing pixels over 18 canvases |
| Frozen global bin edges, never install-local | G3: 0 of 12 siblings moved vs 6 of 12 |
| ~~Δ is the one indispensable structural channel~~ — **stale, corrected** | under the world's constants it is **F (fan-out)**: without F, 11 of 12 and distance 0; without Δ, nothing changes |
| Hue cannot name the language | only 4 language brand colours separate at dE2000 ≥ 20 under tri-vision; Java vs Rust is 9.2 |
| Hue = language carries nothing where it matters | 1.74 bits over 27 repos, **0.00 over the 12 siblings** |
| The build system is not an alternative | collapses to the identical partition and the identical numbers |
| Colour, if used, is one hue with a magnitude | fixed lightness, chroma only, 3-4 steps ≥ 3 JND, canopy mass only |
| A constant hue is harmless but its lightness is not | Garner needs variation; the 8-16 cycle identity band rides on luminance |
| Wrapper combination is real signal, and is form | 1.04 bits on the siblings; a combination cannot be one hue |
| Pairing measures test discipline, not language | fmt 2.8% and spdlog 1.1% are header-only; commons-lang 58.7% |
| Induced grammar is dead | two pre-registered kill conditions fired |
| Declared pairing as a global channel is dead | KC1 fired: C++ 1.1% against a 30% floor |
| 7 of 8 plantness invariants fail as stated | banyan, Araucaria, palms, willow, espalier; I2 and I6 are jointly unsatisfiable |
| Avatar's own botanist used caricature of real features | "a lot of those already exist on Earth… so I exaggerated them" |
| The reference corpus was 12 of 22 Django plugins | replaced: 88 repositories, 10 families, ≤3 per sub-community |
| The old constants mapped one garden, not the world | top size edge 500 files against a world median of 616, q3 2,096 |
| **Gate A FAILS on the rebuilt bar** | garden: change 1.89 against structure 1.83, a margin of **+0.06** where 0.25 was required |
| The old Gate A could not fail | 400 runs with every edge jittered ±30%: it passed every time |
| Freshness is two questions, and they split | `recency` (shared clock, one number per repo) and `fresh` (share touched in the repo's own most recent tenth) |
| `recency` is what survives a quiet repository | dormant six: recency 1.79 bits, while `fresh` and `age` both give 0.00 |
| The reference cannot place `recency` | 76 of its 88 repositories were captured within thirty days of a commit |
| Gate B holds against the world | 87 codes over 88 repos, fullest holds 2; every portfolio keeps 4/5 apart, Ruby with a collision |
| The skeleton is structure alone now | freshness left it; the bar came down from distance 2 to 1, and the thinness is stated, not bought |
| The skeleton costs something at world scale | without freshness, 83 codes over 88 rather than 87, and JS, Java and Ruby each carry a collision |
| Quantile edges are nearly stable at scale | dropping one of 110 moves 1 of 12, where one of 22 moved 10 |
| `relayout` was not a fixed point | fixed in 0.5.11: stagger's factors are cleared per layout; all 18 first frames unchanged |
| The drawing is lawful under a day's work | one file added to the busiest directory moved 3% of sinatra's leaves and 0% of chi's by >2px, median 0.2 and 0.9 px, against a predicted 50% |
| The fan of 0.5.17 turns no limb under a day's work | `lab/stability.py`, one file added to the busiest directory: limbs turned by a degree or more 0% on all six corpus repositories (the golden fan turned 11.6% of express's and 5.6% of gin's); leaves moved >2 px django 0.9%, express 0.0%, flask 7.8%, gin 15.4%, react 2.3%, requests 10.4% (golden: 1.4, 9.9, 0.0, 4.6, 0.5, 12.8); median move under 0.6 px everywhere; relayout a fixed point on every snapshot |
| A proportional fan re-cut whole fans | the first cut, with sectors re-proportioned whenever a sibling appeared, moved 100% of express's and 87% of gin's leaves and turned 44% of gin's limbs; with places cached by key no limb turned, but gin still moved 100% by a median 35 px through the fit rescaling the drawing after the foliage repulsion re-cut two big twigs; the kept scale brought it to 15.4% |
| Gate 0 as built is void | the control scored 17%, below a four-way guess; three design errors, all recorded |
| Gate C as rebuilt cannot be passed by anything | 92 of 110 shape codes are singletons: H(state bin \| code) is 0.05–0.11 bits for all five channels; one structural channel at a time, `recency` keeps 1.20–1.38 of its 1.41 |
| The chroma ladder holds with four steps | lightness fixed at the `frozen` token's, hue the `added` green's; neighbours light 19.8 / 9.7 / 7.0, dark 12.8 / 7.6 / 5.8 dE2000, floor 3.0 |
| Gate D passes | over 110 manifests: gone quiet 5, no CI 2, no tests 0, none with two; predicted one or two failures in the quiet group |
| The canopy scale is the clamp floor | every corpus repository's median leaf length after `fitBox` is 8.0 px at 1280×900, q3 at most 13.7 |
| Gate E fails at that scale, and at every scale to 34 px | closest pair 0.03 apart at 8 px; 0.15–0.18 from 20 to 34 px, against a bar of 0.25 |
| Gate F′ is built and dry-checked, not sat | 12 pairs, substance crosses a directory in 73–100% of files; `--dry` returns VOID as pre-registered |
| Six foliage habits are told apart on a twig at 8 px | closest pair needle against scale at 0.65 (0.59 at 16 px) with lens leaves, 0.42 (0.38) once the leaves are icons, 0.63 (0.52) once they are branded blades, bar 0.25; predicted closest broad against paired near 0.35 |
| Six botanical bark tints read as different woods, and as nothing | closest pair 10.5 dE2000; Niv could not link any of them to any technology, and they are gone |
| The brand colours are given, and one pair sits close | GitHub's colours for the twelve major technologies: 1 of 66 pairs under 8.0 dE2000, Python against TypeScript at 4.5; predicted at least three, with that pair the closest |
| A file's role is told on the blade at focus scale, not at the tree's | at 34 px every role pair in every habit is at least 0.27 apart; at 16 px the needle header against source is 0.15; first run failed at both scales and the needle was widened from 0.16 to 0.22. The branded blade, at twice the half-width, clears every pair at both scales: needle header against source 0.26 at 16 px, closest at 34 px 0.36 |
| The icons moved every canvas | 0.5.12 against 0.5.13: a broad-only grove differs in 101% of its inked pixels (every leaf is a Python icon now), requests 123%, gin 156%, the twigs re-spacing for icons as wide as they are long |
| Rounded limbs change only the ends | 0.5.15 against 0.5.16 by `lab/pixeldiff.py` at dpr 1: requests 0.6%, gin 0.9%, express 1.0%, flask 1.1%, django 3.6%, react 4.3% of canvas pixels differ, all at segment ends and knees; predicted under 5% everywhere and no leaf moved, since `drawBase` alone changed |
| The lens drew at half its nominal width | the quadratic's peak is half its control offset, so a leaf of `wid` was inked `wid/2` wide while the layout spaced it and the hit test caught it at `wid`; found 2026-10-08 when a brand test counted half the pixels it expected; the branded blade is drawn at the nominal width, the lens leaf of an unknown technology is left as measured |

---

## What the knowledge base adds (KNOWLEDGE_BASE.md, another session, 2026-09-14)

Nothing in it overturns a measurement of ours. It agrees with four things we found the hard
way, and it names three the plan does not cover.

**What was claimed here, and what survived checking (2026-09-14).**

- **A1 — misapplied.** Cleveland–McGill ranks how accurately a *quantity* is decoded. The hue
  ruling was about a *nominal* encoding, which A1 does not address and Bertin and Mackinlay
  treat as hue's proper job. Where A1 actually bites is Stage C, whose chroma-carries-a-
  magnitude design is a quantitative encoding on the channel A1 ranks last.
- **C1/F1 — false about this product.** F1 asks for a *search* alongside the tree. There are
  zero `<input>` elements in `tree_watch.html`. The file list exists but ships **off**
  (`aria-pressed="false"`) and shows file counts, never lines. Not satisfied.
- **B3 — half-reversed.** B3 also reports that human-recognisable objects correlate with
  memorability, which argues for keeping identity *in* the plant, and it carries an open
  dispute (Few) about whether memorability licenses design guidance at all.
- **C4/D7 — overstated.** C4 counts anecdote and usage scenarios as *not* strong evaluation.
  Gates A, B, C and E are entropy and Hamming distance over gzipped manifests: no user, no
  task, no baseline. Only Gate 0 and Gate F answer C4, and both are n=1 with the author as
  the subject.
- **D5 — read correctly, placed wrongly.** If Gate 0 can void everything after it, it belongs
  before Stage A, not before Stage C.
- **D2 — reversed.** D2 is filed as counter-evidence, and its finding is that novices are
  *unaware* of the notation experts read. That makes a legend insufficient, not sufficient,
  and it collides with this plan's own promise of a read that is useful from the first day.

**Knowledge-base entries this plan never mentions, and should.** C2: the replication nulls —
EvoStreets N=34 found no difference in time or correctness, and a 2025 semantic-zoom study
"could not show" a productivity gain. Adding richness to a software city has been tried twice
and did not measure. C3: Gource, the nearest neighbour to "let history accumulate into form",
has never been evaluated at all. A4: the pivot is a change at Munzner's top level, validated
entirely at the bottom two. D1: sub-150ms gist extraction is established for *photographs*,
and transfer to synthetic displays is marked NOT ESTABLISHED — that is the link "at a glance"
rests on. D8: there is no cognitive dimension for "resembles a natural object", and quality
is evaluable only against a named activity, which this plan never names. F3: treat every
"it feels more natural" choice as a hypothesis — the pivot's own founding analogy is stated
as a conclusion and registered nowhere.

**Three gaps. Niv approved all three amendments on 2026-09-14.**

1. **D5, the cone-tree result, is the failure mode this plan cannot see.** Subjects were
   *slower* with the richer, more natural 3D tree, the gap *widened* with branching factor, and
   they reported it felt better. Every gate here is internal — does the code separate, does
   colour add bits, does the drawing hold still. None of them compares the plant against a
   plain baseline on a real task, and Gate F is the one person who most wants it to work
   judging his own tool.
   → **Gate 0, built:** `lab/gate0.py`. The same questions answered twice, once from the plant
   and once from the file list already on screen. Time and correctness both recorded. It runs
   before Stage C, because it can invalidate everything after it.

2. **Separability is not accuracy.** Our channel work optimised bits. Cleveland–McGill ranks
   how accurately a channel is *decoded*, and our code rides on area, angle and count — the
   middle and bottom of that ranking. Bits in the manifest are not bits in the eye.
   → every channel declares its rank, and anything that must be compared precisely moves to
   position or length.

3. **Where richness is allowed.** D6: the one clear comprehension win over conventional
   hierarchy views came from abstract geometry, not resemblance. B2: embellishment does aid
   recall, at no measured cost to comprehension. Together: **richness is licensed on what must
   be remembered and forbidden on what must be read.** This does not kill the Pandora
   direction; it aims it.

**One entry retires a defeat.** D2 — reading a graphical notation is a learned skill, and
novices and experts see different things. "A legend-free colour convention cannot be built"
was written here as a loss. A legend is how notation normally works.

---

## The stages

Each stage has a gate. A failed gate stops the next stage; it does not get argued past.

### Stage 0 — sat 2026-09-14, VOID, and retired in that form

Niv sat all 36 questions. The verdict is VOID, and the instrument is what failed. Three errors,
all mine, and they are recorded in `lab/gate0.py`'s docstring and `lab/runs/gate0-2026-09-14.json`:

1. **The control could not answer either.** From the file list alone his overview correctness
   was **17%** — below the 25% a four-way guess gives. A comparison whose baseline is guessing
   measures nothing. The questions ask about lines while the list shows file counts, and its
   folders start closed. Times ran 6 to 87 seconds: puzzle-solving, not a glance.
2. **Every question-by-condition cell held three different repositories**, and the two cells
   never shared one. Any difference is confounded with how hard those repositories are.
3. **The instructions and the void rule contradicted each other** — "answer fast, don't worry
   about a wrong answer", then a rule that voids the run under 50% correct.

What survived, as a hint and not a result: in the watermark condition he was faster on the two
questions the list cannot answer (+31%, +15%) and 25 points more correct across the overview
set, 42% against 17%. At twelve answers per cell that is not significant (Fisher p ≈ 0.19) and
it rides on the confound.

**And the deeper reason it was the wrong gate:** it measured speed of datum extraction, which
KNOWLEDGE_BASE G1–G4 say is not where the expert advantage lives. Rebuilding it with better
questions would fix the craft and keep the category error.

**Replaced by Stage F′ below.** The question "does the watermark get in the way" does not need
a quiz — it needs two weeks of use and one honest answer.

### Stage A — the premise, and it did not hold

**Ruled 2026-09-14, after an adversarial review: Gate A FAILED.**

The rebuilt gate asked change to *beat* structure by a margin twelve repositories can see, and to
survive the population where change is weakest.

| | | |
|---|---|---|
| A1 | garden: best change 1.89 (`spread`) against best static 1.83 (`D`), margin **+0.06**, needed 0.25 | **FAIL** |
| A2 | dormant six: `recency` 1.79 bits, needed 1.0 | PASS |

Predicted before the run: A1 fails at about +0.07, A2 passes on `recency`. Measured +0.06.

**The plan said what to do here and it is being done: the vision goes back on the table rather
than being rescued.** "Change carries what structure cannot" is not supported. Change *ties*
structure on the hard case, and 0.06 bits over twelve repositories is indistinguishable from
nothing.

### Stage A — what it was meant to prove, kept for the record

The vision rests on one claim that has **not** been measured: that dynamic properties beat
static ones on a homogeneous portfolio. Measure it before building anything.

- Re-fetch the 12 siblings recording `git log` dates per file. `lab/fetch_corpus2.py` exists
  and needs a date pass; note that mtimes are destroyed by cloning, so the dates must come
  from history.
- Compute, on the 12 siblings: entropy of recency distribution, of churn concentration, of
  role composition from path names, against the 1.74/0.00 baseline of the static channels.

**Gate A — pass (as written, and it should not have been):** at least one change-derived
channel clears **1.0 bit on the 12 siblings**, where every static channel gives 0.00.

**The fail condition is false and the bar cannot bite.** No static channel gives 0.00; the
best gives 1.83. And the rule takes the maximum of four change channels against half of a
2.00-bit ceiling: over 400 runs with every bin edge jittered ±30%, Gate A never failed once
(minimum 1.55, median 1.89). It ratified a decision rather than testing it. A bar that can
bite has to be a margin over the best static channel, on a population that includes quiet
repositories — the dormant six, where `fresh` collapses.

### Stage B — the skeleton that stays put (one day, lab only)

Not to identify. To be the stable frame change is read against.

- The four structural channels — size, D\*, P1, F, Δ — against frozen edges from a versioned
  reference corpus shipped with the plugin.
- `lab/channels.py` already computes all of them. **It also ships a five-hue palette whose
  members do not separate; that must be removed first.**

**Gate B as written here was never run, and is unfailable anyway:** under frozen constants a
fourteenth repository cannot move any other repository's bins, because `bin_of` reads only
the constants and that one repository's own value. What `lab/channels.py` runs instead is
B1/B3/B4, and a criterion called B2 that was a `print` statement with no computation behind
it — removed 2026-09-14.

**And the skeleton named here does not clear B1.** "The four structural channels" is five
names, and the code uses six: `fresh` is inside `NORM_CHANNELS`. Structure alone gives
minimum distance **1**; only with freshness does it reach the 2 that B1 requires. So identity
already rides on health, which contradicts Stage D's rule below. That has to be resolved
before Stage B means anything.

### Stage C — colour becomes state (two days, lab only)

One hue, fixed lightness, chroma carrying the winning channel from Stage A, three to four
steps, canopy mass only — thin limbs fall below ~20 arcmin into small-field tritanopia.

**Gate C — the Redundancy Bar, rebuilt (Niv, 2026-09-14).**

As written it could not be passed by anything: H(colour | position, shape, **name**), and
`name` is a unique key, so conditioning on it makes the entropy identically zero for every
variable that could ever be encoded. There was also no estimator, no definition of position
and shape as random variables, and no sample-size argument.

Rebuilt: **H(colour bin | shape code) ≥ 0.5 bits** over the 110-repo corpus, where the shape
code is the quantised structural tuple `(n, D, P1, F, Δ)` the skeleton already computes, and
the colour bin is the quantised state channel. Both are discrete and already in
`lab/channels.py`, so the estimate is a plug-in conditional entropy over 110 points with the
counts printed beside it — no continuous density, no identifier. The garden clause is dropped:
twelve points cannot support a conditional entropy estimate, and pretending otherwise is how
the first bar got written.

**Ran 2026-10-07 (`lab/channels.py --gatec`): Gate C FAILS on `recency`, and the bar as rebuilt
cannot be passed by anything either.** Predicted before the run: the plug-in estimate is
degenerate, because 92 of the 110 shape codes are singletons, so H(C | code) lands under 0.3
bits for every channel; conditioned on one structural channel at a time, every state channel
keeps over 1.0 of its bits. Measured:

| channel | H(C) | H(C \| shape code) | H(C \| n), (D), (P1), (F), (Δ) |
|---|---|---|---|
| `recency`, the candidate | 1.41 | **0.05** | 1.20, 1.36, 1.35, 1.38, 1.37 |
| `fresh` | 1.98 | 0.09 | 1.88, 1.92, 1.91, 1.93, 1.89 |
| `age` | 1.99 | 0.09 | 1.86, 1.87, 1.96, 1.94, 1.92 |
| `spread` | 2.00 | 0.09 | 1.93, 1.92, 1.93, 1.94, 1.95 |
| `churn` | 1.99 | 0.11 | 1.92, 1.91, 1.52, 1.94, 1.94 |

A five-channel code over 110 points is nearly a unique key again — 101 distinct codes, 92 of
them alone — so conditioning on it is the first bar's defect in a finer coat: at most 9 bits of
conditional structure can show through it, whichever colour sits on the code. Conditioned on
one structural channel at a time, where every bin has company, `recency` keeps 1.20 to 1.38 of
its 1.41 bits, and `churn` against `P1` is the one real overlap in the table (1.52 of 1.99).
This needs a ruling, not a rescue: the bar has to be restated on a conditioning variable with
company — one structural channel at a time, or the pair that overlaps most — and the candidate's
figures are on the table above for whichever is chosen. Nothing is decided here.

The ladder itself is built and measured (`lab/ladder.py`): one hue, the product's `added`
green at OKLCH hue 154–155°; lightness fixed at the `frozen` token's, OKLab L 0.841 light and
0.420 dark; four chroma steps from grey to the gamut's edge. Predicted neighbours five to nine
dE2000 apart in both themes; measured light 19.8 / 9.7 / 7.0 and dark 12.8 / 7.6 / 5.8. The
first step out of grey is far larger than the rest, and every neighbour clears 3.0. `--write`
turns the four steps into `lab/strategies/state_chroma_<k>/` for the recorder; none of it
touches the product.

### Stage D — what needs you (two days, lab then product)

Three absence markers, no more: no tests, no CI, a subtree gone quiet. Drawn as **absence**
— a bare limb, a gap — never as disease. Each hover-nameable in one clause, each fixable in
under an hour, and **none of them may touch the silhouette**, because identity must be
stable while health is not.

**Gate D, rebuilt (Niv, 2026-09-14):** on the **110 manifests**, no repository shows more than
one marker. The old escape hatch — "unless it genuinely lacks that thing" — let whoever ran the
gate relabel every false alarm as a true positive, so it is gone. In its place: each marker is
decided by a rule written **before** the run and computed from the manifest alone (no tests =
no path matching the repo's own test convention; no CI = no CI configuration file; gone quiet =
`recency` in the top bin). A marker that needs a human to adjudicate whether it is fair is not
a marker. One false alarm per session discredits the channel within a week.

**Ran 2026-10-07 (`lab/gate_d.py`): Gate D PASSES, against a prediction that it would fail.**
The rules were written before the run and sit in the file's docstring. Predicted: five
repositories in the top recency bin, at least one of them also without a CI file, so one or
two repositories with two markers, all in the quiet group. Measured over 110: gone quiet on 5
(bower, docopt, gulp, httpx, leveldb); no CI on 2 (symfony's `console`, a read-only split, and
`kotlinx.coroutines`, whose CI is not kept in the repository); no tests on 0; and **no
repository with two**. The prediction was wrong about the Travis era: bower and gulp have moved
to GitHub workflows and docopt still carries its `.travis.yml`. Three of the "dormant six"
(moment, Modernizr, underscore) are not quiet on the shared clock at all — each saw a commit
within the month of capture — which is why the quiet group is five and not six. Stage D's lab
half is done. The drawing half — a bare limb, a gap, off the silhouette — is a product change
and waits on Niv's word.

### Stage E — language, resolved as form (three days, lab only)

Language leaves colour entirely and becomes organ outline. Form has no palette ceiling: an
outline can hold far more than the four categories colour could.

**Gate E:** eight outlines distinguishable at the canopy scale the corpus actually produces,
tested by rendering and pixel comparison, not by assertion.

**Ran 2026-10-07 (`lab/gate_e.py`): Gate E FAILS, and the scale is the finding.** Eight blades
are drawn in the lab (`lab/workbench/apply.js`: lens, ellipse, needle, drop, oak, heart, maple,
serrate; a `blade by: language` switch in the workbench maps extensions onto them for a look).
Pre-registered: PASS when all 28 pairs are at least 0.25 apart by the Jaccard distance of their
inked pixels, at the canopy scale the corpus produces — the median leaf length after `fitBox`.
Predicted: django and react at the 8 px floor and failing there; the four smaller repositories
at 15 px and more; the corpus median between 12 and 25 px and passing. Measured: **every one of
the six repositories has a median leaf length of 8.0 px** — the clamp floor — at 1280×900, with
q3 between 9.1 and 13.7 px. At 8 px the closest pair is drop against heart at 0.03 and 8 of
28 pairs fall under the bar. Scanning 8 to 34 px, no scale clears the bar for all 28; the
closest pair stays drop/heart or oak/serrate at 0.15–0.18. Two things follow. The product draws
its canopy at the floor of its own clamp for every corpus repository, so at the scale that
exists, form cannot carry a category: Stage E as stated is dead unless the canopy scale
changes, and that is a drawing change. And four of the eight are the lab's own first attempt,
two pairs of them near-twins even at 34 px; eight that separate at 20 px can probably be
drawn, but that would not rescue the stage at 8.

**Resolved as habit, not outline (Niv's word, 2026-10-08; shipped in 0.5.13).** The outline
needed the leaf to be readable and at 8 px it is not. What is readable at 8 px is the twig: how
its leaves sit on it. So technology, read from the file's name alone, now decides the leaf's
*habit* — the angle it leaves the twig at, how narrow it is, how far the petiole holds it, how
tight the row runs, and whether leaves come in opposite pairs. Six habits: broad (Python, Ruby,
PHP, Shell and the rest), needle (C, C++, Rust, Go), paired (Java, Kotlin, C#, Swift), frond
(JavaScript, TypeScript, HTML, CSS), scale (JSON, YAML and config), droop (Markdown and prose).
Length carries lines in every habit, hue stays with state, the legend names the six, and the tip
names the technology.

One thing the first measurement overturned: the 0.5.12 layout ran its two rows from the same
station, so equal leaves already sat in opposite pairs, and "pairs for Java" would have named
what every twig did. The alternate habits (broad, needle, droop) now start their second row half
a step in, a zigzag against the ladder of the paired ones (paired, frond, scale — cypress scales
are decussate pairs). That half step is the whole of what a broad-only repository sees against
0.5.12: 13% of its inked pixels, against a prediction of "most". On the corpus the twigs re-space
and every canvas moves (requests 106% of its inked pixels, react 154%, gin 179%).

Gate E′, pre-registered: a twelve-leaf twig per habit, drawn by the product's own `placeLeaves`
and `drawLeaf` at 8 px, all 15 pairs at least 0.25 apart by the Jaccard distance of their ink.
Predicted: every pair clears it, the closest broad against paired near 0.35. Measured: every
pair clears it, the closest **needle against scale at 0.65** (0.60 at 16 px; 0.61 before the
zigzag), broad against paired at 0.77 — the prediction had the margin wrong by a factor of two
and the pair wrong, because a row's rhythm changes a twig's ink more than a leaf's angle does.

**Niv's review of the first cut, the same day: not legible.** From the whole tree he could not
tell which limb was the C++ project, and a header and its source looked the same. Both are
right: at 8 px a leaf's habit is a texture, not a sign, and the limbs carried nothing. Three
additions, each a function of file names alone:

- **The limb shows its main technology.** Every node tallies authored lines per technology; the
  one with most lines gives the limb its bark tint (six tokens per theme, the product's wood
  among them: pine red-brown for needles, grey for pairs, olive for fronds, dark brown for
  scales, grey-green for drooping) and its form (a conifer limb fans at 0.65 of the span, a
  frond limb at 1.2 with a slight outward tilt, a willow limb lets its branches fall by 0.35
  rad). `lab/ladder.py --bark`, pre-registered at 8.0 dE2000 between every pair: measured
  closest 10.5 light and 10.8 dark, the predicted pair (scale against wood) right in the dark
  theme.
- **The role shows on the blade.** A header or a declaration (.h, .hpp, .pyi, .d.ts, .proto
  and kin) is a flat-sided leaf; a test (a test directory, or a test name in the language's own
  convention) is a toothed one; a source file is the habit's whole leaf. Gate E″,
  pre-registered at 0.25 between every role pair at 34 px, the focus scale: the first run
  failed at both 16 and 34 px (needle header against source 0.08 at 16, needle test against
  source 0.20 at 34, droop test 0.24 at 16); the needle ratio went from 0.16 to 0.22 and a
  tooth got a 1.6 px floor; the second run passes at 34 px (needle pairs 0.29 and 0.27) and
  still fails the needle header at 16 px (0.15), which the pre-registration had predicted.
- **The tips say it in words.** A leaf's tip names its technology and role ("C/C++ header",
  "Python test"); a limb's tip says what it is mostly made of ("mostly C++"); the legend names
  the bark rule and the two blade marks.

One stability note: a limb's dominant technology can flip when a mixed directory's balance
tips, and the limb's fan with it. That is a reshuffle the lawfulness measurement did not cover;
it is rare, it is deterministic, and it is recorded here rather than hidden.

**Niv's review of the second cut, the same day: still not legible, and the reason is the one
that matters.** "What I brought you was only an example of the endless languages, each with its
own brand and its own associative links." He could not link any part of any tree to any
technology — and he was right to ask whether I had checked, because I had measured whether the
twigs were *distinguishable* and never whether anyone could *associate* them. A needle says
nothing about Rust; a red-brown bark says nothing about C++. Both were codes I invented, with
no anchor in anything a reader already carries.

The anchor that exists is the technology's own brand: the colour GitHub shows beside every
language, which every developer has seen on every repository page. So the third cut puts that
colour where the eye lands. A limb's wood is the colour of what the limb is mostly made of
(Python blue, Go cyan, TypeScript blue, C++ pink, Rust tan, Java brown, Ruby dark red); a
leaf's outline is its own file's colour; the fill stays with git state, so growth still reads;
and a "Made of" card lists the technologies with their colours and shares, for the whole tree
or the focused limb, the way GitHub's language bar does. The colours are clamped per theme
(the brightest brought down on white, the darkest lifted on dark). The six botanical bark
tints are gone. The habits stay as texture and the roles as blade marks.

This reverses the plan's own finding that "hue cannot name the language" (the settled table,
2026-09-14). That finding was true of what it measured: brand hues do not separate well enough
to identify a *repository* to a cold reader, and 0.00 bits over twelve Python packages. It was
never about naming a technology to a reader who already knows the colours. `lab/ladder.py
--bark` now measures the brands as given: among the twelve major technologies, 1 of 66 pairs
sits under 8.0 dE2000, Python against TypeScript at 4.5, where the Made-of card names them;
the prediction said at least three pairs, so the brands separate better than the plan had
feared.

**Niv's review of the third cut, the same day: "What's the problem with making leaves that look
like Angular's icon? A rectangular leaf with the red A. Can't you combine the two worlds
visually?"** No problem at all, and it is the answer the colour alone was circling. The fourth
cut makes a leaf *be* the technology's icon, drawn the way the brand draws it: Angular's red
shield with the white A, TypeScript's blue TS square, JavaScript's yellow JS, Python's blue and
yellow pair with the two eyes, the C family's hexagons (C, C++, C#, and `.h` for a header),
Rust's gear, Go's cyan rounded square, Java's cup with its steam, Ruby's gem, React's atom,
Vue's V, HTML5's and CSS3's shields, Shell's `$_`, Markdown's M↓, JSON's braces — some sixty
icons, from a table of shape, colours and letters that any technology can join in one line.
Angular is found by its own file names (`*.component.ts`, `*.service.ts` and kin, `angular.json`)
and React by `.jsx`/`.tsx`. An icon is as wide as it is long and stands upright on its stalk,
so its room on the twig is its own width and the twigs re-space for it. Size is still lines.
Git state is a ring around the icon (green added, orange modified, blue moved, red deleted), an
untouched icon is faded, the red warn ring and the hotspot dashes follow the icon's own shape,
a header's icon has a cut corner and a test's a tick. A technology the viewer does not know
keeps the lens leaf. The icon's colour is also the wood of a limb mostly made of it, and the
Made-of card draws the icons beside the shares. At the whole tree's 8 px the icons read as
coloured shapes — a twig of red shields, a limb of blue hexagons; on focus the letters come in.

Measured: Gate E′ still passes with icon twigs (closest needle against scale 0.42 at 8 px, 0.38
at 16); against 0.5.12 a broad-only grove differs in 101% of its inked pixels and gin in 156%.
Gate E″, the role blades, measured the lens leaf's flat side and teeth; the icon's cut corner
and tick are not measured, and that is recorded here as a gap rather than hidden.

**Niv's fourth word, the same day: this is the connection; keep going, the same but better.**
The crowding was the first thing to measure. Icons are as wide as they are long, so far more
twigs hit `LEAF_ZONE_CAP`; the obvious lever was the cap. Predicted: raising it from 2 to 2.5
frees about a third of the capped strands on every corpus repository. Measured: django 1,827
capped of 3,351 strands at 2 against 1,752 at 2.5 (−4%), react 518 against 441 (−15%), gin 3
against 1, the small repositories unchanged. The cap is not the lever — a twig that holds
twenty-four icons does not fit them in a quarter more length — so it stays at 2, and crowding
is answered where the eye is instead: each icon gets a sticker's white rim (at half strength on the dark theme,
where the dark icons of JSON, Markdown and Shell would otherwise vanish) and a soft shadow, small icons are drawn last so they sit on top, and a zoomed view of a tree under
2,500 parts is drawn as vectors rather than a scaled bitmap, so the icons and their letters are
crisp where they are read. With it: the two-tone shields the brands actually draw (Angular,
HTML5, CSS3), wood tinted by the technology at 30% toward the neutral wood rather than painted
solid, a darker edge on every limb, the warn ring thinner and closer, and the icon in the
hover tip.

**Niv's fifth word, the same day: "Can't you give these icons a more delicate shape, like
leaves in nature, and turn them so they join the tree at the right angle?"** The fifth cut keeps
everything the icon carried and gives it back to the leaf. A known technology's leaf is the
product's own lens blade — a natural leaf on its petiole, turned at its habit's angle, the one
every unknown file always had — painted in the brand's colours: a two-tone brand splits along
the midrib (Angular's two reds, Python's blue and yellow, HTML5's and CSS3's two tones), a thin
midrib in the mark's colour runs base to tip, and the brand's mark sits on the blade: its
letters along the blade, flipped when the blade points left so they never read upside down, or
its pictorial mark (Rust's gear, React's atom, Java's cup, Ruby's gem, Vue's V, Python's two
eyes) upright at the blade's centre. Git state is the blade's outline rather than a ring; the
warn rim and the hotspot dashes follow the blade; a header's blade is the half leaf and a test's
the toothed one, the two shapes Gate E″ already measured, so the gap the fourth cut recorded
closes. The brand shapes (shield, hexagon, square, gear outline) are gone from the table; it
keeps colours, letters and marks. The twig habits keep their angles, spread, pairing and gaps,
and the branded blade keeps its habit's width floored at the broad ratio so a glyph fits; its
footprint is the leaf's own again, so twigs re-space back toward 0.5.12. The Made-of card and the
tip draw the same leaf. In the whole tree the letters are below the 5.5 px threshold and the
brand reads as colour and leaf; on focus and zoom the letters come in.

Found on the way, and recorded in the settled table: the lens leaf had always been inked at
half its nominal width. The branded blade is drawn at the nominal width, which is what the
layout spaced and the hit test caught all along.

Predicted before running: Gate E′ passes with the closest pair between 0.42 and 0.65, since the
blades are wider than the lens and narrower than an icon; Gate E″ passes at both scales for the
branded blade, the needle header at 16 px included. Measured: Gate E′ closest pair needle against
scale 0.63 at 8 px, 0.52 at 16; Gate E″ on the branded blade 0.26 for the needle header at 16 px,
0.36 the closest pair at 34 px, every pair clear.

**Niv's sixth word, the same day, with the icon cut's Angular twig attached: "When the brand
already supplies a leaf-like polygon it is associated with, as Angular's, that should be kept
in the botanical transformation as well. The only issue with these leaves is the angle at
which they are displayed, unrelated to their connection point to the branch."** So a brand
may own its blade. Five do: Angular's, HTML5's and CSS3's shields, Vue's V and Ruby's gem are
drawn as their own polygon in blade coordinates — the flat edge at the petiole, the point at
the tip — and hang from the stalk at the habit's angle exactly as the lens blades do, which is
the one thing the icon cut got wrong. The polygon keeps the brand's proportion (shield 0.85 of
its length wide, V 0.9, gem 0.8) so its footprint on the twig is its own, has no midrib, splits
its two tones the way the icon does, and its letters and marks stand as they stand on the icon,
feet toward the point, so an A on a shield that points down-left reads as Angular's A turned
with its leaf; when the leaf points up the letter is turned a half-turn, so it is never more
than a quarter-turn from upright and an inverted A never reads as Vue's V. A header's shield has the cut corner and a test's the tick, as on the icon; the
other brands keep the lens with its half leaf and teeth. The Made-of card and the tip hang the
same polygon.

Predicted: Gate E′ and Gate E″ unchanged, since neither gate's files carry a polygon brand.
Measured: E′ 0.63 at 8 px and 0.52 at 16, E″ on the branded blade 0.26 and 0.36, as before.
Not measured, and recorded as a gap: the polygon blades' role marks (the tick, the cut corner)
and the polygons themselves against the lens at 8 px.

**Niv's seventh word, 2026-10-09: "Much better! And the branches themselves — can't you make
them with slightly rounder corners, or a bit less sharp?"** Every limb segment was a tapered
quad with square ends, so a child leaving its parent left a notch on one side and a sharp
wedge on the other, and every tip was a cut end. Now a segment is a tapered capsule: a
semicircle of the base width at the base and of the tip width at the tip, so a child's rounded
base sits in its parent's rounded tip and every joint is a smooth knee, and the trunk's foot
and every twig's end are rounded. Because the wood is translucent (38% unless the limb is
hot), the overlaps at the knees would darken, so the wood of one colour and one alpha is
filled in a single pass and overlaps count once; the darker edge line stays on the two sides
of a limb and not around its ends, so a knee shows no ring. The layout is untouched: not one
leaf or joint moves. Predicted: under 5% of canvas pixels differ on every corpus repository,
all at ends and knees. Measured by `lab/pixeldiff.py`: requests 0.6%, gin 0.9%, express 1.0%,
flask 1.1%, django 3.6%, react 4.3%.

**Niv's eighth word, 2026-10-09: "Try to improve the mathematics of how the tree spreads in
space."** The old fan gave every child of a directory a slot on a golden-angle sequence
across the spread, regardless of its size, and the biggest child always took the fan's edge,
so a chain of single directories (`src/app/...`) turned by half the spread at every level and
curled into a spiral, and a huge subtree got the room of a tiny one. The fan of 0.5.17 is a
leader and sectors: children are ordered by lines, the heaviest continues the parent's line,
the rest alternate to either side by rank, and each takes a sector of the spread proportional
to the square root of its file count. A single child goes straight. A mild tropism pulls
every limb a sixth of the way toward up, so deep side limbs do not droop below the
horizontal. The spread per depth (150°, 90°, 60°, times the habit's fan) and the outward tilt
of fronds and drooping foliage are unchanged.

The stability ruling of 2026-09-15 is the constraint, and this cut was measured against it
three times before it held, all recorded in `lab/stability.py`'s docstring. The first
proportional fan re-proportioned every sector whenever a sibling appeared, and the leader
could change hands: one new file moved 100% of express's leaves and 87% of gin's. So each
child's place in the fan is now cached by key beside the order, a known child keeps its place
until the directory's lines change by a tenth, and a newcomer takes the fan's outer edge on
the side with fewer children; group keys are `ext:index` always, so a new extension in a
directory of one extension renames nothing. With that no limb turned anywhere, but gin still
moved 100% by a median 35 px, and not through the fan: the newcomer's foliage changed the
order in which the repulsion settles the two big `go` twigs, one grew, and the fit shrank the
whole drawing by 7%. So the scale is kept between layouts: the fit is computed afresh every
time, the drawing is placed at 92% of it, and the previous scale is kept while the drawing
still fits and is not under 78% of the fit. The fixed point holds because the fit never reads
the kept scale. Measured against the golden fan's baseline, by the same tool on the same
day: no limb turns on any corpus repository (the golden fan turned 11.6% of express's and
5.6% of gin's); leaves moved more than 2 px django 0.9% (was 1.4), express 0.0% (9.9), flask
7.8% (0.0), gin 15.4% (4.6), react 2.3% (0.5), requests 10.4% (12.8), the median move under
0.6 px everywhere. Gin's and flask's shares are the newcomer twig and the neighbours the
repulsion re-settles, not a rescale; they are recorded as they are.

The habit and the blade are a function of
the file's name, so the lawfulness precondition stands: the same file sits the same way today
and tomorrow.

### Stage F′ — the scrambled control (five minutes, after real exposure)

The old Stage F was a masked 12-AFC: pick which repository this plant is. It tested naming.
The literature says the effect worth testing is not naming but **holding a lawful configuration
and feeling a break in it** (KNOWLEDGE_BASE G1, G3, G4), so this stage takes the paradigm those
studies actually used.

**The design, Chase and Simon's own:** after real exposure — weeks, not minutes — show Niv two
drawings of a repository he lives in. One is the true tree. The other is *scrambled*: identical
files, identical line counts, identical colours and identical total mass, with the parts
reassigned to the wrong branches. Then the same pair for a repository he has never opened.

**Gate F′ — pass:** on his own repository he tells the true one from the scrambled one
reliably and quickly, **and** on the unfamiliar repository he cannot. Both halves are needed:
the second is the control that says the difference is learned rather than a drawing artefact.
**Fail:** he cannot separate his own, or he separates the unfamiliar one just as well — in which
case whatever he is reading is a property of the picture, not of his knowledge of the code.

Two things this stage requires before it can run, and they are the real prerequisites of the
whole plan:

- **Lawfulness.** Measured 2026-09-15 and it holds: a day's work moves the drawing by a fraction
  of a pixel, not by a reshuffle. Nothing may be added that breaks this.
- **Exposure.** Nobody can be tested on chunks they have not had the chance to form. This is why
  it comes last, and why it cannot be hurried with a better questionnaire.

**And the honest limit:** n = 1, and he is the owner. A pass licenses a real study, never
concludes one.

**Built 2026-10-07 (`lab/gate_f.py`), dry-checked, not sat.** `--build DIR` writes the sitting:
twelve pairs, six of this repository live from git and six of an unfamiliar one (`serilog`,
away from the six Gate 0 showed), each pair the true tree beside a twin scrambled under its own
seed, the true one on a seeded side. The scramble keeps every path and moves every file's
substance — lines, lines at start, state, kind, times, commit count, subject — by a derangement
that sends it to another directory wherever one is available: 73% to 100% of files cross a
directory per pair here, and directory counts, the multiset of states and the total mass are
unchanged by construction. The page records the time to the click and the correctness, and
`index.html` hands the run back as JSON for `--score`. The verdict is pre-registered in the
file: PASS needs own at least 5 of 6, unfamiliar at most 4 of 6, and own faster by the median;
a `--dry` file or fewer than six answers in a set is VOID. `--dry` ran: twelve answers, VOID by
design. The exposure it waits on is weeks, and `index.html` says so.

#### The protocol (written 2026-11-25, before any exposure)

Niv sits it himself, on this repository. The unfamiliar repository is `serilog`.

**Day 0, once.**

1. Install 0.8.0 (the command under "The look is frozen"). Day 1 is the next day.
2. Set this repository's growth start to the first day of exposure, with `--start` or `since` in
   `.treespeak.json`, and do not change it again until the sitting.
3. Start the log: `lab/runs/gate_f-exposure.md`, one line per day.

**Every working day, about five minutes in all.**

1. Open the viewer on this repository with the product as installed. Nothing from the lab.
2. **Look first, then check.** Before hovering anything, look at the whole tree for half a
   minute. Point to where the last day's work landed, and to two or three files you worked on.
   Then hover to check. This is the rehearsal that forms the chunks; a drawing that is only
   left open in a corner may not form them.
3. Leave it open beside the work for the rest of the session.
4. Log one line: date, minutes it was open, whether step 2 was done, how many of your pointings
   were right, and one thing you noticed.

**Do not, until the sitting.**

- Open `serilog` in any form: its GitHub page, its drawing, a workbench corpus view.
- View this repository through Tissue, Merge or any non-default workbench setting.
- Look inside a `--build` directory, or run `--scramble` on this repository.

**When to sit.** On or after 2026-12-16, and only after at least 15 logged days, at least 10 of
them with step 2 done. Fewer than that: wait, and do not sit early.

**How to sit.**

1. Before building, write in the log what you expect: how many of 6 right on own, how many on
   `serilog`.
2. `python3 lab/gate_f.py --build ~/gatef --repo <this repository> --seed <any number you do not
   reuse>`. Do not look at the files it writes.
3. Open `~/gatef/index.html` in a browser. Sit all twelve pairs in one go, without a break. It
   takes about five minutes. Answer at the pace that feels natural.
4. Save the answers from `index.html` as JSON, then `python3 lab/gate_f.py --score <file>`.
5. Copy the answers to `lab/runs/gate_f-<date>.json` and record the verdict here, beside the
   predictions.

**The verdict** stays as pre-registered on 2026-10-07: PASS needs own at least 5 of 6,
`serilog` at most 4 of 6, and own faster by the median. FAIL is any one of those missed. VOID is
a `--dry` file, fewer than six answers in a set, or a sitting that broke the protocol above.

**Predicted, before any exposure:** own 6 of 6; `serilog` 4 of 6, at the bar. The risk is the
control, not the own half. A scrambled tree may look wrong to anyone who has seen many trees
(a docs folder grown fat, a test folder gone thin), and that would be a property of trees in
general, not of this code. If `serilog` scores 5 or 6, the scramble is too easy to see and has to
be rebuilt before a second sitting, for instance by moving substance only between directories
of the same kind.

**What each outcome means.**

- PASS: the chunks formed. It licenses a study with other people, not a conclusion.
- FAIL on own: three weeks did not form them, or the drawing does not hold what is learned.
  Then the freeze is the finding, and the look is what has to change, by measurement.
- FAIL on the control: the scramble is visible without learning. Rebuild it, then sit again
  after another three weeks.

## In the lab, and waiting (2026-11-25)

Two realms were built in the lab in November and never measured. Both stay in the lab during
the freeze. Each needs its measurements before it can be put to Niv for the product, and the
predictions below are written before any run.

### Tissue — the code as the plant's own material (merged 2026-11-24, PR 6)

Hypothesis (`lab/strategies/tissue/strategy.json`): a leaf's veins are its file's nesting, its
cells its lines, a limb's fibres the files it carries, and a changed file's fibre is coloured down
to the trunk. Nothing is written on the drawing.

**The risk is the 2026-09-15 rule.** The veins follow the blocks inside a file. An ordinary edit
that adds a block near the top moves the start of every vein below it. So Tissue redraws a leaf's
inside whenever its file changes, where the product only changes the leaf's length.

**Drift, predicted.** This repository's own history since 2026-09-01 has 15 active days; the
median day modifies 6 of 194 files (3.1%), the busiest 33 (17%). Predicted: on an active day,
the veins of at least 80% of the modified files move, so about 3% of leaves are redrawn on a
median day and up to 15% on the busiest. The layout itself should not move at all, since Tissue
is drawn over the product's layout.

**Drift, how to measure.** Replay each active day of this repository: snapshot and outline before
and after, draw every leaf at the 34 px focus scale, and count the leaves whose ink differs by more
than 0.10 Jaccard distance. A second number: the same at the whole tree's 8 px, where the veins
should be under the resolution and almost nothing should differ.

**Whether a moving vein breaks the rule is Niv's ruling, not this plan's.** The file did change,
so its leaf changing could be the signal and not noise. The numbers go on the table first.

**Speed, predicted.** The veins come from reading and parsing every file's text on the server
(`outline` in `lab/workbench.py`, files over 400 KB skipped), once per snapshot. On a django
clone (thousands of files), predicted 2 to 5 s for the outline and 1 to 3 MB of JSON. The whole
tree's draw should stay within 1.5 times the product's, because cells are drawn only from 150 px
of leaf and veinlets only at close range. Proposed bar for live use: the outline under 1 s on
django, or built incrementally from the files that changed. Not measured yet.

### Merge — the list and the drawing as one instrument (draft, PR 5)

Hypothesis (`lab/strategies/merged_list/strategy.json`): the branded leaf in each file row, a
spotlight that lifts the hovered limb over the watermark, a tether from row to leaf, and a search
that lights its matches make a file found the usual way one more rehearsal of where it sits.

**It is interaction, so it is frozen out of the product until the sitting.** It also fits the
2026-10-16 ruling (the drawing as a background to a list that already exists) better than any
other realm, so it is the first candidate after Gate F′.

**Predicted.** Off, it is byte-identical to the product (tested in `tests/test_workbench.py`
on its branch). The spotlight redraw per hover on django is 2 to 5 ms at dpr 2, since
it copies one limb and its path to the trunk; bar 8 ms, half a frame. Search over django's paths
is under 5 ms per keystroke.

**The reader test it needs, after Gate F′.** The same exposure protocol on a second repository
of Niv's with Merge on, then the same scrambled sitting. The prediction to beat is the own score
of the first sitting, reached in fewer days.

## What we will not do, and why

| proposal | what killed it |
|---|---|
| categorical hue for language | cannot be built — 4 of the needed colours separate, not 5 — and 0.00 bits on the portfolio |
| hue for language plus chroma for state | at low chroma the hues converge on grey; a stale repo of any language reads as the C++ category |
| grey for foundational languages | no reader holds a prior grey→C++; the absence of a brand is the proof of that |
| the build system as an alternative hue | identical partition, identical numbers |
| install-local bin edges | 6 of 12 siblings moved when a thirteenth arrived |
| induced-grammar module channel | two pre-registered kills |
| declared pairing as a global scalar | KC1 fired on C++ and Java |
| a second-language hue | 0.4 bits at every threshold tested |
| channel K | two values across the whole corpus |
| micro-optimising `drawLeaf` | 4% of `relayout` |
| one `Path2D` for all leaves | measured 1.66× slower |
| a sprite atlas for organ outlines | measured 4.8-5.0× dearer than geometry |
| any `getImageData` in the draw path | 7.9 ms stall at DPR 1, 18.1 ms at DPR 2 |

---

## Two rules that govern the work

**The expectation rule.** Every step carries a predicted number written down *before* the
run, with the actual recorded beside it. This caught every mistake so far, including three
of mine: reading `drawBase` as `relayout`, comparing a 10-way code against a 5-way one, and
substituting my own five languages for the audit's measured clique.

**The drawing rule.** Every change to `plugin/server/tree_watch.html` goes through Niv, even
when the output is identical to the pixel (his ruling, 2026-09-13).

---

## Verification

- `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 -m pytest -q` at the root, with Python
  playwright installed — baseline 174 passed, 10 skipped (2026-11-25); it must not drop. A plain
  `pytest -q` without playwright skips 72 and still shows green, so its count is not a baseline.
- `git diff --stat plugin/` on every lab or docs commit — must come back empty.
- `lab/pixeldiff.py` — zero differing pixels over 6 repos × 3 ratios for any product change.
- `lab/bench.py --repo django` — before and after; predicted versus measured recorded here.
- `lab/channels.py --e1 --e2 --g3 <name>` — after any channel change.
- `tests/test_workbench.py` — product and workbench must match each other.
- `python3 lab/gate0.py --dry` — the harness itself, before any human sits it.
- `lab/channels.py --gatec`, `lab/ladder.py`, `lab/gate_d.py` — no browser; after any channel,
  token or rule change.
- `lab/gate_e.py`, and `--scan` — the blades against the corpus's canopy scale; `--habits` — the six
  foliage habits on a twig, after any change to `HABITS` or `placeLeaves`.
- `python3 lab/gate_f.py --dry` — the scrambled control's harness, before any human sits it.
- Gates 0 and A through F above, in order. Any change under `plugin/` also needs a version bump in
  `plugin/.claude-plugin/plugin.json`.

## Language

Every project artefact — plan, commits, PR titles and bodies, code, comments, docs, tests —
is written in English (Niv's ruling, 2026-09-13). The rule covers artefacts only; the
conversation with Niv runs in Hebrew or English as he pleases.
