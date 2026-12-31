<p align="center">
  <img src="assets/ui_masthead.svg" width="100%" alt="How Your CIBIL Score Actually Works · Bloomberg-Style Special Report">
</p>

<p align="center">
  <a href="https://personalchandrashekhar-star.github.io/cibil-scorecard-math/"><img src="assets/btn_web_edition.svg" height="38" alt="Read Web Edition"></a>&nbsp;&nbsp;<a href="scorecard.py"><img src="assets/btn_scorecard_code.svg" height="38" alt="Scorecard Code"></a>&nbsp;&nbsp;<a href="autoresearch.py"><img src="assets/btn_autoresearch.svg" height="38" alt="Autoresearch Loop"></a>&nbsp;&nbsp;<a href="ENGINE_DOCS.md"><img src="assets/btn_pdf_edition.svg" height="38" alt="Engine Docs &amp; Tests"></a>
</p>

<p align="center">
  <img src="assets/cibil_editorial_illustration_1798697549614.jpg" width="100%" alt="How CIBIL Actually Works editorial cover illustration">
</p>

Quick confession: I am a robotics researcher. I spend my days fighting physics engines, noisy sensors, and matrices that refuse to converge, so I have zero business writing about Indian banking.

Then a coffee-shop argument with a friend pulled me down a 2 a.m. rabbit hole. Half the smart people I know casually tap "Pay Later" at checkout, never realizing those tiny accounts report as personal loans and quietly torch their CIBIL score for years.

<p align="center">
  <img src="assets/ui_formula_top.svg" width="100%" alt="The Core Scoring Formula in Plain English"><br>
  <img src="assets/cibil_expanded_scorecard_equation_1798700375096.jpg" width="100%" alt="Full expanded hypothetical CIBIL scorecard equation"><br>
  <img src="assets/ui_formula_bottom.svg" width="100%" alt="Formula Disclaimer and Notation Legend">
</p>

Here is why I wrote this down: huge lenders run weighted formulas stacked in their own favor, betting on who will slip up while keeping the math behind a curtain. I am not a financial advisor, and the weights above are reconstructed from outside observations rather than leaked code, just so you can see how the game works before it scores you.

