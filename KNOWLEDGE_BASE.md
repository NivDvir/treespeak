# Knowledge Base

External evidence behind this project's design choices. One claim per entry: a direct citation,
a URL, and an evidence tag. No confidence percentages — a claim either cites a controlled
experiment, cites a theoretical/taxonomic framework, cites a design doctrine, or is marked
**NOT ESTABLISHED** because no one has tested it.

Evidence tags:
- **EXPERIMENT** — controlled study with measured outcomes
- **THEORY** — a formal or taxonomic framework, not itself a test
- **DOCTRINE** — a design opinion, stated as such by its own author or by later critics
- **NOT ESTABLISHED** — searched for and not found, or found and explicitly absent (e.g. a paper
  that states the premise but runs no study)

This project's own experiments live in `lab/strategies/*/strategy.json` (see `lab/README.md`);
their `hypothesis` fields are working hypotheses in exactly this document's sense, and graduate
to the product only on Niv's word.

---

## A. Perceptual encoding — what is actually established

### A1. Ranked accuracy of visual channels
**Claim:** Humans decode quantity most accurately from position on a common scale, then
non-aligned position, then length/angle/slope, then area, then volume/curvature, least
accurately from color hue/saturation and shading.
**Evidence:** EXPERIMENT
**Source:** Cleveland, W.S. & McGill, R., "Graphical Perception: Theory, Experimentation, and
Application to the Development of Graphical Methods," *JASA* 79(387), 1984, pp. 531–554.
**Replication:** Heer, J. & Bostock, M., "Crowdsourcing Graphical Perception," CHI 2010 — ran the
same task types via Mechanical Turk and reported results consistent with the 1984 ranking (i.e.
confirmed, not overturned), then extended it with new experiments on rectangular-area perception
(treemap-relevant) and chart-size/gridline effects.
https://idl.cs.washington.edu/files/2010-MTurk-CHI.pdf

**Relevance to this project:** any encoding that maps a quantity (commit count, churn, file size)
onto branch width, leaf area, or color saturation is using the bottom of this ranking. Position
and length-based encodings are the accurate end.

### A2. Bertin's visual variables
**Claim:** Graphic marks can be classified into a fixed set of "visual variables" — position,
size, shape, value (lightness), color/hue, orientation, texture/grain.
**Evidence:** THEORY. Explicitly not derived from controlled experiment — Bertin's own account
describes it as a systematic classification drawn from his cartographic practice; scientific
grounding for the variables was supplied later by other authors (MacEachren, 1995).
**Source:** Bertin, J., *Sémiologie Graphique* (1967) / *Semiology of Graphics* (Eng. trans. 1983).
https://en.wikipedia.org/wiki/Visual_variable

### A3. Mackinlay's APT (expressiveness/effectiveness)
**Claim:** A graphical design should encode exactly the facts in the data (expressiveness), and
among expressive designs, should choose the encoding highest on the Cleveland–McGill accuracy
ranking that the output medium supports (effectiveness).
**Evidence:** THEORY, formalizing A1's experimental ranking into a generative design algorithm.
**Source:** Mackinlay, J., "Automating the Design of Graphical Presentations of Relational
Information," ACM ToG 5(2), 1986.
https://dl.acm.org/doi/10.1145/22949.22950

### A4. Munzner's nested model
**Claim:** Visualization design decomposes into four nested levels — domain problem/data
characterization, operation/data-type abstraction, visual encoding/interaction design, algorithm
design — each with its own failure mode, and each requiring a different kind of validation (field
study for the top level, benchmarking for the bottom).
**Evidence:** THEORY (methodological framework, not itself an experiment).
**Source:** Munzner, T., "A Nested Model for Visualization Design and Validation," IEEE TVCG
15(6), 2009, pp. 921–928.

---

## B. Realism, decoration, and dimensionality

### B1. Data-ink minimalism ("chartjunk")
**Claim (original):** Removing non-data ink improves a chart.
**Evidence:** DOCTRINE. Tufte's own position was not empirically tested when proposed.
**Complication:** a 1994 multi-experiment study found chartjunk's effect on performance was
"highly conditional on the features of the graph and task" — some elements Tufte called junk
measurably helped. A 2007 study found users often preferred non-minimalist charts.
https://www.performancemagazine.org/data-ink-ratio-minimalism-data-visualization/

