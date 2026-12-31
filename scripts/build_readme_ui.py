#!/usr/bin/env python3
"""Generate pure native SVG UI panels for the cibil-scorecard-math README.md.

Zero <foreignObject>, zero em-dashes, zero prose double-dashes.
Bloomberg Businessweek warm-paper palette at width 920px.
"""

from __future__ import annotations

import html
import os
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Palette
PAPER = "#F6F2E9"
CARD = "#EFEADF"
WHITE = "#FFFFFF"
INK = "#111111"
BODY_INK = "#1D1C19"
MUTED = "#55524C"
RULE = "#C8C1B4"
DARK_RULE = "#333333"
DARK_SUB = "#1B1B1B"
DARK_TEXT = "#E2DDD2"
DARK_MUTED = "#A8A399"
ORANGE = "#FF4500"
BLUE = "#0057FF"
BLUE_LIGHT = "#4DA6FF"
TEAL = "#008A64"
TEAL_BG = "#E3F2EC"
ORANGE_BG = "#FDECE6"
BLUE_BG = "#E6EEFF"

SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"
W = 920


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def wrap_lines(text: str, max_chars: int) -> list[str]:
    return textwrap.wrap(text, width=max_chars, break_long_words=False, break_on_hyphens=False)


def svg_wrap(width: int, height: int, body: list[str], title: str = "") -> str:
    title_tag = f"  <title>{esc(title)}</title>\n" if title else ""
    content = "\n".join(body)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">\n'
        f"{title_tag}"
        f"{content}\n"
        f"</svg>\n"
    )


def text_block(
    x: float,
    y: float,
    lines: list[str],
    size: float,
    line_height: float,
    fill: str = BODY_INK,
    weight: str = "400",
    font: str = SANS,
    anchor: str = "start",
    style: str = "",
    letter_spacing: str = "",
) -> str:
    attrs = [
        f'x="{x}"',
        f'y="{y}"',
        f'font-family="{font}"',
        f'font-size="{size}"',
        f'font-weight="{weight}"',
        f'fill="{fill}"',
        f'text-anchor="{anchor}"',
    ]
    if style:
        attrs.append(f'font-style="{style}"')
    if letter_spacing:
        attrs.append(f'letter-spacing="{letter_spacing}"')
    if len(lines) == 1:
        return f'  <text {" ".join(attrs)}>{esc(lines[0])}</text>'
    tspans = []
    for i, ln in enumerate(lines):
        dy = 0 if i == 0 else line_height
        tspans.append(f'    <tspan x="{x}" dy="{dy}">{esc(ln)}</tspan>')
    return f'  <text {" ".join(attrs)}>\n' + "\n".join(tspans) + "\n  </text>"


def write_svg(filename: str, content: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    path = ASSETS / filename
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. Masthead
# ---------------------------------------------------------------------------
def build_masthead() -> str:
    h = 362
    standfirst = (
        "A three-digit number between 300 and 900 quietly decides who gets a credit card, "
        "who pays a higher home-loan rate, and who gets turned away at the counter. Here is "
        "the plain-English truth behind the formula, India's new 2026 weekly reporting rules, "
        "and the everyday mistakes that erase 70 points overnight."
    )
    sf_lines = wrap_lines(standfirst, 96)
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{PAPER}"/>',
        # Top magazine bar
        f'  <line x1="0" y1="1.5" x2="{W}" y2="1.5" stroke="{INK}" stroke-width="3"/>',
        f'  <text x="0" y="30" font-family="{SANS}" font-size="11.5" font-weight="800" fill="{INK}" letter-spacing="1.6">BLOOMBERG-STYLE SPECIAL REPORT</text>',
        f'  <text x="{W}" y="30" font-family="{SANS}" font-size="11.5" font-weight="800" fill="{ORANGE}" letter-spacing="1.6" text-anchor="end">DECEMBER 2026 · INDIA CREDIT</text>',
        f'  <line x1="0" y1="44" x2="{W}" y2="44" stroke="{INK}" stroke-width="2"/>',
        # Kicker
        f'  <text x="0" y="84" font-family="{SANS}" font-size="12" font-weight="800" fill="{ORANGE}" letter-spacing="1.8">PERSONAL FINANCE · SPECIAL INVESTIGATION</text>',
        # Ultra-bold headline
        f'  <text x="0" y="142" font-family="{SANS}" font-size="52" font-weight="900" fill="{INK}" letter-spacing="-1.6">How Your CIBIL Score</text>',
        f'  <text x="0" y="196" font-family="{SANS}" font-size="52" font-weight="900" fill="{INK}" letter-spacing="-1.6">Actually Works</text>',
        # Standfirst
        text_block(0, 232, sf_lines, size=16.5, line_height=24, fill="#2B2A27", weight="400"),
        # Byline bar
        f'  <line x1="0" y1="316" x2="{W}" y2="316" stroke="{INK}" stroke-width="1.2"/>',
        f'  <text x="0" y="340" font-family="{SANS}" font-size="12.5" font-weight="700" fill="{MUTED}">By Research Desk  ·  Dec 31, 2026  ·  8-Min Read  ·  Zero Jargon Edition</text>',
        f'  <text x="{W}" y="340" font-family="{MONO}" font-size="11" font-weight="600" fill="{TEAL}" text-anchor="end">PURE PYTHON · 26/26 TESTS PASS</text>',
        f'  <line x1="0" y1="356" x2="{W}" y2="356" stroke="{RULE}" stroke-width="1"/>',
    ]
    return svg_wrap(W, h, b, "How Your CIBIL Score Actually Works Masthead")


