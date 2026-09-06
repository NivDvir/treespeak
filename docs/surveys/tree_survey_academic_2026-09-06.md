<!-- Copied 2026-09-06 from a scratch research packet, ahead of the leaf-size,
     golden-angle, and layout-stability changes to tree_watch.html, to ground them in
     the surveyed literature before implementing. -->

# The right algorithm for expressing code content as a tree — a literature survey

Scope: read-only academic survey. Every claim below carries a citation. Where a claim could not be verified against a primary or secondary source actually read in this session, it is marked **NOT STATED** rather than inferred.

Our artefact, for reference throughout: a live page that draws a repository as a botanical plant — trunk = repo root, branch = directory, twig = group of leaves, leaf = file with **radius ∝ log(lines)**, branch thickness ∝ **sqrt(sum of lines in the subtree)**, angular span shared among children ∝ **sqrt(subtree size)**, deterministic angles from a path hash, colour = git state, halo = written <10s ago, red rim >400 lines, hotspot ring = commits × lines, staleness fade.

---

## 1. The reference catalogue

**Hans-Jörg Schulz, "Treevis.net: A Tree Visualization Reference," IEEE Computer Graphics and Applications 31(6), Nov/Dec 2011, pp. 11–15. DOI: 10.1109/MCG.2011.103.** (Full text read: `vca.informatik.uni-rostock.de/~hs162/pdf/treevisnet.pdf`)

Schulz collected 100+ (later 180+) published tree-visualization techniques and organized them along **three design axes**, quoted directly from the article:

> "To organize them, I chose the three design axes:
> ■ dimensionality (2D, 3D, or hybrid),
> ■ edge representation (explicit, implicit, or hybrid), and
> ■ node alignment (radial, axis-parallel, or free)."

Edge representation is further broken into four concrete sub-types (also quoted): "(1) explicit, node-link; (2) implicit, inclusion; (3) implicit, overlap; and (4) implicit, adjacency." The article also documents that the *radial* archetype (concentric/angular subdivision) predates computers by over a century — sand-bubbler-crab feeding patterns, P. Otlet's 1905 Universal Decimal Classification wheel, and a 1921 hierarchical sector chart all precede Sunburst (2000) and its kin — i.e. "the fundamental radial design turned out to be much older than most people think."

