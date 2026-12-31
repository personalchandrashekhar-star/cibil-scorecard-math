# cibil-scorecard-math

A pure-Python (zero external dependencies) statistical reconstruction of a hypothetical RBI-regulated **TransUnion CIBIL v3 / CreditVision** consumer credit scorecard (`300–900` scale), accompanied by a Karpathy-style `autoresearch.py` loop benchmarked on a **50,000-borrower synthetic** Indian retail bureau panel.

> **Disclaimer:** Exact production coefficients, binning cutoffs, and training labels used by TransUnion CIBIL remain confidential. This repository models how an RBI-regulated bureau scorecard **should** work from first principles using public statistical methodology. All simulated cohorts are synthetic.

## Files
- **`scorecard.py`** — Zero-dependency reference scorer implementing segmented routing (`NTC -1/NH`, thin-file `1–5`, `300–900`), exponential DPD decay, 6-month OLS balance slope, Laplace-smoothed WoE bins, PDO scaling (`Target 700 @ 50:1 odds, PDO = 40`), and `RC01–RC05` reason-code attribution.
- **`autoresearch.py`** — Iterative mutation/promotion experiment loop (`30,000` train + `20,000` drifted out-of-time validation borrowers) testing static 4-bucket snapshots vs. DPD recency decay vs. 8-feature CreditVision trended attributes vs. PAVA monotonic binning vs. Ridge L2 regularization via Newton-Raphson IRLS.
- **`experiments.tsv`** — Complete run-by-run log of AUC, Gini, KS, Brier Score, ECE, and PSI.

## Quick Run
```bash
python3 scorecard.py      # Score 4 synthetic borrower personas + RC01-RC05 reason codes
python3 autoresearch.py   # Run all 9 out-of-time experiments (~27s, pure stdlib)
```

## Verified Out-of-Time Results (50,000 Synthetic Borrowers)

| Experiment | DPD Decay λ | Trended 8F | PAVA Mono | Ridge L2 | OOT AUC | Gini | KS | Brier | ECE | PSI | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `exp0_static_4bucket` | 0.00 | No | No | 0.5 | 0.7018 | 0.4037 | 0.3049 | 0.07699 | 0.00292 | 0.0020 | KEEP |
| `exp1_decay_004` | 0.04 | No | No | 0.5 | 0.7046 | 0.4091 | 0.3070 | 0.07673 | 0.00317 | 0.0023 | KEEP |
| `exp2_decay_008` | 0.08 | No | No | 0.5 | 0.7055 | 0.4110 | 0.3101 | 0.07650 | 0.00293 | 0.0019 | KEEP |
| `exp3_creditvision_8f` | 0.08 | Yes | No | 0.5 | 0.7290 | 0.4580 | 0.3578 | 0.07481 | 0.00356 | 0.0037 | KEEP |
| `exp4_cv_pava_mono` | 0.08 | Yes | Yes | 0.5 | 0.7290 | 0.4580 | 0.3577 | 0.07481 | 0.00353 | 0.0039 | KEEP |
| `exp5_cv_pava_ridge_2` | 0.08 | Yes | Yes | 2.0 | 0.7290 | 0.4581 | 0.3585 | 0.07481 | 0.00400 | 0.0038 | KEEP |
| `exp6_cv_pava_ridge_10` | 0.08 | Yes | Yes | 10.0 | 0.7293 | 0.4585 | 0.3562 | 0.07480 | 0.00455 | 0.0038 | KEEP |
| `exp7_cv_lam_0085` | 0.085 | Yes | Yes | 2.0 | 0.7292 | 0.4585 | 0.3579 | 0.07476 | 0.00366 | 0.0037 | DROP |
| `exp8_cv_lam_010` | 0.10 | Yes | Yes | 2.0 | **0.7299** | **0.4598** | **0.3603** | **0.07472** | 0.00384 | 0.0039 | **KEEP** |

Moving from a static 4-bucket snapshot (`exp0`) to 8-feature trended CreditVision signals + PAVA monotonic WoE + Ridge IRLS (`exp8`) lifted out-of-time AUC by **+0.0281** (+0.0561 Gini, +0.0554 KS) while lowering Brier score from `0.07699` to `0.07472`.

## Core Mathematical Building Blocks
- **Weight of Evidence & Information Value** — Alan Turing & I.J. Good (1940s); Kullback & Leibler (1951)
- **Logistic Regression, MLE & IRLS** — Fisher (1922); Berkson (1944); Cox (1958); Nelder & Wedderburn (1972)
- **L2 Ridge Regularization** — Hoerl & Kennard (1970)
- **PDO Linear Scaling (300–900)** — Fair & Isaac (1956); Siddiqi (2006)
- **Pool-Adjacent-Violators (PAVA)** — Isotonic regression for monotonic bin bad rates
- **Brier Score & ECE** — Brier (1950); probability calibration validation
- **KS, Gini & PSI** — Kolmogorov & Smirnov (1933/1939); Gini (1912); Jeffreys (1946)
- **Reject Inference** — Hand & Henley (1993); Banasik & Crook (2007)