# ---------------------------------------------------------------------------
# 2. Navigation Button Pills
# ---------------------------------------------------------------------------
def build_button(label: str, sub: str, bg: str, border: str, fg: str, accent: str, width: int = 208) -> str:
    h = 44
    b = [
        f'  <rect x="1" y="1" width="{width - 2}" height="{h - 2}" rx="6" fill="{bg}" stroke="{border}" stroke-width="1.5"/>',
        f'  <circle cx="18" cy="22" r="4.5" fill="{accent}"/>',
        f'  <text x="31" y="19.5" font-family="{SANS}" font-size="12" font-weight="800" fill="{fg}" letter-spacing="0.4">{esc(label)}</text>',
        f'  <text x="31" y="33.5" font-family="{MONO}" font-size="9.5" font-weight="500" fill="{accent if bg == INK else MUTED}">{esc(sub)}</text>',
    ]
    return svg_wrap(width, h, b, label)


# ---------------------------------------------------------------------------
# 3. Formula Stage Top & Bottom
# ---------------------------------------------------------------------------
def build_formula_top() -> str:
    h = 282
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{INK}"/>',
        f'  <rect x="0" y="0" width="8" height="{h}" fill="{ORANGE}"/>',
        f'  <text x="36" y="38" font-family="{SANS}" font-size="11.5" font-weight="800" fill="{ORANGE}" letter-spacing="1.8">THE CORE SCORING FORMULA (PLAIN ENGLISH)</text>',
        f'  <text x="36" y="88" font-family="{SANS}" font-size="29" font-weight="900" fill="{PAPER}" letter-spacing="-0.6">CIBIL Score  =  474  +  58  ×  (Your Credit Health Points)</text>',
        f'  <line x1="36" y1="112" x2="{W - 36}" y2="112" stroke="{DARK_RULE}" stroke-width="1"/>',
    ]

    # 3-column plain English explainer boxes
    col_w = (W - 72 - 32) / 3
    cards = [
        ("474  BASE ANCHOR", ORANGE, "Scaling intercept that pegs a 700 score to exactly 50-to-1 repayment odds."),
        ("58  ODDS MULTIPLIER", BLUE_LIGHT, "Points per unit of log-odds (40 / ln 2). Every +40 points halves default odds."),
        ("CREDIT HEALTH POINTS", "#2ED49E", "Starts at ~3.06 (4.5% market default prior), then shifts across 8 WoE signals."),
    ]
    for i, (title, color, desc) in enumerate(cards):
        cx = 36 + i * (col_w + 16)
        b.append(f'  <rect x="{cx:.1f}" y="132" width="{col_w:.1f}" height="82" rx="3" fill="{DARK_SUB}" stroke="#2E2E2E" stroke-width="1"/>')
        b.append(f'  <rect x="{cx:.1f}" y="132" width="{col_w:.1f}" height="3" fill="{color}"/>')
        b.append(f'  <text x="{cx + 14:.1f}" y="158" font-family="{MONO}" font-size="11" font-weight="700" fill="{color}">{esc(title)}</text>')
        b.append(text_block(cx + 14, 178, wrap_lines(desc, 34), size=12.5, line_height=17.5, fill=DARK_TEXT))

    footer_note = (
        "Final score is clipped and rounded to an integer inside 300 to 900. Five buckets drive the total: "
        "Payment History (~35%), Utilization (~30%), Age (~15%), Mix (~10%), and Enquiries (~10%)."
    )
    b.append(text_block(36, 240, wrap_lines(footer_note, 114), size=12.5, line_height=18, fill=DARK_MUTED))
    return svg_wrap(W, h, b, "Core CIBIL Scoring Formula")


def build_formula_bottom() -> str:
    h = 318
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{INK}"/>',
        f'  <rect x="0" y="0" width="8" height="{h}" fill="{ORANGE}"/>',
        text_block(
            36,
            34,
            wrap_lines(
                "Note: This is a hypothetical formula of how the RBI CIBIL system should work based on "
                "external observations, not TransUnion CIBIL's proprietary production code.",
                104,
            ),
            size=13,
            line_height=19,
            fill="#C8C1B4",
            style="italic",
        ),
        f'  <line x1="36" y1="70" x2="{W - 36}" y2="70" stroke="{DARK_RULE}" stroke-width="1"/>',
        f'  <text x="36" y="96" font-family="{SANS}" font-size="11" font-weight="800" fill="{BLUE_LIGHT}" letter-spacing="1.6">WHAT THE MATHEMATICAL NOTATION MEANS</text>',
    ]

    items = [
        ("Score_i & clip/round", "Final 300 to 900 integer for borrower i. clip and round keep extreme odds inside bureau bounds."),
        ("474.25 & 57.71 (PDO)", "Scaling knobs setting 700 at 50:1 good-to-bad odds and making every +40 pts double repayment odds."),
        ("eta_i (Total Log-Odds)", "Borrower repayment log-odds; starts at +3.055 (a 4.5% market baseline 24-month default prior)."),
        ("WoE(.) (Weight of Evidence)", "Log-odds shift per feature bucket: positive means safer than average, negative means riskier."),
        ("D_i, CUR_max, CUR_agg", "D_i fades late bills over time (rate 0.08/mo). CUR tracks highest single-card vs total limit used."),
        ("m_6m, T/R, Enq_90d, PD_i", "6-month balance slope, full-pay ratio, 90-day hard checks, and 24-month 90+ DPD default chance."),
    ]

    col_w = (W - 72 - 18) / 2
    row_h = 62
    for idx, (sym, desc) in enumerate(items):
        col = idx % 2
        row = idx // 2
        x = 36 + col * (col_w + 18)
        y = 110 + row * (row_h + 6)
        b.append(f'  <rect x="{x:.1f}" y="{y}" width="{col_w:.1f}" height="{row_h}" fill="{DARK_SUB}" stroke="#2A2A2A" stroke-width="1"/>')
        b.append(f'  <rect x="{x:.1f}" y="{y}" width="3" height="{row_h}" fill="{BLUE}"/>')
        b.append(f'  <text x="{x + 12:.1f}" y="{y + 18}" font-family="{MONO}" font-size="11" font-weight="700" fill="{PAPER}">{esc(sym)}</text>')
        b.append(text_block(x + 12, y + 36, wrap_lines(desc, 62), size=11.3, line_height=15.5, fill=DARK_TEXT))

    return svg_wrap(W, h, b, "Formula Disclaimer and Notation Legend")


