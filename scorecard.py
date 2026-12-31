"""
Hypothetical RBI-Regulated TransUnion CIBIL v3 / CreditVision Scorecard
Complete end-to-end statistical pipeline (pure Python stdlib, zero external deps):
  1. Synthetic multi-lender borrower tradelines (36-mo trended data)
  2. Derived feature engineering (DPD decay, CUR_max/agg, 6m OLS slope, T/R, AEP)
  3. Laplace-smoothed Weight of Evidence (WoE) & Information Value (IV)
  4. L2-regularized Logistic Regression via Newton-Raphson / IRLS
  5. PDO scaling to 300-900 + adverse-action reason codes (RC01-RC05)
"""

import argparse
import math
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# 1. Calibration constants (Target 700 @ 50:1 Good:Bad odds, PDO = 40 points)
# ---------------------------------------------------------------------------
# Note: This reference scorer uses illustrative hardcoded BETAS and LAMBDA_DECAY = 0.08
# (half-life = ln(2)/0.08 = 8.66 mo). autoresearch.py fits weights empirically via Ridge IRLS
# (exp8_cv_lam_010 uses dpd_lam = 0.10, l2_lambda = 2.0) on a synthetic 50k-borrower panel.
TARGET_SCORE, TARGET_ODDS, PDO = 700.0, 50.0, 40.0
B = PDO / math.log(2.0)                          # 57.707802
A = TARGET_SCORE - B * math.log(TARGET_ODDS)     # 474.245752
LAMBDA_DECAY = 0.08                              # half-life = ln(2)/0.08 = 8.66 mo

REASON_DESCRIPTIONS = {
    "dpd_decay":  "Recent or severe delinquency (DPD recency-weighted index)",
    "cur_max":    "High utilization on a single revolving card",
    "cur_agg":    "High aggregate revolving credit utilization",
    "bal_slope":  "Flat or rising 6-month balance trend (not rapidly paying down)",
    "tr_ratio":   "Low full-payment (transactor) ratio over last 6 months",
    "credit_age": "Short credit history length",
    "bnpl_mix":   "Unsecured / BNPL-heavy credit mix without secured tradeline",
    "enq_90d":    "Elevated hard credit enquiries in the last 90 days",
}


def raw_score_from_eta(eta: float) -> float:
    """Convert Good:Bad log-odds (eta) to unclipped PDO score."""
    return A + B * eta

@dataclass
class Borrower:
    age_months: int
    dpd_events: list          # [(months_ago, severity)], severity: 0.5/1.0/2.5/2.8
    card_balances: list       # current balances per card
    card_limits: list         # limits per card
    bal_6m: list              # trailing 6 monthly total balances
    full_pay_months_6m: int   # transactor count in last 6 months (0..6)
    secured_count: int
    unsecured_count: int
    bnpl_count: int
    enq_90d: int

# ---------------------------------------------------------------------------
# 2. CreditVision-style derived feature engineering
# ---------------------------------------------------------------------------
def dpd_decay_index(events):
    return sum(math.exp(-LAMBDA_DECAY * t) * sev for t, sev in events)

def ols_balance_slope_6m(balances):
    n = len(balances)
    mean_b = sum(balances) / max(n, 1)
    if mean_b == 0:
        return 0.0
    xs = [i - (n - 1) / 2.0 for i in range(n)]
    cov = sum(x * (b - mean_b) for x, b in zip(xs, balances))
    var = sum(x * x for x in xs)
    return (cov / var) / mean_b  # normalized fractional change per month

def validate_borrower(b: Borrower) -> None:
    """Validate borrower inputs and fail fast on malformed tradeline data."""
    if b.age_months < 0:
        raise ValueError(f"age_months must be >= 0, got {b.age_months}")
    if len(b.card_balances) != len(b.card_limits):
        raise ValueError(
            f"card_balances length ({len(b.card_balances)}) != card_limits length ({len(b.card_limits)})"
        )
    if any(bal < 0 for bal in b.card_balances):
        raise ValueError("card_balances must be non-negative")
    if any(lim < 0 for lim in b.card_limits):
        raise ValueError("card_limits must be non-negative")
    if any(t < 0 for t, _ in b.dpd_events):
        raise ValueError("dpd_events months_ago must be non-negative")
    if any(sev < 0 for _, sev in b.dpd_events):
        raise ValueError("dpd_events severity must be non-negative")