### B2. Embellishment and memorability
**Claim:** Visually embellished ("chartjunk"-bearing) charts are recalled significantly better
weeks later than plain charts, with no measured cost to comprehension accuracy at time of
reading.
**Evidence:** EXPERIMENT.
**Source:** Bateman, S. et al., "Useful Junk? The Effects of Visual Embellishment on Comprehension
and Memorability of Charts," CHI 2010, pp. 2573–2582.
**Caveat:** a later paper (Li & Moacdieh, 2014) is reported to complicate this with more
task-dependent results; its specific objections were not independently verified for this entry.

### B3. Memorability ≠ comprehension
**Claim:** Visualizations that are memorable at a glance tend to stay memorable, and
human-recognizable objects/icons correlate with memorability — but memorability is explicitly
**not** the same outcome as effectiveness or comprehension.
**Evidence:** EXPERIMENT (~2,070 visualizations, crowdsourced).
**Source:** Borkin, M. et al., "What Makes a Visualization Memorable?" IEEE TVCG 19(12), 2013.
**Live dispute:** Stephen Few has argued memorability research does not address comprehension and
should not license design guidance on that basis; Munzner (who supervised follow-up work in this
line) has acknowledged the dispute as open.
https://tamaramunzner.wordpress.com/2016/01/16/on-the-memorability-debate/

### B4. 3D vs. 2D for quantitative reading
**Claim:** 2D bar charts are read more accurately than 3D bar charts; 3D requires a larger true
difference before viewers can reliably tell values apart.
**Evidence:** EXPERIMENT (psychophysical just-noticeable-difference study), reported secondhand —
the primary source was not independently opened for this entry; treat as lower confidence than
A1/B2/B3.
**Source:** Hughes, B.M., "Just Noticeable Differences in 2D and 3D Bar Charts," *Perceptual and
Motor Skills*, 2001.

---

## C. Metaphor-based software visualization — the direct evidence

### C1. CodeCity — the one controlled experiment with a positive result
**Claim:** A city-metaphor visualization of a codebase (buildings = classes, districts =
packages) beat an Eclipse-IDE-plus-spreadsheet baseline on program-comprehension tasks.
**Evidence:** EXPERIMENT. N=41 (21 academic, 20 industry), 4 locations, 3 countries,
between-subjects, two Java systems (medium/large), 10 comprehension tasks.
**Result:** overall correctness +24.26% for CodeCity vs. baseline (F(1,37)=14.722, p=.001);
overall completion time −12.01% (F(1,37)=4.392, p=.043).
**Qualification, stated by the authors themselves:** the advantage held for *overview*-dependent
tasks; on precision-focused tasks (finding one exact class) CodeCity did **not** outperform the
baseline — "Excel is very efficient." One of the three experimenters was the tool's own author;
graded blind by the other two, but the authors do not claim this fully removes the risk.
**Source:** Wettel, Lanza, Robbes, "Software Systems as Cities: A Controlled Experiment," ICSE
2011.
https://wettel.github.io/download/Wettel11a-icse.pdf

### C2. Replication attempts after CodeCity — null results
**Claim tested:** that 2D/3D/VR environment choice for a city-metaphor visualization
(EvoStreets) affects task time or correctness.
**Result:** "We could not find statistically significant differences among the three
environments with regard to the time needed by the participants to solve the tasks... as well as
the correctness of the supplied answers."
**Evidence:** EXPERIMENT, N=34.
**Source:** Steinbeck, Koschke, Rüdel, ICPC 2019; follow-up: Koschke & Steinbeck, LNI 2022.

**Separately:** a 2025 test of adding semantic zoom to a 3D software-city view: "we could not
show that our implementation increases productivity in software visualization tasks."
**Source:** Hansen, Bamberg, Baumann, Hasselbring, arXiv:2510.00003.
https://arxiv.org/html/2510.00003

