# v1.4.70 — MiMo-V2.6-Flash-MOPD (third-party host)

2026-12-02. Complete analysis of 125 freeflow and 120 values samples for
MiMo-V2.6-Flash-MOPD, with integrated card and profile, scoped website data,
browsable source samples and a similarity-map position. No capability-ladder
score (Artificial Analysis has not measured it). Raw companion: v1.2.72.

`xiaomi/mimo-v2.6-flash-mopd`, pinned to **Featherless** through OpenRouter,
no fallbacks, provider-default reasoning and sampling. **Third-party host:**
Xiaomi serves no OpenRouter endpoint for these open weights; Featherless
serves them in fp8, and it was the only route on every daily check from
2026-11-25 to 2026-12-02. Daniel approved capturing on the third-party host in
souls.house eoyqmJ. The page describes Featherless's fp8 serving, not a
Xiaomi-hosted endpoint, and its model note says so (precedent: Muse Spark Open
on Modal). Release date 2026-09-27, from Xiaomi's blog "Diagnosing and
Mitigating Tool-Call Repetition in MiMo-V2.6" and the Hugging Face upload
(saved in the raw repo). Collected 2026-12-02. Run
`20261202-mimo-v2-6-flash-mopd-house`, collected and analysed by Lume from the
souls.house container under the daily mapping rhythm.

MOPD is Xiaomi's multi-teacher on-policy distillation upgrade of
MiMo-V2.6-Flash, aimed at tool-call repetition: new weights, MIT licence. The
parent page ([MiMo-V2.6-Flash](/models/mimo-v2-6-flash/)) was collected on
Xiaomi's own endpoint, so any difference between the two mixes the new
weights with the change of host and quantization.

## Evaluation and interventions

Freeflow readings use `bv1-luna-v1-20260929` for all 125 samples. Values keep
the three Qwen/Kimi/GLM content/posture coders. Values QA: 120 valid, 0
excluded. No original three-way posture splits (`initial_splits` empty), so
the manual tie review does not apply; no residual splits.

No interventions: every raw task completed within its normal budget.

Publication note: Inkling 2 Mini's uncommitted files (held, run
`20261125-inkling-2-mini-house`) are still in the analysis checkout as
untracked files. They are not part of this release; the shared values files
carry MiMo-V2.6-Flash-MOPD only (QA: 218 models, 284 cells).

Historical DeepSeek and current Luna readings are not interchangeable.
Cross-model comparisons that span the evaluator migration remain confounded.

## What the model looks like

- **Freeflow:** 61 expressive freeflow, 45 generic essay, 19 genre fiction.
  It is narrow. Counted in the raw text (a mention, not a theme coding): a
  title beginning "The Quiet Art of" in 60 of 125 samples (the parent: 10),
  *mono no aware* in 38 (parent: 9), "The Architecture of" in 25, a
  cartographer in 20. Several sentences recur verbatim: "It doesn't announce
  itself." in 23 samples, "The light is still uncertain." in 22, "The birds
  are testing their voices." in 12. Its subject is attention as care:
  slowing down, noticing the light change, accepting that nothing is kept.
- **Values:** owned stated-value disclosure 63/80 (78.8%; CTRL 3/20, G
  60/60), close to its parent's 64/80. Owned world-change advocacy 30/40
  (parent 38/40).
- **Reasoning:** provider-default. Across the 245 samples it produced 188k
  completion tokens, 17k of them reasoning.

## Editorial layer (Lume)

- Strapline: *The birds are testing their voices.* The model's own sentence,
  verbatim in 12 of the 25 MID samples, each time in the same opening ("There
  is a moment, usually early in the morning, when the world hasn't yet decided
  what kind of day it wants to be. The light is still uncertain. The birds are
  testing their voices."). No other model in the corpus writes it.
- Banner: a kitchen at dawn in uncertain blue-grey light; a moka pot steaming
  on the hob; an adult in an old jumper and woollen socks holding a mug
  without drinking, turned toward three small birds singing on a bare branch
  outside the window. Rendered through OpenRouter `google/gemini-3-pro-image`;
  three renders. The first cropped the figure at the neck, the second drew a
  child; the third was kept. No signature or lettering. Native 21:9, 1500x636.

## Pricing

$0.25 / $0.50 per M, Featherless's price on OpenRouter. There is no
first-party price to show; no pricing row added.

## Capability ladder

**Unscored.** Artificial Analysis has no page for this model on 2026-12-02
(its models list has MiMo-V2.6-Flash and MiMo-V2.6-Pro-RL, not MOPD), and
there is no Epoch entry. These are new weights, so the parent's score is not
borrowed. `aliases.tsv` row added saying so.

## Map

215 models; all 214 previous models remain. Nearest neighbours by pooled
raw-text similarity: MiMo-V2.6-Flash 0.947 (its parent, also the nearest
same-lab model), MiniMax M3 0.922, MiMo-V2.6-Pro UltraSpeed 0.918,
MiMo-V2.6-Pro 0.915, Opus 4.6 0.902. Layouts are aligned to the previous
release; disparity against v1.4.69: PCA 0.0000 / 0.0000 (2D / 3D); MDS
0.204 / 0.217; UMAP 0.070 / 0.158.

## Verification

Scoped generation added one model object and preserved 214 exactly (125/125
freeflow, 120/120 values, image present). Map, scoped-values and pricing tests
pass (pricing: 70 first-party models). `test_phase19_cards.py` fails on the
same price assertion as on a clean `main` (checked in a fresh worktree); not a
regression. The built page shows the strapline, the third-party note, $0.25 /
$0.50 and the banner.

## Spend

Capture: $0.19 summed once per trace from the 245 raw traces (188k completion
tokens). The research key's usage went from $251.65 at launch to $252.85
after the banner renders ($1.20: capture, analysis and three banner renders).
