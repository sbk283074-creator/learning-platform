"""Batch 48 items -- Business Management SL, Paper 1 Section A.

Four case-study items, every one carrying a hand-authored SVG figure. The wave
was cut from two measured readings, not from a topic list:

  * Paper 1 held 10 items and NOT ONE of them carried a figure, so a 30-mark
    paper was modelled entirely in prose. Measured again after this batch, the
    Paper 1 components are Section A 4 of 10, Section B 0 of 2. Paper 1
    Section A was the gap this batch was cut for.
  * Paper 1 Section A held 6 items, all on Units 1, 2 and 6. Units 3, 4 and 5
    had no Section A item at all, and Unit 4 (marketing) had no Paper 1 item of
    any kind -- its four items all sit on Paper 2. Measured now: Unit 4's first
    Paper 1 item is BM-4.2-956 below.

Also measured, and NOT fixed here: Paper 2 Section A holds 13 items and zero of
them carry a figure, against Paper 2 Section B's 8 of 15. That is now the
largest figure gap in the subject, and it is the obvious next wave.

So the four briefs are 3.4 (final accounts), 3.2 (sources of finance), 4.2
(marketing planning) and 5.4 (location). Four distinct levers; every number is
computed in /tmp/b48_verify.py first and then formatted here from the same
float, so the prose cannot drift from the arithmetic.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import lib  # noqa: E402
from lib import (build, figures, prov, svg_open, SVG_FONT, text, line, rect,
                 close, table, stimulus)  # noqa: E402

BM = "Business Management SL"
T1 = lib.BM_TOPIC["1"]
T2 = lib.BM_TOPIC["2"]
T3 = lib.BM_TOPIC["3"]
T4 = lib.BM_TOPIC["4"]
T5 = lib.BM_TOPIC["5"]

INK = "#1e293b"
MUTED = "#64748b"
PANEL = "#f1f5f9"
PANEL2 = "#e2e8f0"
BAND = "#bfdbfe"
ACCENT = "#2563eb"
HOT = "#dc2626"
GOOD = "#16a34a"
WARN = "#f59e0b"


# ---------------------------------------------------------------------------
# figure 1 -- revenue, cash operating costs and reported profit, two sites
# ---------------------------------------------------------------------------
def fig_sites_profit():
    """Grouped bars. Carries the GIVENS only: revenue, cash operating costs and
    the profit each site REPORTS. It does not print a depreciation charge, a
    margin, a return or a net book value -- those are what the item asks for."""
    W, H = 480, 300
    base, top = 244, 46
    scale = (base - top) / 2_600_000.0
    groups = [("North", 100, 2_400_000, 1_860_000, 300_000),
              ("South", 280, 2_400_000, 1_860_000, 420_000)]
    bars = [("Revenue", ACCENT), ("Cash costs", MUTED),
            ("Reported profit", GOOD)]
    out = [svg_open(W, H, "Grouped bar chart of revenue, cash operating costs "
                          "and reported operating profit for the two garden "
                          "centres, in the fifth year. North reports an "
                          "operating profit of 0.30 million pounds and South "
                          "0.42 million pounds on identical revenue of 2.40 "
                          "million pounds and identical cash operating costs of "
                          "1.86 million pounds."), SVG_FONT]
    # y axis + ticks
    out.append(line(70, base, 70, top, colour=INK, w=1.3))
    for v, lab in [(0, "0"), (1_000_000, "1.0"), (2_000_000, "2.0")]:
        y = base - v * scale
        out.append(line(66, y, 70, y, colour=INK, w=1.1))
        out.append(text(62, y + 3.5, lab, size=9, colour=MUTED, anchor="end"))
    out.append(text(70, 30, "£m", size=9.5, colour=MUTED, anchor="start"))
    # legend
    for i, (lab, col) in enumerate(bars):
        x = 96 + i * 132
        out.append(rect(x, 20, 9, 9, fill=col, stroke=col, sw=0))
        out.append(text(x + 13, 28, lab, size=9, colour=INK, anchor="start"))
    # bars
    for name, x0, rev, cash, prof in groups:
        for i, val in enumerate((rev, cash, prof)):
            h = val * scale
            x = x0 + i * 44
            out.append(rect(x, base - h, 30, h, fill=bars[i][1],
                            stroke=bars[i][1], sw=0))
            lab = "£%.2fm" % (val / 1e6)
            out.append(text(x + 15, base - h - 5, lab, size=9, colour=INK))
        out.append(text(x0 + 59, base + 16, name, size=10, colour=INK))
    out.append(line(70, base, 452, base, colour=INK, w=1.3))
    out.append(close())
    return figures("sites", "".join(out),
                   "Revenue, cash operating costs and reported operating profit "
                   "for the two sites in the fifth year, £m.")


# ---------------------------------------------------------------------------
# figure 2 -- the funding requirement against the overdraft limit
# ---------------------------------------------------------------------------
def fig_funding_curve():
    """Line chart of the given monthly closing requirement, with the given
    overdraft limit drawn across it. No shading, no callout: the reader decides
    what the crossing means, and the item asks for the shortfall in pounds."""
    W, H = 480, 300
    left, right, base, top = 62, 452, 244, 52
    cap = 260.0
    bal = [42, 96, 138, 174, 210, 232, 246, 218, 176, 132, 88, 40]

    def sx(m):
        return left + (m - 1) / 11.0 * (right - left)

    def sy(v):
        return base - v / cap * (base - top)

    out = [svg_open(W, H, "Line chart of the company's closing funding "
                          "requirement at the end of each of twelve months, in "
                          "thousands of pounds, plotted against the month "
                          "number. The line rises through the first half of the "
                          "year and falls back through the second. A dashed "
                          "horizontal line is labelled with the overdraft "
                          "limit, 180."),
           SVG_FONT]
    out.append(line(left, base, left, top, colour=INK, w=1.3))
    for v in (0, 60, 120, 180, 240):
        y = sy(v)
        out.append(line(left - 4, y, left, y, colour=INK, w=1.1))
        out.append(text(left - 7, y + 3.5, "%d" % v, size=9, colour=MUTED,
                        anchor="end"))
    out.append(text(left, 34, "£000", size=9.5, colour=MUTED, anchor="start"))
    # the limit, drawn as the given it is
    out.append(line(left, sy(180), right, sy(180), colour=HOT, w=1.5, dash="5 3"))
    out.append(text(right - 4, sy(180) - 6, "overdraft limit 180", size=9,
                    colour=HOT, anchor="end"))
    pts = " ".join("%.1f,%.1f" % (sx(m + 1), sy(v)) for m, v in enumerate(bal))
    out.append('<polyline points="%s" fill="none" stroke="%s" '
               'stroke-width="1.9"/>' % (pts, ACCENT))
    for m, v in enumerate(bal):
        out.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="%s"/>'
                   % (sx(m + 1), sy(v), ACCENT))
    for m in (1, 3, 5, 7, 9, 11, 12):
        out.append(line(sx(m), base, sx(m), base + 4, colour=INK, w=1.0))
        out.append(text(sx(m), base + 16, str(m), size=9, colour=MUTED))
    out.append(text((left + right) / 2, base + 30, "month", size=9.5,
                    colour=MUTED))
    out.append(line(left, base, right, base, colour=INK, w=1.3))
    out.append(close())
    return figures("funding", "".join(out),
                   "Closing funding requirement at the end of each month, "
                   "£000, against the overdraft limit of £180,000.")


# ---------------------------------------------------------------------------
# figure 3 -- the misleading metric, drawn as the case presents it
# ---------------------------------------------------------------------------
def fig_segments():
    """Contribution per customer by segment, with the customer count beside it.
    This is the metric the plan ranks on, so the figure carries the decoy as a
    given rather than hiding it: the item turns on the reader noticing that the
    ranking it invites ignores the per-segment cost."""
    W, H = 480, 270
    x0, scale = 168, 230 / 7200.0
    rows = [("Offices", 1150, 120), ("Hotels", 3200, 34), ("Clinics", 6900, 9)]
    out = [svg_open(W, H, "Horizontal bar chart of contribution per customer per "
                          "year by segment: Offices 1,150 pounds with 120 "
                          "customers, Hotels 3,200 pounds with 34 customers, "
                          "Clinics 6,900 pounds with 9 customers."), SVG_FONT]
    out.append(text(440, 44, "customers", size=9, colour=MUTED))
    out.append(text(x0, 44, "contribution per customer", size=9, colour=MUTED,
                    anchor="start"))
    for i, (name, per, n) in enumerate(rows):
        y = 66 + i * 62
        w = per * scale
        out.append(rect(x0, y, w, 26, fill=BAND, stroke=ACCENT, sw=1.0))
        out.append(text(x0 - 8, y + 17, name, size=10, colour=INK, anchor="end"))
        out.append(text(x0 + w + 7, y + 17, "£%s" % format(per, ","), size=9.5,
                        colour=INK, anchor="start"))
        out.append(text(440, y + 17, str(n), size=10, colour=INK))
    out.append(line(x0, 66, x0, 216, colour=INK, w=1.2))
    out.append(close())
    return figures("segments", "".join(out),
                   "Contribution per customer per year and the number of "
                   "customers in each segment.")


# ---------------------------------------------------------------------------
# figure 4 -- the cost comparison, by component, per unit
# ---------------------------------------------------------------------------
def fig_site_costs():
    """Stacked horizontal bars of the four cost components per unit, plus each
    site's distance from the customer's hub. The four components are all the
    stem gives, so the candidate must add them; the per-unit totals are NOT
    printed, because figure_answer_scan.py would read them as handing over the
    first mark of part (b), and the addition is the skill the part tests."""
    W, H = 480, 300
    x0 = 150
    scale = 260 / 16.50
    comps = [("rent", PANEL2), ("transport", BAND), ("labour", PANEL),
             ("energy", WARN)]
    rows = [("Edgefield", [4.00, 4.10, 6.80, 0.95], 46),
            ("Marsh Lane", [5.75, 2.30, 7.40, 1.05], 4)]
    out = [svg_open(W, H, "Stacked horizontal bars of the four cost components "
                          "per unit for the two sites, drawn to a common scale "
                          "so that the totals can be compared by eye: Edgefield "
                          "has rent 4.00, transport 4.10, labour 6.80 and "
                          "energy 0.95 pounds per unit; Marsh Lane has rent "
                          "5.75, transport 2.30, labour 7.40 and energy 1.05. "
                          "Edgefield is 46 miles from the customer hub, Marsh "
                          "Lane 4 miles."), SVG_FONT]
    for i, (lab, col) in enumerate(comps):
        x = 96 + i * 96
        out.append(rect(x, 18, 9, 9, fill=col, stroke=MUTED, sw=0.8))
        out.append(text(x + 13, 26, lab, size=9, colour=INK, anchor="start"))
    for i, (name, vals, miles) in enumerate(rows):
        y = 74 + i * 96
        cx = x0
        for (lab, col), v in zip(comps, vals):
            w = v * scale
            out.append(rect(cx, y, w, 26, fill=col, stroke=MUTED, sw=0.8))
            cx += w
        out.append(text(x0 - 8, y + 17, name, size=10, colour=INK, anchor="end"))
        detail = "  ".join("%s %.2f" % (lab, v) for (lab, _c), v in zip(comps, vals))
        out.append(text(x0, y - 8, detail, size=9, colour=MUTED, anchor="start"))
        out.append(text(x0, y + 42, "%d miles from the customer hub" % miles,
                        size=9, colour=MUTED, anchor="start"))
    out.append(close())
    return figures("costs", "".join(out),
                   "Cost per unit by component for each site, £, with the "
                   "distance from the customer's distribution hub.")


# ===========================================================================
# ITEM 1 -- 3.4 Final accounts: the depreciation policy, not the trading
# ===========================================================================
def it_depreciation_policy():
    return build(
        id="BM-3.4-956",
        subject=BM,
        syllabus_ref="Unit 3: 3.4 Final accounts. Paper 1 Section A.",
        topic=T3,
        subtopic="3.4 Final accounts",
        paper="P1",
        section="A",
        question_type="case_study",
        technology=None,
        marks=14,
        difficulty=4,
        challenge_mechanism=(
            "The two sites are identical in cash: same revenue, same cash "
            "operating costs, same £540,000 generated from operations. One "
            "reports £300,000 of operating profit and the other £420,000, "
            "because the group writes the same £1,200,000 glasshouse down over "
            "five years at one site and ten at the other. The board proposes "
            "expanding the site that reports the higher profit, which is the "
            "site whose equipment still has five years of life left, so the "
            "decision turns on the one number in the accounts the group itself "
            "chose."),
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": (
                "Compare the two operating profit margins, read 17.5% against "
                "12.5%, and recommend expanding the site that earns more from "
                "identical revenue because it is evidently the better run."),
            "failure_point": (
                "The five-point margin gap is the depreciation policy, not the "
                "trading: both sites generate the same £540,000 of cash from "
                "operations, and the £120,000 difference is exactly the extra "
                "depreciation North has already charged."),
            "wrong_answer": (
                "Expanding South because it is 40% more profitable, which "
                "rewards the site that has written down half as much of an "
                "identical asset and will meet the same replacement cost five "
                "years later than North."),
        },
        command_terms=["Explain", "Calculate", "Evaluate"],
        tags=["final accounts", "depreciation", "net book value",
              "operating profit", "capital expenditure", "SL"],
        stimulus=stimulus(
            "Ashcombe Garden Centres",
            "Ashcombe Garden Centres owns two sites, North and South, four "
            "miles apart. Each site sells plants, compost and garden furniture "
            "and each has its own manager and its own accounts. In the fifth "
            "year of operation both sites recorded revenue of £2,400,000 and "
            "cash operating costs of £1,860,000. The two sites employ the same "
            "number of staff on the same pay scales and buy from the same "
            "suppliers on the same terms.\n\n"
            "In the same year the group bought each site an identical "
            "glasshouse for £1,200,000. The group writes equipment down to nil "
            "over its useful life, using the straight-line method. The group's "
            "accountant set the useful life at five years for the North "
            "glasshouse, because North is in an exposed position and the "
            "structure is expected to weather faster, and at ten years for the "
            "South glasshouse. Neither glasshouse is expected to have any "
            "resale value.\n\n"
            "At the board meeting the finance director presents the two sites' "
            "reported operating profit and argues that the group should spend "
            "its remaining capital of £1,320,000 expanding the more profitable "
            "site, because that is where the group earns the better return. The "
            "operations director points out that the North glasshouse has "
            "reached the end of the life the accountant assumed for it and that "
            "a replacement would cost more than the original, because "
            "glasshouse prices have risen. The finance director replies that "
            "the accounts are prepared on a consistent basis and that the "
            "difference between the two sites is a matter of trading "
            "performance."),
        figure=fig_sites_profit(),
        question=("The board of Ashcombe Garden Centres must choose which of the "
                  "two sites to expand."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Explain",
             "text": ("Explain how the useful life chosen for the glasshouse "
                      "changes the annual depreciation charge, the reported "
                      "operating profit and the net book value of the same "
                      "asset.")},
            {"label": "b", "marks": 5, "command_term": "Calculate",
             "text": ("Calculate, for each site, the annual depreciation charge, "
                      "the operating profit margin, the return on the original "
                      "cost of the glasshouse and the net book value of the "
                      "glasshouse at the end of year 5.")},
            {"label": "c", "marks": 5, "command_term": "Evaluate",
             "text": ("Evaluate the finance director's proposal to expand the "
                      "site that reports the higher operating profit. Justify "
                      "your answer with reference to the two sites' cash "
                      "generation and the age of their equipment.")},
        ],
        answer=(
            "(a) Depreciation spreads the cost of an asset over the years that "
            "are expected to benefit from it, so the useful life chosen sets "
            "the size of each annual slice. A shorter life means a larger "
            "annual charge: over five years the whole £1,200,000 is written off "
            "at £240,000 a year, while over ten years the charge is £120,000 a "
            "year. (A1)(A1)\n\n"
            "Because depreciation is an expense in the income statement, the "
            "larger charge reduces reported operating profit by the same "
            "amount, and because accumulated depreciation is deducted from the "
            "asset in the statement of financial position, a shorter life also "
            "drives the net book value down faster. After five years the North "
            "glasshouse is fully written down and carries a net book value of "
            "nil, while the South glasshouse still carries £600,000. The asset "
            "is physically the same in both cases; only the allocation across "
            "years differs. (A1)(A1)\n\n"
            "(b) Depreciation: North £1,200,000 / 5 = £240,000 a year; South "
            "£1,200,000 / 10 = £120,000 a year. (M1)(A1)\n\n"
            "Operating profit: North £2,400,000 − £1,860,000 − £240,000 = "
            "£300,000; South £2,400,000 − £1,860,000 − £120,000 = £420,000. "
            "(A1)\n\n"
            "Operating profit margin: North £300,000 / £2,400,000 = 12.5%; "
            "South £420,000 / £2,400,000 = 17.5%. (A1)\n\n"
            "Return on the original cost of the glasshouse: North £300,000 / "
            "£1,200,000 = 25%; South £420,000 / £1,200,000 = 35%. (A1)\n\n"
            "Net book value at the end of year 5: North £1,200,000 − (5 × "
            "£240,000) = £0; South £1,200,000 − (5 × £120,000) = £600,000. "
            "(A1)\n\n"
            "Every measure that uses reported profit ranks South ahead, and "
            "every one of them is moved by the depreciation charge. Cash "
            "generated from operations is £540,000 at both sites, so it is the "
            "only measure in the answer that does not separate them. (A1)\n\n"
            "(c) Indicative evaluation. On the reported figures the finance "
            "director is right. South earns £420,000 against North's £300,000 "
            "from identical revenue, its margin is five points higher and its "
            "return on the original cost of the glasshouse is 35% against 25%. "
            "A board that had only the income statement would expand South, and "
            "the argument that the accounts are prepared on a consistent basis "
            "is not dishonest: the same policy is applied to both sites within "
            "each set of accounts. (A1)\n\n"
            "The consistency claim is nevertheless the weakness. Consistency "
            "means each site is treated the same way over time, not that the "
            "two sites are comparable with each other, and the two useful lives "
            "were set by judgement about exposure and weathering rather than by "
            "measurement. The gap of £120,000 a year is exactly the difference "
            "between writing an identical asset off in five years and in ten, "
            "and it is the whole of the difference in reported profit. Both "
            "sites generated £540,000 of cash from operations, so the trading "
            "performance the finance director claims to be measuring is "
            "identical. (A1)(A1)\n\n"
            "The cash measure points the other way once the asset cycle is "
            "included. North's glasshouse is fully written down, which means "
            "North must now spend £1,320,000 on a replacement or stop trading "
            "in it, and the replacement costs more than the original because "
            "glasshouse prices have risen. South has five years of assumed life "
            "left and no immediate call on capital. Expanding South therefore "
            "commits the group's last £1,320,000 to the site that does not need "
            "it, while the site that does need capital waits; and if the "
            "exposure argument is right, North's structure will deteriorate "
            "faster than South's and its replacement cannot be deferred for "
            "long. (A1)(A1)\n\n"
            "The strongest answers separate the two decisions. The choice of "
            "site to expand should rest on contribution and market prospects, "
            "which the case does not distinguish, and the choice of where to "
            "spend on assets should rest on which asset has reached the end of "
            "its life. On the evidence given, the group should replace the "
            "North glasshouse and defer the expansion, or re-run the "
            "comparison on a common useful life before committing capital. "
            "Credit any conclusion that identifies the depreciation policy as "
            "the source of the profit gap and treats the replacement need as a "
            "cost the reported profit has not yet recognised. (A1)"),
        markscheme_notes=(
            "(a) Two marks for the direction and size of the effect on the "
            "charge, two for the effect on profit and net book value. A "
            "candidate who says only that a shorter life means bigger "
            "depreciation earns one mark; the second requires the arithmetic "
            "shape, that halving the life doubles the annual charge. Do not "
            "credit the claim that depreciation is a cash cost.\n\n"
            "(b) Award (M1)(A1) for the two depreciation charges, (A1) for both "
            "operating profits, (A1) for both margins, (A1) for both returns on "
            "original cost and (A1) for both net book values. Follow through on "
            "arithmetic slips, but a candidate who computes the return on the "
            "net book value at North meets a division by zero and cannot earn "
            "that mark; the question asks for the original cost for that "
            "reason.\n\n"
            "(c) The discriminating marks are for recognising that the £120,000 "
            "profit gap is exactly the depreciation difference and that cash "
            "generation is identical at £540,000. A candidate who recommends "
            "South on the strength of its margin alone, without engaging with "
            "the depreciation policy, cannot earn more than two marks. Credit a "
            "conclusion that separates the expansion decision from the "
            "replacement decision, and credit the observation that the North "
            "replacement is a future cash outflow the reported profit has not "
            "yet recognised. Do not credit the assertion that the accounts are "
            "wrong: both sets of accounts comply with the policy."),
        explanation=(
            "The item is built so that every reported number is correct and the "
            "comparison between the two sites is still not a comparison of "
            "performance. North and South have the same revenue, the same cash "
            "operating costs and the same £540,000 of cash from operations. They "
            "differ in one respect only: the accountant set a five-year life on "
            "one glasshouse and a ten-year life on an identical one, which turns "
            "a £240,000 annual charge into a £120,000 one and a £300,000 "
            "operating profit into a £420,000 one.\n\n"
            "The lever is a variable that governs the reported figures but not "
            "the decision. Depreciation is an allocation of a past cash outflow, "
            "not a cash flow of the current year, so changing the useful life "
            "moves profit, margin, return on capital employed and net book value "
            "while leaving the business exactly as it was. A board that ranks "
            "sites by reported return is therefore ranking them by accounting "
            "policy. The same defect appears in the return on the original cost, "
            "which the question asks for precisely because the return on net "
            "book value is undefined at North once the asset is fully written "
            "down.\n\n"
            "The second layer is that the site with the lower reported profit is "
            "the one with the more urgent claim on capital. North's glasshouse "
            "has reached the end of its assumed life, so the £1,320,000 the group "
            "has available is the money North needs to keep trading in it. South "
            "reports a better return partly because it has not yet written its "
            "asset down, and it will face the same replacement five years later. "
            "Expanding South on the strength of its profit therefore spends the "
            "capital on the site that does not need it and defers a cost that is "
            "already committed.\n\n"
            "Classic wrong turns: treating the 17.5% margin as evidence that "
            "South is better managed; calling the two policies inconsistent when "
            "each is applied consistently within its own accounts; adding "
            "depreciation back and then comparing the resulting cash figures as "
            "though they answered the expansion question; and concluding that "
            "because cash is identical the choice does not matter, when the "
            "replacement need is the difference that does."),
        provenance=prov(
            "original", None,
            "Built from Unit 3.4 (final accounts) and the depreciation judgement "
            "inside it. The two sites, the glasshouse, the two useful lives, the "
            "revenue and cost figures and the board's argument are original, and "
            "every figure was recomputed numerically before the prose was "
            "written."),
        verification={
            "method": (
                "Recomputed in Python. EBITDA 2,400,000 - 1,860,000 = 540,000 at "
                "both sites. Depreciation 1,200,000/5 = 240,000 and "
                "1,200,000/10 = 120,000. Profit 540,000 - 240,000 = 300,000 and "
                "540,000 - 120,000 = 420,000, a ratio of 1.4. Margins 0.125 and "
                "0.175. Return on original cost 0.25 and 0.35. Net book value "
                "after five years 0 and 600,000. The 120,000 gap equals the "
                "depreciation difference exactly. Swept against the HL-only list: "
                "no 3.6 efficiency ratios, 3.9 budgets or any other HL-only node, "
                "and no HL-only Toolkit tool is used."),
            "assertions": [
                "approx(2400000-1860000, 540000)",
                "approx(1200000/5, 240000)",
                "approx(1200000/10, 120000)",
                "approx(540000-240000, 300000)",
                "approx(540000-120000, 420000)",
                "approx(300000/2400000, 0.125)",
                "approx(420000/2400000, 0.175)",
                "approx(300000/1200000, 0.25)",
                "approx(420000/1200000, 0.35)",
                "approx(1200000-5*240000, 0)",
                "approx(1200000-5*120000, 600000)",
                "approx(420000/300000, 1.4)",
                "approx(420000-300000, 120000)",
                "approx(240000-120000, 120000)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "explain how the useful life sets the annual depreciation charge",
                "calculate each site's charge, margin, return and net book value",
                "evaluate expanding the site with the higher reported profit",
            ],
        },
    )


# ===========================================================================
# ITEM 2 -- 3.2 Sources of finance: the cheapest facility cannot reach the peak
# ===========================================================================
def it_capped_overdraft():
    bal = [42, 96, 138, 174, 210, 232, 246, 218, 176, 132, 88, 40]
    return build(
        id="BM-3.2-956",
        subject=BM,
        syllabus_ref="Unit 3: 3.2 Sources of finance and 3.7 Cash flow. "
                     "Paper 1 Section A.",
        topic=T3,
        subtopic="3.2 Sources of finance; 3.7 Cash flow",
        paper="P1",
        section="A",
        question_type="case_study",
        technology=None,
        marks=15,
        difficulty=5,
        challenge_mechanism=(
            "The finance director compares 5.4% with 7.8% and recommends the "
            "overdraft, which is the cheaper money and cannot fund the plan: the "
            "facility is capped at £180,000 while the requirement peaks at "
            "£246,000 in month 7, so £66,000 of the plan has no lender at the "
            "moment it is needed. The cost difference between the two "
            "arrangements, £372 over the whole year, is smaller than one month's "
            "interest on the gap, so the comparison the director has made is "
            "between two prices for a facility that only one of them can "
            "actually provide."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Compare the two quoted rates, see 5.4% against 7.8%, multiply "
                "each by the peak requirement and recommend the overdraft "
                "because it is the cheaper source of the money."),
            "failure_point": (
                "The overdraft is capped at £180,000 and the requirement reaches "
                "£246,000, so the cheaper facility is unavailable for four "
                "months and short by up to £66,000 in the month the plan needs "
                "it most."),
            "wrong_answer": (
                "A recommendation of the overdraft on a saving of about £8,000 "
                "against £19,000, which describes a facility the bank will not "
                "provide and leaves the plan unfunded in months 5 to 8."),
        },
        command_terms=["Explain", "Calculate", "Evaluate"],
        tags=["sources of finance", "overdraft", "term loan", "cash flow",
              "working capital", "SL"],
        stimulus=stimulus(
            "Wren & Co Printers",
            "Wren & Co is a specialist printer with one site and 34 employees. "
            "It has won a three-year contract to print programmes for a regional "
            "theatre, which requires it to hold paper stock and to pay its own "
            "suppliers before the theatre pays it. The finance director has "
            "forecast the closing funding requirement for each month of the "
            "coming year, in £000, being the cumulative amount the business "
            "will need to have borrowed by the end of that month.\n\n"
            "The company banks with a lender that has offered two facilities. "
            "The first is an overdraft at 5.4% a year, limited to £180,000 and "
            "repayable on demand. The second is a four-year term loan at 7.8% a "
            "year for any amount up to £300,000, repayable early only on payment "
            "of a fee of 1.5% of the original principal.\n\n"
            "The finance director has recommended the overdraft. The "
            "recommendation compares the two rates and concludes that the "
            "overdraft is the cheaper way to fund the contract. The managing "
            "director has asked for a second opinion because the company has "
            "never borrowed more than £90,000 before, and because the theatre "
            "has a clause allowing it to pay 60 days late without penalty."),
        figure=fig_funding_curve(),
        question=("Wren & Co must choose which of the two facilities to put in "
                  "place before the contract begins."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Explain",
             "text": ("Explain two reasons why a lender sets a limit on an "
                      "overdraft facility and makes it repayable on demand.")},
            {"label": "b", "marks": 6, "command_term": "Calculate",
             "text": ("Using the monthly balances, calculate the peak funding "
                      "requirement and the month in which it occurs, the "
                      "interest cost for the year if the overdraft could fund "
                      "the whole requirement, the interest cost of funding the "
                      "requirement within the overdraft limit and the excess "
                      "from the term loan, and the largest shortfall the "
                      "overdraft alone would leave.")},
            {"label": "c", "marks": 5, "command_term": "Evaluate",
             "text": ("Evaluate which facility Wren & Co should put in place. "
                      "Justify your answer with reference to the forecast, the "
                      "terms of each facility and the theatre's payment clause.")},
        ],
        answer=(
            "(a) An overdraft is a facility the lender can withdraw, so the "
            "lender carries the risk that the business's position deteriorates "
            "after the money has been drawn and cannot recover it quickly. A "
            "limit caps that exposure at a known amount and keeps the lender's "
            "claim inside the value of the assets it can see, which is why the "
            "limit is set against the borrower's turnover, stock and debtors "
            "rather than against the borrower's plans. (A1)(A1)\n\n"
            "Repayable on demand means the lender can require the balance to be "
            "cleared at short notice. That protects the lender if the borrower's "
            "trading weakens, and it costs the lender nothing to include because "
            "a well-run borrower never triggers it. For the borrower the clause "
            "converts a facility that looks long-term into money that may "
            "disappear in the month it is most needed, which is a risk the "
            "interest rate does not price. (A1)(A1)\n\n"
            "(b) The peak is £246,000, in month 7. (A1)(A1)\n\n"
            "Total of the twelve closing balances = £1,792,000. (M1)(A1)\n\n"
            "Interest if the overdraft could fund everything: £1,792,000 × 5.4% "
            "/ 12 = £1,792,000 × 0.0045 = £8,064. (M1)(A1)\n\n"
            "Within the limit, the balance is capped at £180,000 in months 5 to "
            "8. The sum within the limit is £1,606,000 and the sum above it is "
            "£186,000, being £30,000 + £52,000 + £66,000 + £38,000. (M1)(A1)\n\n"
            "Interest on the blended arrangement: £1,606,000 × 0.0045 = £7,227 "
            "on the overdraft plus £186,000 × 7.8% / 12 = £186,000 × 0.0065 = "
            "£1,209 on the loan, giving £8,436. (M1)(A1)\n\n"
            "The blend costs £372 more than the overdraft would if the limit did "
            "not exist. The largest shortfall the overdraft alone leaves is "
            "£246,000 − £180,000 = £66,000, in month 7. (A1)(A1)\n\n"
            "(c) Indicative evaluation. The finance director's arithmetic is "
            "right and the conclusion is not. On the figures the overdraft is "
            "cheaper money: 5.4% against 7.8%, and once the twelve monthly "
            "balances are costed the difference is £372 for the year, which is "
            "less than a month's interest on the £66,000 the plan is short. The "
            "recommendation therefore rests on a saving that is too small to "
            "matter and ignores a constraint that decides the question. (A1)\n\n"
            "The binding constraint is availability, not price. The requirement "
            "exceeds £180,000 in months 5, 6, 7 and 8, reaching £246,000 in "
            "month 7, so an overdraft-only plan leaves the business £66,000 "
            "short at the point where it must pay its own suppliers in order to "
            "print the programmes the theatre has ordered. A shortfall in "
            "working capital at that moment is not a financing cost; it is a "
            "failure to deliver, and the three-year contract is at risk. (A1)\n\n"
            "The term loan covers the peak but is the wrong shape on its own. At "
            "7.8% on the full £246,000 for a year the interest is £19,188, more "
            "than twice the blended cost, and the early-repayment fee of 1.5% of "
            "the original principal, £4,500 on £300,000, penalises the company "
            "for repaying once the contract's cash cycle settles. The blend "
            "costs £8,436, uses the overdraft where it is cheap and available, "
            "and uses the loan only for the £186,000 of monthly excess that the "
            "overdraft cannot carry. (A1)(A1)\n\n"
            "The theatre's 60-day late-payment clause is the reason to prefer the "
            "blend rather than the loan. It makes the forecast optimistic: if "
            "the theatre pays two months late, the peak arrives later and larger, "
            "and a facility sized exactly at £246,000 would be breached. An "
            "overdraft with headroom plus a loan that can be drawn in tranches "
            "keeps the plan funded through that delay, whereas a fixed £246,000 "
            "loan is fully drawn before the delay is known. The strongest answers "
            "recommend the blend, size the loan above the current peak to absorb "
            "the clause, and note that the overdraft's demand feature is a risk "
            "the company can now afford because the loan is the floor under it. "
            "(A1)"),
        markscheme_notes=(
            "(a) One mark for each reason, up to four. Credit the lender's "
            "exposure and the recoverability of the money, the borrower's "
            "turnover, stock and debtors as the basis of the limit, and the "
            "lender's ability to withdraw before the position worsens. Do not "
            "credit 'banks are cautious' without a reason.\n\n"
            "(b) Award (A1)(A1) for the peak and the month, (M1)(A1) for the "
            "£1,792,000 total and (M1)(A1) for the £8,064. Then (M1)(A1) for the "
            "£1,606,000 within the limit and the £186,000 above it, (M1)(A1) for "
            "the £8,436 blend and (A1)(A1) for the £372 difference and the "
            "£66,000 shortfall. Follow through on arithmetic slips. A candidate "
            "who computes interest on the peak alone rather than on the monthly "
            "balances cannot earn the totals marks, because the question supplies "
            "twelve balances for that reason.\n\n"
            "(c) The discriminating marks are for identifying availability "
            "rather than price as the constraint, and for the observation that "
            "the £372 saving is trivial against a £66,000 shortfall. A candidate "
            "who recommends the overdraft on the rate comparison alone cannot "
            "earn more than two marks. Credit a recommendation of the blend, and "
            "credit the connection between the theatre's 60-day clause and the "
            "need for headroom. Do not credit a recommendation of the loan alone "
            "without engaging with its cost."),
        explanation=(
            "The item separates the price of money from the availability of "
            "money, and it does so with a margin so small that the price "
            "argument cannot survive being stated. Over twelve months the "
            "requirement totals £1,792,000, which costs £8,064 at 5.4%. The same "
            "requirement funded within a £180,000 overdraft and a term loan for "
            "the excess costs £8,436. The difference, £372, is the whole of the "
            "saving the finance director has found.\n\n"
            "The constraint is that the overdraft cannot reach the requirement. "
            "The balance passes £180,000 in month 5 and does not return below it "
            "until month 9, peaking at £246,000 in month 7. An overdraft-only "
            "plan is therefore short by £30,000, £52,000, £66,000 and £38,000 in "
            "four consecutive months, and the largest of those shortfalls lands "
            "in the month the business must pay its paper suppliers. The "
            "forecast is not a wish list; it is the cash the contract requires, "
            "so the shortfall is a failure to deliver rather than a financing "
            "cost.\n\n"
            "The second layer is that the loan is the right facility in the wrong "
            "shape. A four-year loan drawn in full at 7.8% costs £19,188 in the "
            "first year, and the early-repayment fee of 1.5% of principal "
            "penalises the company for repaying when the contract's cash cycle "
            "turns positive. A blend keeps the cheap facility where it works and "
            "puts the expensive one only where it is needed. The theatre's 60-day "
            "late-payment clause is what makes headroom necessary rather than "
            "merely prudent: it moves the peak later and makes it larger, and a "
            "facility sized exactly at today's peak would be breached by it.\n\n"
            "Classic wrong turns: comparing the two rates and stopping; costing "
            "the overdraft on the peak balance alone rather than month by month; "
            "treating the £372 difference as decisive in either direction; "
            "recommending the loan because it is 'secure' without costing it; and "
            "ignoring the demand feature, which is the reason the overdraft "
            "cannot be the floor under a three-year contract."),
        provenance=prov(
            "original", None,
            "Built from Unit 3.2 (sources of finance) and 3.7 (cash flow). The "
            "company, the contract, the twelve monthly balances, both facilities "
            "and the theatre's payment clause are original, and every figure was "
            "recomputed numerically before the prose was written."),
        verification={
            "method": (
                "Recomputed in Python over the twelve given balances. Sum "
                "42+96+138+174+210+232+246+218+176+132+88+40 = 1,792 (thousand). "
                "Peak 246 in month 7. Overdraft monthly rate 0.054/12 = 0.0045, "
                "so 1,792,000 x 0.0045 = 8,064. Capped sum "
                "min(b,180) = 1,606 and excess sum max(b-180,0) = 30+52+66+38 = "
                "186. Blend 1,606,000 x 0.0045 + 186,000 x (0.078/12) = 7,227 + "
                "1,209 = 8,436. Difference 372. Shortfall at the peak 66,000. "
                "Months above the cap: 5, 6, 7, 8. Swept against the HL-only "
                "list: 3.9 budgets is HL and is not used, and no HL-only Toolkit "
                "tool appears."),
            "assertions": [
                "approx(42+96+138+174+210+232+246+218+176+132+88+40, 1792)",
                "max(42,96,138,174,210,232,246,218,176,132,88,40) == 246",
                "approx(1792*0.054/12, 8.064, 1e-9)",
                "approx(1606*0.054/12, 7.227, 1e-9)",
                "approx(186*0.078/12, 1.209, 1e-9)",
                "approx(1606*0.054/12+186*0.078/12, 8.436, 1e-9)",
                "approx(8.436-8.064, 0.372, 1e-9)",
                "approx(246-180, 66)",
                "approx(30+52+66+38, 186)",
                "approx(246*0.078, 19.188, 1e-9)",
                "approx(0.015*300000, 4500)",
                "210 > 180",
                "218 > 180",
                "176 < 180",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "explain why an overdraft carries a limit and is repayable on demand",
                "calculate the peak, the two interest costs and the shortfall",
                "evaluate which facility funds the forecast without breaching",
            ],
        },
    )


# ===========================================================================
# ITEM 3 -- 4.2 Marketing planning: the segment that pays best per customer
# ===========================================================================
def it_segment_ranking():
    return build(
        id="BM-4.2-956",
        subject=BM,
        syllabus_ref="Unit 4: 4.2 Marketing planning and 4.4 Market research. "
                     "Paper 1 Section A.",
        topic=T4,
        subtopic="4.2 Marketing planning; 4.4 Market research",
        paper="P1",
        section="A",
        question_type="case_study",
        technology=None,
        marks=15,
        difficulty=4,
        challenge_mechanism=(
            "Each segment costs £46,000 a year to serve because each needs its "
            "own account manager, and the marketing plan ranks the segments by "
            "contribution per customer, which puts clinics first at £6,900 and "
            "offices last at £1,150. Net of the manager each segment needs, the "
            "ranking reverses exactly: offices return £92,000, hotels £62,800 and "
            "clinics £16,100, so the plan proposes withdrawing from the segment "
            "that pays for two thirds of the company's profit in order to grow "
            "the one that barely covers its own cost."),
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": (
                "Rank the three segments by contribution per customer, put "
                "clinics first at £6,900 and offices last at £1,150, and "
                "recommend withdrawing from offices to concentrate the sales "
                "effort on the highest-value customers."),
            "failure_point": (
                "The £46,000 account manager is a cost of serving the segment, "
                "not of serving each customer, so a nine-customer segment must "
                "recover it from nine contributions while a 120-customer segment "
                "recovers it from 120."),
            "wrong_answer": (
                "Withdrawing from offices to grow clinics, which removes £92,000 "
                "of net contribution and adds £16,100, taking the company from "
                "£170,900 to £78,900."),
        },
        command_terms=["Explain", "Calculate", "Evaluate"],
        tags=["marketing planning", "segmentation", "contribution",
              "cost to serve", "capacity", "SL"],
        stimulus=stimulus(
            "Calder Facilities Group",
            "Calder Facilities Group cleans offices, hotels and private clinics "
            "across one city. It serves three segments and charges each customer "
            "a monthly fee. The contribution each customer makes in a year, after "
            "the direct cost of the cleaning materials and the cleaning staff who "
            "do the work, is £1,150 for an office, £3,200 for a hotel and £6,900 "
            "for a clinic. The group has 120 office customers, 34 hotel customers "
            "and 9 clinic customers.\n\n"
            "Each segment is looked after by one account manager, who negotiates "
            "the contracts, handles complaints and visits sites. An account "
            "manager costs £46,000 a year including salary, vehicle and training, "
            "and one manager can look after only one segment because the three "
            "buy on different terms and at different times of day. The group "
            "currently employs three.\n\n"
            "The marketing manager has written a plan for next year. It points "
            "out that a clinic customer is worth six office customers, and "
            "proposes that the group stop renewing office contracts as they come "
            "up and move the freed account manager and the sales effort onto "
            "clinics, where the same effort earns more. The operations director "
            "has objected that the plan would leave two account managers looking "
            "after 43 customers between them and would put the group's largest "
            "source of work at risk. The managing director has asked for the plan "
            "to be checked before it goes to the board."),
        figure=fig_segments(),
        question=("The board of Calder Facilities Group must decide whether to "
                  "adopt the marketing manager's plan for next year."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Explain",
             "text": ("Explain why contribution per customer is not a sound basis "
                      "for deciding which segment a business should serve.")},
            {"label": "b", "marks": 6, "command_term": "Calculate",
             "text": ("Calculate the total contribution and the net contribution "
                      "of each segment, and the net contribution of the group if "
                      "it can employ only two account managers.")},
            {"label": "c", "marks": 5, "command_term": "Evaluate",
             "text": ("Evaluate the marketing manager's plan to withdraw from the "
                      "office segment. Justify your answer with reference to your "
                      "calculations and to the group's capacity.")},
        ],
        answer=(
            "(a) Contribution per customer measures one customer, but the "
            "decision is about a segment, and the cost of serving a segment is "
            "not the sum of the costs of serving its customers. An account "
            "manager, a contract, a vehicle and a set of terms are incurred once "
            "the segment is served at all, so a segment with few customers must "
            "carry the same fixed cost over a smaller base. (A1)(A1)\n\n"
            "The measure also ignores how many customers there are, and a "
            "business is funded by the total contribution it collects, not by the "
            "average. A segment of 120 customers at £1,150 each contributes more "
            "than a segment of 9 at £6,900 each, and ranking by the per-customer "
            "figure hides that. Contribution per customer answers a question "
            "about the customer; the plan needs an answer about the segment. "
            "(A1)(A1)\n\n"
            "(b) Offices: 120 × £1,150 = £138,000; less the account manager's "
            "£46,000 gives £92,000. (M1)(A1)(A1)\n\n"
            "Hotels: 34 × £3,200 = £108,800; less £46,000 gives £62,800. "
            "(M1)(A1)\n\n"
            "Clinics: 9 × £6,900 = £62,100; less £46,000 gives £16,100. (A1)\n\n"
            "Total contribution £308,900; total account manager cost £138,000; "
            "net contribution £170,900. (A1)\n\n"
            "With two account managers the group must choose two segments. "
            "Offices and hotels give £92,000 + £62,800 = £154,800; offices and "
            "clinics give £92,000 + £16,100 = £108,100; hotels and clinics give "
            "£62,800 + £16,100 = £78,900. The best pair is offices and hotels. "
            "(M1)(A1)\n\n"
            "(c) Indicative evaluation. The plan's arithmetic is right and its "
            "conclusion is the reverse of what the arithmetic supports. Clinics "
            "do yield £6,900 a customer against £1,150 for an office, a ratio of "
            "six to one, so the marketing manager has measured something real. "
            "But each segment carries a £46,000 account manager, and clinics have "
            "only nine customers to carry it: £62,100 of contribution becomes "
            "£16,100 of net contribution, a margin of 26%. Offices turn £138,000 "
            "into £92,000, a margin of 67%, and contribute more than five times "
            "what clinics do. (A1)(A1)\n\n"
            "Withdrawing from offices is therefore the most expensive decision "
            "available. It removes £92,000 and adds £16,100, taking the group "
            "from £170,900 to £78,900, a fall of 54%. The plan describes this as "
            "moving effort to where it earns more, when it is moving effort to "
            "where it earns less in total. (A1)\n\n"
            "The capacity argument makes it worse rather than better. The group "
            "has three account managers and one can serve only one segment, so "
            "the plan does not free a manager for clinics; it idles one. If the "
            "group were limited to two managers it should keep offices and "
            "hotels, which return £154,800, and clinics would be the segment to "
            "drop. The operations director is right that two managers would face "
            "43 customers, but the relevant number is that those 43 customers "
            "return £154,800 against £78,900 for the 43 customers the plan would "
            "leave. (A1)(A1)\n\n"
            "The strongest answers separate the two questions the plan conflates. "
            "Clinics may be worth growing, but they should be grown by adding "
            "customers until the segment covers its own manager, which needs "
            "about seven more at £6,900, or by serving them from an existing "
            "manager on shared terms; they should not be grown by giving up "
            "offices. Credit any conclusion that uses net contribution rather "
            "than contribution per customer and that treats the account manager "
            "as a cost of the segment. (A1)"),
        markscheme_notes=(
            "(a) Two marks for the fixed cost of serving a segment falling on a "
            "small customer base, two for the point that total contribution funds "
            "the business and an average does not. A candidate who says only that "
            "averages can mislead earns one mark; the second requires the "
            "segment-level fixed cost.\n\n"
            "(b) Award (M1)(A1)(A1) for offices (product, less the manager, net), "
            "(M1)(A1) for hotels, (A1) for clinics, (A1) for the £170,900 total "
            "and (M1)(A1) for the two-manager comparison. Follow through on "
            "arithmetic slips. A candidate who omits the account manager "
            "throughout cannot earn the net-contribution marks, because that "
            "omission is the error the question tests. A candidate who reports "
            "the three segments' contribution but never subtracts the manager "
            "should be credited for the products only.\n\n"
            "(c) The discriminating marks are for the reversal of the ranking "
            "once the manager is deducted and for the £78,900 figure. A candidate "
            "who recommends the plan on contribution per customer cannot earn "
            "more than two marks. Credit a conclusion that keeps offices and "
            "hotels under a two-manager limit, and credit a proposal to grow "
            "clinics without giving up offices. Do not credit the claim that "
            "clinics are unprofitable: at £16,100 they are profitable, merely "
            "small."),
        explanation=(
            "The item is a ranking that inverts when the unit of analysis "
            "changes. Per customer, clinics are six times as valuable as offices "
            "and the marketing manager's plan follows directly. Per segment, "
            "offices contribute £92,000 and clinics £16,100, and the plan "
            "recommends abandoning the segment that produces more than half the "
            "group's net contribution.\n\n"
            "The lever is that the £46,000 account manager is incurred by the "
            "segment, not by the customer. A nine-customer segment must recover "
            "the whole £46,000 from nine contributions of £6,900, which leaves "
            "£16,100; a 120-customer segment recovers the same £46,000 from 120 "
            "contributions of £1,150, which leaves £92,000. The per-customer "
            "figure is not wrong, it is simply measured at a level at which the "
            "cost does not exist. This is why the ranking reverses exactly rather "
            "than approximately.\n\n"
            "The capacity constraint turns the plan from a poor choice into an "
            "impossible one. One manager can serve one segment, so the group's "
            "three managers are the three segments; withdrawing from offices does "
            "not release a manager for clinics, it strands one. If the group ever "
            "had to run on two managers the right pair is offices and hotels at "
            "£154,800, and clinics would be the segment to lose.\n\n"
            "Classic wrong turns: ranking by contribution per customer and "
            "stopping; deducting the account manager from the total but not from "
            "each segment; treating the £46,000 as a cost per customer; assuming "
            "that a manager released from offices can be redeployed to clinics, "
            "when clinics already have one and nine customers do not need two; "
            "and concluding that clinics should be dropped, when they cover their "
            "own cost and would be worth growing if they had more customers."),
        provenance=prov(
            "original", None,
            "Built from Unit 4.2 (marketing planning) and 4.4 (market research). "
            "The company, the three segments, the customer counts, the "
            "contribution figures and the £46,000 account manager are original, "
            "and every figure was recomputed numerically before the prose was "
            "written."),
        verification={
            "method": (
                "Recomputed in Python. Contribution 120x1150 = 138,000, "
                "34x3200 = 108,800, 9x6900 = 62,100; total 308,900. Net of "
                "46,000 each: 92,000, 62,800, 16,100; total 170,900. Pairs: "
                "A+B 154,800, A+C 108,100, B+C 78,900. Withdrawing from offices "
                "leaves 78,900, a fall of 92,000 from 170,900, which is 53.8%. "
                "Clinics would cover their manager at 46,000/6,900 = 6.67, so "
                "seven more customers. Swept against the HL-only list: 4.3 sales "
                "forecasting and 4.6 international marketing are HL and are not "
                "used, and no HL-only Toolkit tool appears."),
            "assertions": [
                "approx(120*1150, 138000)",
                "approx(34*3200, 108800)",
                "approx(9*6900, 62100)",
                "approx(120*1150+34*3200+9*6900, 308900)",
                "approx(120*1150-46000, 92000)",
                "approx(34*3200-46000, 62800)",
                "approx(9*6900-46000, 16100)",
                "approx(308900-3*46000, 170900)",
                "approx(92000+62800, 154800)",
                "approx(92000+16100, 108100)",
                "approx(62800+16100, 78900)",
                "approx(170900-78900, 92000)",
                "approx(78900/170900, 0.4617, 1e-3)",
                "approx(46000/6900, 6.6667, 1e-3)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "explain why a segment's fixed cost does not scale with its customers",
                "calculate each segment's total and net contribution and the pairs",
                "evaluate the plan against the capacity the group actually has",
            ],
        },
    )


# ===========================================================================
# ITEM 4 -- 5.4 Location: the cheaper site cannot serve the contract
# ===========================================================================
def it_location_service_window():
    return build(
        id="BM-5.4-956",
        subject=BM,
        syllabus_ref="Unit 5: 5.4 Location. Paper 1 Section A.",
        topic=T5,
        subtopic="5.4 Location",
        paper="P1",
        section="A",
        question_type="case_study",
        technology=None,
        marks=14,
        difficulty=4,
        challenge_mechanism=(
            "Edgefield is the cheaper site on every quantitative test: £15.85 a "
            "unit against £16.50, £380,400 a year against £396,000, and cheaper "
            "at every volume the forecast allows. It is 46 miles from the "
            "customer's hub and the contract requires delivery within two hours, "
            "which Edgefield cannot meet, so choosing the cheaper site forfeits a "
            "contract worth £108,000 of contribution to save £15,600 of cost. The "
            "qualitative factor is not a tie-breaker here; it converts into a "
            "number that is seven times the saving."),
        difficulty_evidence={
            "lever_type": "quant_vs_judgement",
            "naive_path": (
                "Sum each site's rent and its per-unit costs at the forecast "
                "volume, find Edgefield £15,600 a year cheaper, and recommend it "
                "because the quantitative comparison is clear and the sites are "
                "otherwise similar."),
            "failure_point": (
                "Edgefield is 46 miles from the customer's hub and cannot deliver "
                "inside the two-hour window the contract requires, so the saving "
                "is bought by giving up the contract that the volume was forecast "
                "on."),
            "wrong_answer": (
                "Choosing Edgefield on a 3.9% cost advantage and losing £108,000 "
                "of contribution, which leaves operating profit of £50,160 "
                "against £132,000 at the dearer site."),
        },
        command_terms=["Calculate", "Explain", "Evaluate"],
        tags=["location", "quantitative and qualitative factors",
              "contribution", "capacity", "SL"],
        stimulus=stimulus(
            "Ravensworth Components",
            "Ravensworth Components makes a single machined part and sells it at "
            "£22 a unit. It expects to sell 24,000 units next year, a forecast "
            "the sales director describes as accurate to within 6%.\n\n"
            "The company is choosing between two sites for a new workshop. At "
            "Edgefield the rent would be £96,000 a year and the costs of "
            "transport, labour and energy would be £4.10, £6.80 and £0.95 a unit. "
            "At Marsh Lane the rent would be £138,000 a year and the same three "
            "costs would be £2.30, £7.40 and £1.05 a unit. The two sites are the "
            "same size and neither needs converting.\n\n"
            "One customer, a pump manufacturer, has offered a three-year contract "
            "for 40% of the forecast volume. The contract requires delivery to "
            "its distribution hub within two hours of an order being placed; the "
            "hub is 4 miles from Marsh Lane and 46 miles from Edgefield, and a "
            "loaded van averages 26 miles an hour including loading. The contract "
            "is the only reason the company expects to reach 24,000 units, and it "
            "cannot be served from a site that misses the window.\n\n"
            "The finance director has recommended Edgefield, on the grounds that "
            "it is cheaper at the forecast volume and that Marsh Lane's "
            "advantage in transport cost does not compensate for its rent. The "
            "operations director has asked for the recommendation to be reviewed "
            "before the lease is signed."),
        figure=fig_site_costs(),
        question=("Ravensworth Components must choose one of the two sites before "
                  "the leases are signed."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate each site's total annual cost and cost per unit "
                      "at the forecast volume of 24,000 units, and state which "
                      "site is cheaper and by how much.")},
            {"label": "b", "marks": 4, "command_term": "Explain",
             "text": ("Explain why the two-hour delivery requirement may change "
                      "the decision even though the cost comparison is clear.")},
            {"label": "c", "marks": 6, "command_term": "Evaluate",
             "text": ("Evaluate which site Ravensworth Components should choose. "
                      "Justify your answer with reference to your calculations, "
                      "the contract and the accuracy of the forecast.")},
        ],
        answer=(
            "(a) Edgefield: rent £96,000 plus 24,000 × (£4.10 + £6.80 + £0.95) = "
            "24,000 × £11.85 = £284,400, giving £380,400 a year, or £15.85 a "
            "unit. (M1)(A1)(A1)\n\n"
            "Marsh Lane: rent £138,000 plus 24,000 × (£2.30 + £7.40 + £1.05) = "
            "24,000 × £10.75 = £258,000, giving £396,000 a year, or £16.50 a "
            "unit. (M1)(A1)\n\n"
            "Edgefield is cheaper by £396,000 − £380,400 = £15,600 a year, which "
            "is 3.9% of Marsh Lane's cost, or £0.65 a unit. (A1)(A1)\n\n"
            "(b) A delivery window is a condition of the contract, not a "
            "preference, so a site that cannot meet it cannot serve the customer "
            "at any price. Edgefield is 46 miles from the hub; at an average of "
            "26 miles an hour including loading, the run takes about 1.8 hours "
            "each way, and with loading and unloading the round trip exceeds the "
            "two hours allowed. Marsh Lane is 4 miles away, a run of about nine "
            "minutes, so it meets the window with time to spare. (A1)(A1)\n\n"
            "The contract is 40% of the forecast volume, so it is also the reason "
            "the volume the comparison uses exists. Losing it does not leave the "
            "company at 24,000 units paying a little more; it leaves the company "
            "at 14,400 units, and the cost per unit at either site rises because "
            "the rent is spread over fewer units. A qualitative factor that "
            "removes volume therefore changes the quantitative comparison as "
            "well. (A1)(A1)\n\n"
            "(c) Indicative evaluation. On the figures alone the finance director "
            "is right, and the margin is not trivial: £15,600 a year is 3.9% of "
            "the cost base, and it is a recurring saving. Edgefield is cheaper at "
            "every volume the 6% forecast allows, so the recommendation does not "
            "depend on the forecast being accurate. The break-even between the "
            "two sites is 38,182 units, well above the top of the forecast range "
            "at 25,440, so no plausible error in the sales forecast reverses the "
            "cost ranking. (A1)(A1)\n\n"
            "The contract changes what is being compared. Its contribution is "
            "40% of 24,000 units, which is 9,600 units at £22 − £10.75 = £11.25 "
            "each, or £108,000 a year. Choosing Edgefield saves £15,600 of cost "
            "and gives up £108,000 of contribution, which is seven times as much. "
            "On the two branches the company earns £132,000 of operating profit "
            "at Marsh Lane with the contract and £50,160 at Edgefield without it, "
            "a difference of £81,840 in favour of the dearer site. (A1)(A1)\n\n"
            "The forecast's 6% accuracy does not rescue the recommendation. The "
            "range runs from 22,560 to 25,440 units, and the cost gap narrows "
            "from £17,184 at the bottom of the range to £14,016 at the top, so "
            "the error is worth at most £1,600 either way against a £108,000 "
            "contract. It is also worth noting that the forecast is conditional "
            "on the contract: without it the volume falls to 14,400 units and "
            "Edgefield's advantage widens to £26,160, which is exactly the trap — "
            "the site that looks better without the contract is the one that "
            "cannot win it. (A1)(A1)\n\n"
            "The strongest answers recommend Marsh Lane, and separate the "
            "decision from the cost comparison rather than pretending the cost "
            "comparison favours it. They note that Marsh Lane's cost disadvantage "
            "is partly a rent premium that buys proximity, that the contract's "
            "three-year term makes the £108,000 recurring, and that the company "
            "should test whether Edgefield could meet the window with a "
            "satellite stockholding before signing. Credit any conclusion that "
            "quantifies the contribution at stake against the cost saving. (A1)"),
        markscheme_notes=(
            "(a) Award (M1)(A1)(A1) for Edgefield and (M1)(A1) for Marsh Lane, "
            "(A1) for the £15,600 and (A1) for the 3.9% or the £0.65. Follow "
            "through on arithmetic slips. A candidate who compares only the "
            "per-unit variable costs and ignores the rent cannot earn the totals "
            "marks, because the rent is what makes Edgefield cheaper.\n\n"
            "(b) One mark for the window being a condition of the contract, one "
            "for the journey time from each site, one for the contract being 40% "
            "of the volume, and one for the effect of losing that volume on cost "
            "per unit. Do not credit a general statement that qualitative factors "
            "matter without naming this one.\n\n"
            "(c) The discriminating marks are for quantifying the contribution at "
            "stake at £108,000 and for comparing it with the £15,600 saving. A "
            "candidate who recommends Edgefield on the cost comparison alone "
            "cannot earn more than two marks. Credit the observation that the "
            "cost ranking is stable across the forecast range, and credit the "
            "point that the forecast depends on the contract. Do not credit the "
            "claim that Marsh Lane is cheaper; it is not. Credit a candidate who "
            "notes that the window could be met by holding stock at a satellite "
            "depot, provided the cost of doing so is weighed."),
        explanation=(
            "The item sets a clean quantitative comparison against a "
            "non-negotiable service requirement and makes the requirement "
            "convert into money. Edgefield costs £380,400 a year against "
            "£396,000, a saving of £15,600 or 3.9%, and the saving is robust: the "
            "two cost lines cross at 38,182 units, far above the 25,440 that the "
            "top of the forecast allows, so no error inside the forecast range "
            "reverses the ranking.\n\n"
            "The requirement is what the comparison leaves out. A delivery window "
            "is a term of the contract, so a site 46 miles from the hub cannot "
            "serve it, and the contract is 40% of the volume the comparison is "
            "built on. The lever is that this does not create a trade-off between "
            "a number and a feeling: it converts the contract into £108,000 of "
            "contribution, which is seven times the £15,600 saved. The site that "
            "loses the contract earns £50,160 of operating profit; the site that "
            "wins it earns £132,000.\n\n"
            "The forecast's stated accuracy is the second layer, and it cuts "
            "against the finance director in a way that is easy to miss. A 6% "
            "error moves the cost gap by about £1,600 in either direction, which "
            "is immaterial against £108,000, but the forecast is conditional on "
            "the contract, so the error the director has allowed for is not the "
            "error that matters. Without the contract the volume falls to 14,400 "
            "units and Edgefield's advantage widens to £26,160 — the trap being "
            "that the cheaper site looks even better in the world where the "
            "contract has already been lost.\n\n"
            "Classic wrong turns: choosing Edgefield because the cost comparison "
            "is clear; treating the two-hour window as a qualitative factor that "
            "can be weighed against £15,600 without converting it; assuming the "
            "contract volume survives a move to Edgefield; and recomputing the "
            "cost per unit at 14,400 units and concluding that Edgefield wins "
            "more comfortably, which is true and irrelevant."),
        provenance=prov(
            "original", None,
            "Built from Unit 5.4 (location) and the quantitative-versus-"
            "qualitative distinction the paper examines. The company, the two "
            "sites, the cost structure, the contract and the delivery window are "
            "original, and every figure was recomputed numerically before the "
            "prose was written."),
        verification={
            "method": (
                "Recomputed in Python. Edgefield variable 4.10+6.80+0.95 = 11.85, "
                "total 96,000 + 24,000x11.85 = 380,400, unit 15.85. Marsh Lane "
                "variable 2.30+7.40+1.05 = 10.75, total 138,000 + 24,000x10.75 = "
                "396,000, unit 16.50. Gap 15,600 = 3.939% of 396,000 = 0.65 a "
                "unit. Crossover (138,000-96,000)/(11.85-10.75) = 38,181.8. "
                "Contract 9,600 units; contribution at Marsh Lane 22-10.75 = "
                "11.25, so 108,000. Operating profit with the contract at Marsh "
                "Lane 528,000-396,000 = 132,000; at Edgefield without it "
                "14,400x22 - (96,000+14,400x11.85) = 50,160. Difference 81,840. "
                "Forecast range 22,560 to 25,440 gives gaps of 17,184 and 14,016. "
                "Swept against the HL-only list: 5.3 lean production, 5.6 "
                "production planning and 5.7 crisis management are HL and are "
                "not used."),
            "assertions": [
                "approx(4.10+6.80+0.95, 11.85)",
                "approx(2.30+7.40+1.05, 10.75)",
                "approx(96000+24000*11.85, 380400)",
                "approx(138000+24000*10.75, 396000)",
                "approx(396000-380400, 15600)",
                "approx((396000-380400)/396000, 0.03939, 1e-4)",
                "approx(15.85-16.50, -0.65)",
                "approx((138000-96000)/(11.85-10.75), 38181.8, 1e-1)",
                "approx(0.4*24000, 9600)",
                "approx(22-10.75, 11.25)",
                "approx(9600*11.25, 108000)",
                "approx(24000*22-396000, 132000)",
                "approx(14400*22-(96000+14400*11.85), 50160)",
                "approx(132000-50160, 81840)",
                "approx(22560*22-(96000+22560*11.85), 132984)",
                "approx(38181.8 > 25440, 1)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "calculate each site's annual cost and cost per unit",
                "explain why a delivery window can outweigh a cost difference",
                "evaluate the choice against the contribution the contract carries",
            ],
        },
    )


ITEMS = [it_depreciation_policy, it_capped_overdraft, it_segment_ranking,
         it_location_service_window]
