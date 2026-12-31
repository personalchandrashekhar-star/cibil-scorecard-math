"""
Karpathy-style autoresearch loop for a hypothetical RBI-CIBIL v3 / CreditVision scorecard.
Runs on a synthetic 50,000-borrower Indian retail bureau panel (clearly labeled synthetic):
  - Iteratively mutates feature sets, DPD decay lambda, monotonic PAVA binning, and Ridge L2 lambda
  - Evaluates out-of-time AUC, Gini, KS, Brier Score, ECE, and PSI
  - Keeps only improvements over baseline; logs every run to experiments.tsv

Pure Python standard library (zero external dependencies).
"""

import csv
import math
import random
import time

SEED = 20261231
N_TRAIN = 30000
N_OOT = 20000  # Out-of-time validation cohort (slight macro drift simulated)


def sigmoid(z):
    if z >= 0:
        ez = math.exp(-z)
        return 1.0 / (1.0 + ez)
    ez = math.exp(z)
    return ez / (1.0 + ez)


def generate_cohort(n, seed, drift=0.0):
    """Generate synthetic Indian retail bureau borrowers (24m 90+ DPD outcome)."""
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        age_m = rng.choice([6, 9, 12, 18, 24, 36, 48, 60, 84, 120])
        has_secured = 1 if rng.random() < (0.38 - 0.04 * drift) else 0
        bnpl = rng.choices([0, 1, 2, 3], weights=[0.55, 0.25, 0.14, 0.06])[0]
        enq_90d = rng.choices([0, 1, 2, 3, 4, 5], weights=[0.42, 0.24, 0.16, 0.09, 0.06, 0.03])[0]
        cur_agg = min(1.2, max(0.0, rng.betavariate(1.6, 3.2) + 0.06 * drift))
        cur_max = min(1.3, cur_agg + rng.uniform(0.0, 0.35))
        bal_slope = rng.gauss(0.01 + 0.02 * drift, 0.09)
        revolver_6m = min(6, max(0, int(round(6 * min(1.0, max(0.0, cur_agg * 1.1 + rng.gauss(0, 0.25)))))))

        # Past DPD events [(months_ago, severity)]
        dpd_events = []
        p_late = 0.04 + 0.14 * (cur_max > 0.7) + 0.08 * (revolver_6m >= 4) + 0.03 * drift
        if rng.random() < p_late:
            sev = rng.choices([0.5, 1.0, 2.5, 2.8], weights=[0.55, 0.25, 0.15, 0.05])[0]
            dpd_events.append((rng.randint(1, 30), sev))
        if rng.random() < 0.04:
            dpd_events.append((rng.randint(3, 35), rng.choice([0.5, 1.0])))

        # True latent data-generating bad-risk log-odds (unknown to the learner)
        d_true = sum(math.exp(-0.085 * t) * s for t, s in dpd_events)
        z_bad = (
            -3.35
            + 1.35 * min(d_true, 3.5)
            + 1.25 * max(0.0, cur_max - 0.30)
            + 0.75 * max(0.0, cur_agg - 0.25)
            + 3.20 * max(0.0, bal_slope)
            + 0.22 * max(0, revolver_6m - 2)
            - 0.012 * min(age_m, 84)
            - 0.42 * has_secured
            + 0.24 * bnpl
            + 0.22 * enq_90d
            + rng.gauss(0.0, 0.45)
        )
        y = 1 if rng.random() < sigmoid(z_bad) else 0
        rows.append({
            "age_m": age_m,
            "has_secured": has_secured,
            "bnpl": bnpl,
            "enq_90d": enq_90d,
            "cur_agg": cur_agg,
            "cur_max": cur_max,
            "bal_slope": bal_slope,
            "revolver_6m": revolver_6m,
            "dpd_events": dpd_events,
            "y": y,
        })
    return rows


def bin_value(val, edges):
    for i, e in enumerate(edges):
        if val <= e:
            return i
    return len(edges)


def pava_monotonic(goods, bads, increasing_bad_rate=True):
    """Pool-Adjacent-Violators algorithm for monotonic bin bad rates."""
    blocks = [[float(g), float(b)] for g, b in zip(goods, bads)]
    i = 0
    while i < len(blocks) - 1:
        r1 = (blocks[i][1] + 0.5) / (blocks[i][0] + blocks[i][1] + 1.0)
        r2 = (blocks[i + 1][1] + 0.5) / (blocks[i + 1][0] + blocks[i + 1][1] + 1.0)
        violated = (r1 > r2) if increasing_bad_rate else (r1 < r2)
        if violated:
            blocks[i] = [blocks[i][0] + blocks[i + 1][0], blocks[i][1] + blocks[i + 1][1]]
            blocks.pop(i + 1)
            if i > 0:
                i -= 1
        else:
            i += 1
    # Map each original bin back to its pooled rate (simplified: count reconstruction)
    rates = []
    idx = 0
    for g_blk, b_blk in blocks:
        r = (b_blk + 0.5) / (g_blk + b_blk + 1.0)
        acc_g = acc_b = 0.0
        while idx < len(goods) and (acc_g < g_blk - 1e-6 or acc_b < b_blk - 1e-6 or (g_blk == 0 and b_blk == 0)):
            acc_g += goods[idx]
            acc_b += bads[idx]
            rates.append(r)
            idx += 1
            if acc_g >= g_blk - 1e-6 and acc_b >= b_blk - 1e-6:
                break
    return rates[:len(goods)]


