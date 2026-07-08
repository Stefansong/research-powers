# Simulation / Numerical Study — Design Template

For the `simulation` typology (numerical simulation, Monte Carlo experiments, parameter sweeps —
no real-world data collection, but empirical rigor is still mandatory). Wording tracks the
NeurIPS Paper Checklist's reproducibility items so this template doubles as a draft answer sheet.

---

## 1. 仿真任务与目标 (Simulation Objective)

- **What is being simulated and why**: state the system/process being modeled, and the specific
  question the simulation is designed to answer (e.g., "does algorithm X converge faster than Y
  under distribution shift Z, holding all else equal").
- **Simulation vs. real-data study — justify the choice**: state why simulation is appropriate
  (e.g., ground truth is otherwise unobservable, real data is too costly/risky, need controlled
  confounders) rather than defaulting to simulation for convenience.
- **Simplifying assumptions**: list every assumption the simulator makes that could break the
  claim if violated in the real system (e.g., i.i.d. sampling, stationary environment, noiseless
  observations) — this is the simulation-study analogue of a limitations section.

## 2. 随机种子管理 (Random Seed Management)

- **Seed scope**: enumerate every source of randomness controlled by the seed — environment
  initialization, parameter initialization, stochastic policy/sampling, data-generating-process
  noise — and confirm all are seeded (an unseeded RNG anywhere silently breaks reproducibility).
- **Seed count and selection**: run ≥5 independent seeds per configuration (more for
  high-variance settings, e.g. RL); do not report only the best-of-N seeds — report all runs and
  their spread, not a cherry-picked one.
- **Seed independence check**: confirm seeds are drawn independently across runs (not derived by
  incrementing a shared counter in a way that correlates early state) and that parallel workers
  do not silently share an RNG stream.
- **Reporting**: list the exact seed values used (or the seed-generation procedure) in the
  released code so a third party can reproduce the exact run set, not just "similar" results.

## 3. 参数扫描设计 (Parameter Sweep Design)

- **Swept parameters**: list every parameter varied, its range, and the sweep granularity
  (linear/log-spaced grid, random search, Bayesian optimization) — and justify the choice given
  the parameter's expected sensitivity.
- **Fixed parameters**: list every parameter held fixed during the sweep and its value, so the
  sweep result is interpretable (a sweep over one parameter is meaningless without knowing what
  else was held constant).
- **Interaction effects**: state whether parameters were swept independently (one-factor-at-a-
  time) or jointly (full/partial factorial); one-factor-at-a-time sweeps miss interaction effects
  and this limitation should be disclosed if used for compute reasons.
- **Sweep budget and selection rule**: state the total number of configurations run and the rule
  used to select the reported "best" configuration (e.g., best validation-set performance,
  median across seeds) — selecting the best test-set configuration post hoc is a leakage error.

## 4. 可复现环境 (Reproducible Environment)

- **Environment specification**: pin exact versions — language/runtime, simulator/library
  versions, and all dependencies (e.g., a `requirements.txt`/lockfile or container image
  digest, not just "numpy, scipy" without versions).
- **Containerization**: provide a Dockerfile or equivalent container spec where feasible so the
  numerical environment (BLAS backend, GPU driver/CUDA version) is reproducible, since numerical
  results can shift across BLAS/CUDA versions even with identical code and seeds.
- **Hardware/OS disclosure**: report OS, CPU/GPU model, and any hardware-dependent
  non-determinism sources (e.g., GPU non-determinism in certain reduction operations) that could
  affect exact reproducibility even with fixed seeds.
- **Code release**: release the exact simulation code, config files, and analysis scripts used
  to produce every reported number and figure — matching the ML Reproducibility Checklist's code
  items (dependency spec, training/eval code, README with the exact command to reproduce results).

## 5. 统计报告 (Statistical Reporting)

- **Variance across seeds/configurations**: report mean ± std (or 95% CI) across seeds for every
  headline result, not a single run.
- **Statistical comparison**: when comparing two simulated methods/conditions, use a paired test
  across matched seeds (or a bootstrap CI on the difference) rather than comparing means alone;
  state the test and its assumptions (e.g., normality, independence across seeds).
- **Sensitivity analysis**: report how the headline conclusion changes under the simplifying
  assumptions in §1 (e.g., re-run with added observation noise) — a simulation result that is
  brittle to its own assumptions should say so explicitly, not bury it.

## 6. 算力与运行时披露 (Compute & Runtime Disclosure)

| Item | Disclose |
|---|---|
| Hardware | CPU/GPU type and count used for the simulation |
| Runtime per configuration | wall-clock time for one seed/one sweep point |
| Total sweep cost | total compute across the full parameter sweep (all seeds × all configurations) |
| Scaling note | how runtime/memory scales with the swept parameters, if relevant to reproducing at different scales |

## Reporting Standard Cross-Reference

- Primary: NeurIPS Paper Checklist (experiments/reproducibility items) or venue-specific
  equivalent
- Supplement: ML Reproducibility Checklist (Pineau) — code, dependency, and infrastructure items
  map directly onto §4 and §6 above
