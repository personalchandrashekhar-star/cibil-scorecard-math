"""Unit tests verifying mathematical invariants for cibil-scorecard-math.

Run with:
    python3 -m unittest discover -s tests -v
"""

import math
import random
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import autoresearch
import scorecard


def make_borrower(**overrides):
    defaults = dict(
        age_months=36,
        dpd_events=[],
        card_balances=[15000, 10000],
        card_limits=[100000, 100000],
        bal_6m=[25000, 25000, 25000, 25000, 25000, 25000],
        full_pay_months_6m=5,
        secured_count=1,
        unsecured_count=1,
        bnpl_count=0,
        enq_90d=1,
    )
    defaults.update(overrides)
    return scorecard.Borrower(**defaults)


class TestRoutingAndBounds(unittest.TestCase):
    def test_ntc_routing(self):
        b = make_borrower(age_months=0)
        res = scorecard.score_borrower(b)
        self.assertEqual(res["score"], -1)
        self.assertIsNone(res["pd_24m"])
        self.assertEqual(res["reasons"], [])

    def test_thin_file_routing(self):
        good_thin = make_borrower(
            age_months=3, dpd_events=[], card_balances=[2000], card_limits=[20000]
        )
        res_good = scorecard.score_borrower(good_thin)
        self.assertEqual(res_good["score"], 0)
        self.assertIsNone(res_good["pd_24m"])
        self.assertIn("5/5", res_good["band"])

        risky_thin = make_borrower(
            age_months=5, dpd_events=[(1, 1.0)], card_balances=[15000], card_limits=[20000]
        )
        res_risky = scorecard.score_borrower(risky_thin)
        self.assertEqual(res_risky["score"], 0)
        self.assertIsNone(res_risky["pd_24m"])
        self.assertIn("3/5", res_risky["band"])

    def test_score_strictly_bounded_300_900(self):
        extremes = [
            make_borrower(
                age_months=120, dpd_events=[], card_balances=[0], card_limits=[500000],
                bal_6m=[50000, 40000, 30000, 20000, 10000, 1000], full_pay_months_6m=6,
                secured_count=3, unsecured_count=1, bnpl_count=0, enq_90d=0,
            ),
            make_borrower(
                age_months=6,
                dpd_events=[(1, 2.8), (2, 2.8), (3, 2.5), (4, 2.5)],
                card_balances=[120000], card_limits=[100000],
                bal_6m=[10000, 25000, 45000, 70000, 95000, 120000],
                full_pay_months_6m=0, secured_count=0, unsecured_count=5,
                bnpl_count=10, enq_90d=15,
            ),
        ]
        for b in extremes:
            res = scorecard.score_borrower(b)
            self.assertGreaterEqual(res["score"], 300)
            self.assertLessEqual(res["score"], 900)
            self.assertGreaterEqual(res["pd_24m"], 0.0)
            self.assertLessEqual(res["pd_24m"], 100.0)


class TestInputValidation(unittest.TestCase):
    def test_mismatched_card_lengths_raises(self):
        b = make_borrower(card_balances=[1000, 2000], card_limits=[50000])
        with self.assertRaises(ValueError):
            scorecard.score_borrower(b)

    def test_negative_months_ago_raises(self):
        b = make_borrower(dpd_events=[(-2, 1.0)])
        with self.assertRaises(ValueError):
            scorecard.score_borrower(b)

    def test_negative_balance_or_age_raises(self):
        with self.assertRaises(ValueError):
            scorecard.score_borrower(make_borrower(card_balances=[-100, 0]))
        with self.assertRaises(ValueError):
            scorecard.score_borrower(make_borrower(age_months=-1))

    def test_woe_smoothed_guards_zero_totals(self):
        with self.assertRaises(ValueError):
            scorecard.woe_smoothed(1, 0, 0, 10)
        with self.assertRaises(ValueError):
            scorecard.woe_smoothed(1, 0, 10, 0)


class TestPDOInvariant(unittest.TestCase):
    def test_target_score_at_target_odds(self):
        eta_target = math.log(scorecard.TARGET_ODDS)
        self.assertAlmostEqual(
            scorecard.raw_score_from_eta(eta_target),
            scorecard.TARGET_SCORE,
            places=9,
        )

    def test_doubling_odds_adds_exact_pdo_points(self):
        for eta in (-4.0, -1.5, 0.0, 1.25, 3.055, 5.5):
            s1 = scorecard.raw_score_from_eta(eta)
            s2 = scorecard.raw_score_from_eta(eta + math.log(2.0))
            self.assertAlmostEqual(s2 - s1, 40.0, places=9)

    def test_halving_odds_subtracts_exact_pdo_points(self):
        s1 = scorecard.raw_score_from_eta(2.0)
        s2 = scorecard.raw_score_from_eta(2.0 - math.log(2.0))
        self.assertAlmostEqual(s1 - s2, 40.0, places=9)


