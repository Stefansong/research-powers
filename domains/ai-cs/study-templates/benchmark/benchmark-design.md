# Benchmark / Computational Evaluation Study — Design Template

For the `computational-benchmark` typology (`benchmark`, model evaluation, dataset + baselines +
metrics + leaderboard-style comparison). Fill in each section when designing the study; the
wording deliberately tracks the NeurIPS Paper Checklist so the resulting protocol doubles as a
draft answer sheet for that checklist at submission time.

---

## 1. 任务定义 (Task Definition)

- **Task statement**: one precise sentence — input, output, and the decision/prediction being
  evaluated (e.g., "given a clinical note, predict the ICD-10 code set"). Vague task statements
  ("improve reasoning") are not benchmarkable; force a measurable input→output mapping.
- **Scope boundary**: explicitly state what is *out of scope* (e.g., "single-turn only, no
  multi-turn dialogue evaluated") — this maps to NeurIPS Checklist Q1 (claims match scope).
- **Intended use vs. evaluated use**: state whether the benchmark measures a capability the model
  is intended for, or a stress-test/adversarial setting; do not conflate the two in the writeup.
- **Novelty framing**: if this is a new benchmark, state what existing benchmark(s) it supersedes
  or complements and why (avoid redundant benchmark proliferation without justification).

## 2. 数据划分与泄漏防护 (Data Splitting & Leakage Prevention)

- **Split protocol**: train/validation/test sizes and the splitting method (random, temporal,
  by-source, by-entity) — pick the method that matches the deployment distribution shift you
  care about, not just whatever is convenient.
- **Leakage checks** (mandatory, not optional):
  - Near-duplicate / template overlap between train and test (e.g., MinHash or embedding-similarity
    dedup pass).
  - Pretraining-corpus contamination check for any benchmark evaluated against a pretrained/
    foundation model — search for verbatim test-set strings in known pretraining corpora or
    report that this could not be verified and why.
  - Temporal leakage: for any time-stamped data, confirm the test set is strictly later than
    training data if the task claims to measure generalization to the future.
- **Held-out reporting policy**: state how many times the test set has been queried during
  development (test-set reuse across many submission cycles silently inflates apparent progress).
- **Release plan**: state whether the test-set labels will be released publicly, kept as a
  hidden leaderboard, or rotated — and the tradeoff this implies for future contamination.

## 3. 基线选择原则 (Baseline Selection Principles)

- **Coverage rule**: include (a) a trivial/majority-class or heuristic baseline, (b) the strongest
  prior published method, and (c) at least one same-family ablation of the proposed method —
  a single cherry-picked weak baseline is a common desk-reject-level flaw.
- **Fair-comparison rule**: baselines must be given comparable compute/tuning budget to the
  proposed method (same number of hyperparameter trials, same training steps where applicable);
  document any exception and why it's justified.
- **Reimplementation vs. reported numbers**: state whether baseline numbers are copied from the
  original paper (cite it) or reimplemented (state framework/version and validate against the
  original paper's reported numbers on at least one shared setting first).
- **Human baseline** (where applicable, e.g. LLM/VLM evaluation): include a human-expert or
  human-annotator baseline on the same test instances, not a different sample.

## 4. 指标族与聚合 (Metric Families & Aggregation)

- **Primary metric**: the single metric the paper's headline claim rests on — state it explicitly
  and justify why it is the right primary metric for this task (e.g., AUPRC over accuracy under
  class imbalance).
- **Secondary/diagnostic metrics**: calibration, per-class or per-subgroup breakdowns, failure-mode
  taxonomy — report these even when the primary metric looks good, since a single aggregate score
  routinely hides subgroup disparities or brittle failure modes.
- **Aggregation rule across tasks/subsets**: if reporting one number across many sub-tasks, state
  the aggregation method (macro-average, micro-average, weighted by subset size) — different
  choices are not interchangeable and should not be switched between comparisons.
- **Confidence intervals or error bars on every headline number**: a point estimate without a
  variance/interval is not a complete result (NeurIPS Checklist: "results with central tendency
  and variation").

## 5. 多种子统计 (Multi-Seed Statistics)

- **Minimum seed count**: report results across ≥3 random seeds (≥5 preferred for smaller-scale
  experiments); a single-seed result reported as a comparison winner is not statistically
  supportable for stochastic training methods.
- **What varies across seeds**: state explicitly whether the seed controls weight initialization
  only, or also data shuffling/order and any stochastic augmentation — different seed scopes are
  not comparable across papers.
- **Statistical test for comparisons**: when claiming method A > method B, report a paired
  statistical test (e.g., paired t-test or bootstrap CI over seeds) rather than comparing mean
  values alone; state the test used and its assumptions.
- **Reporting format**: mean ± std (or 95% CI) for every headline comparison table, not just in
  an appendix footnote.

## 6. 算力预算表 (Compute Budget Disclosure Table)

Mandatory table (or equivalent structured disclosure) covering, per experiment or experiment
family:

| Item | Disclose |
|---|---|
| Hardware | GPU/TPU type and count (e.g., 8× A100-80GB) |
| Training time | wall-clock time per run |
| Total compute | estimated total GPU-hours across all reported runs (incl. failed/tuning runs if feasible) |
| Hyperparameter search | number of configurations tried and selection method |
| Estimated cost or energy | approximate cloud cost or estimated energy/CO2, where feasible |

This directly answers the NeurIPS Checklist's compute-disclosure item and the ML Reproducibility
Checklist's "average runtime ... or estimated energy cost" and "computing infrastructure" items
(see `reporting-standards/standards-index.yaml`) — fill this table once and reuse it for whichever
venue's checklist the paper targets.

## Reporting Standard Cross-Reference

- Primary: NeurIPS Paper Checklist (or venue-specific equivalent, e.g. AAAI reproducibility
  checklist, ARR Responsible NLP Checklist)
- Supplement: ML Reproducibility Checklist (Pineau) for code/artifact completeness
- If releasing a new dataset alongside the benchmark: Datasheets for Datasets
- If releasing a trained model checkpoint: Model Cards