Every time you apply for a loan or card in India, lenders pull that single 300-to-900 number. The Reserve Bank of India sets the rules, while a private bureau called [TransUnion CIBIL](https://www.linkedin.com/company/transunion) computes the score itself to answer one question: **how likely are you to fall 90 days behind on a bill in the next 12 to 24 months?**

<p align="center">
  <img src="assets/ui_stat_row.svg" width="100%" alt="300 to 900 scale, +40 pts PDO, 7 days RBI weekly reporting">
</p>

<p align="center">
  <img src="assets/ui_ch01.svg" width="100%" alt="Chapter 01: Five Buckets Run the Score">
</p>

Think of the five categories below like the grading rubric for a long exam. Payment history and how much of your limit you use account for nearly **two-thirds of your entire grade**. Get those two right and almost everything else works itself out over time.

<p align="center">
  <img src="assets/ui_buckets_table.svg" width="100%" alt="Five Buckets Approximate Weight Table">
</p>

<p align="center">
  <img src="assets/cibil_scoring_engine_infographic_1798697552031.jpg" width="100%" alt="Five Buckets Run the 300-900 Score">
  <br><sub><em>Approximate factor weights inside TransUnion CIBIL's 300 to 900 model alongside RBI's July 2026 reporting and dispute rules.</em></sub>
</p>

Before scoring anyone, the system also sorts borrowers into groups. Someone who has never taken a loan or card gets a **"No History"** label (called **-1**). Someone with less than six months of history gets a simple **1-to-5 starter rating**. Only after six months do you enter the main **300-to-900** scale.

<p align="center">
  <img src="assets/ui_ch02.svg" width="100%" alt="Chapter 02: Zero Missed Payments Can Still Score 532">
</p>

Older credit scores only took a single photo of your debt each month. Modern CIBIL models (called *CreditVision*) watch a **three-year movie** instead. They check whether your balances are quietly creeping up, whether you pay your full bill or only the tiny minimum amount, and whether you max out one card even when your others sit empty.

<p align="center">
  <img src="assets/cibil_score_chart_businessweek_1798697678770.jpg" width="100%" alt="Zero Missed Payments Can Still Score 532">
  <br><sub><em>Output from our hypothetical Python reconstruction across four classic borrower profiles. Notice the third bar: zero missed payments, yet a score of 532 because of 85% utilization, rising balances, and four recent credit applications.</em></sub>
</p>

<p align="center">
  <img src="assets/ui_pullquote.svg" width="100%" alt="Pullquote: Paying every bill on time keeps you out of trouble. Keeping your balance low and steady is what actually gets you into the 800 club.">
</p>

Time heals most minor bruises, too. In standard risk math, the sting of a single late payment shrinks by roughly half every **nine months**. A 30-day slip last month hurts dramatically more than the exact same slip two years ago.

<p align="center">
  <img src="assets/ui_ch03.svg" width="100%" alt="Chapter 03: Six Everyday Traps That Tank Good Scores">
</p>

Most sudden score crashes in India have nothing to do with reckless borrowing. Across hundreds of documented reports from Indian borrowers, six boring mistakes cause almost all the damage:

<p align="center">
  <img src="assets/ui_traps_grid.svg" width="100%" alt="Six Everyday Traps Grid">
</p>

<p align="center">
  <img src="assets/ui_glossary.svg" width="100%" alt="Quick Glossary: DPD, CUR, FOIR, Hard Enquiry">
</p>

<p align="center">
  <img src="assets/ui_ch04.svg" width="100%" alt="Chapter 04: India's 2026 Rulebook Is Faster Than America's">
</p>

While the United States and the United Kingdom still update most credit files once a month, India's central bank made credit reporting almost real-time. Since **July 1, 2026**, lenders must send updates four times a month: on the 9th, 16th, 23rd, and the last day of each month.

Disputes carry real teeth now too. If a bank or bureau makes a mistake on your report, they have **30 calendar days** total to fix it (21 days for the bank, 9 days for the bureau). Miss that deadline and they owe you **₹100 every single day** straight to your bank account. On August 31, 2026, RBI fined TransUnion CIBIL **₹26.8 lakh** for delaying those payouts.

<p align="center">
  <img src="assets/ui_global_table.svg" width="100%" alt="Global Credit Bureau Comparison Table">
</p>

And India is already moving past pure bureau scores. Through the consent-based **Account Aggregator** network, lenders can read live bank-statement cashflow directly, facilitating **₹3.82 lakh crore** in loans in FY26, with nearly **1 in 5 borrowers** being brand new to credit. Alongside it, RBI's **Unified Lending Interface (ULI)** now connects **117 lenders** to land, GST, and dairy records.

<p align="center">
  <img src="assets/ui_ch05.svg" width="100%" alt="Chapter 05: Building the Machine, One Broken Idea at a Time">
</p>

Suppose a bank handed you thirty million Indian loan files tomorrow morning and asked you to predict who will stop paying over the next two years. Your first instinct would probably look like a college spreadsheet: toss card balances, credit limits, account age, and missed bills into a weighted average and rank everyone from top to bottom.

Within ten minutes, that spreadsheet breaks. One borrower owes ₹18,000 on a ₹20,000 starter card; another owes ₹1,50,000 on a ₹20,00,000 corporate card. In raw rupees, the second person carries eight times more debt, yet the first person is the one running out of oxygen. Toss in a single billionaire outlier, or an empty cell for a newcomer with zero loan history, and raw averages fly off the page. Every piece of mathematics inside a modern credit bureau exists because a simpler idea failed in exactly this way.

### 1. Turning messy rupees into a universal codebreaker currency

To cure scale and outliers in one stroke, credit pioneers borrowed a weapon forged at Bletchley Park in 1941. While breaking German Enigma ciphers, Alan Turing and his young statistical assistant I. J. Good needed one common currency to combine wildly different clues (a weather intercept at dawn, a repeated three-letter header at noon) into a single bet. Good called that unit the **Weight of Evidence (WoE)**.

Applied to lending, you slice a raw trait like single-card utilization into practical buckets: 0 to 10%, 10 to 30%, 30 to 50%, all the way past 75%. Inside each bucket, you divide the share of all good repayers who land there by the share of all defaulters who land there, then take the natural logarithm. Rupees, percentages, and missing blanks all dissolve into pure log-odds shift: positive when a bucket shelters safe borrowers, negative when defaults cluster inside it. Before any trait earns a seat in the final equation, risk teams total its separation power across all buckets using **Information Value (IV)**, built on Solomon Kullback and Richard Leibler's 1951 divergence formula, and discard weak columns that mostly add noise.

<p align="center">
  <img src="assets/chapter5_part_a_equations_1798700693036.jpg" width="100%" alt="Chapter 5 Part A: How the Weights Are Built">
  <br><sub><em>Act I of the scorecard: Turing &amp; Good's Weight of Evidence, Kullback-Leibler Information Value screening, and Ridge-regularized logistic log-odds.</em></sub>
</p>

### 2. Stopping correlated clues from triple-counting the same stress

Once eight strong traits sit in Weight of Evidence units, a second failure appears if you simply add them together. A borrower carrying ₹85,000 on a ₹1,00,000 card simultaneously triggers high single-card utilization, high aggregate utilization, and a rising balance curve. Adding raw clues blindly counts the same cash crunch three times and pushes predicted default risk past 100%.

British statistician David Cox closed that probability leak in 1958 with **logistic regression**, wrapping the weighted sum inside a smooth S-curve (on Joseph Berkson's 1944 logit scale) so default risk always lands cleanly between 0% and 100% while every clue stays additive on the log-odds line. Twelve years later, chemical engineers Arthur Hoerl and Robert Kennard supplied the missing guardrail: an **L2 Ridge penalty** that taxes oversized weights so correlated debt signals share credit peacefully instead of exploding in opposite directions.

### 3. Adding a clock for memory and a camera for motion

Even a Ridge logistic model still misreads human lives if it treats a credit report like a frozen passport photo. Imagine two borrowers who both show 50% card utilization on Tuesday morning. The first is paying down a medical bill from 85% three months ago; the second climbed from 15% to 50% in five straight months by paying minimum dues. A static snapshot scores them identically.

Trended bureau engines (like TransUnion CIBIL's CreditVision upgrade) fix snapshot blindness by bolting on two nineteenth- and twentieth-century classics. To capture motion, the model fits a straight line across your last six monthly balances using **ordinary least squares**, the curve-fitting method Adrien-Marie Legendre published in 1805 and Carl Friedrich Gauss used to track lost asteroids. Debt acceleration becomes a single slope. To capture memory, old missed bills fade through the **exponential half-life decay** Ernest Rutherford and Frederick Soddy wrote down for radioactive atoms in 1902. At a monthly decay rate around `0.08` to `0.10`, a late payment loses half its sting roughly every seven to nine clean months rather than punishing you at full volume for seven flat years.

<p align="center">
  <img src="assets/chapter5_partb_equations_card_1798700694994.jpg" width="100%" alt="Chapter 5 Part B: Time Decay, Trended Slopes and Validation">
  <br><sub><em>Act II of the scorecard: exponential delinquency half-life, 6-month least-squares debt velocity, Fair &amp; Isaac's PDO ruler, and live drift alarms.</em></sub>
</p>

### 4. Turning cold log-odds into three human digits

At the end of that pipeline, the server spits out a number like `+6.04` or `+1.00`. Mathematically, the prediction is done; practically, no auto-loan officer wants to underwrite cars off `+4.31 log-odds`. In 1956, engineer Bill Fair and mathematician Earl Isaac left the Stanford Research Institute, rented a small San Francisco apartment on $800 of capital, and popularized an affine dial called **Points to Double the Odds (PDO)**.

Anchor `700` points at `50-to-1` good-to-bad odds and set every `+40` points to double those repayment odds, and raw log-odds stretch seamlessly onto CIBIL's **300 to 900** ruler (`474.25 + 57.71 × log-odds`). Before any bank trusts that ruler, validation teams measure its peak separation between repayers and defaulters using **Kolmogorov-Smirnov (KS)** distance and **Corrado Gini's** rank index, then wire up a live **Population Stability Index (PSI)** alarm, rooted in Sir Harold Jeffreys's 1946 symmetric divergence, to flag whenever macro shocks shift borrower behavior past `0.25`.

<p align="center">
  <img src="assets/ui_ch06.svg" width="100%" alt="Chapter 06: Walking One Borrower Through the Live Engine">
</p>

Knowing why each brick entered the cathedral is half the puzzle; watching the engine fit thirty million files and score one real human shows how cold the arithmetic really is. Because Ridge logistic regression has no single pencil-and-paper shortcut, bureau servers solve the weights iteratively through **Newton-Raphson (Iteratively Reweighted Least Squares)**.

Starting from flat zero weights, each round scores every borrower, assigns an attention weight `p(1 - p)`, and steps downhill until log-loss settles in six to ten passes. That `p(1 - p)` multiplier is quietly ruthless: obvious prime borrowers near `0.2%` risk and deep defaulters near `90%` risk barely tug the boundary, while borderline applicants sitting near `50/50` command maximum mathematical focus right where lending errors burn real capital. Adding `+0.5` to every bucket count (**Laplace smoothing**) ensures rare bins with zero observed defaults never divide by zero.

<p align="center">
  <img src="assets/chapter6_pipeline_equations_1798701516193.jpg" width="100%" alt="Chapter 6 Complete Production Calculation Pipeline">
  <br><sub><em>Inside the live engine: Newton-Raphson IRLS optimization, borderline variance weighting, Laplace-smoothed WoE bins, PDO integer mapping, and automatic RC01 to RC05 reason codes.</em></sub>
</p>

### Anatomy of a 532: how Arjun crashes without ever missing a bill

Watch what happens when we feed one everyday borrower, call him **Arjun**, into our calibrated eight-feature engine. Arjun has held credit for 24 months and has **paid every single bill on time**. Under a 4.5% market-wide two-year default rate, every applicant starts at baseline prior log-odds of `+3.055`, putting **650.55 starting points** on the board before the bureau inspects a single personal habit.

Arjun's spotless repayment ledger gets rewarded first. Zero days past due yields a decay index of `0.00`, landing him in the top payment bin (`WoE = +0.88`, weight `1.05`) and adding `+0.924` to his log-odds, or **+53.32 points**. His running score climbs to **703.87**. If CIBIL only counted missed due dates, Arjun would qualify for prime credit before lunch.

Then the balance and velocity sensors read the rest of his file. Arjun owns two ₹1,00,000 cards: one carries ₹85,000 (`85%` single-card utilization) and the second carries ₹15,000 (`50%` combined utilization). That `85%` spike drops him into the `>75%` danger bucket (`WoE = -1.55`, weight `0.72`), slicing **-64.40 points** off his score, while `50%` aggregate utilization shaves another **-7.68 points**. Worse, his total card debt climbed steadily from ₹40,000 to ₹1,00,000 across the past six statements (a `+17.6%` monthly least-squares slope, costing **-27.15 points**), and he cleared his full statement balance only once in those six months (costing **-26.31 points**).

Three smaller drags finish the job. Twenty-four months of credit history trims **-5.63 points**; carrying an active Buy Now Pay Later account with zero secured loans trims **-6.35 points**; and firing off four hard loan enquiries in 90 days chops **-34.28 points**. Across all eight traits, Arjun surrenders `-2.0529` in log-odds (`-118.47` net points from the prior), leaving final log-odds of `+1.0021` (just `2.72-to-1` repayment odds, or a **26.85% two-year default probability**). Plug `+1.0021` into `474.25 + 57.71 × 1.0021` and round to the nearest integer: Arjun's screen reads **532**. Subtracting his points in each feature from that feature's best possible bucket automatically prints his rejection reason codes: `RC01` single-card utilization (**-96.81 pts** below ideal), `RC02` recent enquiries (**-47.61 pts**), and `RC03` minimum-due revolving (**-43.49 pts**).

<p align="center">
  <img src="assets/ui_arjun_waterfall.svg" width="100%" alt="Arjun 532 Scorecard Waterfall Ledger">
</p>

```python
# Verified Runnable Reference (Pure Python stdlib · Zero External Dependencies)
# Run full trace: python3 scorecard.py --trace

B = 40.0 / math.log(2.0)                       # 57.707802
A = 700.0 - B * math.log(50.0)                 # 474.245752
INTERCEPT = math.log((1.0 - 0.045) / 0.045)    # 3.055049 (4.5% prior bad rate)

def dpd_decay_index(events, lam=0.08):
    return sum(math.exp(-lam * t) * sev for t, sev in events)

def woe_smoothed(good_b, bad_b, total_good, total_bad):
    return math.log((good_b + 0.5) / (bad_b + 0.5)) - math.log(total_good / total_bad)

def score_borrower(woes, betas, max_woes):
    eta = INTERCEPT + sum(beta * w for beta, w in zip(betas, woes))
    score = int(max(300, min(900, round(A + B * eta))))
    pd_24m = 1.0 / (1.0 + math.exp(eta))
    reasons = sorted(
        [(name, round(B * beta * (w_max - w), 2))
         for name, beta, w_max, w in zip(FEATURES, betas, max_woes, woes) if w < w_max],
        key=lambda kv: kv[1], reverse=True
    )[:5]
    return score, round(pd_24m * 100, 2), reasons
```

**Four verified personas from `scorecard.py --trace`:** Established Prime (60m, 0 DPD, 8% CUR) → **823** (0.24% PD) · Early Builder (6m, FD card) → **765** (0.65% PD) · Arjun, Maxed Revolver (0 DPD, 85% CUR, +17.6% slope) → **532** (26.85% PD) · Recent Derogatory (90+ DPD, 3m ago) → **350** (89.63% PD).

### How a live scorecard rots, and how bureaus keep it honest

Shipping the model is where three subtler headaches begin. First, sample noise in small buckets can accidentally reward 65% card utilization over 45% utilization, creating a perverse loophole where paying down debt drops a borrower's score; bureaus iron out those kinks using Miriam Ayer's 1955 **Pool-Adjacent-Violators Algorithm (PAVA)** so riskier bins never earn higher points. Second, a model can rank borrowers in decent order while still misstating real default odds, so governance teams audit probability accuracy with meteorologist Glenn Brier's 1950 quadratic score and **Expected Calibration Error (ECE)**.

The deepest blind spot is survivorship bias. Banks only observe whether *approved* applicants repaid; rejected applicants vanish without a repayment label. As statisticians David Hand and William Henley demonstrated in 1993, training next year's scorecard strictly on yesterday's approved winners warps the score distribution when real applicants walk through the door, a distortion bureaus patch through **reject inference** (splitting or parceling rejected files with inferred default odds across score bands).

<p align="center">
  <img src="assets/ch6_part_b_equations_1798702827581.jpg" width="100%" alt="Chapter 6 Part B: Monotonicity, Calibration and Drift Governance">
  <br><sub><em>Keeping a live bureau honest: PAVA monotonic pooling, Brier &amp; ECE probability calibration, and Hand &amp; Henley reject inference against survivorship bias.</em></sub>
</p>

To watch every piece of this story earn its keep in code, we ran a 12-stage experiment loop across **50,000 synthetic Indian borrower profiles** (30,000 training files plus 20,000 macro-drifted out-of-time test files, audited by a 26-test invariant suite). Moving from a static four-bucket snapshot to the full eight-feature CreditVision trended engine lifted out-of-time AUC from **0.7018 to 0.7299** (+0.0562 Gini, +0.0561 KS), concentrating **31.72% of all future defaults** inside the riskiest 10% decile (`3.17x` lift). When we censored the bottom 30% of applicants (`9,159` rejected files) to mimic bank survivorship bias, naive approved-only training blew population drift to a red-alert **PSI of 0.2976**; adding score-band parceling reject inference pulled PSI all the way back down to **0.0032** while recovering **0.7277 AUC**.

<p align="center">
  <img src="assets/ui_benchmark_table.svg" width="100%" alt="12-Stage 50,000-Borrower Benchmark and Reject Inference Table">
</p>

<p align="center">
  <img src="assets/ui_sources.svg" width="100%" alt="Sources: Where Every Number Came From">
</p>

1. RBI Amendment Directions on Weekly Reporting (eff. July 1, 2026): `RBI/DOR/2025-26/110` &amp; `119`; Fortnightly rule: `RBI/2024-25/60`.
2. RBI Dispute SLA &amp; ₹100/day Compensation (Oct 26, 2023): `RBI/2023-24/72` &amp; `73`; Free Annual Report: `DBR.CID.BC.No.11/2016-17`.
3. RBI Monetary Penalty Orders (Aug 31, 2026): TransUnion CIBIL (₹26.83L), CRIF High Mark (₹6.90L), Equifax (₹1.19L); Experian (₹2.00L, Mar 2025).
4. TransUnion CIBIL public disclosures: Enhanced CreditVision (36-month trended data, 15-month 90+ DPD window, ~27% ranking lift) and NTC 100 to 200 score.
5. Sahamati FY26 *Credit Reimagined* report &amp; RBI Annual Report (Account Aggregator &amp; ULI adoption figures).
6. Open-source credit scorecard libraries: [optbinning](https://github.com/guillermo-navas-palencia/optbinning), [skorecard](https://github.com/ing-bank/skorecard), [scorecardpy](https://github.com/ShichenXie/scorecardpy), [Teymur102](https://github.com/Teymur102/credit-risk-scorecard), and [gourav-kcodes](https://github.com/gourav-kcodes/credit_risk_scorecard).
7. Community evidence on `r/CreditCardsIndia`: [70-pt micro-DPD drop](https://www.reddit.com/r/CreditCardsIndia/comments/1ul6quz/cibil_impacted_by_70_points_help_please_is_it/), [100+ enquiries thread](https://www.reddit.com/r/CreditCardsIndia/comments/1pzmt08/have_you_ever_seen_anyone_with_a_credit_enquiry/), [Settled vs Closed](https://www.reddit.com/r/CreditCardsIndia/comments/1ymx4fa/people_who_settled_their_credit_cards_or_personal/), and [enquiry cooling-off](https://www.reddit.com/r/CreditCardsIndia/comments/1l80l4w/please_give_me_advice_regarding_cibil/).

---

<details>
<summary><strong>Developer Engine Docs, CLI Commands &amp; 26-Test Verification Suite</strong></summary>

Read the complete technical specification, decile KS table, Murphy Brier decomposition, drift stress tests, and mathematical bibliography in **[ENGINE_DOCS.md](ENGINE_DOCS.md)**.

```bash
python3 scorecard.py --trace                  # Step-by-step arithmetic walkthrough per persona
python3 -m unittest discover -s tests -v      # Run all 26 mathematical invariant tests (~0.2s)
python3 autoresearch.py                       # Run all 12 experiments & drift checks (~29s)
python3 scripts/build_readme_ui.py            # Regenerate all 22 native SVG UI panels
```

</details>