# ---------------------------------------------------------------------------
# 4. 3-Column Headline Stat Row
# ---------------------------------------------------------------------------
def build_stat_row() -> str:
    h = 136
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{PAPER}"/>',
        f'  <line x1="0" y1="1.5" x2="{W}" y2="1.5" stroke="{INK}" stroke-width="2.5"/>',
        f'  <line x1="0" y1="{h - 1}" x2="{W}" y2="{h - 1}" stroke="{INK}" stroke-width="1.5"/>',
    ]
    stats = [
        ("300 to 900", ORANGE, "Main CIBIL scoring scale after 6 months of credit history (below that: -1 or 1 to 5)."),
        ("+40 pts", INK, "Points to Double the Odds (PDO): every +40 pts cuts estimated default odds roughly in half."),
        ("7 days", BLUE, "India's July 2026 RBI weekly reporting cadence (9th, 16th, 23rd, and month-end)."),
    ]
    col_w = W / 3
    for i, (num, color, desc) in enumerate(stats):
        x = i * col_w + (0 if i == 0 else 22)
        if i > 0:
            b.append(f'  <line x1="{i * col_w:.1f}" y1="22" x2="{i * col_w:.1f}" y2="{h - 22}" stroke="{RULE}" stroke-width="1"/>')
        b.append(f'  <text x="{x:.1f}" y="62" font-family="{SANS}" font-size="38" font-weight="900" fill="{color}" letter-spacing="-1.2">{esc(num)}</text>')
        b.append(text_block(x, 88, wrap_lines(desc, 42), size=13, line_height=18, fill=MUTED))
    return svg_wrap(W, h, b, "Key CIBIL Metrics Summary")


# ---------------------------------------------------------------------------
# 5. Chapter Banners
# ---------------------------------------------------------------------------
def build_chapter_banner(kicker: str, title: str) -> str:
    h = 92
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{PAPER}"/>',
        f'  <line x1="0" y1="14" x2="{W}" y2="14" stroke="{INK}" stroke-width="2.5"/>',
        f'  <text x="0" y="42" font-family="{SANS}" font-size="11.5" font-weight="800" fill="{ORANGE}" letter-spacing="1.8">{esc(kicker)}</text>',
        f'  <text x="0" y="76" font-family="{SANS}" font-size="28" font-weight="900" fill="{INK}" letter-spacing="-0.7">{esc(title)}</text>',
    ]
    return svg_wrap(W, h, b, f"{kicker} {title}")


# ---------------------------------------------------------------------------
# 6. Chapter 01: Five Buckets Visual Table
# ---------------------------------------------------------------------------
def build_buckets_table() -> str:
    rows = [
        ("Payment History", 35, ORANGE, "Paying every bill on time; recency-weighted DPD decay index (half-life ~9 mo)."),
        ("Credit Utilization", 30, BLUE, "Highest single-card CUR, aggregate CUR, 6m balance slope, and full-pay ratio."),
        ("Credit History Age", 15, TEAL, "Months since your oldest active credit line; longer clean history reduces risk."),
        ("Credit Mix", 10, "#6E56CF", "Balance of secured (home/auto/FD) vs unsecured cards and BNPL personal loans."),
        ("Recent Enquiries", 10, "#8C6D1F", "Hard credit checks in the last 90 days; clustered applications raise stress flags."),
    ]
    row_h = 56
    header_h = 40
    h = header_h + len(rows) * row_h + 12
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{PAPER}"/>',
        # Column headers
        f'  <text x="8" y="24" font-family="{SANS}" font-size="11" font-weight="800" fill="{MUTED}" letter-spacing="1.3">BUCKET</text>',
        f'  <text x="206" y="24" font-family="{SANS}" font-size="11" font-weight="800" fill="{MUTED}" letter-spacing="1.3">APPROX. WEIGHT</text>',
        f'  <text x="410" y="24" font-family="{SANS}" font-size="11" font-weight="800" fill="{MUTED}" letter-spacing="1.3">WHAT THE MODEL ACTUALLY MEASURES</text>',
        f'  <line x1="0" y1="36" x2="{W}" y2="36" stroke="{INK}" stroke-width="2"/>',
    ]
    bar_max = 140
    for i, (name, pct, color, desc) in enumerate(rows):
        y = header_h + i * row_h
        if i % 2 == 1:
            b.append(f'  <rect x="0" y="{y}" width="{W}" height="{row_h}" fill="{CARD}"/>')
        b.append(f'  <text x="8" y="{y + 33}" font-family="{SANS}" font-size="15" font-weight="800" fill="{INK}">{esc(name)}</text>')
        # Bar pill
        bw = (pct / 35.0) * bar_max
        b.append(f'  <rect x="206" y="{y + 20}" width="{bar_max}" height="14" rx="7" fill="#DDD6C7"/>')
        b.append(f'  <rect x="206" y="{y + 20}" width="{bw:.1f}" height="14" rx="7" fill="{color}"/>')
        b.append(f'  <text x="{206 + bar_max + 10}" y="{y + 32}" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{INK}">~{pct}%</text>')
        b.append(text_block(410, y + 25, wrap_lines(desc, 68), size=12.8, line_height=16.5, fill=BODY_INK))
        stroke = INK if i == len(rows) - 1 else RULE
        sw = 2 if i == len(rows) - 1 else 1
        b.append(f'  <line x1="0" y1="{y + row_h}" x2="{W}" y2="{y + row_h}" stroke="{stroke}" stroke-width="{sw}"/>')

    return svg_wrap(W, h, b, "Five Buckets That Run the CIBIL Score")