### C3. Gource — never empirically evaluated
No controlled experiment or comprehension study of any kind was found for Gource (the
tree-of-commits animation tool this project is most visually adjacent to). It is presented as a
tool/demo, not tested.
**Evidence:** NOT ESTABLISHED.

### C4. Field-wide: most software-visualization tools are never evaluated
**Claim:** across the field's own venues, most proposed visualization approaches ship with no
real evaluation.
**Evidence:** EXPERIMENT/META — full census of the literature, not a sample.
**Source:** Merino, Ghafari, Anslow, Nierstrasz, "A Systematic Literature Review of Software
Visualization Evaluation," JSS 144 (2018), 165–180. Reviewed all 387 full papers from
SOFTVIS/VISSOFT; studied 181 in depth.
**Result:** 62% (113/181) lack a strong evaluation (no evaluation, or only anecdotal/usage-scenario
evidence). Only 29% (53/181) ran an experiment. Authors' stated conclusion: low real-world
adoption follows from "unproven effectiveness and lack of evaluations."
http://scg.unibe.ch/archive/papers/Meri18a.pdf

**Follow-up census** (2013–2019, 105 papers): only 9 of 61 "empirical methodology" papers
addressed evaluation; roughly half of identified tools are no longer available; average tool
lifespan ≈ 3.7 years.
https://ar5iv.labs.arxiv.org/html/2003.00643

---

## D. The naturalism/evolutionary argument, tested link by link

This project's working premise is that a tree-shaped, organic representation should be easier to
read than an abstract one because human vision evolved to parse natural scenes. Below is what
each link of that chain actually has behind it.

### D1. Established — rapid gist extraction from *photographs*
**Claim:** the human visual system categorizes a natural photographic scene (e.g. animal /
no animal) in well under 150ms via largely feed-forward, pre-attentive processing.
**Evidence:** EXPERIMENT.
**Source:** Thorpe, Fize & Marlot, "Speed of processing in the human visual system," *Nature*
381, 1996.
**Scope limit, explicit:** stimuli were real photographs. Neither this paper nor the related
"spatial envelope"/gist work (Oliva & Torralba) claims or tests transfer to synthetic/abstract
displays — that extension is **NOT ESTABLISHED** in this literature.

### D2. Counter-evidence — graphical reading is a learned skill, not an innate given
**Claim:** experts and novices literally *see* different things in the same graphical notation;
comprehension depends on trained use of "secondary notation" (layout, grouping cues), which
novices are specifically unaware of.
**Evidence:** OBSERVATIONAL STUDY.
**Source:** Petre, M., "Why Looking Isn't Always Seeing: Readership Skills and Graphical
Programming," *CACM* 38(6), 1995.
http://www.cs.toronto.edu/~chechik/courses18/csc2125/paper12.pdf
**Direct implication:** this runs counter to an innate/automatic evolutionary-advantage account —
if the advantage were mechanism-level and automatic, it should not be this dependent on training.

### D3. Counter-evidence — effectiveness comes from abstraction, not resemblance
**Claim:** spatial/visual representations aid thought when their structure is congruent with the
content's structure — through selective omission and schematization, not through photographic or
organic resemblance. "Maps are not simply shrunken aerial photographs."
**Evidence:** THEORY/REVIEW, citing controlled experiments (e.g. Zacks & Tversky 1999 on bar vs.
line graphs).
**Source:** Tversky, B., "Visualizing Thought," *Topics in Cognitive Science* 3, 2011.
https://www.tc.columbia.edu/faculty/bt2158/faculty-profile/files/2011_Tversky_VisualizingThoughts.pdf