def build_feature_matrix(rows, dpd_lam, use_trended, use_pava, fit_stats=None):
    def get_raw(r):
        d = sum(math.exp(-dpd_lam * t) * s for t, s in r["dpd_events"])
        base = {
            "dpd_decay": (d, [0.0, 0.15, 0.60], True),
            "cur_agg": (r["cur_agg"], [0.15, 0.30, 0.50, 0.70], True),
            "age_m": (r["age_m"], [12, 24, 48, 72], False),
            "enq_90d": (r["enq_90d"], [0, 1, 2, 3], True),
        }
        if use_trended:
            base.update({
                "cur_max": (r["cur_max"], [0.20, 0.40, 0.60, 0.80], True),
                "bal_slope": (r["bal_slope"], [-0.04, 0.02, 0.08, 0.15], True),
                "revolver_6m": (r["revolver_6m"], [0, 2, 4], True),
                "bnpl_mix": (r["bnpl"] - 1.5 * r["has_secured"], [-1.0, 0.0, 1.0, 2.0], True),
            })
        return base

    keys = list(get_raw(rows[0]).keys())
    if fit_stats is None:
        tot_g = sum(1 for r in rows if r["y"] == 0)
        tot_b = sum(1 for r in rows if r["y"] == 1)
        fit_stats = {"keys": keys, "woe": {}, "iv": {}}
        for k in keys:
            _, edges, inc_bad = get_raw(rows[0])[k]
            nb = len(edges) + 1
            goods = [0] * nb
            bads = [0] * nb
            for r in rows:
                bi = bin_value(get_raw(r)[k][0], edges)
                if r["y"] == 1:
                    bads[bi] += 1
                else:
                    goods[bi] += 1
            if use_pava:
                pr = pava_monotonic(goods, bads, inc_bad)
                prior_odds = tot_g / max(tot_b, 1)
                woes = [math.log((1.0 - p) / max(p, 1e-6)) - math.log(prior_odds) for p in pr]
            else:
                woes = [
                    math.log((g + 0.5) / (b + 0.5)) - math.log(tot_g / max(tot_b, 1))
                    for g, b in zip(goods, bads)
                ]
            iv = sum(((g + 0.5) / (tot_g + 0.5 * nb) - (b + 0.5) / (tot_b + 0.5 * nb)) * w for g, b, w in zip(goods, bads, woes))
            fit_stats["woe"][k] = (edges, woes)
            fit_stats["iv"][k] = iv

    X = []
    for r in rows:
        raw = get_raw(r)
        vec = [1.0]
        for k in fit_stats["keys"]:
            edges, woes = fit_stats["woe"][k]
            vec.append(woes[bin_value(raw[k][0], edges)])
        X.append(vec)
    return X, fit_stats