# ---------------------------------------------------------------------------
# 7. Chapter 02: Cobalt Pullquote Card
# ---------------------------------------------------------------------------
def build_pullquote() -> str:
    h = 132
    quote = (
        '"Paying every bill on time keeps you out of trouble. '
        'Keeping your balance low and steady is what actually gets you into the 800 club."'
    )
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{CARD}"/>',
        f'  <rect x="0" y="0" width="6" height="{h}" fill="{BLUE}"/>',
        text_block(32, 42, wrap_lines(quote, 76), size=20.5, line_height=29, fill=INK, weight="800"),
        f'  <text x="32" y="106" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{MUTED}">Plain-English takeaway from 36-month trended scoring models</text>',
    ]
    return svg_wrap(W, h, b, "Pullquote on Utilization vs Payment History")


# ---------------------------------------------------------------------------
# 8. Chapter 03: Six Traps 2x3 Grid
# ---------------------------------------------------------------------------
def build_traps_grid() -> str:
    traps = [
        (
            "1. The ₹20 leftover bill",
            True,
            "Rounding errors on third-party payment apps, cashback reversals after a return, or 18% GST on a fee can leave a tiny balance unpaid. Automated bank systems still mark it late, triggering 60 to 100+ point drops.",
        ),
        (
            "2. Paying on the last day",
            True,
            "If a payment via UPI or a bill app reaches your bank after the 3-day grace window, the late mark counts from the original due date. Pay 3 to 5 days early to skip the gamble.",
        ),
        (
            "3. The 'Buy Now, Pay Later' drag",
            False,
            "Many PayLater apps quietly report as small personal loans. Some split one signup into two separate loan accounts, cluttering your report and dragging down approvals.",
        ),
        (
            "4. Clicking 'pre-approved' banners",
            False,
            "Each card application leaves a footprint for two years. Applying to 4 to 6 cards within a few months triggers automatic rejections at many banks even if your score is above 770.",
        ),
        (
            "5. 'Settled' is not 'Closed'",
            False,
            "Closed means you paid 100% of what you owed. Settled means the bank accepted a discount to end the fight, leaving a warning label on your file for up to 7 years.",
        ),
        (
            "6. The rookie dip at month 12 to 18",
            False,
            "New borrowers often start surprisingly high (750 to 820), then see a normal 20 to 50 point dip once the system starts judging credit age and mix more strictly.",
        ),
    ]
    gap = 18
    cw = (W - gap) / 2
    ch = 132
    h = 3 * ch + 2 * gap + 8
    b = [f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{PAPER}"/>']
    for i, (title, warn, desc) in enumerate(traps):
        col = i % 2
        row = i // 2
        x = col * (cw + gap)
        y = row * (ch + gap)
        top_color = ORANGE if warn else INK
        b.append(f'  <rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" fill="{CARD}"/>')
        b.append(f'  <rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="4" fill="{top_color}"/>')
        b.append(f'  <text x="{x + 20:.1f}" y="{y + 32}" font-family="{SANS}" font-size="16" font-weight="800" fill="{INK}">{esc(title)}</text>')
        b.append(text_block(x + 20, y + 56, wrap_lines(desc, 57), size=13, line_height=18.5, fill="#2B2A27"))
    return svg_wrap(W, h, b, "Six Everyday Traps That Tank Good CIBIL Scores")


# ---------------------------------------------------------------------------
# 9. Chapter 03: Quick Glossary Card
# ---------------------------------------------------------------------------
def build_glossary() -> str:
    items = [
        ("DPD", "Days Past Due", "How many days late a payment arrived. 000 means on time; 030, 060, or 090 means one, two, or three months late."),
        ("CUR", "Credit Utilization", "Share of your total card limit in use. A ₹30,000 bill on a ₹1,00,000 limit is 30% utilization. Lower is calmer."),
        ("FOIR", "Income Ratio", "Share of monthly take-home pay eaten by EMIs. Most Indian banks say no past 40% to 50%, even at a 780 score."),
        ("Hard Enquiry", "Application Footprint", "Record left when you formally ask a bank for a loan or card. Checking your own score never hurts it."),
    ]
    h = 212
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{WHITE}" stroke="{INK}" stroke-width="1.5"/>',
        f'  <text x="24" y="30" font-family="{SANS}" font-size="11.5" font-weight="800" fill="{ORANGE}" letter-spacing="1.6">QUICK GLOSSARY (NO JARGON LEFT UNEXPLAINED)</text>',
        f'  <line x1="24" y1="42" x2="{W - 24}" y2="42" stroke="{RULE}" stroke-width="1"/>',
    ]
    cw = (W - 48 - 24) / 2
    for i, (abbr, full, desc) in enumerate(items):
        col = i % 2
        row = i // 2
        x = 24 + col * (cw + 24)
        y = 66 + row * 64
        b.append(f'  <text x="{x:.1f}" y="{y}" font-family="{SANS}" font-size="13.5" font-weight="800" fill="{INK}">{esc(abbr)} ({esc(full)})</text>')
        b.append(text_block(x, y + 18, wrap_lines(desc, 56), size=12.5, line_height=17, fill="#2B2A27"))
    return svg_wrap(W, h, b, "Quick Credit Glossary")


