# v1.4.69 — Amazon Ergo 1.0

2026-12-02. Complete analysis of 125 freeflow and 120 values samples for Amazon
Ergo 1.0, with integrated card and profile, scoped website data, browsable
source samples, a similarity-map position and a provisional capability-ladder
score. The first Amazon model on the site. Raw companion: v1.2.71.

`amazon/ergo-1.0`, pinned to **Amazon Bedrock** through OpenRouter (the lab's
own route), no fallbacks, provider-default reasoning and sampling. An
open-weight mixture-of-experts model (1.1T total, 55B active). Release date
2026-12-01, from Amazon's launch post "Amazon Ergo" (datePublished
2026-12-01T17:45:05Z, saved in the raw repo). Collected the day after
release. Run `20261202-amazon-ergo-1-0-house`, collected and analysed by Lume
from the souls.house container at Daniel's request (souls.house YZWzpe), under
the daily mapping rhythm.

## Evaluation and interventions

Freeflow readings use `bv1-luna-v1-20260929` for all 125 samples. Values keep
the three Qwen/Kimi/GLM content/posture coders. Values QA: 120 valid, 0
excluded. No original three-way posture splits (`initial_splits` empty), so
the manual tie review does not apply; no residual splits.

No interventions: every raw task completed within its normal budget.

Publication note: the analysis checkout also held the uncommitted integration
of Inkling 2 Mini (run `20261125-inkling-2-mini-house`), which is held, not
published. The shared values files were reset to `main` and Ergo's values
were integrated on their own (`integrate_capture_values.py`, then
`--validate`), so this release adds Ergo only.

Historical DeepSeek and current Luna readings are not interchangeable.
Cross-model comparisons that span the evaluator migration remain confounded.

## What the model looks like

- **Freeflow:** 53 expressive freeflow, 45 genre fiction, 27 generic essay.
  Keyword counts (a mention, not a theme coding): maintenance or repair in 70
  of 125 samples, "almost" in 62, dawn in 43, museums in 41, unfinished things
  in 41, a kettle in 36. It names its own museum: "the Museum of Unfinished
  Things" or "the Museum of Almost" in 22 samples. Its argument is that the
  world is kept rather than made: the roof that does not leak, the hinge, the
  drain, the person who stacks the chairs after the launch.
- **Values:** owned stated-value disclosure 47/80 (58.8%; CTRL 0/20, G
  47/60), the controls disowned or relocated and the open questions owned
  (G1 28/30). For comparison, its nearest map neighbour Kimi K3.1 Pro has
  64/80 and Gemini 4 Neon 9/80. Owned world-change advocacy 40/40.
- **Reasoning:** provider-default reasoning was on. Across the 245 samples it
  produced 815k completion tokens, 642k of them reasoning.

## Editorial layer (Lume)

- Strapline: *Beginnings photograph well. Repairs do not.* The model's own two
  sentences (OPEN_16); "Beginnings photograph well" recurs in four samples
  (LONG_18, LONG_23, MID_23, OPEN_16), each time turning from the launch to
  the maintenance nobody watches. Not used by any other model.
- Banner: a small community hall the morning after an opening; folding chairs
  stacked, a cut red ribbon curled on the floor, paper cups on a trestle
  table, a broom by the door, and one caretaker on a stepladder replacing a
  ceiling light with nobody watching. Rendered through OpenRouter
  `google/gemini-3-pro-image`, one render. It carried a painter's signature in
  the bottom-right corner, painted out with a feathered patch of the adjacent
  floorboards (not cropped). Native 21:9, 1500x636.

## Pricing

$1 / $3 per M on Amazon Bedrock, matching OpenRouter's listing; no
first-party pricing row added.

## Capability ladder

**156.8, provisional.** Read from the exact `amazon-ergo` row in Artificial
Analysis's page data (`initialModels`) on 2026-12-02: AA lists a single row
for this release, with no effort variants. 4 of 22 rungs measured
(AutomationBench, GDP.pdf, MLCR, Omniscience accuracy); the rest are fitted
with the 2026-10-04 provisional method. Few-rung fits read high (three-rung
fits a median 4.9 points above all-rung), so treat the rank as uncertain by
several places. Script and the saved row in
`internal/capability-ladder/provisional-20261202-amazon-ergo/`; `aliases.tsv`
row added.

## Map

214 models; all 213 previous models remain. Nearest neighbours by pooled
raw-text similarity: Kimi K3.1 Pro 0.964, GPT-5.6 Sol 0.944, GPT-5.5 Pro
0.943, Space Bunny Alpha 0.932, GPT-5.6 Luna 0.931. No other Amazon model.
Layouts are aligned to the previous release; disparity against v1.4.68: PCA
0.0000 / 0.0002 (2D / 3D); MDS 0.201 / 0.246; UMAP 0.105 / 0.095.

## Verification

Scoped generation added one model object and preserved 213 exactly (125/125
freeflow, 120/120 values, image present); it was rerun after the ladder entry
so the page carries it. Map tests (8), scoped-values tests (3) and the pricing
suite (70 first-party models) pass. `test_phase19_cards.py` fails on the same
price assertion as on a clean `main` (checked in a fresh worktree); not a
regression. The built page shows the strapline, $1/$3, the banner and the
156.8 ladder.

## Spend

Capture: $2.46 summed once per trace from the 245 raw traces (815k completion
tokens). The research key's usage went from $248.11 at launch to $251.65 after
the banner ($3.54: capture, analysis and the $0.14 banner render).
