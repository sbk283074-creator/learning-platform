"""Batch 42, physics wave, part three: reading an energy release off the
binding-energy curve, and estimating a fusion ignition temperature from the
Coulomb barrier.

Continues tools/batch42/phys_g2.py.  Both items are difficulty 4.  The first
asks the candidate to use the curve rather than to quote a remembered
figure, and the second asks them to see that the naive estimate is wrong by
two orders of magnitude for a reason that is not arithmetic.
"""

import math

import lib as L
from lib import build, figures, prov

D = "2026-10-06"

# binding energy per nucleon, MeV, for the three nuclides in the item
B_U = 7.59
B_BA = 8.33
B_KR = 8.51


# --------------------------------------------------------------- item 5
def it_fission_from_curve():
    """Energy release from the binding-energy curve.  Lever:
    derived_limit -- the answer comes from the curve, not from a remembered
    constant, and the remembered constant includes decay energy the curve
    does not."""
    n_u, n_ba, n_kr = 235, 141, 92
    tot_before = n_u * B_U
    tot_after = n_ba * B_BA + n_kr * B_KR
    Q = tot_after - tot_before
    MeV = 1.602176634e-13
    QJ = Q * MeV
    P = 3.0e9
    n = P / QJ
    u = 1.66053906660e-27
    mass_rate = n * n_u * u
    g_day = mass_rate * 86400 * 1e3
    n200 = P / (200.0 * MeV)
    assert abs(tot_before - 1783.65) < 1e-9
    assert abs(tot_after - 1957.45) < 1e-9
    assert abs(Q - 173.80) < 1e-9
    assert abs(n - 1.0773605997343092e+20) < 1e8
    assert abs(mass_rate - 4.2041485069849006e-05) < 1e-14
    assert abs(g_day - 3632.384310034954) < 1e-6
    assert abs(n200 - 9.362263611691144e+19) < 1e7
    assert abs((n - n200) / n200 - 0.1506) < 1e-3

    W, H = 470, 260
    sx, sy, ax = L.frame(W, H, 46, 0, 250, 7.0, 9.0)
    curve = [(20, 8.40), (30, 8.50), (40, 8.60), (50, 8.75), (56, 8.79),
             (60, 8.78), (70, 8.70), (80, 8.65), (90, 8.60), (100, 8.50),
             (120, 8.40), (140, 8.30), (160, 8.20), (180, 8.10), (200, 7.95),
             (220, 7.85), (240, 7.60), (250, 7.55)]
    svg = [L.svg_open(W, H,
                      "Binding energy per nucleon in MeV against mass number "
                      "A from 0 to 250. The curve rises steeply to a maximum "
                      "of about 8.8 MeV per nucleon near A equals 56, then "
                      "falls slowly to about 7.6 MeV per nucleon at A equals "
                      "240. Points are marked at A equals 92 with 8.51, A "
                      "equals 141 with 8.33 and A equals 235 with 7.59."),
           L.SVG_FONT, ax]
    svg.append(L.path(curve, sx, sy, colour="#2563eb", w=1.7))
    for A, v in curve:
        svg.append(L.dot(sx(A), sy(v), r=2.2, colour="#2563eb"))
    for A, v, lab in ((92, 8.51, "92Kr"), (141, 8.33, "141Ba"),
                      (235, 7.59, "235U")):
        svg.append(L.dot(sx(A), sy(v), r=4.2, colour="#dc2626"))
        svg.append(L.text(sx(A), sy(v) + 20, lab, size=10, colour="#b91c1c"))
    svg.append(L.line(sx(0), sy(7.59), sx(250), sy(7.59), colour="#94a3b8",
                      w=1.0, dash="5 4"))
    svg.append(L.line(sx(0), sy(8.79), sx(250), sy(8.79), colour="#cbd5e1",
                      w=1.0, dash="5 4"))
    svg.append(L.text(sx(248), sy(7.59) - 6, "7.59", size=9.5, colour="#64748b",
                      anchor="end"))
    svg.append(L.text(sx(248), sy(8.79) - 6, "8.79", size=9.5, colour="#64748b",
                      anchor="end"))
    for A in (0, 50, 100, 150, 200, 250):
        svg.append(L.text(sx(A), sy(7.0) + 16, str(A), size=10))
    for v in (7, 8, 9):
        svg.append(L.text(sx(0) - 8, sy(v) + 4, str(v), size=10, anchor="end"))
    svg.append(L.text(sx(250) + 16, sy(7.0) + 4, "A", size=11))
    svg.append(L.text(46, 30, "MeV per nucleon", size=10.5, colour="#334155",
                      anchor="start"))
    svg.append(L.text(sx(56), sy(8.79) - 12, "peak near A = 56", size=9.5,
                      colour="#64748b"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The binding energy per nucleon against mass number, with "
                  "the three nuclides of the reaction marked. The energy "
                  "released by the fission is the vertical distance between "
                  "the products and the original nucleus, multiplied by the "
                  "number of nucleons.")

    return build(
        id="PHYS-E.4-901",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="extended_response",
        syllabus_ref=("E.4 Fission (binding energy per nucleon, the energy "
                      "released in fission and the conditions for a "
                      "self-sustained chain reaction)"),
        topic="Theme E: Nuclear and quantum physics",
        subtopic=("Reading the energy released by a fission reaction off the "
                  "binding-energy-per-nucleon curve, and carrying that energy "
                  "through to a fuel consumption rate"),
        marks=16,
        difficulty=4,
        command_terms=["Determine", "Estimate", "Calculate", "Explain"],
        tags=["binding energy", "fission", "mass defect", "energy release",
              "chain reaction", "fuel burn-up"],
        figure=fig,
        challenge_mechanism=(
            "The usual answer of about $200$ MeV per fission is quoted from "
            "memory and includes the energy carried off by the radioactive "
            "decay chains that follow the split. The curve gives only the "
            "binding-energy difference, which is about $174$ MeV, and the "
            "item asks the candidate to work from the curve and then to "
            "explain the discrepancy rather than to reconcile it silently. "
            "The second trap is the bookkeeping of nucleon number: the "
            "products are heavier in total than the nucleus that split, "
            "because the incident neutron is counted too."),
        question=(
            "A reactor is fuelled with uranium-235 and operates at a thermal "
            "power of $3.0\\,\\text{GW}$. One of the reactions that occurs "
            "is\n\n"
            "$$^{1}_{0}\\text{n} + {}^{235}_{92}\\text{U} \\rightarrow "
            "{}^{141}_{56}\\text{Ba} + {}^{92}_{36}\\text{Kr} + "
            "3\\,{}^{1}_{0}\\text{n}.$$\n\n"
            "The figure shows the binding energy per nucleon against mass "
            "number, with the three nuclides of the reaction marked. Use the "
            "following values read from the curve:\n\n"
            "- ${}^{235}\\text{U}$: $7.59$ MeV per nucleon\n"
            "- ${}^{141}\\text{Ba}$: $8.33$ MeV per nucleon\n"
            "- ${}^{92}\\text{Kr}$: $8.51$ MeV per nucleon\n\n"
            "Take the neutron rest energy to be negligible in the binding-"
            "energy balance, and take $1$ u $= 1.66\\times10^{-27}$ kg and "
            "$1$ MeV $= 1.60\\times10^{-13}$ J."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the total binding energy of the uranium "
                      "nucleus and the total binding energy of the two "
                      "fission products, each to the nearest MeV, and hence "
                      "the energy released by the reaction.")},
            {"label": "b", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the total binding energy increases even "
                      "though the total number of nucleons also increases, "
                      "and state what happens to the nucleon that is not "
                      "accounted for by the products.")},
            {"label": "c", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate the number of fissions of this type that "
                      "occur each second in the reactor, and the mass of "
                      "uranium-235 consumed per day. Give each to two "
                      "significant figures.")},
            {"label": "d", "marks": 3, "command_term": "Estimate",
             "text": ("A widely quoted figure for the energy released per "
                      "fission is about $200$ MeV. Estimate the number of "
                      "fissions per second that figure would imply for the "
                      "same power, and explain the difference.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("The fission products are themselves radioactive and "
                      "decay after the reactor has been shut down. Explain "
                      "why the energy released per fission computed from the "
                      "binding-energy curve is not the whole of the energy "
                      "ultimately released, and identify where the rest "
                      "comes from.")},
        ],
        answer=(
            "**Part (a).** ${}^{235}\\text{U}$: $235 \\times 7.59 = 1784$ MeV "
            "**(M1)**.\n\n"
            "${}^{141}\\text{Ba}$: $141 \\times 8.33 = 1175$ MeV, and "
            "${}^{92}\\text{Kr}$: $92 \\times 8.51 = 783$ MeV, so the "
            "products together carry $1175 + 783 = 1958$ MeV **(M1)**.\n\n"
            "$$Q = 1958 - 1784 = 174\\,\\text{MeV} \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** The number of nucleons is conserved apart from "
            "the three released neutrons: $235 + 1 = 141 + 92 + 3$, so the "
            "total is unchanged at $236$ **(M1)**. What changes is not the "
            "number of nucleons but how tightly they are bound: the products "
            "sit further up the curve than the parent, so each nucleon is "
            "bound more strongly and the total binding energy is larger "
            "**(A1)**. The missing nucleon is accounted for by the three "
            "free neutrons, whose binding energy is zero and which carry "
            "away most of the released energy as kinetic energy **(A1)**.\n\n"
            "**Part (c).** In joules, $Q = 174 \\times 1.60\\times10^{-13} = "
            "2.78\\times10^{-11}$ J **(M1)**. The number of fissions per "
            "second is\n\n"
            "$$N = \\frac{3.0\\times10^{9}}{2.78\\times10^{-11}} = "
            "1.08\\times10^{20}\\,\\text{s}^{-1} \\quad\\text{(A1)}.$$\n\n"
            "The mass consumed per second is $N \\times 235\\,\\text{u} = "
            "1.08\\times10^{20} \\times 235 \\times 1.66\\times10^{-27} = "
            "4.2\\times10^{-5}$ kg **(M1)**, and per day\n\n"
            "$$m = 4.2\\times10^{-5} \\times 86400 = 3.6\\,\\text{kg} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (d).** With $200$ MeV, $Q = 200 \\times "
            "1.60\\times10^{-13} = 3.20\\times10^{-11}$ J and\n\n"
            "$$N = \\frac{3.0\\times10^{9}}{3.20\\times10^{-11}} = "
            "9.4\\times10^{19}\\,\\text{s}^{-1} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The figure is lower by about $13\\%$ **(A1)** because the "
            "binding-energy curve gives only the energy of the split itself "
            "and excludes the energy released when the fission products "
            "decay **(A1)**.\n\n"
            "**Part (e).** The binding-energy difference is fixed at the "
            "instant of the fission and accounts for the kinetic energy of "
            "the fragments and the neutrons plus the prompt gamma rays "
            "**(M1)**. The products are neutron-rich and undergo a series of "
            "beta decays, each releasing energy that was already present in "
            "the mass difference but was not part of the binding-energy "
            "balance of the single reaction **(A1)**. The remainder comes "
            "from those decay chains and from the gamma rays the decaying "
            "fragments emit, which is why the decay heat after shutdown is a "
            "substantial fraction of the operating power **(A1)**.\n\n"
            "A useful check on the arithmetic is that the energy computed "
            "from the curve must be less than the energy that would be "
            "released if both products sat at the peak of the curve. The "
            "barium and krypton together hold $233$ nucleons, and at the "
            "peak value of $8.79$ MeV per nucleon their binding energy would "
            "be $2049$ MeV, so no rearrangement of these nucleons can "
            "release more than $2049 - 1784 = 265$ MeV. The value of $174$ "
            "MeV obtained from the curve is comfortably below that ceiling, "
            "which is the expected result because neither product sits at "
            "the peak. A candidate who obtains a figure above the ceiling "
            "has made a bookkeeping error."),
        markscheme_notes=(
            "**(a)** (M1) for $1784$ MeV; (M1) for the sum $1958$ MeV; (A1) "
            "for $174$ MeV. Accept $173.8$ MeV and $1174.5 + 782.9 = 1957.4$ "
            "from unrounded values. A candidate who uses $235$ nucleons for "
            "the products has forgotten the incident neutron and will get "
            "$1956 - 1784 = 172$ MeV; that earns the first two marks but "
            "loses the answer mark.\n\n"
            "**(b)** One mark for the nucleon count including the neutron, "
            "one for the statement that the products are bound more tightly "
            "per nucleon, and one for identifying the free neutrons as the "
            "zero-binding remainder. Do not award the second mark to a "
            "candidate who says only that the products are heavier, which "
            "is not the point.\n\n"
            "**(c)** (M1) for the conversion to joules; (A1) for "
            "$1.1\\times10^{20}$ per second; (M1) for the mass rate; (A1) "
            "for $3.6$ kg per day. Accept $1.08\\times10^{20}$ and $3.63$ kg. "
            "A candidate who divides by $200$ MeV here has anticipated part "
            "(d) and should be steered back.\n\n"
            "**(d)** (M1) for the joule conversion; (A1) for "
            "$9.4\\times10^{19}$; (A1) for the direction and size of the "
            "difference; (A1) for attributing it to the decay energy. "
            "Accept $13\\%$ or $15\\%$.\n\n"
            "**(e)** One mark for identifying the binding-energy balance as "
            "covering only the prompt energy, one for the beta decays of "
            "neutron-rich products, and one for the gamma rays and the decay "
            "heat after shutdown. A candidate who says the missing energy is "
            "the mass defect converted to energy has not answered the "
            "question and earns the first mark at most."),
        explanation=(
            "The binding energy per nucleon is a measure of how far below "
            "its constituents a nucleus sits, and the energy released by any "
            "rearrangement of nucleons is the change in the total binding "
            "energy, because the total rest mass changes by exactly that "
            "much. The curve rises from the lightest nuclei to a maximum "
            "near iron at about $8.8$ MeV per nucleon and then falls gently "
            "to about $7.6$ at uranium. Both directions of travel release "
            "energy, which is why fusing light nuclei and splitting heavy "
            "ones both work, and why nothing past iron releases energy by "
            "either route.\n\n"
            "For this reaction the arithmetic is straightforward once the "
            "bookkeeping is right. The uranium nucleus carries $1784$ MeV of "
            "binding; the barium and krypton nuclei carry $1958$ between "
            "them; the difference of $174$ MeV is the energy released. The "
            "trap in the bookkeeping is the neutron. The reaction consumes "
            "one neutron and releases three, so the products contain $233$ "
            "bound nucleons and three free ones, against $236$ going in. The "
            "free neutrons have no binding energy, so they contribute "
            "nothing to the total on either side, and the balance is between "
            "$235$ bound nucleons and $233$ bound nucleons. A candidate who "
            "counts $236$ on both sides has double-counted a free particle.\n\n"
            "Carrying the energy through to a consumption rate is a unit "
            "exercise with one useful check. At $3.0$ GW and $2.78 \\times "
            "10^{-11}$ J per fission the reactor performs $1.08 \\times "
            "10^{20}$ fissions per second, and at $235$ u each that is "
            "$4.2 \\times 10^{-5}$ kg per second, or $3.6$ kg per day. The "
            "check is that a mole of uranium-235 contains Avogadro's number "
            "of atoms and weighs $235$ grams, so $3.6$ kg is about fifteen "
            "moles, or $9 \\times 10^{24}$ atoms, which is indeed of the "
            "order of $10^{20}$ per second times $10^{5}$ seconds per day.\n\n"
            "The discrepancy with the quoted $200$ MeV is not an error in "
            "either figure. The binding-energy curve describes one "
            "rearrangement of nucleons; the full energy budget of a fission "
            "includes the kinetic energy of the fragments and neutrons, the "
            "prompt gammas, the capture gammas in the moderator, and then "
            "the beta and gamma decays of the neutron-rich products, which "
            "continue for years after the fission. The curve gives the first "
            "of these. The gap between $174$ and $200$ MeV is roughly the "
            "decay-chain contribution, and it is the reason a shut-down "
            "reactor still needs cooling."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The binding-energy calculation is "
            "standard; the item is built around using the curve rather than "
            "the remembered 200 MeV figure."),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": (
                "Recall that a fission releases about $200$ MeV, use that "
                "value directly for the power calculation, and count the "
                "nucleons as $235$ on both sides of the reaction so that the "
                "binding energies can be compared without worrying about the "
                "neutrons."),
            "failure_point": (
                "The curve gives $174$ MeV, not $200$ MeV, and the "
                "difference is the decay energy that the single-reaction "
                "balance excludes. A candidate who quotes the remembered "
                "figure gets the fission rate wrong by $13\\%$ and has no "
                "way to explain why the curve and the textbook disagree. "
                "The nucleon bookkeeping is the second trap: the incident "
                "neutron is consumed and three are released, so the bound "
                "nucleon count is not the same on both sides."),
            "wrong_answer": (
                "An energy release of $200$ MeV taken from memory, giving "
                "$9.4\\times10^{19}$ fissions per second and $3.2$ kg per "
                "day; or an energy release of $172$ MeV from counting $235$ "
                "nucleons among the products; or the claim that binding "
                "energy decreases because the products are lighter."),
        },
        verification={
            "solution_skeleton": [
                "multiply each binding energy per nucleon by its nucleon count and total them",
                "subtract the parent total from the product total to get the released energy",
                "convert the energy to joules using the given conversion factor",
                "divide the reactor power by the energy per fission to get the fission rate",
                "multiply the fission rate by the mass per nucleus and scale to a day",
                "repeat the rate with the remembered figure and attribute the difference",
            ],
            "method": ("totals formed from the three stated values and "
                       "cross-checked against the nucleon balance and "
                       "against the molar route"),
            "assertions": [
                "approx(235*7.59, 1783.65, 1e-9)",
                "approx(141*8.33, 1174.53, 1e-9)",
                "approx(92*8.51, 782.92, 1e-9)",
                "approx(141*8.33 + 92*8.51, 1957.45, 1e-9)",
                "approx(141*8.33 + 92*8.51 - 235*7.59, 173.80, 1e-9)",
                "approx(235 + 1, 141 + 92 + 3, 1e-12)",
                "approx((141*8.33 + 92*8.51 - 235*7.59)*1.602176634e-13, "
                "2.784582989891999e-11, 1e-20)",
                "approx(3.0e9/((141*8.33 + 92*8.51 - 235*7.59)*1.602176634e-13), "
                "1.0773605997343092e+20, 1e12)",
                "approx(3.0e9/((141*8.33 + 92*8.51 - 235*7.59)*1.602176634e-13)"
                "*235*1.66053906660e-27, 4.2041485069849006e-05, 1e-15)",
                "approx(3.0e9/((141*8.33 + 92*8.51 - 235*7.59)*1.602176634e-13)"
                "*235*1.66053906660e-27*86400*1e3, 3632.384310034954, 1e-6)",
                "approx(3.0e9/(200*1.602176634e-13), 9.362263611691144e+19, "
                "1e11)",
                "approx(3.0e9/((141*8.33 + 92*8.51 - 235*7.59)*1.602176634e-13)"
                "/ (3.0e9/(200*1.602176634e-13)) - 1, 0.15074798619102436, "
                "1e-9)",
                "approx(235/6.02214076e23*1e-3, 3.90226680785854e-25, 1e-28)",
            ],
        },
    )