# ---------------------------------------------------------------------------
# 10. Chapter 04: Global Comparison Table
# ---------------------------------------------------------------------------
def build_global_table() -> str:
    rows = [
        ("India (CIBIL)", "300 to 900", "Weekly (4x/mo)", "Up to 7 years", True),
        ("United States (FICO)", "300 to 850", "Monthly", "7 yrs (10 yrs bankruptcy)", False),
        ("Germany (SCHUFA)", "100 to 999", "Event / quarterly", "3 yrs default focus", False),
        ("United Kingdom", "0 to 999 / 1,000 / 710", "Monthly", "6 years", False),
        ("China (PBOC CRC)", "State record + bureaus", "Periodic feeds", "5 years hard cap", False),
    ]
    header_h = 40
    row_h = 48
    h = header_h + len(rows) * row_h + 10
    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{PAPER}"/>',
        f'  <text x="12" y="24" font-family="{SANS}" font-size="11" font-weight="800" fill="{MUTED}" letter-spacing="1.2">COUNTRY</text>',
        f'  <text x="240" y="24" font-family="{SANS}" font-size="11" font-weight="800" fill="{MUTED}" letter-spacing="1.2">SCORE SCALE</text>',
        f'  <text x="455" y="24" font-family="{SANS}" font-size="11" font-weight="800" fill="{MUTED}" letter-spacing="1.2">UPDATE SPEED</text>',
        f'  <text x="665" y="24" font-family="{SANS}" font-size="11" font-weight="800" fill="{MUTED}" letter-spacing="1.2">BAD MARKS STAY</text>',
        f'  <line x1="0" y1="36" x2="{W}" y2="36" stroke="{INK}" stroke-width="2"/>',
    ]
    for i, (country, scale, speed, stay, hi) in enumerate(rows):
        y = header_h + i * row_h
        if hi:
            b.append(f'  <rect x="0" y="{y}" width="{W}" height="{row_h}" fill="{ORANGE_BG}"/>')
            b.append(f'  <rect x="0" y="{y}" width="4" height="{row_h}" fill="{ORANGE}"/>')
        elif i % 2 == 0:
            b.append(f'  <rect x="0" y="{y}" width="{W}" height="{row_h}" fill="{CARD}"/>')
        fw = "800" if hi else "600"
        b.append(f'  <text x="14" y="{y + 29}" font-family="{SANS}" font-size="14" font-weight="{fw}" fill="{INK}">{esc(country)}</text>')
        b.append(f'  <text x="240" y="{y + 29}" font-family="{MONO}" font-size="12.5" fill="{BODY_INK}">{esc(scale)}</text>')
        if hi:
            b.append(f'  <rect x="455" y="{y + 12}" width="136" height="24" rx="12" fill="{ORANGE}"/>')
            b.append(f'  <text x="523" y="{y + 28}" font-family="{SANS}" font-size="12" font-weight="800" fill="{WHITE}" text-anchor="middle">{esc(speed)}</text>')
        else:
            b.append(f'  <text x="455" y="{y + 29}" font-family="{SANS}" font-size="13.5" fill="{BODY_INK}">{esc(speed)}</text>')
        b.append(f'  <text x="665" y="{y + 29}" font-family="{SANS}" font-size="13.5" font-weight="{"700" if hi or "China" in country else "400"}" fill="{BODY_INK}">{esc(stay)}</text>')
        sw = 2 if i == len(rows) - 1 else 1
        sc = INK if i == len(rows) - 1 else RULE
        b.append(f'  <line x1="0" y1="{y + row_h}" x2="{W}" y2="{y + row_h}" stroke="{sc}" stroke-width="{sw}"/>')

    return svg_wrap(W, h, b, "Global Credit Bureau Comparison")