class TestMonotonicity(unittest.TestCase):
    def test_worsening_dpd_never_increases_score(self):
        dpd_levels = [
            [],
            [(24, 0.5)],
            [(12, 1.0)],
            [(3, 2.5)],
            [(1, 2.8), (2, 2.5)],
        ]
        scores = [scorecard.score_borrower(make_borrower(dpd_events=e))["score"] for e in dpd_levels]
        for a, b in zip(scores, scores[1:]):
            self.assertGreaterEqual(a, b, f"Score increased as DPD worsened: {scores}")

    def test_worsening_utilization_never_increases_score(self):
        bals = [5000, 20000, 40000, 65000, 90000]
        scores = [
            scorecard.score_borrower(
                make_borrower(card_balances=[bal, bal], card_limits=[100000, 100000])
            )["score"]
            for bal in bals
        ]
        for a, b in zip(scores, scores[1:]):
            self.assertGreaterEqual(a, b, f"Score increased as CUR worsened: {scores}")

    def test_worsening_balance_slope_never_increases_score(self):
        slopes = [
            [60000, 52000, 44000, 36000, 28000, 20000],
            [40000, 40000, 40000, 40000, 40000, 40000],
            [30000, 33000, 36000, 39000, 42000, 45000],
            [15000, 25000, 40000, 55000, 75000, 95000],
        ]
        scores = [scorecard.score_borrower(make_borrower(bal_6m=s))["score"] for s in slopes]
        for a, b in zip(scores, scores[1:]):
            self.assertGreaterEqual(a, b, f"Score increased as balance slope worsened: {scores}")

    def test_adding_enquiries_never_increases_score(self):
        scores = [scorecard.score_borrower(make_borrower(enq_90d=e))["score"] for e in range(0, 7)]
        for a, b in zip(scores, scores[1:]):
            self.assertGreaterEqual(a, b, f"Score increased as enquiries rose: {scores}")

    def test_fewer_transactor_months_never_increases_score(self):
        scores = [
            scorecard.score_borrower(make_borrower(full_pay_months_6m=m))["score"]
            for m in range(6, -1, -1)
        ]
        for a, b in zip(scores, scores[1:]):
            self.assertGreaterEqual(a, b, f"Score increased as transactor count dropped: {scores}")


class TestReasonCodeInvariance(unittest.TestCase):
    def test_reason_codes_invariant_to_intercept_shift(self):
        b = make_borrower(
            age_months=24,
            dpd_events=[(6, 1.0)],
            card_balances=[78000, 20000],
            card_limits=[100000, 100000],
            bal_6m=[30000, 38000, 46000, 55000, 68000, 80000],
            full_pay_months_6m=1,
            secured_count=0,
            bnpl_count=2,
            enq_90d=4,
        )
        orig = scorecard.INTERCEPT
        try:
            base = scorecard.score_borrower(b)["reasons"]
            for delta in (-3.0, -0.75, 0.5, 2.5):
                scorecard.INTERCEPT = orig + delta
                shifted = scorecard.score_borrower(b)["reasons"]
                self.assertEqual(base, shifted)
        finally:
            scorecard.INTERCEPT = orig


class TestPAVAMonotonicity(unittest.TestCase):
    def _assert_mono(self, rates, increasing):
        for a, b in zip(rates, rates[1:]):
            if increasing:
                self.assertLessEqual(a, b + 1e-12)
            else:
                self.assertGreaterEqual(a, b - 1e-12)

    def test_empty_and_single_bin(self):
        self.assertEqual(autoresearch.pava_monotonic([], [], True), [])
        rates = autoresearch.pava_monotonic([9], [1], True)
        self.assertEqual(len(rates), 1)
        self.assertAlmostEqual(rates[0], 1.5 / 11.0, places=9)

    def test_all_zero_bins_and_embedded_zeros_do_not_corrupt_neighbors(self):
        cases = [
            ([0, 0, 0, 0], [0, 0, 0, 0], True),
            ([0, 10, 0, 5, 0], [0, 2, 0, 3, 0], True),
            ([0, 10, 0, 5, 0], [0, 5, 0, 1, 0], False),
            ([5, 0, 0, 5], [1, 0, 0, 4], True),
        ]
        for goods, bads, inc in cases:
            rates = autoresearch.pava_monotonic(goods, bads, increasing_bad_rate=inc)
            self.assertEqual(len(rates), len(goods))
            self._assert_mono(rates, inc)
        # Verify empty (0,0) bin in the middle does NOT merge two valid monotonic bins
        rates = autoresearch.pava_monotonic([90, 0, 5], [10, 0, 5], increasing_bad_rate=True)
        self.assertAlmostEqual(rates[0], 10.5 / 101.0, places=9)
        self.assertAlmostEqual(rates[1], rates[0], places=9)
        self.assertAlmostEqual(rates[2], 5.5 / 11.0, places=9)

    def test_ties_and_non_monotonic_pooling(self):
        goods = [5, 9, 6]
        bads = [5, 1, 4]
        rates = autoresearch.pava_monotonic(goods, bads, increasing_bad_rate=True)
        self.assertEqual(len(rates), 3)
        self._assert_mono(rates, True)
        pooled = (5 + 1 + 0.5) / (5 + 9 + 5 + 1 + 1.0)
        self.assertAlmostEqual(rates[0], pooled, places=9)
        self.assertAlmostEqual(rates[1], pooled, places=9)
        self.assertAlmostEqual(rates[2], (4 + 0.5) / (10 + 1.0), places=9)

    def test_decreasing_risk_feature(self):
        goods = [40, 50, 80, 95]
        bads = [10, 12, 5, 2]
        rates = autoresearch.pava_monotonic(goods, bads, increasing_bad_rate=False)
        self.assertEqual(len(rates), 4)
        self._assert_mono(rates, False)


