# cibil-scorecard-math: Engine Documentation & Technical Reference

> **Magazine Landing Page:** Open [README.md](README.md) or the live interactive web edition at [personalchandrashekhar-star.github.io/cibil-scorecard-math](https://personalchandrashekhar-star.github.io/cibil-scorecard-math/).

A pure-Python (zero external dependencies) statistical reconstruction of a hypothetical RBI-regulated **TransUnion CIBIL v3 / CreditVision** consumer credit scorecard (`300 to 900` scale), accompanied by a Karpathy-style `autoresearch.py` loop benchmarked on a **50,000-borrower synthetic** Indian retail bureau panel and a 26-test `unittest` mathematical invariant suite.

> **Disclaimer:** Exact production coefficients, binning cutoffs, and training labels used by TransUnion CIBIL remain confidential. This repository models how an RBI-regulated bureau scorecard **should** work from first principles using public statistical methodology. All simulated cohorts are synthetic.

## Files
- **`scorecard.py`**: Zero-dependency reference scorer implementing segmented routing (`NTC -1/NH`, thin-file `1 to 5`, `300 to 900`), input validation, exponential DPD decay, 6-month OLS balance slope, Laplace-smoothed WoE bins, PDO scaling (`Target 700 @ 50:1 odds, PDO = 40`), human-readable `RC01 to RC05` reason codes, and `--trace` arithmetic walkthrough mode. Uses illustrative hardcoded `BETAS` and `LAMBDA_DECAY = 0.08` (distinct from `autoresearch.py`'s fitted Ridge IRLS weights).
- **`autoresearch.py`**: Iterative mutation/promotion experiment loop (`30,000` train + `20,000` drifted out-of-time validation borrowers) testing static 4-bucket snapshots vs. DPD recency decay vs. 8-feature CreditVision trended attributes vs. exact PAVA monotonic binning vs. Ridge L2 regularization via Newton-Raphson IRLS, plus tie-invariant midrank AUC/KS, 10-decile KS cutoff table, Murphy Brier decomposition, multi-cohort PSI drift stress testing, and Reject Inference (`Oracle` vs `KGB` vs `Fuzzy Augmentation` vs `Parceling`).
- **`tests/test_scorecard.py`**: 26 pure-stdlib `unittest` checks covering bounds/routing, input validation, exact `+40.0` PDO doubling invariant, strict monotonicity, intercept-shift reason-code invariance, PAVA empty-bin `(0,0)` non-corruption, row-permutation-invariant AUC/KS under heavy ties, Brier decomposition identity, weighted IRLS vs row duplication, reject inference smoke check, and `--trace` CLI smoke test.
- **`experiments.tsv`**: Complete run-by-run log (`\n` line endings) of AUC, Gini, KS, Brier Score, ECE, and PSI.
- **`scripts/build_readme_ui.py`**: Deterministic pure-Python generator for the 22 native SVG UI panels rendered inside `README.md`.

## Quick Run
```bash
python3 scorecard.py                          # Score 4 synthetic borrower personas + RC01 to RC05
python3 scorecard.py --trace                  # Step-by-step arithmetic walkthrough per persona
python3 -m unittest discover -s tests -v      # Run all 26 mathematical invariant tests (~0.2s)
python3 autoresearch.py                       # Run all experiments, tables & drift checks (~29s)
python3 scripts/build_readme_ui.py            # Regenerate all 22 SVG UI panels in assets/
```

## Example `--trace` Walkthrough (Excerpt)
```text
Feature      Metric             Bin Match              WoE  Beta   b*WoE      Pts
────────────────────────────────────────────────────────────────────────────────────
dpd_decay    0.0000             == 0 (no DPD)        +0.88  1.05  +0.924   +53.32
cur_max      0.0800             <= 0.10              +0.78  0.72  +0.562   +32.41
cur_agg      0.0800             <= 0.10              +0.55  0.35  +0.193   +11.11
bal_slope    -0.0206            (-0.05, 0.03]        +0.12  0.42  +0.050    +2.91
tr_ratio     1.0000             >= 0.85              +0.62  0.48  +0.298   +17.17
credit_age   60 mo              >= 60 mo             +0.68  0.65  +0.442   +25.51
bnpl_mix     bnpl=0, sec=True   secured & 0 BNPL     +0.58  0.50  +0.290   +16.74
enq_90d      0                  == 0                 +0.42  0.55  +0.231   +13.33
────────────────────────────────────────────────────────────────────────────────────
Unclipped PDO Score = 474.2458 + 57.7078 * (+6.0441) = 823.04 -> clipped [300,900]: 823
24-month PD (90+DPD)= 1 / (1 + exp(eta)) = 0.24%
Ranked Reason Codes (point deficit vs. best bin):
  RC01: bal_slope  -  8.00 pts  (Flat or rising 6-month balance trend (not rapidly paying down))
```

## Verified Out-of-Time Results (50,000 Synthetic Borrowers, Midrank Tie-Invariant)

| Experiment | DPD Decay λ | Trended 8F | PAVA Mono | Ridge L2 | OOT AUC | Gini | KS | Brier | ECE | PSI | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `exp0_static_4bucket` | 0.00 | No | No | 0.5 | 0.7018 | 0.4036 | 0.3041 | 0.07699 | 0.00292 | 0.0020 | KEEP |
| `exp1_decay_004` | 0.04 | No | No | 0.5 | 0.7045 | 0.4090 | 0.3070 | 0.07673 | 0.00317 | 0.0023 | KEEP |
| `exp2_decay_008` | 0.08 | No | No | 0.5 | 0.7054 | 0.4109 | 0.3094 | 0.07650 | 0.00293 | 0.0019 | KEEP |
| `exp3_creditvision_8f` | 0.08 | Yes | No | 0.5 | 0.7290 | 0.4580 | 0.3577 | 0.07481 | 0.00356 | 0.0037 | KEEP |
| `exp4_cv_pava_mono` | 0.08 | Yes | Yes | 0.5 | 0.7290 | 0.4580 | 0.3576 | 0.07481 | 0.00353 | 0.0039 | KEEP |
| `exp5_cv_pava_ridge_2` | 0.08 | Yes | Yes | 2.0 | 0.7290 | 0.4581 | 0.3584 | 0.07481 | 0.00400 | 0.0038 | KEEP |
| `exp6_cv_pava_ridge_10` | 0.08 | Yes | Yes | 10.0 | 0.7293 | 0.4585 | 0.3561 | 0.07480 | 0.00455 | 0.0038 | KEEP |
| `exp7_cv_lam_0085` | 0.085 | Yes | Yes | 2.0 | 0.7292 | 0.4585 | 0.3579 | 0.07476 | 0.00366 | 0.0037 | DROP |
| `exp8_cv_lam_010` | 0.10 | Yes | Yes | 2.0 | **0.7299** | **0.4598** | **0.3602** | **0.07472** | 0.00384 | 0.0039 | **KEEP** |

> *Single-seed note:* The true synthetic DGP uses `dpd_lam = 0.085`; `exp8` (`0.10`) edging `exp7` (`0.085`) by `+0.0007` AUC on one seed is within sampling noise. Overall, moving from `exp0` to `exp8` lifts OOT AUC by **+0.0281** (`+0.0562` Gini, `+0.0561` KS) while lowering Brier score from `0.07699` to `0.07472`.

## Decile Lift & KS Capture Table (`exp8_cv_lam_010`, OOT `n = 20,000`)

```text
Dec ScoreRng     N   Gds  Bads    Bad%  CumGd%  CumBd%      KS   Lift
──────────────────────────────────────────────────────────────────────────
  1  426-560  2000  1436   564  28.20%   7.88%  31.72%  0.2384  3.17x
  2  560-585  2000  1694   306  15.30%  17.18%  48.93%  0.3175  1.72x
  3  585-602  2000  1754   246  12.30%  26.80%  62.77%  0.3596  1.38x
  4  602-617  2000  1861   139   6.95%  37.02%  70.58%  0.3357  0.78x
  5  617-630  2000  1868   132   6.60%  47.27%  78.01%  0.3074  0.74x
  6  630-642  2000  1895   105   5.25%  57.67%  83.91%  0.2625  0.59x
  7  642-654  2000  1908    92   4.60%  68.14%  89.09%  0.2095  0.52x
  8  654-668  2000  1918    82   4.10%  78.66%  93.70%  0.1504  0.46x
  9  668-686  2000  1934    66   3.30%  89.28%  97.41%  0.0814  0.37x
 10  686-748  2000  1954    46   2.30% 100.00% 100.00%  0.0000  0.26x
```

## Calibration & Multi-Cohort PSI Drift Stress Test
- **Murphy (1973) Brier Decomposition (`exp8_cv_lam_010`, OOT):** `Exact Brier = 0.07472` | Binned Murphy (`Rel - Res + Unc`): `0.00005 - 0.00603 + 0.08100 = 0.07502` (`within-bin gap = -0.00030`).
- **Drift Stress Test (`10,000` borrowers per cohort):**

| Drift | Bad Rate | AUC | Brier | ECE | PSI | RAG Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.00` | 8.42% | 0.7141 | 0.07171 | 0.00527 | 0.0006 | `STABLE` |
| `0.35` | 8.76% | 0.7265 | 0.07413 | 0.00355 | 0.0062 | `STABLE` |
| `1.00` | 10.08% | 0.7347 | 0.08294 | 0.00528 | 0.0555 | `STABLE` |
| `1.80` | 12.13% | 0.7365 | 0.09605 | 0.00598 | 0.1964 | `WARN` |

Because the simulated macro drift shifts borrower covariates rather than injecting an unobserved base-rate shock, calibration remains tight (`ECE = 0.00598` at `drift = 1.80`). Fitting an intercept shift on a `1,000`-row calibration slice (`delta = +0.0338`) leaves held-out `9,000`-row Brier essentially unchanged (`0.09630 -> 0.09633`, `ECE 0.00724 -> 0.00816`).

## Reject Inference Experiment (30% Censored Applicants -> Full Unbiased OOT)
Simulated legacy underwriting cutoff accepts `20,841` borrowers and censors `9,159` rejected applicants:

| Method | OOT AUC | Gini | KS | Brier | ECE | PSI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `oracle_full_pop` (`exp8`) | **0.7299** | **0.4598** | **0.3602** | **0.07472** | **0.00384** | 0.0039 |
| `exp9_ri_kgb_censored` | 0.7269 | 0.4538 | 0.3544 | 0.07543 | 0.01048 | 0.2976 |
| `exp10_ri_fuzzy_augment` | 0.7269 | 0.4538 | 0.3544 | 0.07543 | 0.01048 | 0.0036 |
| `exp11_ri_parceling` (1.25x uplift) | 0.7277 | 0.4554 | 0.3545 | 0.07508 | 0.00683 | 0.0032 |

*Key insight:* Self-scored **Fuzzy Augmentation** using KGB's own `p_bad` is an exact MLE fixed point (expected gradient is zero on rejected rows), so AUC/Brier/ECE match KGB while realigning the reference score distribution (`PSI: 0.2976 -> 0.0036`). **Parceling** with a `1.25x` prudence uplift recovers `+0.0008` AUC and reduces ECE (`0.01048 -> 0.00683`).

## Core Mathematical Building Blocks
- **Weight of Evidence & Information Value**: Alan Turing & I.J. Good (1940s); Kullback & Leibler (1951)
- **Logistic Regression, MLE & IRLS**: Fisher (1922); Berkson (1944); Cox (1958); Nelder & Wedderburn (1972)
- **L2 Ridge Regularization**: Hoerl & Kennard (1970)
- **PDO Linear Scaling (300 to 900)**: Fair & Isaac (1956); Siddiqi (2006)
- **Pool-Adjacent-Violators (PAVA)**: Isotonic regression for monotonic bin bad rates
- **Brier Score, Murphy Decomposition & ECE**: Brier (1950); Murphy (1973)
- **KS, Gini & PSI**: Kolmogorov & Smirnov (1933/1939); Gini (1912); Jeffreys (1946)
- **Reject Inference (Fuzzy Augmentation & Parceling)**: Hand & Henley (1993); Banasik & Crook (2007)