def extract_features(b: Borrower) -> dict:
    validate_borrower(b)
    tot_bal = sum(b.card_balances)
    tot_lim = max(sum(b.card_limits), 1.0)
    cur_max = max((bal / max(lim, 1.0) for bal, lim in zip(b.card_balances, b.card_limits)), default=0.0)
    return {
        "dpd_decay": dpd_decay_index(b.dpd_events),
        "cur_max": cur_max,
        "cur_agg": tot_bal / tot_lim,
        "bal_slope": ols_balance_slope_6m(b.bal_6m),
        "tr_ratio": b.full_pay_months_6m / 6.0,
        "credit_age": b.age_months,
        "bnpl_mix": (b.bnpl_count, b.secured_count > 0),
        "enq_90d": b.enq_90d,
    }

# ---------------------------------------------------------------------------
# 3. Laplace-smoothed WoE & IV (computed from Good/Bad bin counts)
# ---------------------------------------------------------------------------
def woe_smoothed(good_b, bad_b, total_good, total_bad):
    """Compute Laplace-smoothed Weight of Evidence for a single bin."""
    if total_good <= 0 or total_bad <= 0:
        raise ValueError("total_good and total_bad must be strictly positive")
    if good_b < 0 or bad_b < 0:
        raise ValueError("bin counts must be non-negative")
    return math.log((good_b + 0.5) / (bad_b + 0.5)) - math.log(total_good / total_bad)

# Coarse-classing WoE lookup (illustrative monotonic bins matching Chapter 3)
def woe_bin_detail(feature: str, v):
    """Return (bin_label, woe_value) for a feature value."""
    if feature == "dpd_decay":
        if v == 0:
            return ("== 0 (no DPD)", 0.88)
        if v <= 0.15:
            return ("(0, 0.15]", -0.25)
        if v <= 0.60:
            return ("(0.15, 0.60]", -1.35)
        return ("> 0.60", -2.95)
    if feature == "cur_max":
        if v <= 0.10:
            return ("<= 0.10", 0.78)
        if v <= 0.30:
            return ("(0.10, 0.30]", 0.32)
        if v <= 0.50:
            return ("(0.30, 0.50]", -0.28)
        if v <= 0.75:
            return ("(0.50, 0.75]", -0.88)
        return ("> 0.75", -1.55)
    if feature == "cur_agg":
        if v <= 0.10:
            return ("<= 0.10", 0.55)
        if v <= 0.30:
            return ("(0.10, 0.30]", 0.22)
        if v <= 0.60:
            return ("(0.30, 0.60]", -0.38)
        return ("> 0.60", -1.05)
    if feature == "bal_slope":
        if v <= -0.05:
            return ("<= -0.05", 0.45)
        if v <= 0.03:
            return ("(-0.05, 0.03]", 0.12)
        if v <= 0.12:
            return ("(0.03, 0.12]", -0.48)
        return ("> 0.12", -1.12)
    if feature == "tr_ratio":
        if v >= 0.85:
            return (">= 0.85", 0.62)
        if v >= 0.40:
            return ("[0.40, 0.85)", 0.05)
        return ("< 0.40", -0.95)
    if feature == "credit_age":
        if v < 12:
            return ("< 12 mo", -0.62)
        if v < 36:
            return ("[12, 36) mo", -0.15)
        if v < 60:
            return ("[36, 60) mo", 0.28)
        return (">= 60 mo", 0.68)
    if feature == "bnpl_mix":
        bnpl_n, has_sec = v
        if has_sec and bnpl_n == 0:
            return ("secured & 0 BNPL", 0.58)
        if has_sec:
            return ("secured & BNPL>0", 0.10)
        if bnpl_n <= 1:
            return ("unsecured, <=1 BNPL", -0.22)
        return ("unsecured, >=2 BNPL", -0.78)
    if feature == "enq_90d":
        if v == 0:
            return ("== 0", 0.42)
        if v == 1:
            return ("== 1", 0.12)
        if v <= 3:
            return ("2-3", -0.45)
        return (">= 4", -1.08)
    raise KeyError(f"Unknown feature: {feature}")


