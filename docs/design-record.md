# Design record

What has been measured about the Treespeak drawing, and what each measurement settled. Every row was
run with the instruments in `lab/` (see `lab/README.md`), with the number predicted before the run.
`KNOWLEDGE_BASE.md` holds the outside evidence the design draws on;
`docs/technobotanical_drawing_methodology.md` is the drawing's specification.

## Stability at 1.0.0

`lab/stability.py`, one new file added to the busiest directory, leaves moved by more than 2 px:
django 0.6%, express 10.8%, flask 0%, gin 0%, react 4.9%, requests 6.4%. No limb turns, and
relayout is a fixed point.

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
