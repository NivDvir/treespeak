<!-- The live plan. KNOWLEDGE_BASE.md holds the external evidence this project draws on;
     this holds the project's own measurements, its gates, and the decisions taken on them.
     Every gate verdict here was run in lab/, and a claim without a measurement behind it does
     not belong in the settled table. Started 2026-09-14, current as of 2026-09-15. -->

# the-growing-tree — strategy and staged plan (2026-09-14)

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
| Gate 0 as built is void | the control scored 17%, below a four-way guess; three design errors, all recorded |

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

### Stage E — language, resolved as form (three days, lab only)

Language leaves colour entirely and becomes organ outline. Form has no palette ceiling: an
outline can hold far more than the four categories colour could.

**Gate E:** eight outlines distinguishable at the canopy scale the corpus actually produces,
tested by rendering and pixel comparison, not by assertion.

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

- `pytest -q` at the root — baseline 59 passed, 6 skipped; it must not drop.
- `git diff --stat plugin/` on every lab or docs commit — must come back empty.
- `lab/pixeldiff.py` — zero differing pixels over 6 repos × 3 ratios for any product change.
- `lab/bench.py --repo django` — before and after; predicted versus measured recorded here.
- `lab/channels.py --e1 --e2 --g3 <name>` — after any channel change.
- `tests/test_workbench.py` — product and workbench must match each other.
- `python3 lab/gate0.py --dry` — the harness itself, before any human sits it.
- Gates 0 and A through F above, in order. Any change under `plugin/` also needs a version bump in
  `plugin/.claude-plugin/plugin.json`.

## Language

Every project artefact — plan, commits, PR titles and bodies, code, comments, docs, tests —
is written in English (Niv's ruling, 2026-09-13). The rule covers artefacts only; the
conversation with Niv runs in Hebrew or English as he pleases.