### D4. Conceptual metaphor theory itself is disputed
**Claim under dispute:** that abstract concepts are cognitively structured via mappings to
concrete source domains (Lakoff & Johnson, 1980) — the theoretical ancestor of "natural imagery
aids thought."
**Evidence:** THEORY, directly challenged.
**Source (critique):** Murphy, G., "On metaphoric representation," *Cognition* 60, 1996 — argues
the strong version (metaphor as constitutive of thought) lacks a coherent processing account, and
the weak version (ordinary structural similarity between independently-represented domains)
explains the same data without requiring "metaphoric representation" at all.
https://dl.icdst.org/pdfs/files/bb8581cb16189273edc2c0f0c2a972ba.pdf
**Its extension into visualization design** (Risch's image-schema framework for InfoVis) is
presented by its own proponent as an unvalidated, falsifiable proposal — Risch states plainly
that "systematic psychological and software user studies are needed to validate or disprove
these predictions."
https://arxiv.org/pdf/0809.0884

### D5. Direct test of a "natural-feeling" representation for hierarchy — negative result
**Claim tested:** cone trees (a richer, more perceptually salient 3D representation of hierarchy)
help users locate data in a document hierarchy versus a conventional 2D tree browser.
**Result:** subjects were **slower** with cone trees, and the gap **widened** as branching factor
increased — despite subjects being subjectively enthusiastic and reporting the 3D view gave a
better intuitive "feel" for structure.
**Evidence:** EXPERIMENT.
**Source:** Cockburn & McKenzie, "An Evaluation of Cone Trees," People and Computers XIV, 2000.
**Why this matters here:** it is the clearest documented case of the exact failure mode this
project risks — a representation that *feels* more natural/intuitive underperforming a plain one
on the actual task.

### D6. The nearest positive counter-example is not naturalistic
**Claim tested:** Beamtrees (a compact, purely geometric hierarchy visualization — stacked
circular beams, no organic metaphor) versus nested/cushion treemaps.
**Result:** significantly more effective for extracting global hierarchical information (12
participants, 4×5 factorial design).
**Evidence:** EXPERIMENT.
**Source:** van Ham & van Wijk, "Beamtrees: Compact Visualization of Large Hierarchies,"
Information Visualization 2(1), 2003.
**Why this matters here:** the one clear comprehension win over conventional hierarchy views in
this literature came from abstract geometric redesign, not from resembling a natural object.

### D7. The paper closest to this project's own premise — untested
**Claim:** a botanical/tree rendering of a large abstract hierarchy is easier to read because
"we can easily see the branches, leaves and their arrangement in a botanical tree" (the authors'
own stated rationale — nearly identical to this project's premise).
**Evidence:** **NOT ESTABLISHED.** The paper contains no user study and no quantitative comparison
to conventional layouts (node-link, treemap). Benefit is asserted as design rationale only,
demonstrated on example datasets.
**Source:** Kleiberg, van de Wetering, van Wijk, "Botanical Visualization of Huge Hierarchies,"
IEEE InfoVis 2001.
https://www.cg.tuwien.ac.at/courses/InfoVis/HallOfFame/2007/Seidl/InfoVis2001%20Botanical%20Visualization%20of%20Huge%20Hierarchies%20%5BErnst%20Kleiberg%5D.pdf

### D8. Cognitive Dimensions of Notations — no dimension for naturalism
**Claim:** a notation's quality cannot be judged in the abstract; every dimension (abstraction
gradient, closeness of mapping, visibility, viscosity, etc.) is only evaluable relative to the
specific activity the user is performing with it, and improving one dimension typically costs
another. There is no dimension corresponding to "resembles a natural object."
**Evidence:** THEORY (design-evaluation framework).
**Source:** Green & Petre et al., "Cognitive Dimensions of Notations," Cognitive Technology 2001.
https://www.cl.cam.ac.uk/~afb21/publications/CT2001.pdf

---

## E. What D1–D8 add up to

The chain "evolution optimized human vision for natural scenes → therefore a natural-looking
data display is easier to understand" has an established first link (D1) and two direct,
on-point tests of its final link, both negative or absent (D5, D7), plus two independent
theoretical lines arguing the mechanism is wrong in principle (D2 on learned skill, D3/D8 on
abstraction-over-resemblance). The one clearly positive result in adjacent territory (D6) did not
use a natural metaphor at all.

This does not mean the premise is false — it means it is untested where it matters most (D7 is
literally the paper that should have tested it and didn't), and where the nearest test exists
(D5), it went the other way.

---

## F. Implications for this project

1. **Reserve the tree metaphor for overview tasks, not precise ones** (C1's own qualification:
   CodeCity lost to a spreadsheet on exact-lookup tasks). A file finder / search should exist
   alongside the tree, not be replaced by it.
2. **Do not encode a quantity that matters through color hue/saturation or leaf/branch area
   alone** (A1) — these are the least accurate channels. Use position/length-based encoding
   (e.g. vertical placement, branch length) for anything the user must compare precisely.
3. **The organic/botanical premise is this project's own D7 gap.** Nothing in the literature
   confirms or denies it for this specific case. Treat every stylistic choice justified by "it
   feels more natural/alive" as a hypothesis, not a settled design fact — which is exactly what
   `lab/strategies/*/strategy.json`'s `hypothesis` field already does for this project's own
   trials (see `lab/README.md`).
4. **Embellishment is not free but not simply costly either** (B2/B3) — it can aid recall without
   costing comprehension, but memorability and understanding are different outcomes and should
   not be conflated when judging whether a change "worked."
5. **Empirical validation is rare in this field, not exhausted** (C4) — the absence of prior
   negative results for a specific design choice is not evidence it works; most designs in this
   space were simply never checked.
6. **A-E measure reading a value; section G measures holding a configuration** — and the second
   is what this project is betting on. Whatever A1 says about comparing quantities, it says
   nothing about whether a whole shape can be learned until a break in it is felt. Any test
   built here has to say which of the two it is testing, because a design can win one and lose
   the other.

---

## G. Expertise, chunking, and the felt anomaly — what sections A-D never tested

Added 2026-09-14 on Niv's argument. Sections A-D ask one question: does a display help someone
*read a value or answer a task*. There is a second, older literature asking a different one:
does a display let a trained eye hold a whole configuration, and feel it when the configuration
is wrong. The two are not the same effect and the second is the one this project is betting on.

### G1. The chess result — expertise is chunking, and it collapses on random boards
**Claim:** Chess masters reconstruct a briefly shown position far better than beginners, and
that advantage very nearly disappears when the pieces are placed at random instead of taken
from a real game. The masters are not remembering pieces; they are remembering a small number
of meaningful configurations.
**Evidence:** EXPERIMENT.
**Source:** Chase, W.G. & Simon, H.A., "Perception in Chess," *Cognitive Psychology* 4(1),
1973, 55-81; building on de Groot, A.D., *Thought and Choice in Chess* (1946/1965).
https://pubmed.ncbi.nlm.nih.gov/9709441/ (Gobet & Simon's review, which restates the original
finding and the chunk estimate of roughly 50,000)

### G2. The qualification — the advantage on random boards is small, not zero
**Claim:** With enough trials the skill effect on *random* positions is reliably present, just
much smaller. Chase and Simon's "vanishes" is too strong; chunks generalise a little.
**Evidence:** EXPERIMENT.
**Source:** Gobet, F. & Simon, H.A., "Recall of rapidly presented random chess positions is a
function of skill," *Psychonomic Bulletin & Review* 3(2), 1996, 159-163.
https://link.springer.com/article/10.3758/BF03212414
**Why it matters here:** the mechanism is real but it is not magic, and the honest version of
the claim is "much better on lawful material, a little better on anything".

### G3. The same result, on programmers, with programs instead of boards
**Claim:** Experienced programmers recall a normal program far better than a scrambled one,
and the skill advantage goes with the scrambling. For the most experienced group the reported
difference is about three to one — 18 lines recalled from a normal program against 6 from a
scrambled one.
**Evidence:** EXPERIMENT. The three-to-one figure is quoted from a later paper's account of the
study; the primary was not opened for this entry.
**Source:** McKeithen, K.B., Reitman, J.S., Rueter, H.H. & Hirtle, S.C., "Knowledge
organization and skill differences in computer programmers," *Cognitive Psychology* 13(3),
1981, 307-325.
https://www.sciencedirect.com/science/article/abs/pii/0010028581900128
**Why it matters here:** this is the chess experiment run on this project's own material. The
effect is not a chess curiosity; it is documented for code.

### G4. Experts are disrupted by violations of convention, not only by errors
**Claim:** Expert programmers carry "programming plans" (stereotyped fragments) and "rules of
discourse" (conventions about how plans compose). A program that computes the right answer but
breaks a convention costs experts more than it costs novices — the expert advantage shrinks on
unidiomatic code, because the expectation the expert brings is what is being violated.
**Evidence:** EXPERIMENT, reported secondhand. The primary is a scanned PDF that could not be
read for this entry, so the direction is recorded and the effect sizes are not.
**Source:** Soloway, E. & Ehrlich, K., "Empirical Studies of Programming Knowledge," *IEEE
Transactions on Software Engineering* SE-10(5), 1984, 595-609.
https://dl.acm.org/doi/10.1109/TSE.1984.5010283
**Why it matters here:** this is the "feeling the slap" half. Expertise shows up not only as
better recall of the lawful case but as discomfort in the unlawful one.

### G5. What G1-G4 add up to, and what they do not say

They establish that on lawful material, a trained reader holds far more of a configuration than
an untrained one, that the effect collapses when the lawfulness is removed, and that it has been
shown for code. They say nothing about whether a *drawing* of a repository can become such
material. No study found here has tried it. That is this project's own gap, and it is a
different gap from D7's: D7 asked whether a botanical layout is easier to read, and the answer
was never tested. This asks whether a botanical layout can be learned until a break in it is
felt, which nobody has asked at all.

Three things follow for the design, and they are sharper than anything in A-D:

1. **Lawfulness is a hard precondition, not a preference.** Chunks can only form against a
   mapping that holds still: the same structure must draw the same way, today and tomorrow.
   Measured in this repository 2026-09-14 — adding one file to the busiest directory moved 3%
   of sinatra's leaves and 0% of chi's more than two pixels, median movement 0.2 and 0.9 pixels.
   The precondition holds. The predicted figure before the run was over 50%, so this was a
   pleasant surprise and it is what `LCACHE`'s order stability and the 0.5.11 fixed-point fix
   are worth.
2. **The right experiment is the scrambled control, and it cannot be run on a naive observer.**
   Chase and Simon's design needs an expert. The equivalent here is: after real exposure, show
   the reader their own repository's tree and a scrambled version with identical parts, and see
   whether the difference is felt. A first-glance quiz on unfamiliar repositories, which is what
   Gate 0 was, measures the one thing this literature says the effect is *not* about.
3. **What the drawing must carry is the configuration, not the datum.** A1's ranking still
   governs any quantity a reader must *compare*. It says nothing about whether a whole shape can
   be held in mind, which is the claim here.

### G6. The reader's throughput is about ten bits per second, whatever the task
**Claim:** Measured across very different tasks — typing, speech, reading, memory sport,
blindfolded speed-cubing, video-game play — the information rate of human behaviour comes out
near 10 bits per second, against a sensory inflow the authors put near 10^9 bits per second.
They argue that the "outer" sensory brain is massively parallel while the "inner" brain that
decides what to do is serial, and that this is why thought feels slow and single-threaded.
**Evidence:** THEORY. A review and an argument built on measurements it compiles from others'
experiments; it runs no new study.
**Source:** Zheng, J. & Meister, M., "The Unbearable Slowness of Being: Why do we live at
10 bits/s?", *Neuron* 113(2), 2025, 192-204. https://doi.org/10.1016/j.neuron.2024.11.008
Preprint: https://arxiv.org/abs/2408.10234
**Why it matters here:** the budget is fixed and small. Code written by an assistant arrives
faster than ten bits per second can read it line by line, and no display raises the rate. What a
display can change is the unit the rate is spent on: G1-G3 say a trained reader spends it on
configurations, not on pieces, so a chunk read at ten bits per second covers far more code than
a line does. That is the whole case for a lawful drawing, and it names the limit of the bet:
nothing here shows a drawing is a better unit than text, only that the unit, not the rate, is
what is open to design. It is also the measured fact behind the line the project is named for
(the naming decision of 2026-10-16): the human at bits per second is the tree.
**What it does not establish:** the paper is about behaviour and decision, not about reading
pictures or code, and the figure is a review's estimate across tasks, not a measurement on
programmers.