# ---------------------------------------------------------------------------
# 11. Chapter 06: Arjun 532 Waterfall Ledger
# ---------------------------------------------------------------------------
def build_arjun_waterfall() -> str:
    steps = [
        ("Base Prior (4.5% default)", 650.55, 650.55, "base", "Starting log-odds +3.055"),
        ("Zero DPD (on-time)", 53.32, 703.87, "pos", "0.00 decay index"),
        ("Single-card CUR 85%", -64.40, 639.47, "neg", "WoE -1.55 (>75% bin)"),
        ("Aggregate CUR 50%", -7.68, 631.79, "neg", "WoE -0.38 (30-60%)"),
        ("6m bal slope +17.6%", -27.15, 604.64, "neg", "Rising debt velocity"),
        ("Full-pay 1/6 months", -26.31, 578.33, "neg", "Minimum-due revolver"),
        ("Credit age 24 mo", -5.63, 572.70, "neg", "12 to 36 mo bin"),
        ("Unsecured + 1 BNPL", -6.35, 566.35, "neg", "No secured tradeline"),
        ("4 enquiries (90 days)", -34.28, 532.08, "neg", "Clustered applications"),
    ]
    top_h = 84
    row_h = 38
    bot_h = 104
    h = top_h + len(steps) * row_h + bot_h

    # Scale: map score range [480, 740] to x in [356, 760]
    x_min, x_max = 356, 760
    s_min, s_max = 480.0, 740.0

    def sx(val: float) -> float:
        return x_min + (max(s_min, min(s_max, val)) - s_min) / (s_max - s_min) * (x_max - x_min)

    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>',
        # Header band
        f'  <rect x="0" y="0" width="{W}" height="{top_h}" fill="{INK}"/>',
        f'  <rect x="0" y="0" width="8" height="{top_h}" fill="{ORANGE}"/>',
        f'  <text x="28" y="32" font-family="{SANS}" font-size="11" font-weight="800" fill="{ORANGE}" letter-spacing="1.6">SCORECARD LEDGER · ARJUN WALKTHROUGH (scorecard.py --trace)</text>',
        f'  <text x="28" y="62" font-family="{SANS}" font-size="22" font-weight="900" fill="{PAPER}">Zero Missed Payments, Yet Score Lands at 532</text>',
        # Right badge
        f'  <rect x="{W - 186}" y="16" width="162" height="52" rx="4" fill="{ORANGE}"/>',
        f'  <text x="{W - 105}" y="42" font-family="{SANS}" font-size="24" font-weight="900" fill="{WHITE}" text-anchor="middle">532</text>',
        f'  <text x="{W - 105}" y="59" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{WHITE}" text-anchor="middle">26.85% 24m PD</text>',
    ]

    # Grid ticks behind bars
    for tick in (500, 550, 600, 650, 700):
        tx = sx(tick)
        b.append(f'  <line x1="{tx:.1f}" y1="{top_h}" x2="{tx:.1f}" y2="{top_h + len(steps) * row_h}" stroke="#DFD9CC" stroke-width="1"/>')
        b.append(f'  <text x="{tx:.1f}" y="{top_h + len(steps) * row_h + 15}" font-family="{MONO}" font-size="10" fill="{MUTED}" text-anchor="middle">{tick}</text>')

    prev_score = 0.0
    for i, (label, delta, running, kind, note) in enumerate(steps):
        y = top_h + i * row_h
        b.append(f'  <line x1="0" y1="{y + row_h}" x2="{W}" y2="{y + row_h}" stroke="#E5DFD3" stroke-width="1"/>')
        b.append(f'  <text x="18" y="{y + 23}" font-family="{SANS}" font-size="12" font-weight="700" fill="{INK}">{esc(label)}</text>')
        b.append(f'  <text x="204" y="{y + 23}" font-family="{SANS}" font-size="10.2" fill="{MUTED}">{esc(note)}</text>')

        if kind == "base":
            bx1 = sx(s_min)
            bx2 = sx(running)
            color = "#55524C"
            d_txt = f"{running:.2f}"
        elif kind == "pos":
            bx1 = sx(prev_score)
            bx2 = sx(running)
            color = TEAL
            d_txt = f"+{delta:.2f}"
        else:
            bx1 = sx(running)
            bx2 = sx(prev_score)
            color = ORANGE
            d_txt = f"{delta:.2f}"

        bw = max(4.0, bx2 - bx1)
        b.append(f'  <rect x="{bx1:.1f}" y="{y + 10}" width="{bw:.1f}" height="18" rx="2" fill="{color}"/>')
        b.append(f'  <text x="822" y="{y + 23}" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{color if kind != "base" else INK}" text-anchor="end">{esc(d_txt)}</text>')
        b.append(f'  <text x="900" y="{y + 23}" font-family="{MONO}" font-size="11.5" font-weight="600" fill="{INK}" text-anchor="end">{running:.1f}</text>')
        prev_score = running

    # Footer: Reason codes RC01..RC03
    fy = top_h + len(steps) * row_h + 26
    b.append(f'  <line x1="20" y1="{fy}" x2="{W - 20}" y2="{fy}" stroke="{INK}" stroke-width="1.5"/>')
    b.append(f'  <text x="20" y="{fy + 22}" font-family="{SANS}" font-size="11" font-weight="800" fill="{ORANGE}" letter-spacing="1.4">TOP REASON CODES (POINT DEFICIT VS BEST BIN)</text>')
    rcs = [
        ("RC01 · cur_max", "-96.81 pts", "85% on one card vs <=10% ideal"),
        ("RC02 · enq_90d", "-47.61 pts", "4 hard checks vs 0 ideal"),
        ("RC03 · tr_ratio", "-43.49 pts", "1/6 full-pay months vs >=85%"),
    ]
    rw = (W - 40 - 24) / 3
    for i, (rc, pts, desc) in enumerate(rcs):
        rx = 20 + i * (rw + 12)
        b.append(f'  <rect x="{rx:.1f}" y="{fy + 32}" width="{rw:.1f}" height="40" rx="3" fill="{CARD}" stroke="{RULE}" stroke-width="1"/>')
        b.append(f'  <text x="{rx + 10:.1f}" y="{fy + 49}" font-family="{MONO}" font-size="11" font-weight="700" fill="{INK}">{esc(rc)}</text>')
        b.append(f'  <text x="{rx + rw - 10:.1f}" y="{fy + 49}" font-family="{MONO}" font-size="11" font-weight="700" fill="{ORANGE}" text-anchor="end">{esc(pts)}</text>')
        b.append(f'  <text x="{rx + 10:.1f}" y="{fy + 64}" font-family="{SANS}" font-size="10.5" fill="{MUTED}">{esc(desc)}</text>')

    return svg_wrap(W, h, b, "Arjun 532 Scorecard Waterfall Ledger")