class TestAutoresearchUtilities(unittest.TestCase):
    def test_auc_and_ks_invariant_under_row_shuffling_with_heavy_ties(self):
        # All rows fall into only 2 identical score groups -> heavy ties
        X = [[1.0, 0.0]] * 10 + [[1.0, 1.0]] * 10
        y = [1, 0, 1, 0, 1, 0, 0, 0, 1, 0] + [0, 0, 1, 0, 0, 0, 1, 0, 0, 0]
        beta = [0.0, 1.0]
        base, _ = autoresearch.evaluate(X, y, beta)
        rng = random.Random(42)
        for _ in range(10):
            idxs = list(range(len(X)))
            rng.shuffle(idxs)
            Xs = [X[i] for i in idxs]
            ys = [y[i] for i in idxs]
            m, _ = autoresearch.evaluate(Xs, ys, beta)
            self.assertAlmostEqual(m["auc"], base["auc"], places=12)
            self.assertAlmostEqual(m["ks"], base["ks"], places=12)

    def test_brier_decomposition_identity(self):
        preds = [0.05, 0.12, 0.25, 0.40, 0.55, 0.72, 0.85, 0.91] * 5
        y = [0, 0, 0, 1, 0, 1, 1, 1] * 5
        bd = autoresearch.brier_decomposition(preds, y, n_bins=10)
        self.assertAlmostEqual(
            bd["reliability"] - bd["resolution"] + bd["uncertainty"],
            bd["brier_decomp"],
            places=12,
        )
        self.assertLess(abs(bd["brier"] - bd["brier_decomp"]), 0.01)

    def test_decile_lift_table_invariants(self):
        preds = [0.95, 0.85, 0.75, 0.65, 0.55, 0.45, 0.35, 0.25, 0.15, 0.05] * 10
        y = [1, 1, 1, 0, 1, 0, 0, 0, 0, 0] * 10
        scores = [400 + 45 * i for i in range(10)] * 10
        tbl = autoresearch.decile_lift_table(preds, y, n_deciles=10, scores=scores)
        self.assertEqual(len(tbl), 10)
        self.assertEqual(sum(r["count"] for r in tbl), len(y))
        self.assertAlmostEqual(tbl[-1]["cum_bad_pct"], 100.0, places=6)
        self.assertAlmostEqual(tbl[-1]["cum_good_pct"], 100.0, places=6)
        self.assertGreater(tbl[0]["lift"], 1.0)

    def test_weighted_irls_matches_row_duplication(self):
        X = [[1.0, 0.8], [1.0, -0.5], [1.0, 0.2], [1.0, -1.0]]
        y = [0, 1, 0, 1]
        weights = [2.0, 1.0, 3.0, 2.0]
        beta_w = autoresearch.fit_irls_ridge(X, y, l2_lambda=1.0, sample_weights=weights)
        X_rep, y_rep = [], []
        for xi, yi, wi in zip(X, y, weights):
            for _ in range(int(wi)):
                X_rep.append(xi)
                y_rep.append(yi)
        beta_rep = autoresearch.fit_irls_ridge(X_rep, y_rep, l2_lambda=1.0)
        for a, b in zip(beta_w, beta_rep):
            self.assertAlmostEqual(a, b, places=5)

    def test_reject_inference_smoke(self):
        tr = autoresearch.generate_cohort(600, 11, drift=0.0)
        oot = autoresearch.generate_cohort(400, 22, drift=0.2)
        ri = autoresearch.run_reject_inference_experiment(
            tr, [r["y"] for r in tr], oot, [r["y"] for r in oot], reject_frac=0.30
        )
        self.assertEqual(ri["n_accepted"] + ri["n_rejected"], len(tr))
        for k in ("kgb", "fuzzy", "parcel"):
            self.assertGreater(ri[k]["auc"], 0.5)

    def test_trace_cli_smoke(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scorecard.py"), "--trace"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("PDO Calibration:", proc.stdout)
        self.assertIn("Final log-odds eta", proc.stdout)
        self.assertIn("24-month PD (90+DPD)", proc.stdout)
        self.assertIn("RC01:", proc.stdout)


if __name__ == "__main__":
    unittest.main()