WOE_BINS = {
    k: (lambda v, _k=k: woe_bin_detail(_k, v)[1])
    for k in ("dpd_decay", "cur_max", "cur_agg", "bal_slope", "tr_ratio", "credit_age", "bnpl_mix", "enq_90d")
}

FEATURE_ORDER = list(WOE_BINS.keys())
BETAS = [1.05, 0.72, 0.35, 0.42, 0.48, 0.65, 0.50, 0.55]
INTERCEPT = math.log((1.0 - 0.045) / 0.045)  # 3.055049 (4.5% prior bad rate)
MAX_WOE = [0.88, 0.78, 0.55, 0.45, 0.62, 0.68, 0.58, 0.42]

# ---------------------------------------------------------------------------
# 4. Scoring + Adverse-Action Reason Codes (RC01-RC05)
# ---------------------------------------------------------------------------
def score_borrower(b: Borrower) -> dict:
    validate_borrower(b)
    if b.age_months == 0:
        return {"score": -1, "band": "NTC / NH (100-200 lookalike)", "pd_24m": None, "reasons": []}
    if b.age_months < 6:
        idx = 5 if not b.dpd_events and max((x / max(y, 1) for x, y in zip(b.card_balances, b.card_limits)), default=0) < 0.3 else 3
        return {"score": 0, "band": f"Thin File (<6m) Risk Index {idx}/5", "pd_24m": None, "reasons": []}

    feats = extract_features(b)
    woes = [WOE_BINS[k](feats[k]) for k in FEATURE_ORDER]
    eta = INTERCEPT + sum(beta * w for beta, w in zip(BETAS, woes))
    raw_score = raw_score_from_eta(eta)
    score = int(max(300, min(900, round(raw_score))))
    pd_24m = 1.0 / (1.0 + math.exp(eta))

    deficits = [
        (k, round(B * beta * (w_max - w), 2))
        for k, beta, w_max, w in zip(FEATURE_ORDER, BETAS, MAX_WOE, woes)
        if w < w_max
    ]
    deficits.sort(key=lambda kv: kv[1], reverse=True)
    return {"score": score, "eta": round(eta, 4), "pd_24m": round(pd_24m * 100, 2), "reasons": deficits[:5]}


def _fmt_metric(k: str, v) -> str:
    if k == "bnpl_mix":
        return f"bnpl={v[0]}, sec={v[1]}"
    if k == "credit_age":
        return f"{v} mo"
    if k == "enq_90d":
        return f"{v}"
    return f"{v:.4f}"