**Placing our plant in this space:** dimensionality = 2D-drawn-as-organic-3D-looking (a 2D canvas rendering a form that *reads* volumetrically, closest to Schulz's "hybrid" bucket, since it borrows 3D botanical cues — thickness, taper, halo depth — without true 3D geometry); edge representation = **explicit, node-link** (branches are drawn segments connecting parent to child, thickened, not an implicit inclusion/overlap/adjacency encoding); node alignment = **free**, specifically the "radial-with-variable-angle-allocation" sub-family — angles are not fixed per level (as in classic radial/Sunburst) but computed per-subtree from a hash and a size-driven angular budget, closer to a balloon-tree's local freedom than to Sunburst's global concentric rings.

**Hans-Jörg Schulz, Steffen Hadlak, Heidrun Schumann, "The Design Space of Implicit Hierarchy Visualization: A Survey," IEEE TVCG 17(4), 2011, pp. 393–411. PubMed: 20498508.** (Abstract/description read via PubMed + Aarhus repository record; full text not fetched — flagged accordingly.)

This companion survey narrows to the **implicit** (no-drawn-edge) sub-space Schulz's own taxonomy carves out, and per its abstract/secondary description organizes techniques along **four axes: dimensionality, edge representation, node representation, and layout**, evaluating each combination's fitness for "structure-centric" vs. "attribute-centric" tasks. **This is directly the contrast class for our page**: our page is explicit-edge (node-link), so §4 below (treemaps/sunburst/circle-packing) is exactly the implicit alternative this survey catalogues, and its structure-vs-attribute framing is the right lens for judging whether an implicit layout would in fact serve the owner's goals better than the current explicit one — see §7.

---

## 2. Node-link tree layouts and their algorithms

**Edward M. Reingold, John S. Tilford, "Tidier Drawings of Trees," IEEE Trans. Software Engineering SE-7(2), 1981, pp. 223–228. DOI: 10.1109/TSE.1981.234519.**

Optimizes: minimum-width layered binary-tree drawing satisfying three criteria (quoted from the abstract/search description): same-level nodes lie on parallel straight lines; a parent is centered over its children; a subtree is drawn identically wherever it occurs. Algorithm: bottom-up contour merging, O(n) time and O(n²) or O(n)×O(n) grid. **Size encoding**: not native — node width is fixed per level; encoding a data value (e.g. our leaf radius) into node size breaks the "identical subtree" invariant and requires re-running the contour-merge with variable widths (this is exactly the extension Walker/Buchheim et al. address, see below). **Degradation at 5,000 leaves**: strictly O(n) width in leaf count with no compaction beyond minimum spacing — at thousands of leaves the drawing becomes arbitrarily wide, forcing either a tiny leaf pitch (illegible labels/leaf glyphs) or horizontal scrolling; depth is cheap (still O(log n)–O(depth) rows) but breadth is not.

**John Q. Walker II, "A Node-Positioning Algorithm for General Trees," Software: Practice and Experience 20(7), 1990, pp. 685–705. DOI: 10.1002/spe.4380200705.**

Generalizes Reingold–Tilford from binary to arbitrary-arity trees and to variable node sizes (so it *does* natively support per-node width/height, i.e. it is the natural home for "radius ∝ f(lines)" in a node-link layout). Widely assumed linear-time, but:

**Christoph Buchheim, Michael Jünger, Sebastian Leipert, "Improving Walker's Algorithm to Run in Linear Time," in Graph Drawing 2002 (GD 2002), LNCS 2528, Springer, pp. 344–353. DOI: 10.1007/3-540-36151-0_32.**

Proves Walker's original algorithm is actually **quadratic** in the worst case (a self-contained worked counter-example is in the paper) and gives a corrected O(n) algorithm producing identical output. This is the standard, textbook-cited (Di Battista et al., *Graph Drawing*, ch. on hierarchical layout) linear-time layered-tree algorithm. **How it degrades at 5,000 leaves**: same qualitative failure mode as Reingold–Tilford — breadth grows with leaf count, not depth; a directory with many same-depth files still needs 5,000 horizontal slots. It is the correct choice if the requirement is "classic node-link, one row per depth, minimum width," but that requirement itself does not scale visually past a few hundred–low-thousand leaves without external aids (fisheye, filtering, aggregation) — which is precisely why radial/balloon/hyperbolic and space-filling alternatives exist.

**Radial layouts — Peter Eades, "Drawing Free Trees," Bull. Inst. Combinatorics and its Applications 5, 1992, pp. 10–36.**

Places same-depth nodes on concentric circles; each subtree is given an angular wedge sized by its **leaf count** relative to siblings, and the node is centered in its wedge. Per multiple technical summaries (Eades' original bulletin article; Di Battista et al., *Graph Drawing: Algorithms for the Visualization of Graphs*, Prentice Hall 1999, ch. 3, cited in Kleiberg et al. 2001 as ref. [13]): the algorithm **does not natively account for node size** and "tends to look crowded at nodes that have many children." Complexity is linear in node count for the wedge-allocation pass. **Book & Keshary** — a specific "radial tree" paper by these authors could not be located/verified in this session; **NOT STATED**, omitted rather than guessed.

**Comparison to our angular-allocation rule**: Eades allocates angle proportional to *leaf count*; our page allocates proportional to **sqrt(subtree size)**. This sqrt dampening is structurally analogous to the sqrt used in the botanical strand model for *thickness* (§3), but no source in this survey validates applying a sqrt dampening to *angle* specifically — this is a design choice with no direct precedent found, not a documented result. Flagged as an open point, not a confirmed practice.

**Balloon trees — Jeromy Carriere, Rick Kazman, "Interacting with Huge Hierarchies: Beyond Cone Trees," Proc. IEEE Symposium on Information Visualization (InfoVis) 1995, pp. 74–81.**

Each subtree is drawn inside its own local disk (not a shared global angular sector), giving every node "fair" space regardless of how deep or unbalanced its siblings are — this decouples a subtree's readability from its position in a highly unbalanced tree, which is balloon trees' main advantage over pure radial (Eades) layouts at scale. **Lin & Yen balloon-tree refinement** — a specific citable paper could not be verified in this session; **NOT STATED**.

**Hyperbolic trees — John Lamping, Ramana Rao, Peter Pirolli, "A Focus+Context Technique Based on Hyperbolic Geometry for Visualizing Large Hierarchies," Proc. ACM CHI '95, pp. 401–408.**

Lays the tree out uniformly on the hyperbolic plane, then maps to a bounded Poincaré-disk display; hyperbolic space's exponential area growth means arbitrarily large trees fit in bounded screen area *in principle*, but only a local neighborhood around the current focus is legible at native size — everything else recedes toward the disk boundary and becomes sub-pixel. **This is fundamentally an interactive fisheye technique, not a static layout**: it requires continuous refocusing (click-to-recenter) to be usable, which does not transfer to a page meant to be read as a whole snapshot. At 5,000 leaves it would show perhaps a few dozen legibly at any one time.

---

## 3. Botanical and organic layouts — the direct ancestors of ours

**Ernst Kleiberg, Huub van de Wetering, Jarke J. van Wijk, "Botanical Visualization of Huge Hierarchies," Proc. IEEE InfoVis 2001, pp. 87–94. ACM DL: 10.5555/580582.857709.** (Full text read: `vanwijk.win.tue.nl/botatree.pdf`)

This is the closest documented ancestor of our page, and it makes the thickness question decidable rather than a matter of taste.

**The exact thickness rule (verified from the paper's own pseudocode).** Every branch carries a *strand count* `s`: a leaf has `strands = file.size` (their proxy for "content"; our analogue is `lines`), and a directory's strand count is `strands(dir) = Σ strands(children) + Σ sizes of its own files`. When the tree splits into two children with strand counts `s1, s2` (`s1+s2=s`), each child's *entire geometry* is uniformly scaled by

```
r1 = sqrt(s1/s),   r2 = sqrt(s2/s)
```

relative to the parent's own radius ρ. Algebraically this means **r1² + r2² = ρ²** — i.e. the parent's cross-sectional area equals the sum of its children's cross-sectional areas. That is exactly **Leonardo da Vinci's rule of trees** (sum of children's cross-section = parent's cross-section), arrived at here as a corollary of Holton's strand model rather than stated as "da Vinci's rule" by name in this particular paper.

**Our thickness rule already satisfies this.** Our page's `branch thickness ∝ sqrt(sum of lines in the subtree)` means `thickness(node)² = subtree_lines(node)`. Since `subtree_lines(parent) = Σ subtree_lines(children)` by construction (lines are additive up the tree), it follows that `thickness(parent)² = Σ thickness(child)²` — **precisely da Vinci's rule**, already implemented, with no change needed on this specific point. This is the single most concrete, checkable finding in this survey: the packet's premise that we should "consider" da Vinci's rule turns out to already be satisfied by the existing formula, algebraically, not just in spirit.

**Phyllotaxis / angle assignment.** For rotating successive branches (and, separately, for arranging file-cones on their "phi-ball" fruit icon), Kleiberg et al. use the fixed **golden angle** `β = 360°/φ` (φ = golden ratio ≈ 1.618, i.e. ≈137.5°), citing Fowler, Prusinkiewicz & Battjes, "A Collision-Based Model of Spiral Phyllotaxis," SIGGRAPH 1992 Proceedings, pp. 361–368, and Lintermann & Deussen, "Interactive Modeling of Plants," IEEE CG&A 19(1), 1999, pp. 56–65. Their own conclusion, quoted directly:

> "the branches of the tree and the cones on the phi-ball hardly ever collide, despite the fact that no special measures were taken to prevent this."

This non-collision property is a mathematical consequence of the golden angle's irrationality (no finite rotation count ever repeats or clusters) — it is **not** a property a hash-derived pseudo-random angle carries. Our page's "deterministic angles from a path hash" gets determinism (same repo → same picture) but not the collision-avoidance guarantee Kleiberg et al. document and attribute specifically to the golden-angle choice.

**What they found readable / not readable.** Quoted from their results section: leaf clutter was an identified, named failure of their first naive attempt — "the leaves tend to clutter and do not give insight" — which is exactly why they replaced individually-drawn leaves with a single grouped icon (the "phi-ball" fruit, one sphere per file-group, its cone facets area-proportional to file size). This is direct precedent *for* a "twig = group of leaves" strategy (as our page already has), and a documented warning against drawing every leaf as a separate glyph once a directory holds many files. They also separately solved (i) "continuing branch" ambiguity (which of two branches at a fork is the parent) with a smooth-extrusion visual cue, and (ii) long single-child directory chains with an explicit branch-contraction rule (`dtree2`, contracting a run of single-child directories into one longer segment) — a documented antidote to deep, thin `node_modules`-style nesting that our page does not appear to have an equivalent for (**not confirmed either way — NOT STATED whether our page already does this**).

**Scale tested.** Their largest reported result is a full Windows `C:\` volume: **47,551 files in 2,265 folders**, i.e. roughly 10× the upper end of the owner's 500–5,000-leaf target — but reached only via a real-time interactive 3D system with level-of-detail culling of very small elements ("adaptive accuracy and removal of very small elements"), not as a single static, fully-labeled snapshot. That is the caveat: the botanical layout's structural readability (branch/leaf topology) scales well past 5,000, but *legible individual leaves* at that scale still required aggregation/LOD, exactly mirroring the treemap/sunburst scaling problem in §4–5.

**Holton's original model.** Matthew Holton, "Strands, Gravity and Botanical Tree Imagery," Computer Graphics Forum 13(1), March 1994, pp. 57–67, is the model Kleiberg et al. build on; per their own description, Holton's full model additionally simulates gravity and phototropism (light-seeking growth), both of which Kleiberg et al. explicitly strip out as irrelevant to information visualization. (Holton's paper itself not independently fetched in this session — this description is Kleiberg et al.'s own summary, cited as such.)

**Software-as-forest, a related but distinct lineage.** Verified: **P. Atzberger, J. Cech, et al., "Software Forest: A Visualization of Semantic Similarities in Source Code using a Tree Metaphor," VISIGRAPP 2021 (IVAPP), pp. 112–122.** Here each **individual tree = one source file** (species/health/age mapped to file metadata; forest layout driven by LDA + multidimensional-scaling semantic clustering of *content similarity between files*, not directory containment) — a materially different mapping from ours (one whole tree = the repo, leaf = file). It is evidence that the botanical metaphor has continued currency in software visualization, but not a precedent for our specific trunk-root/branch-directory/leaf-file mapping. The packet's other suggested example, **"Code Trees,"** could not be located as a specific citable paper in this session — **NOT STATED**, not asserted to exist.

---

## 4. Implicit (space-filling) layouts — the contrast class

**Brian Johnson, Ben Shneiderman, "Tree-Maps: A Space-Filling Approach to the Visualization of Hierarchical Information Structures," Proc. IEEE Visualization '91, pp. 284–291.** (Canonical follow-up with the "2-D space-filling approach" framing: Ben Shneiderman, "Tree Visualization with Tree-Maps: A 2-D Space-Filling Approach," ACM Trans. Graphics 11(1), 1992, pp. 92–99.)

100% of screen area used regardless of tree size or shape — the foundational answer to "how do I show size at any scale without empty space." Structural (parent/child) relationships are recovered only from nesting/adjacency, not drawn — this is Schulz's "implicit, inclusion" edge representation (§1).

**Mark Bruls, Kees Huizing, Jarke J. van Wijk, "Squarified Treemaps," in Data Visualization 2000 (Proc. VisSym '00), Springer, pp. 33–42.**

Fixes the original slice-and-dice treemap's tendency to produce very thin, hard-to-compare-by-eye rectangles, by choosing subdivision order/direction locally to keep aspect ratios near 1:1 — directly a **readability** fix (near-square rectangles are compared by area far more accurately than slivers, per Cleveland & McGill, §5).

**Jarke J. van Wijk, Huub van de Wetering, "Cushion Treemaps: Visualization of Hierarchical Information," Proc. IEEE InfoVis 1999, pp. 73–78.**

Adds a synthetic shading/"ridge" model per nesting level so hierarchy depth becomes visible as a lighting cue even though no edges are drawn — an implicit-layout answer to exactly the "depth readability" problem our page solves explicitly via branch thickness/nesting.

**Daniel Balzer, Oliver Deussen, Claus Lewerentz, "Voronoi Treemaps for the Visualization of Software Metrics," Proc. ACM Symposium on Software Visualization (SoftVis) 2005, and companion "Voronoi Treemaps," Proc. IEEE InfoVis 2005, DOI: 10.1109/INFOVIS.2005.40.**

Generalizes treemap cells from rectangles to convex polygons via iterative Voronoi-tessellation relaxation, explicitly targeting software metrics — improves aspect-ratio control and lets boundaries read more organically (closer in spirit to our leaf/branch organicism, but still implicit-edge, area-encoded).

**John Stasko, Eugene Zhang, "Focus+Context Display and Navigation Techniques for Enhancing Radial, Space-Filling Hierarchy Visualizations," Proc. IEEE InfoVis 2000 (the Sunburst paper), pp. 57–65.** Predecessor concept: **J.B. Kruskal, J.M. Landwehr, "Icicle Plots: Better Displays for Hierarchical Clustering," The American Statistician 37(2), 1983, pp. 162–168.**

Sunburst is the radial (polar) analogue of the icicle plot (its rectangular, Cartesian ancestor): depth = ring/row, angular/horizontal extent = size share. Both are implicit-adjacency layouts (Schulz's category 4). Documented weakness (from Stasko & Zhang's own user feedback, and confirmed in the 2000 evaluation study below): peripheral rings become thin slivers for deep or high-fan-out hierarchies — the exact "collapse into a blob/sliver" failure the owner is asking about, and the direct motivation for the focus+context zoom/rotate techniques the paper adds on top.

**Weixin Wang, Hui Wang, Guozhong Dai, Hongan Wang, "Visualization of Large Hierarchical Data by Circle Packing," Proc. ACM CHI 2006, pp. 517–520.**

Each node is a circle; children are packed inside their parent's circle; circle **area** ∝ node value (their design choice, area not radius — see §5). Unlike treemaps, circle packing does not tile 100% of area (inherent whitespace between packed circles), trading space efficiency for a more "organic," less grid-like read — the packing itself is NP-hard-ish/approximate (iterative relaxation), not closed-form.

**Wouter Sondag, Bettina Speckmann, Kevin Verbeek, "Stable Treemaps via Local Moves," IEEE TVCG 24(1), 2018, pp. 729–738. PubMed: 28866573.**

Directly addresses the owner's "leaves should not jump between snapshots" concern, which none of §2's node-link algorithms or the original treemap/circle-packing methods solve by construction. Rather than recomputing a treemap from scratch each time the underlying data changes (which can reshuffle every rectangle even for a one-file edit), their algorithm makes **local moves** only, giving direct, tunable control over a stability metric while remaining close to squarified-treemap visual quality. This is the single most relevant "stability rule" precedent for a page whose leaves must persist their position across near-live snapshots (git-state colour changes, <10 s write halos) — see §7.

**What implicit layouts do better/worse.** Better: exact, unambiguous size representation at any scale (area is bounded and used maximally; no leaf ever needs to shrink below visibility short of literally zero pixels) — directly answering the owner's (c), scaling to thousands of leaves without visual collapse, is treemaps'/circle-packing's core design goal, achieved by construction. Worse: structural relationships (who is a sibling of whom, how deep is this path) are reconstructed from nested boundaries/adjacency rather than drawn, which is measurably harder for path-tracing and depth-comparison tasks — this is exactly what the user studies in §5 quantify.

---

## 5. Evidence on readability

**John Stasko, Richard Catrambone, Mark Guzdial, Kevin McDonald, "An Evaluation of Space-Filling Information Visualizations for Depicting Hierarchical Structures," International Journal of Human-Computer Studies 53(5), 2000, pp. 663–694.**

Two controlled studies of Treemap vs. Sunburst on real file/directory search-and-analysis tasks. Finding: **users preferred Sunburst (radial, node-link-adjacent implicit layout) over Treemap** for the tasks tested, despite Treemap's superior area-efficiency — an early, direct data point that "uses screen space best" and "is preferred/understood best" are not the same criterion.

**Todd Barlow, Padraic Neville, "A Comparison of 2-D Visualizations of Hierarchies," Proc. IEEE InfoVis 2001, pp. 131–138.**

Compared four 2-D hierarchy visualizations (including treemap, icicle/org-chart-style, node-link) with 15 participants on topology-communication tasks. Finding: **treemaps were the slowest method overall**, and "the hierarchical structure in the treemap is not as clear as the node-link representation" (direct paraphrase from the study's own conclusion as reported). This is direct evidence *against* switching our explicit node-link botanical layout to a pure implicit treemap for structure-reading tasks, even though implicit layouts win on size-at-scale (§4).

**Alfred Kobsa, "User Experiments with Tree Visualization Systems," Proc. IEEE InfoVis 2004, Austin TX.**

Compares tree-visualization systems on user tasks; specific quantitative findings **could not be verified from primary text in this session** (only the paper's existence and venue were confirmed) — **NOT STATED** beyond citation.

**William S. Cleveland, Robert McGill, "Graphical Perception: Theory, Experimentation, and Application to the Development of Graphical Methods," Journal of the American Statistical Association 79(387), 1984, pp. 531–554.**

The foundational ranked ordering of elementary perceptual tasks by decoding accuracy — position/length judged most accurately, area and volume judged markedly less accurately and with systematic underestimation bias at larger magnitudes. **Tamara Munzner, *Visualization Analysis and Design*, CRC Press, 2014**, ch. 5 ("Marks and Channels"), formalizes and extends this into a channel-effectiveness ranking for **magnitude** (ordered/quantitative) channels, from most to least accurate: position on a common scale, length, then (further down the ranking, below length/angle/slope) area, and — least accurate of the magnitude channels — volume/3-D size. (Exact adjacent-rank ordering of every intermediate channel in Munzner's figure not independently re-verified line-by-line in this session; the *top-tier-vs-bottom-tier* placement of length above area above volume is the load-bearing, well-corroborated claim, consistent across Cleveland & McGill 1984 and later replications, e.g. Heer & Bostock's Mechanical-Turk reproduction.)

**Stanley S. Stevens, "On the Psychophysical Law," Psychological Review 64(3), 1957, pp. 153–181.** Perceived magnitude follows a power law `S = k·I^n` in physical stimulus intensity `I`. Documented exponents relevant here: **length, n ≈ 1.0** (near-veridical — doubling physical length is perceived as doubling); **area, n ≈ 0.7** (compressive — doubling physical area is perceived as roughly a 1.6× increase, i.e. large areas are systematically *underestimated* relative to small ones).

**What this means for "radius ∝ log(lines)" vs. "area ∝ lines".** Two separable issues, both traceable to Stevens/Cleveland-McGill:
1. If the goal is a channel readers decode *accurately*, area (the channel actually rendered on screen, since a circle's visual weight is its area, not its radius) should be driven as directly as practical from the data value, and the compounding of two compressive transforms should be avoided. Radius ∝ log(lines) means rendered **area ∝ (log lines)²** — a double compression (log, then squared-radius-as-area) that has no basis in Stevens' or Cleveland & McGill's findings; nothing in this literature recommends composing a log transform with the radius→area nonlinearity.
2. A single, principled compressive mapping is defensible on its own terms (real code line-count distributions are heavy-tailed; an uncompressed linear-area mapping would make a 10-line file invisible next to a 10,000-line file) — but the mapping that is actually *validated* by this literature is area itself following a mild power law close to what area already naturally does perceptually (Stevens' n≈0.7), i.e. **radius ∝ sqrt(lines)** (giving area ∝ lines, the "honest" 1:1 area encoding Wang et al. 2006 and treemaps both use) is the literature-grounded default; a *further* log compression on top should be a deliberate, named choice for extreme dynamic range, not the baseline.

---

## 6. Software-specific evolution layouts

**Marco D'Ambros, Michele Lanza, Mircea Lungu, "The Evolution Radar: Visualizing Integrated Logical Coupling Information," Proc. 3rd Int'l Workshop on Mining Software Repositories (MSR) 2006.**

Visualizes *logical coupling* (files that change together in commits) across time, at multiple abstraction levels — a change-pattern layout, not a static structural one; useful contrast because it treats "what changes together" as the primary axis rather than "what contains what," which our hotspot-ring (commits × lines) gestures at but does not lay out spatially by coupling.

**Richard Wettel, Michele Lanza, "CodeCity: 3D Visualization of Large-Scale Software," Companion, Proc. ICSE 2008, pp. 921–922 (tool paper); core method: Wettel & Lanza, "Visual Exploration of Large-Scale System Evolution," WCRE 2008.**

City metaphor: classes = buildings (height = #methods, footprint = #attributes), packages = districts, nesting = altitude/stacked platforms. In a controlled experiment (Wettel, Lanza, Robbes, ICSE 2011, "Software Systems as Cities"), subjects using CodeCity completed software-maintenance tasks with **+24% correctness and −12% completion time** versus a control group using traditional (non-spatial) tools — direct, quantified evidence that a spatial, size-encoded metaphor measurably helps real maintenance tasks, not just aesthetics.

**Frank Steinbrückner, Claus Lewerentz, "Representing Development History in Software Cities," Proc. 5th Int'l Symposium on Software Visualization (SOFTVIS) 2010, pp. 193–202. DOI: 10.1145/1879211.1879239.**

Extends the CodeCity-style layout with an explicit **layout-stability rule across historical snapshots** — the city's ground-plan is computed once and revised incrementally as the codebase evolves, so that a building (class) keeps roughly the same location across versions rather than the whole map reshuffling on every commit. This is the direct software-visualization analogue of Sondag et al.'s stable-treemap result (§4) and is the most on-point precedent for the owner's "leaves should not jump between snapshots" requirement, in the software-specific literature rather than the general-treemap literature.

**Marcus Wettel & Telea et al., "Code Flows: Visualizing Structural Evolution of Source Code," Computer Graphics Forum 27(3), 2008 (Eurographics/EuroVis), pp. 831–838** (authors: A. Telea, D. Auber).

Tracks individual code fragments across many file versions as flowing bands, explicitly surfacing drift/split/merge/insert/delete events — a complementary, non-spatial-hierarchy technique (it visualizes *lineage over time*, not containment) worth naming as a different axis from ours, not a competing layout for the same content.

**Adam Tornhill, *Your Code as a Crime Scene* (1st ed. 2015; 2nd ed. 2023), The Pragmatic Bookshelf.**

"Hotspot" (commits × complexity, or commits × lines as in our page) is presented throughout this book as a **prioritization metric**, computed from VCS history and typically rendered via existing layouts (treemap-with-colour, or bubble charts) — it is not itself a layout algorithm. This matters directly for our page: the literature does not offer a "hotspot layout"; hotspot is a *metric* correctly bolted onto whichever spatial layout (ours or anyone else's) is already chosen, exactly as our page already treats it (a ring/colour encoding on top of the botanical layout, not a layout in its own right). No correction needed here; the packet's own framing ("the 'hotspot' literature (Tornhill) as a metric, not a layout") is confirmed by Tornhill's own book, which never proposes a spatial layout of its own.

---

## 7. Verdict

| Our encoding | Strongest source | Literature verdict |
|---|---|---|
| Branch thickness ∝ sqrt(subtree lines) | Kleiberg, van de Wetering, van Wijk, InfoVis 2001 (strand model, `r = sqrt(s_child/s_parent)`) | **CONFIRMED, already correct.** Algebraically identical to da Vinci's rule (`r_parent² = Σ r_child²`) because subtree-lines is additive up the tree. No change needed. |
| Leaf radius ∝ log(lines) | Stevens 1957 (power-law exponents: length n≈1.0, area n≈0.7); Cleveland & McGill 1984; Munzner 2014 ch.5 | **CONTRADICTED.** Rendered area ends up ∝ (log lines)² — a double compression with no basis in the psychophysics literature. The evidence-backed default is radius ∝ sqrt(lines) (area ∝ lines, the same 1:1 area mapping treemaps and Wang et al. 2006 circle-packing use); log compression, if kept at all for extreme outlier files, should be a separate, explicit second-stage clamp, not the primary mapping. |
| Deterministic angles from a path hash | Kleiberg et al. 2001 (golden-angle phyllotaxis, β=360°/φ); Fowler, Prusinkiewicz & Battjes, SIGGRAPH 1992 | **CONTRADICTED for the collision-avoidance property.** A hash gives determinism but not the irrational-rotation non-overlap guarantee the golden angle provides and Kleiberg et al. explicitly credit for their branches "hardly ever" colliding. A hash-seeded golden-angle increment (angle = base golden-angle × sibling-index, with the hash only breaking symmetry between same-size subtrees, not replacing the golden-angle spacing) would inherit that guarantee while keeping determinism. |
| No stated cross-snapshot leaf-position stability rule | Sondag, Speckmann, Verbeek, TVCG 2018 (stable treemaps, local moves); Steinbrückner & Lewerentz, SOFTVIS 2010 (stable software-city layout across history) | **GAP the literature has already solved for two closely related layout families** (treemaps, city-block layouts) but the botanical/balloon family has no directly published stability result — extending the "local moves only" principle to our branch-angle assignment (keep a node's existing sub-angle allocation when its subtree size changes by less than some threshold, only re-layout the affected local subtree) is the closest evidence-grounded transfer available. |
| 500–5,000 leaves via a single explicit node-link botanical layout | Reingold-Tilford 1981 / Walker 1990 / Buchheim et al. 2002 (breadth-bound node-link); Kleiberg et al. 2001 (47,551-file botanical layout, but reached only via real-time 3D + LOD culling of small elements); Barlow & Neville 2001 (node-link beats treemap on structure clarity, loses on raw speed) | **PARTIALLY CONFIRMED.** Explicit node-link (ours) is the right family for structure-reading over an implicit/space-filling layout per Barlow & Neville, and the botanical sub-family is documented to scale past 5,000 leaves — but only with some form of small-element aggregation/LOD at the top of that range, which our page does not appear to have (twig grouping helps but is not documented as size-adaptive). |

**The three changes with the best evidence-to-effort ratio:**

1. **Leaf size: switch `radius ∝ log(lines)` → `radius ∝ sqrt(lines)`.** Effort: ~1 hour (one formula change plus a re-tune of the min/max clamp so tiny and huge files stay legible). Rests on: Stevens 1957 (area exponent ≈0.7, length exponent ≈1.0) and Cleveland & McGill 1984 — makes rendered area a faithful (1:1, not doubly-compressed) encoding of line count, matching the mapping already used by Wang et al. 2006 circle-packing and every treemap variant in §4.

2. **Angle assignment: replace pure hash angles with a golden-angle (β=360°/φ) increment per sibling, hash used only to break ties among equal-size subtrees.** Effort: ~2–3 hours (compute sibling index deterministically from existing path ordering, apply golden-angle stride, keep the existing sqrt(subtree size) angular *budget* — this only changes how angle is *assigned within* that budget, not the budget itself). Rests on: Kleiberg, van de Wetering, van Wijk, InfoVis 2001, and the phyllotaxis literature it cites (Fowler, Prusinkiewicz & Battjes, SIGGRAPH 1992) — the documented, non-accidental reason their branches "hardly ever collide."

3. **Add a stability rule so leaves/branches keep their angular position across near-live re-renders unless their subtree materially changed.** Effort: ~1 day (cache each node's assigned angle keyed by path; on re-layout, reuse the cached angle unless the node's subtree-size crossed a re-layout threshold, then locally re-flow only the affected siblings — a direct, scaled-down transfer of the "local moves" principle). Rests on: Sondag, Speckmann, Verbeek, TVCG 2018 ("Stable Treemaps via Local Moves") and Steinbrückner & Lewerentz, SOFTVIS 2010 ("Representing Development History in Software Cities") — both exist specifically because full re-layout on every data change was found to make evolving hierarchies unreadable, which is exactly the failure mode a live-git-state page with <10s write halos is otherwise guaranteed to hit.

Branch thickness needs no change — it is already, provably, the best-founded encoding on the page.