def solve_linear(M, v):
    """Gaussian elimination with partial pivoting."""
    n = len(v)
    A = [row[:] + [v[i]] for i, row in enumerate(M)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[piv] = A[piv], A[i]
        div = A[i][i] if abs(A[i][i]) > 1e-12 else 1e-12
        for j in range(i, n + 1):
            A[i][j] /= div
        for r in range(n):
            if r != i:
                f = A[r][i]
                for j in range(i, n + 1):
                    A[r][j] -= f * A[i][j]
    return [A[i][n] for i in range(n)]


def fit_irls_ridge(X, y, l2_lambda=1.0, max_iter=12):
    """Fit L2-regularized logistic regression (predicting P(good) = 1 - y) via Newton-Raphson IRLS."""
    d = len(X[0])
    beta = [0.0] * d
    for _ in range(max_iter):
        H = [[l2_lambda if i == j and i > 0 else 0.0 for j in range(d)] for i in range(d)]
        g = [-l2_lambda * beta[i] if i > 0 else 0.0 for i in range(d)]
        for xi, yi in zip(X, y):
            t = 1.0 - yi  # target = Good (1)
            eta = sum(bi * xij for bi, xij in zip(beta, xi))
            p = sigmoid(eta)
            w = max(p * (1.0 - p), 1e-6)
            diff = t - p
            for i in range(d):
                g[i] += xi[i] * diff
                for j in range(d):
                    H[i][j] += w * xi[i] * xi[j]
        step = solve_linear(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-6:
            break
    return beta


def evaluate(X, y, beta, train_scores=None):
    preds_bad = []
    scores = []
    B = 40.0 / math.log(2.0)
    A = 700.0 - B * math.log(50.0)
    for xi in X:
        eta = sum(bi * xij for bi, xij in zip(beta, xi))
        p_bad = 1.0 - sigmoid(eta)
        preds_bad.append(p_bad)
        scores.append(max(300.0, min(900.0, A + B * eta)))

    # Brier score
    brier = sum((p - yi) ** 2 for p, yi in zip(preds_bad, y)) / len(y)

    # AUC (rank-sum exact formula)
    pairs = sorted(zip(preds_bad, y), key=lambda kv: kv[0])
    n_bad = sum(y)
    n_good = len(y) - n_bad
    rank_sum_bad = sum(i + 1 for i, (_, yi) in enumerate(pairs) if yi == 1)
    auc = (rank_sum_bad - n_bad * (n_bad + 1) / 2.0) / max(n_bad * n_good, 1)
    gini = 2.0 * auc - 1.0

    # KS statistic
    cum_g = cum_b = 0.0
    ks = 0.0
    for _, yi in pairs:
        if yi == 1:
            cum_b += 1.0 / max(n_bad, 1)
        else:
            cum_g += 1.0 / max(n_good, 1)
        ks = max(ks, abs(cum_g - cum_b))

    # ECE (10 equal-width probability bins)
    bins = [[] for _ in range(10)]
    for p, yi in zip(preds_bad, y):
        bins[min(9, int(p * 10))].append((p, yi))
    ece = sum(
        (len(b) / len(y)) * abs(sum(p for p, _ in b) / len(b) - sum(yi for _, yi in b) / len(b))
        for b in bins if b
    )

    # PSI (vs train score distribution across 10 bands 300..900)
    psi = 0.0
    if train_scores is not None:
        edges = [420, 480, 540, 600, 660, 720, 760, 800, 840]
        exp_c = [0.0] * 10
        act_c = [0.0] * 10
        for s in train_scores:
            exp_c[bin_value(s, edges)] += 1.0
        for s in scores:
            act_c[bin_value(s, edges)] += 1.0
        for ec, ac in zip(exp_c, act_c):
            ep = max(ec / len(train_scores), 1e-4)
            ap = max(ac / len(scores), 1e-4)
            psi += (ap - ep) * math.log(ap / ep)

    return {"auc": auc, "gini": gini, "ks": ks, "brier": brier, "ece": ece, "psi": psi}, scores


def main():
    t0 = time.time()
    train = generate_cohort(N_TRAIN, SEED, drift=0.0)
    oot = generate_cohort(N_OOT, SEED + 77, drift=0.35)
    y_tr = [r["y"] for r in train]
    y_oot = [r["y"] for r in oot]

    experiments = [
        ("exp0_static_4bucket",   0.00, False, False, 0.5),
        ("exp1_decay_004",        0.04, False, False, 0.5),
        ("exp2_decay_008",        0.08, False, False, 0.5),
        ("exp3_creditvision_8f",  0.08, True,  False, 0.5),
        ("exp4_cv_pava_mono",     0.08, True,  True,  0.5),
        ("exp5_cv_pava_ridge_2",  0.08, True,  True,  2.0),
        ("exp6_cv_pava_ridge_10", 0.08, True,  True,  10.0),
        ("exp7_cv_lam_0085",      0.085, True, True,  2.0),
        ("exp8_cv_lam_010",       0.10, True,  True,  2.0),
    ]

    best_auc = -1.0
    results = []
    for name, lam_d, trended, pava, l2 in experiments:
        X_tr, stats = build_feature_matrix(train, lam_d, trended, pava)
        X_oot, _ = build_feature_matrix(oot, lam_d, trended, pava, fit_stats=stats)
        beta = fit_irls_ridge(X_tr, y_tr, l2_lambda=l2)
        _, tr_scores = evaluate(X_tr, y_tr, beta)
        m, _ = evaluate(X_oot, y_oot, beta, train_scores=tr_scores)
        kept = "KEEP" if m["auc"] > best_auc else "DROP"
        if m["auc"] > best_auc:
            best_auc = m["auc"]
        results.append({
            "experiment": name, "dpd_lam": lam_d, "trended": trended,
            "pava": pava, "l2_lambda": l2,
            "oot_auc": round(m["auc"], 4), "gini": round(m["gini"], 4),
            "ks": round(m["ks"], 4), "brier": round(m["brier"], 5),
            "ece": round(m["ece"], 5), "psi": round(m["psi"], 4),
            "status": kept,
        })
        print(f"{name:22s} | AUC={m['auc']:.4f} Gini={m['gini']:.4f} KS={m['ks']:.4f} Brier={m['brier']:.5f} ECE={m['ece']:.5f} PSI={m['psi']:.4f} [{kept}]")

    with open("experiments.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(results)
    print(f"Done in {time.time() - t0:.2f}s. Best OOT AUC = {best_auc:.4f}. Logged to experiments.tsv.")


if __name__ == "__main__":
    main()