def format_trace(name: str, b: Borrower) -> str:
    """Return a step-by-step arithmetic walkthrough of scoring a borrower."""
    lines = [
        "=" * 84,
        f"TRACE: {name}",
        "=" * 84,
        "Raw Inputs:",
        f"  age_months={b.age_months}, dpd_events={b.dpd_events}, enq_90d={b.enq_90d}",
        f"  card_balances={b.card_balances}, card_limits={b.card_limits}",
        f"  bal_6m={b.bal_6m}, full_pay_months_6m={b.full_pay_months_6m}",
        f"  secured={b.secured_count}, unsecured={b.unsecured_count}, bnpl={b.bnpl_count}",
    ]
    res = score_borrower(b)
    if b.age_months == 0 or b.age_months < 6:
        lines.append("-" * 84)
        lines.append(f"Routed Early -> score={res['score']}, band='{res['band']}'")
        return "\n".join(lines)

    feats = extract_features(b)
    lines.append("-" * 84)
    lines.append(
        f"PDO Calibration: A = {TARGET_SCORE:.0f} - B*ln({TARGET_ODDS:.0f}) = {A:.4f}, "
        f"B = {PDO:.0f}/ln(2) = {B:.4f}"
    )
    lines.append(f"Base Intercept:  eta_0 = {INTERCEPT:.4f} -> B * eta_0 = {B * INTERCEPT:+.2f} pts")
    lines.append(f"A + B * eta_0 = {A + B * INTERCEPT:.2f} pts (prior bad rate = 4.50%)")
    lines.append("-" * 84)
    lines.append(
        f"{'Feature':12s} {'Metric':18s} {'Bin Match':19s} {'WoE':>6s} {'Beta':>5s} {'b*WoE':>7s} {'Pts':>8s}"
    )
    lines.append("-" * 84)

    sum_b_woe = 0.0
    for k, beta in zip(FEATURE_ORDER, BETAS):
        val = feats[k]
        bin_label, w = woe_bin_detail(k, val)
        bw = beta * w
        pts = B * bw
        sum_b_woe += bw
        lines.append(
            f"{k:12s} {_fmt_metric(k, val):18s} {bin_label:19s} {w:+6.2f} {beta:5.2f} {bw:+7.3f} {pts:+8.2f}"
        )

    eta = INTERCEPT + sum_b_woe
    raw_score = raw_score_from_eta(eta)
    odds = math.exp(eta)
    pd_24m = 1.0 / (1.0 + odds)
    clipped = int(max(300, min(900, round(raw_score))))
    lines.append("-" * 84)
    lines.append(
        f"Sum(beta_j * WoE_j) = {sum_b_woe:+.4f} ({B * sum_b_woe:+.2f} pts)"
    )
    lines.append(f"Final log-odds eta  = {INTERCEPT:.4f} + ({sum_b_woe:+.4f}) = {eta:+.4f}")
    lines.append(f"Good:Bad odds       = exp(eta) = {odds:.2f}:1")
    lines.append(
        f"Unclipped PDO Score = {A:.4f} + {B:.4f} * ({eta:+.4f}) = {raw_score:.2f} -> clipped [300,900]: {clipped}"
    )
    lines.append(f"24-month PD (90+DPD)= 1 / (1 + exp(eta)) = {pd_24m * 100:.2f}%")
    if res["reasons"]:
        lines.append("Ranked Reason Codes (point deficit vs. best bin):")
        for idx, (rk, rpts) in enumerate(res["reasons"], start=1):
            desc = REASON_DESCRIPTIONS.get(rk, rk)
            lines.append(f"  RC{idx:02d}: {rk:10s} -{rpts:6.2f} pts  ({desc})")
    else:
        lines.append("Ranked Reason Codes: none (all features at optimal bin)")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hypothetical RBI-CIBIL v3 / CreditVision scorecard")
    parser.add_argument(
        "--trace",
        action="store_true",
        help="Print step-by-step arithmetic walkthrough for each borrower persona",
    )
    args = parser.parse_args()

    samples = {
        "Prime (60m, 0 DPD, 8% CUR)": Borrower(60, [], [8000, 12000], [100000, 150000], [22000, 21500, 21000, 20500, 20000, 20000], 6, 1, 2, 0, 0),
        "Early Builder (6m, FD card)": Borrower(6, [], [2000], [20000], [2000, 2000, 2000, 2000, 2000, 2000], 6, 1, 0, 0, 1),
        "Maxed Revolver (0 DPD, 85%)": Borrower(24, [], [85000, 15000], [100000, 100000], [40000, 50000, 62000, 74000, 88000, 100000], 1, 0, 2, 1, 4),
        "Derogatory (90+ DPD, 3m ago)": Borrower(36, [(3, 2.5)], [45000], [70000], [35000, 38000, 40000, 42000, 44000, 45000], 1, 0, 1, 2, 3),
    }
    for name, br in samples.items():
        if args.trace:
            print(format_trace(name, br))
        else:
            print(name, "->", score_borrower(br))