# ---------------------------------------------------------------------------
# 12. Chapter 06: 12-Stage 50,000-Borrower Benchmark & Reject Inference Table
# ---------------------------------------------------------------------------
def build_benchmark_table() -> str:
    rows = [
        ("exp0_static_4bucket", "0.00", "No", "0.7018", "0.4036", "0.3041", "0.07699", "0.0020", "Baseline", "base"),
        ("exp1_decay_004", "0.04", "No", "0.7045", "0.4090", "0.3070", "0.07673", "0.0023", "KEEP", "keep"),
        ("exp2_decay_008", "0.08", "No", "0.7054", "0.4109", "0.3094", "0.07650", "0.0019", "KEEP", "keep"),
        ("exp3_creditvision_8f", "0.08", "Yes", "0.7290", "0.4580", "0.3577", "0.07481", "0.0037", "KEEP", "keep"),
        ("exp4_cv_pava_mono", "0.08", "PAVA", "0.7290", "0.4580", "0.3576", "0.07481", "0.0039", "KEEP", "keep"),
        ("exp5_cv_pava_ridge_2", "0.08", "PAVA", "0.7290", "0.4581", "0.3584", "0.07481", "0.0038", "KEEP", "keep"),
        ("exp6_cv_pava_ridge_10", "0.08", "PAVA", "0.7293", "0.4585", "0.3561", "0.07480", "0.0038", "KEEP", "keep"),
        ("exp7_cv_lam_0085", "0.085", "PAVA", "0.7292", "0.4585", "0.3579", "0.07476", "0.0037", "DROP", "drop"),
        ("exp8_cv_lam_010", "0.10", "PAVA", "0.7299", "0.4598", "0.3602", "0.07472", "0.0039", "Best Full", "best"),
        ("exp9_ri_kgb_censored", "0.10", "KGB", "0.7269", "0.4538", "0.3544", "0.07543", "0.2976", "Drift Fail", "fail"),
        ("exp10_ri_fuzzy_augment", "0.10", "Fuzzy", "0.7269", "0.4538", "0.3544", "0.07543", "0.0036", "RI-Fuzzy", "info"),
        ("exp11_ri_parceling", "0.10", "Parcel", "0.7277", "0.4554", "0.3545", "0.07508", "0.0032", "RI Fixed", "best"),
    ]
    top_h = 66
    hdr_h = 34
    row_h = 33
    h = top_h + hdr_h + len(rows) * row_h + 44

    b = [
        f'  <rect x="0" y="0" width="{W}" height="{h}" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>',
        f'  <rect x="0" y="0" width="{W}" height="{top_h}" fill="{INK}"/>',
        f'  <rect x="0" y="0" width="8" height="{top_h}" fill="{BLUE}"/>',
        f'  <text x="24" y="27" font-family="{SANS}" font-size="11" font-weight="800" fill="{BLUE_LIGHT}" letter-spacing="1.5">12-STAGE EXPERIMENT BENCHMARK (50,000 SYNTHETIC BORROWERS)</text>',
        f'  <text x="24" y="51" font-family="{SANS}" font-size="17" font-weight="800" fill="{PAPER}">Out-of-Time AUC Lift (+0.0281) &amp; Reject Inference Drift Recovery</text>',
        # Column headers
        f'  <text x="16" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9">EXPERIMENT STAGE</text>',
        f'  <text x="230" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9">λ</text>',
        f'  <text x="284" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9">MODE</text>',
        f'  <text x="364" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9">OOT AUC</text>',
        f'  <text x="498" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9">GINI</text>',
        f'  <text x="566" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9">KS</text>',
        f'  <text x="632" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9">BRIER</text>',
        f'  <text x="716" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9">PSI</text>',
        f'  <text x="844" y="{top_h + 22}" font-family="{SANS}" font-size="10" font-weight="800" fill="{MUTED}" letter-spacing="0.9" text-anchor="middle">VERDICT</text>',
        f'  <line x1="0" y1="{top_h + hdr_h}" x2="{W}" y2="{top_h + hdr_h}" stroke="{INK}" stroke-width="2"/>',
    ]

    for i, (name, lam, mode, auc, gini, ks, brier, psi, verdict, tag) in enumerate(rows):
        y = top_h + hdr_h + i * row_h
        if tag == "best":
            b.append(f'  <rect x="0" y="{y}" width="{W}" height="{row_h}" fill="{TEAL_BG}"/>')
        elif tag == "fail":
            b.append(f'  <rect x="0" y="{y}" width="{W}" height="{row_h}" fill="{ORANGE_BG}"/>')
        elif i % 2 == 1:
            b.append(f'  <rect x="0" y="{y}" width="{W}" height="{row_h}" fill="{CARD}"/>')

        fw = "700" if tag in ("best", "fail") else "400"
        b.append(f'  <text x="16" y="{y + 21}" font-family="{MONO}" font-size="11.5" font-weight="{fw}" fill="{INK}">{esc(name)}</text>')
        b.append(f'  <text x="230" y="{y + 21}" font-family="{MONO}" font-size="11.5" fill="{BODY_INK}">{esc(lam)}</text>')
        b.append(f'  <text x="284" y="{y + 21}" font-family="{SANS}" font-size="11.5" fill="{BODY_INK}">{esc(mode)}</text>')
        b.append(f'  <text x="364" y="{y + 21}" font-family="{MONO}" font-size="11.5" font-weight="{fw}" fill="{INK}">{esc(auc)}</text>')
        # Mini AUC progress bar (scaled 0.695 to 0.735)
        auc_v = float(auc)
        bw = max(6.0, ((auc_v - 0.695) / 0.040) * 62.0)
        bar_c = TEAL if tag == "best" else (ORANGE if tag == "fail" else BLUE)
        b.append(f'  <rect x="420" y="{y + 12}" width="62" height="9" rx="4.5" fill="#DDD6C7"/>')
        b.append(f'  <rect x="420" y="{y + 12}" width="{bw:.1f}" height="9" rx="4.5" fill="{bar_c}"/>')

        b.append(f'  <text x="498" y="{y + 21}" font-family="{MONO}" font-size="11.5" fill="{BODY_INK}">{esc(gini)}</text>')
        b.append(f'  <text x="566" y="{y + 21}" font-family="{MONO}" font-size="11.5" fill="{BODY_INK}">{esc(ks)}</text>')
        b.append(f'  <text x="632" y="{y + 21}" font-family="{MONO}" font-size="11.5" fill="{BODY_INK}">{esc(brier)}</text>')
        psi_c = ORANGE if tag == "fail" else (TEAL if tag == "best" else BODY_INK)
        b.append(f'  <text x="716" y="{y + 21}" font-family="{MONO}" font-size="11.5" font-weight="{fw}" fill="{psi_c}">{esc(psi)}</text>')

        # Pill verdict badge
        pill_bg = {
            "best": TEAL,
            "fail": ORANGE,
            "keep": "#1D1C19",
            "info": BLUE,
            "drop": "#9A948A",
            "base": "#6F6A61",
        }[tag]
        b.append(f'  <rect x="800" y="{y + 7}" width="88" height="19" rx="9.5" fill="{pill_bg}"/>')
        b.append(f'  <text x="844" y="{y + 20}" font-family="{SANS}" font-size="10.2" font-weight="800" fill="{WHITE}" text-anchor="middle">{esc(verdict)}</text>')

        # Extra divider above reject inference block (before exp9)
        if i == 8:
            b.append(f'  <line x1="0" y1="{y + row_h}" x2="{W}" y2="{y + row_h}" stroke="{INK}" stroke-width="1.8"/>')
        else:
            b.append(f'  <line x1="0" y1="{y + row_h}" x2="{W}" y2="{y + row_h}" stroke="{RULE}" stroke-width="0.9"/>')

    fy = top_h + hdr_h + len(rows) * row_h
    b.append(
        f'  <text x="16" y="{fy + 26}" font-family="{SANS}" font-size="11.5" fill="{MUTED}">'
        f'Top 10% risk decile captures 31.72% of all future defaults (3.17x lift). '
        f'30% applicant censoring spikes PSI to 0.2976; parceling RI restores PSI to 0.0032.</text>'
    )
    return svg_wrap(W, h, b, "12-Stage Credit Scorecard Benchmark Table")