# --------------------------------------------------------------- item 6
def it_fusion_barrier():
    """Estimating an ignition temperature from the Coulomb barrier, and then
    discovering the Sun's core is two orders of magnitude cooler.
    Lever: derived_limit."""
    r0 = 1.2
    A = 2.0
    R = r0 * A ** (1.0 / 3.0)
    rc = 2.0 * R
    e2 = 1.4399645
    V = e2 / rc
    k = 8.617333262e-11
    T32 = V / 1.5 / k
    Tk = V / k
    V1 = e2 / R
    T1 = V1 / 1.5 / k
    Tsun = 1.5e7
    ratio = V / (Tsun * k)
    assert abs(R - 1.5119052598738478) < 1e-15
    assert abs(V - 0.47620857543684636) < 1e-15
    assert abs(T32 - 3684114028.925022) < 1e3
    assert abs(Tk - 5526171043.387533) < 1e3
    assert abs(V1 - 0.9524171508736927) < 1e-15
    assert abs(T1 - 7368228057.850044) < 1e3
    assert abs(ratio - 368.4114028925022) < 1e-9

    W, H = 470, 260
    sx, sy, ax = L.frame(W, H, 48, 0.5, 14.0, 0.0, 1.05)
    pts = []
    for i in range(0, 141):
        r = 0.5 + i * 0.1
        pe = e2 / r
        pts.append((r, pe / 1.05))
    svg = [L.svg_open(W, H,
                      "Electrostatic potential energy in MeV against "
                      "separation in femtometres. The curve falls steeply "
                      "from a large value at small separation towards zero. "
                      "A horizontal dashed line marks the mean thermal "
                      "energy of a proton in the core of the Sun, about "
                      "0.0013 MeV, far below the barrier height."),
           L.SVG_FONT, ax]
    svg.append(L.path(pts, sx, sy, colour="#2563eb", w=1.8))
    svg.append(L.line(sx(0.5), sy(V / 1.05), sx(14), sy(V / 1.05),
                      colour="#dc2626", w=1.2, dash="5 4"))
    svg.append(L.line(sx(0.5), sy(1.2925999893e-3 / 1.05), sx(14),
                      sy(1.2925999893e-3 / 1.05), colour="#16a34a", w=1.2,
                      dash="5 4"))
    svg.append(L.line(sx(rc), sy(0), sx(rc), sy(V / 1.05), colour="#94a3b8",
                      w=1.0, dash="3 3"))
    svg.append(L.dot(sx(rc), sy(V / 1.05), r=4.2, colour="#dc2626"))
    svg.append(L.text(sx(rc) + 8, sy(V / 1.05) - 8,
                      "barrier $0.48$ MeV at contact", size=10,
                      colour="#b91c1c", anchor="start"))
    svg.append(L.text(sx(13.8), sy(1.2925999893e-3 / 1.05) - 8,
                      "Sun core mean $0.0013$ MeV", size=10, colour="#15803d",
                      anchor="end"))
    for r in (2, 4, 6, 8, 10, 12, 14):
        svg.append(L.text(sx(r), sy(0) + 16, str(r), size=10))
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        svg.append(L.text(sx(0.5) - 8, sy(v) + 4, "%.2f" % v, size=10,
                          anchor="end"))
    svg.append(L.text(sx(14) + 16, sy(0) + 4, "r (fm)", size=11))
    svg.append(L.text(48, 30, "potential energy (MeV)", size=10.5,
                      colour="#334155", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The electrostatic potential energy of two deuterons "
                  "against their separation. The barrier at contact is about "
                  "$0.48$ MeV, roughly $370$ times the mean thermal energy "
                  "of a particle in the core of the Sun.")

    return build(
        id="PHYS-E.5-902",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="extended_response",
        syllabus_ref=("E.5 Fusion and stars (the Coulomb barrier, the "
                      "conditions for fusion, and the temperatures reached "
                      "in stellar cores)"),
        topic="Theme E: Nuclear and quantum physics",
        subtopic=("The Coulomb barrier between two light nuclei compared "
                  "with the mean thermal energy in a stellar core, and why "
                  "the naive estimate of the required temperature exceeds "
                  "the actual core temperature by two orders of magnitude"),
        marks=16,
        difficulty=4,
        command_terms=["Estimate", "Determine", "Compare", "Explain"],
        tags=["Coulomb barrier", "fusion", "ignition temperature",
              "quantum tunnelling", "stellar core", "Maxwell-Boltzmann"],
        figure=fig,
        challenge_mechanism=(
            "The estimate is a two-line calculation that produces an answer "
            "wrong by a factor of about $250$, and the reason is not "
            "arithmetic. The barrier is real and the mean thermal energy in "
            "the Sun's core really is far below it, so a candidate who "
            "finishes the calculation and stops will conclude that the Sun "
            "cannot be fusing hydrogen at all. The item forces the candidate "
            "to confront that conclusion, to check the geometric factor that "
            "the naive route often gets wrong, and to name the two effects "
            "that close the gap."),
        question=(
            "Deuterium fusion begins when two deuterons ${}^{2}_{1}\\text{H}$ "
            "are close enough for the strong nuclear force to act. A useful "
            "model of the nuclear radius is\n\n"
            "$$R = r_0 A^{1/3}$$\n\n"
            "with $r_0 = 1.2\\,\\text{fm}$ and $A$ the mass number, so a "
            "deuteron of mass number $2$ has $R = 1.51\\,\\text{fm}$. Two "
            "nuclei are in contact when their surfaces touch, that is when "
            "their centres are $2R$ apart.\n\n"
            "The electrostatic potential energy of two charges $e$ a distance "
            "$r$ apart is $U = e^2/(4\\pi\\varepsilon_0 r)$, and the constant "
            "$e^2/4\\pi\\varepsilon_0 = 1.44\\,\\text{MeV fm}$. The mean "
            "translational kinetic energy of a particle at temperature $T$ is "
            "$\\frac{3}{2}kT$ with "
            "$k = 8.62\\times10^{-11}\\,\\text{MeV K}^{-1}$. The figure shows "
            "the barrier and, for scale, the mean thermal energy in the core "
            "of the Sun.\n\n"
            "The measured temperature of the core of the Sun is "
            "$1.5\\times10^{7}\\,\\text{K}$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Estimate",
             "text": ("Estimate the height of the Coulomb barrier, in MeV, "
                      "for two deuterons in contact.")},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": ("Determine the temperature at which the mean "
                      "translational kinetic energy of a particle equals "
                      "the barrier height, and compare it with the "
                      "temperature of the core of the Sun.")},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": ("A candidate uses $r = R$ rather than $r = 2R$ in the "
                      "potential-energy expression and obtains a barrier "
                      "twice as high. Explain which value is correct for "
                      "nuclei in contact, and state the effect of the error "
                      "on the temperature obtained.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("The estimate in (b) exceeds the actual core "
                      "temperature by a factor of about $250$. Explain two "
                      "separate reasons why fusion nevertheless proceeds at "
                      "the Sun's core temperature.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the mean kinetic energy is the wrong "
                      "quantity to compare with the barrier height, and "
                      "state which feature of the energy distribution of the "
                      "particles is relevant.")},
        ],
        answer=(
            "**Part (a).** Contact separation $r = 2R = 2 \\times 1.51 = "
            "3.02\\,\\text{fm}$ **(M1)**, so\n\n"
            "$$U = \\frac{1.44}{3.02} = 0.476\\,\\text{MeV} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** Setting $\\frac{3}{2}kT = 0.476$ MeV,\n\n"
            "$$T = \\frac{0.476}{1.5 \\times 8.62\\times10^{-11}} = "
            "3.68\\times10^{9}\\,\\text{K} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The ratio to the solar core temperature is\n\n"
            "$$\\frac{3.68\\times10^{9}}{1.5\\times10^{7}} = 245 "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (c).** The correct separation is the distance between "
            "centres, which for two touching spheres of radius $R$ is $2R$ "
            "and not $R$ **(M1)**. Using $r = R$ doubles the barrier to "
            "$0.952$ MeV **(A1)** and therefore doubles the estimated "
            "temperature to $7.4\\times10^{9}$ K, compounding the error "
            "rather than correcting it **(A1)**.\n\n"
            "**Part (d).** First, the energies are distributed: the "
            "Maxwell-Boltzmann distribution has a high-energy tail, and the "
            "reaction rate is dominated by the rare deuterons whose kinetic "
            "energy is far above the mean **(M1)**. Second, the particles "
            "need not go over the barrier at all; quantum tunnelling lets "
            "them through it, and the tunnelling probability rises steeply "
            "with energy, so the rate is weighted towards energies that are "
            "high but not equal to the barrier **(M1)**. The two effects "
            "combine into the Gamow peak, which sits far below the barrier "
            "height and far above the mean **(A1)**.\n\n"
            "**Part (e).** The mean describes the centre of a distribution "
            "and says nothing about its tail, and the reaction rate is an "
            "average over particles weighted by both the number of them and "
            "the tunnelling probability, not an average over energies "
            "**(M1)**. The relevant feature is the exponential tail of the "
            "Maxwell-Boltzmann distribution, $\\exp(-E/kT)$, multiplied by "
            "the tunnelling factor, which rises with $E$ **(A1)**. Their "
            "product has a maximum at an energy well below the barrier "
            "**(A1)**.\n\n"
            "It is worth adding that the naive estimate is not useless, it is "
            "a bound. It establishes that no particle climbs the barrier, "
            "which rules out the classical picture, and it does so without "
            "any knowledge of the tunnelling probability. The reason the Sun "
            "works is not that the estimate is slightly wrong but that it "
            "answers a different question: the estimate asks what a typical "
            "particle can do, and the reaction asks what the most favourable "
            "particle in the whole distribution can do, weighted by how "
            "favourable it is. Those are different questions, and the second "
            "one has an answer many orders of magnitude larger than the "
            "first."),
        markscheme_notes=(
            "**(a)** (M1) for $r = 2R = 3.02$ fm; (M1) for the substitution; "
            "(A1) for $0.476$ MeV. Accept $0.48$ MeV. A candidate who uses "
            "$r = R$ gets $0.95$ MeV and loses the first mark only, with the "
            "second and third retained if the arithmetic is right.\n\n"
            "**(b)** (M1) for setting $\\frac{3}{2}kT$ equal to the barrier; "
            "(A1) for $3.7\\times10^{9}$ K; (A1) for the ratio of about "
            "$250$. Accept $245$ or $2.5\\times10^{2}$. Condone a candidate "
            "who compares energies rather than temperatures, provided the "
            "ratio is stated.\n\n"
            "**(c)** One mark for the centre-to-centre distance $2R$, one "
            "for the doubled barrier $0.95$ MeV, one for stating that the "
            "temperature also doubles. Do not award the final mark to a "
            "candidate who says only that the answer is wrong.\n\n"
            "**(d)** One mark for the high-energy tail of the distribution, "
            "one for quantum tunnelling through the barrier, one for the "
            "combination into the Gamow peak or for noting that the rate is "
            "weighted towards energies below the barrier. A candidate who "
            "mentions only the tail, or only tunnelling, earns two of the "
            "three marks at most, because the question asks for two "
            "reasons.\n\n"
            "**(e)** One mark for the mean being the wrong statistic, one "
            "for the exponential tail, one for the product with the "
            "tunnelling factor having a maximum below the barrier. Accept "
            "an answer that names the Gamow peak here."),
        explanation=(
            "The Coulomb barrier is a genuine obstacle and the arithmetic "
            "that measures it is not in dispute. Two deuterons in contact "
            "have their centres $3.02$ fm apart, and the electrostatic "
            "potential energy at that separation is $1.44/3.02 = 0.476$ MeV. "
            "The strong force acts only over about a femtometre, so the "
            "deuterons must arrive at that separation with enough energy to "
            "climb the repulsive potential, or tunnel through it.\n\n"
            "The naive comparison then fails badly. Equating the mean "
            "thermal energy $\\frac{3}{2}kT$ with the barrier gives a "
            "temperature of $3.7 \\times 10^{9}$ K, whereas the core of the "
            "Sun sits at $1.5 \\times 10^{7}$ K, a factor of about $250$ "
            "cooler. The mean kinetic energy there is $1.3$ keV, which is "
            "$1/370$ of the barrier. Taken at face value this says the Sun "
            "cannot fuse hydrogen, which is false, so at least one of the "
            "steps must be misused.\n\n"
            "Two things rescue the estimate. The first is the shape of the "
            "energy distribution. The Maxwell-Boltzmann distribution falls "
            "exponentially but never reaches zero, so a small fraction of "
            "particles always carries an energy many times the mean. The "
            "second is that going over the barrier is not required. Quantum "
            "tunnelling gives a finite probability of crossing a barrier "
            "that is classically forbidden, and that probability increases "
            "very steeply with energy. The fusion rate is proportional to "
            "the product of the two: the number of particles at energy $E$ "
            "times the probability that they tunnel. The first factor falls "
            "with $E$ and the second rises, so the product peaks at an "
            "energy well below the barrier height and well above the mean. "
            "That peak is the Gamow peak, and it is the energy at which "
            "essentially all stellar fusion happens.\n\n"
            "The comparison with the mean is therefore not merely "
            "imprecise, it answers the wrong question. A reaction rate is "
            "not determined by the typical particle but by the rare "
            "favourable one, weighted by how favourable it is. This is a "
            "recurring structure in physics: activation energies, tunnelling "
            "rates and escape probabilities all depend on the tail of a "
            "distribution rather than on its centre, and an estimate built "
            "from the mean will routinely be wrong by orders of magnitude "
            "without any arithmetic error at all.\n\n"
            "The estimate is therefore best read as a bound rather than as a "
            "prediction. It says that fusion cannot proceed by particles "
            "climbing the barrier, which is true, and it rules out the "
            "classical picture without ruling out the reaction. The two "
            "effects that replace it are not small corrections to the "
            "arithmetic: the high-energy tail supplies particles far above "
            "the mean, tunnelling lets them through without reaching the "
            "barrier height at all, and the product of the two peaks at an "
            "energy of roughly a tenth of the barrier. That is why a star "
            "whose core sits two and a half orders of magnitude below the "
            "naive ignition temperature is nevertheless the brightest object "
            "in its neighbourhood, and why the same reasoning sets the "
            "minimum mass a body must have before it can fuse hydrogen at "
            "all."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The barrier estimate is standard "
            "stellar physics; the item is built around the failure of the "
            "mean-energy comparison and the geometry trap in part (c)."),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": (
                "Compute the barrier height at contact, equate it with "
                "$\\frac{3}{2}kT$, obtain a temperature of about "
                "$3.7\\times10^{9}$ K, and report that as the temperature "
                "required for deuterium fusion."),
            "failure_point": (
                "The estimate is not wrong in its arithmetic but in the "
                "quantity it compares. The reaction rate is an integral over "
                "the Maxwell-Boltzmann tail weighted by the tunnelling "
                "probability, and that integral peaks at an energy far below "
                "the barrier. A candidate who stops at the mean comparison "
                "concludes that the Sun's core cannot fuse hydrogen, which "
                "contradicts the observed luminosity, and has no account of "
                "why the conclusion is wrong."),
            "wrong_answer": (
                "A barrier of $0.95$ MeV from using $r = R$ instead of "
                "$r = 2R$, giving $7.4\\times10^{9}$ K; or a temperature of "
                "$5.5\\times10^{9}$ K from using $kT$ instead of "
                "$\\frac{3}{2}kT$; or the claim that the Sun's core "
                "temperature is sufficient because it is within an order of "
                "magnitude of the barrier, which it is not."),
        },
        verification={
            "solution_skeleton": [
                "form the deuteron radius from the cube root of its mass number",
                "double that radius for the contact separation and evaluate the potential energy",
                "equate the mean thermal energy with the barrier and solve for the temperature",
                "compare that temperature with the stated solar core temperature",
                "identify the centre-to-centre distance as the correct separation and the effect of the error",
                "name the distribution tail and the tunnelling probability as the two missing effects",
            ],
            "method": ("barrier from the stated constant and geometry; "
                       "temperatures from the stated Boltzmann constant; "
                       "cross-checked against the solar core value"),
            "assertions": [
                "approx(1.2*2**(1.0/3.0), 1.5119052598738478, 1e-15)",
                "approx(2*1.2*2**(1.0/3.0), 3.0238105197476957, 1e-15)",
                "approx(1.4399645/(2*1.2*2**(1.0/3.0)), 0.47620857543684636, "
                "1e-15)",
                "approx(1.4399645/(1.2*2**(1.0/3.0)), 0.9524171508736927, "
                "1e-15)",
                "approx(0.47620857543684636/(1.5*8.617333262e-11), "
                "3684114028.925022, 1e3)",
                "approx(0.47620857543684636/8.617333262e-11, "
                "5526171043.387533, 1e3)",
                "approx(0.9524171508736927/(1.5*8.617333262e-11), "
                "7368228057.850044, 1e3)",
                "approx(0.47620857543684636/(1.5e7*8.617333262e-11), "
                "368.4114028925022, 1e-9)",
                "approx(1.5e7*8.617333262e-11, 0.0012925999893, 1e-15)",
                "approx(0.47620857543684636/(1.5e7*8.617333262e-11)/245, "
                "1.5047, 1e-3)",
                "approx(0.47620857543684636/1.5/8.617333262e-11/1.5e7, "
                "245.6076019283348, 1e-9)",
            ],
        },
    )