def main() -> None:
    outputs: list[tuple[str, str]] = [
        ("ui_masthead.svg", build_masthead()),
        ("btn_web_edition.svg", build_button("READ WEB EDITION", "github.io live site", INK, INK, PAPER, ORANGE, 208)),
        ("btn_scorecard_code.svg", build_button("SCORECARD CODE", "scorecard.py", CARD, INK, INK, BLUE, 198)),
        ("btn_autoresearch.svg", build_button("AUTORESEARCH LOOP", "autoresearch.py", CARD, INK, INK, TEAL, 208)),
        ("btn_pdf_edition.svg", build_button("ENGINE DOCS & TESTS", "ENGINE_DOCS.md", WHITE, INK, INK, ORANGE, 208)),
        ("ui_formula_top.svg", build_formula_top()),
        ("ui_formula_bottom.svg", build_formula_bottom()),
        ("ui_stat_row.svg", build_stat_row()),
        ("ui_ch01.svg", build_chapter_banner("CHAPTER 01", "Five Buckets Run the Score")),
        ("ui_ch02.svg", build_chapter_banner("CHAPTER 02", "Zero Missed Payments Can Still Score 532")),
        ("ui_ch03.svg", build_chapter_banner("CHAPTER 03", "Six Everyday Traps That Tank Good Scores")),
        ("ui_ch04.svg", build_chapter_banner("CHAPTER 04", "India's 2026 Rulebook Is Faster Than America's")),
        ("ui_ch05.svg", build_chapter_banner("CHAPTER 05", "Building the Machine, One Broken Idea at a Time")),
        ("ui_ch06.svg", build_chapter_banner("CHAPTER 06", "Walking One Borrower Through the Live Engine")),
        ("ui_sources.svg", build_chapter_banner("SOURCES", "Where Every Number Came From")),
        ("ui_buckets_table.svg", build_buckets_table()),
        ("ui_pullquote.svg", build_pullquote()),
        ("ui_traps_grid.svg", build_traps_grid()),
        ("ui_glossary.svg", build_glossary()),
        ("ui_global_table.svg", build_global_table()),
        ("ui_arjun_waterfall.svg", build_arjun_waterfall()),
        ("ui_benchmark_table.svg", build_benchmark_table()),
    ]
    for name, content in outputs:
        write_svg(name, content)
    print(f"Generated {len(outputs)} SVG UI panels in {ASSETS}")


if __name__ == "__main__":
    main()
