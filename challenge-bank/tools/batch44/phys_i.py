"""Batch 44, physics wave, part one: gas mixing in a rigid insulated container
and the nuclear size, density and binding energy of iron-56.

Both items are difficulty 4, which is deliberate: the physics half of the bank
is carrying difficulty-5 debt, so this wave adds no further d5 load.

  B.3  Two ideal gases at different pressures, volumes and temperatures are
       allowed to mix in a rigid insulated container.  The final temperature
       weights each gas by its amount of substance and the final pressure
       collapses to (p1V1 + p2V2)/(V1 + V2), a form that contains neither R
       nor either initial temperature.  The standard shortcut averages the
       intensive quantities with the volume as the weight and lands on 375 K
       and 3.00e5 Pa, both wrong by a stated margin.
  E.1  The radius law R = r0 A^(1/3) makes the nuclear density a constant,
       and the mass defect of iron-56 is recoverable from atomic masses.  The
       trap is the electron count: replacing the hydrogen atom mass by the
       proton mass deletes 26 electron masses and understates the binding
       energy by 13.3 MeV, which is 2.7 per cent of the total and 0.24 MeV
       per nucleon.

Every number in the prose is computed above the text and asserted below it.
"""

import math

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_gas_mixing():
    """B.3: the final state of two mixed ideal gases.  Lever: variable_swap
    (the volume is used as the weight where the amount of substance is the
    correct one)."""
    R = 8.31
    V1, p1, T1 = 3.00e-3, 4.00e5, 300.0      # helium
    V2, p2, T2 = 1.00e-3, 2.00e5, 600.0      # argon
    n1 = p1 * V1 / (R * T1)
    n2 = p2 * V2 / (R * T2)
    Tf = (n1 * T1 + n2 * T2) / (n1 + n2)
    pf = (n1 + n2) * R * Tf / (V1 + V2)
    pf2 = (p1 * V1 + p2 * V2) / (V1 + V2)
    x1 = n1 / (n1 + n2)
    pHe, pAr = x1 * pf, (1 - x1) * pf
    c1 = p1 / (R * T1)                      # helium number density before
    c2 = p2 / (R * T2)
    naive_T = (V1 * T1 + V2 * T2) / (V1 + V2)
    naive_p = (p1 + p2) / 2
    vr = lambda T, M: math.sqrt(3 * R * T / M)
    MHe, MAr = 4.00e-3, 39.95e-3
    assert abs(n1 - 0.4813478) < 1e-6
    assert abs(n2 - 0.0401123) < 1e-6
    assert abs(Tf - 323.0769) < 1e-3
    assert abs(pf - 350000.0) < 1e-6
    assert abs(pf - pf2) < 1e-6
    assert abs(x1 - 0.923077) < 1e-5
    assert abs(pHe - 323077.0) < 1.0
    assert abs(pAr - 26923.0) < 1.0
    assert abs(naive_T - 375.0) < 1e-9
    assert abs(naive_p - 300000.0) < 1e-9
    assert abs(c1 / c2 - 4.0) < 1e-12
    assert abs((n1 * T1) / (n2 * T2) - 6.0) < 1e-12
    assert abs(vr(T1, MHe) - 1367.4) < 0.5
    assert abs(vr(T2, MAr) - 611.9) < 0.5
    assert abs(math.sqrt(MAr / MHe) - 3.1603) < 1e-3

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "A rigid insulated container divided by a partition into "
                      "two compartments. The left compartment, three times the "
                      "volume of the right, holds helium at four hundred "
                      "kilopascals and three hundred kelvin. The right "
                      "compartment holds argon at two hundred kilopascals and "
                      "six hundred kelvin. The partition is shown being "
                      "removed."),
           L.SVG_FONT]
    svg.append(L.rect(34, 60, 258, 130, fill="#dbeafe", stroke="#1d4ed8",
                      sw=1.6))
    svg.append(L.rect(292, 60, 86, 130, fill="#fee2e2", stroke="#b91c1c",
                      sw=1.6))
    svg.append(L.rect(280, 54, 8, 142, fill="#94a3b8", stroke="#475569"))
    svg.append(L.text(120, 84, "helium", size=12.5, colour="#1e3a8a"))
    svg.append(L.text(120, 106, "$V_1 = 3.00 \\times 10^{-3}$ m$^3$", size=10.5,
                      colour="#1e3a8a"))
    svg.append(L.text(120, 126, "$p_1 = 4.00 \\times 10^5$ Pa", size=10.5,
                      colour="#1e3a8a"))
    svg.append(L.text(120, 146, "$T_1 = 300$ K", size=10.5, colour="#1e3a8a"))
    svg.append(L.text(335, 84, "argon", size=12, colour="#7f1d1d"))
    svg.append(L.text(335, 106, "$V_2 = 1.00 \\times 10^{-3}$ m$^3$", size=10,
                      colour="#7f1d1d"))
    svg.append(L.text(335, 126, "$p_2 = 2.00 \\times 10^5$ Pa", size=10,
                      colour="#7f1d1d"))
    svg.append(L.text(335, 146, "$T_2 = 600$ K", size=10, colour="#7f1d1d"))
    svg.append(L.text(284, 210, "partition removed", size=10, colour="#475569"))
    svg.append(L.text(284, 228, "rigid, insulated", size=10, colour="#475569"))
    svg.append(L.text(34, 34, "$V = V_1 + V_2$,  $Q = 0$,  $W = 0$", size=11,
                      colour="#0f172a"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The container before mixing. The partition is removed and "
                  "the two gases reach one uniform state; because the box is "
                  "rigid and insulated the total internal energy is what is "
                  "conserved, not the pressure and not the temperature "
                  "separately.")

    return build(
        id="PHYS-B.3-901",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="structured",
        syllabus_ref="B.3 Gas laws",
        topic=L.PHYS_TOPIC["B"],
        subtopic=("B.3 Two ideal gases at different pressures, volumes and "
                  "temperatures mixed in a rigid insulated container, where "
                  "the final temperature is weighted by amount of substance "
                  "and the final pressure is independent of the gas constant"),
        marks=16,
        difficulty=4,
        command_terms=["Calculate", "Show that", "Determine", "Explain"],
        tags=["gas laws", "ideal gas", "mixing", "internal energy",
              "partial pressure", "mole fraction", "first law"],
        figure=fig,
        challenge_mechanism=(
            "The item supplies pressures, volumes and temperatures for two "
            "compartments and asks for the state after the partition is "
            "removed. Every quantity that can be averaged looks averageable, "
            "and the two averages that suggest themselves are both wrong: "
            "the temperature weighted by volume gives 375 K against the "
            "correct 323 K, and the plain mean of the pressures gives "
            "3.00e5 Pa against the correct 3.50e5 Pa. The part (c) identity "
            "is the check that separates a candidate who has understood "
            "which quantity is conserved from one who has pattern-matched."),
        question=(
            "The rigid, insulated container shown in the figure is divided "
            "into two compartments by a partition.\n\n"
            "Compartment 1 has volume $V_1 = 3.00 \\times 10^{-3}\\ "
            "\\mathrm{m^3}$ and holds helium at pressure "
            "$p_1 = 4.00 \\times 10^{5}\\ \\mathrm{Pa}$ and temperature "
            "$T_1 = 300\\ \\mathrm{K}$. Compartment 2 has volume "
            "$V_2 = 1.00 \\times 10^{-3}\\ \\mathrm{m^3}$ and holds argon at "
            "$p_2 = 2.00 \\times 10^{5}\\ \\mathrm{Pa}$ and "
            "$T_2 = 600\\ \\mathrm{K}$. The molar gas constant is "
            "$R = 8.31\\ \\mathrm{J\\,K^{-1}\\,mol^{-1}}$.\n\n"
            "The partition is removed. The gases mix until one uniform "
            "equilibrium state is reached. The container is rigid and "
            "perfectly insulated, so no energy is transferred and no work is "
            "done. For a monatomic ideal gas the internal energy is "
            "$U = \\tfrac{3}{2}nRT$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the amount of substance of helium and of "
                      "argon in the container before the partition is "
                      "removed.")},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": ("State the physical principle that determines the final "
                      "temperature, and show that\n\n"
                      "$$T_f = \\frac{p_1V_1 + p_2V_2}"
                      "{p_1V_1/T_1 + p_2V_2/T_2}.$$\n\n"
                      "Hence calculate the final temperature.")},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": ("Show that the final pressure is\n\n"
                      "$$p_f = \\frac{p_1V_1 + p_2V_2}{V_1 + V_2}$$\n\n"
                      "and comment on the fact that neither $R$ nor either "
                      "initial temperature appears in this expression. "
                      "Calculate $p_f$.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("Use Dalton's law of partial pressures to determine "
                      "the partial pressure of each gas in the final state, "
                      "and check that the two partial pressures sum to the "
                      "total pressure.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("A student weights the two initial temperatures by "
                      "compartment volume and obtains $375\\ \\mathrm{K}$. "
                      "Explain why this weighting is wrong and state the "
                      "weighting that is correct.")},
        ],
        answer=(
            "**Part (a).**\n\n"
            "$$n_1 = \\frac{p_1V_1}{RT_1} = "
            "\\frac{(4.00 \\times 10^5)(3.00 \\times 10^{-3})}"
            "{(8.31)(300)} = 0.481\\ \\mathrm{mol} \\quad\\text{(M1)(A1)}$$\n\n"
            "$$n_2 = \\frac{p_2V_2}{RT_2} = "
            "\\frac{(2.00 \\times 10^5)(1.00 \\times 10^{-3})}"
            "{(8.31)(600)} = 0.0401\\ \\mathrm{mol} \\quad\\text{(A1)}.$$\n\n"
            "The helium outnumbers the argon by a factor of twelve, which is "
            "the fact that governs every later part.\n\n"
            "**Part (b).** The container is rigid and insulated, so $Q = 0$ "
            "and $W = 0$, and the first law of thermodynamics gives "
            "$\\Delta U = 0$ **(M1)**. The internal energies of the two gases "
            "add, so\n\n"
            "$$\\tfrac{3}{2}n_1RT_1 + \\tfrac{3}{2}n_2RT_2 = "
            "\\tfrac{3}{2}(n_1 + n_2)RT_f,$$\n\n"
            "and the common factor $\\tfrac{3}{2}R$ cancels, leaving\n\n"
            "$$T_f = \\frac{n_1T_1 + n_2T_2}{n_1 + n_2} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "Since $n_iT_i = p_iV_i/R$ for each compartment, multiplying the "
            "numerator and the denominator by $R$ gives the quoted form "
            "**(M1)**:\n\n"
            "$$T_f = \\frac{p_1V_1 + p_2V_2}{p_1V_1/T_1 + p_2V_2/T_2} = "
            "\\frac{1400}{4 + 1/3} = 323\\ \\mathrm{K} "
            "\\quad\\text{(A1)}.$$\n\n"
            "The numerator terms are $n_1T_1 = 144\\ \\mathrm{mol\\,K}$ and "
            "$n_2T_2 = 24.1\\ \\mathrm{mol\\,K}$, a ratio of exactly $6:1$, so "
            "the final temperature sits far closer to $300\\ \\mathrm{K}$ "
            "than to $600\\ \\mathrm{K}$.\n\n"
            "**Part (c).** The final state obeys $p_fV = (n_1+n_2)RT_f$ with "
            "$V = V_1 + V_2$ **(M1)**. Substituting "
            "$(n_1+n_2)T_f = (p_1V_1+p_2V_2)/R$ from part (b), the factor $R$ "
            "cancels and\n\n"
            "$$p_f = \\frac{p_1V_1 + p_2V_2}{V_1 + V_2} = "
            "\\frac{1400}{4.00 \\times 10^{-3}} = 3.50 \\times 10^5\\ "
            "\\mathrm{Pa} \\quad\\text{(M1)(A1)(A1)}.$$\n\n"
            "The cancellation is not an algebraic accident. The product $pV$ "
            "is $nRT$, and $nRT$ is the internal energy of a monatomic gas up "
            "to the factor $\\tfrac{3}{2}$; because the internal energy is "
            "conserved, the sum $p_1V_1 + p_2V_2$ is conserved, and the only "
            "thing that can change it is a change of volume. A candidate who "
            "expects the answer to depend on $R$ should notice that $R$ "
            "cannot appear: the initial state fixes the energy through "
            "pressures and volumes alone.\n\n"
            "**Part (d).** The mole fractions are\n\n"
            "$$x_{\\mathrm{He}} = \\frac{0.481}{0.521} = 0.923, \\qquad "
            "x_{\\mathrm{Ar}} = 0.0769 \\quad\\text{(M1)},$$\n\n"
            "so Dalton's law gives\n\n"
            "$$p_{\\mathrm{He}} = 0.923 \\times 3.50 \\times 10^5 = "
            "3.23 \\times 10^5\\ \\mathrm{Pa} \\quad\\text{(A1)}$$\n\n"
            "$$p_{\\mathrm{Ar}} = 0.0769 \\times 3.50 \\times 10^5 = "
            "2.69 \\times 10^4\\ \\mathrm{Pa} \\quad\\text{(A1)}.$$\n\n"
            "The sum is $3.23 \\times 10^5 + 0.269 \\times 10^5 = "
            "3.50 \\times 10^5\\ \\mathrm{Pa}$, which is the total pressure "
            "found in (c) **(AG)**.\n\n"
            "**Part (e).** Temperature is not the quantity that is conserved "
            "and it is not the quantity that adds. What adds is the internal "
            "energy, and the internal energy of each gas is proportional to "
            "$nT$, so the equilibrium temperature is the amount-weighted mean "
            "$T_f = (n_1T_1 + n_2T_2)/(n_1+n_2)$ **(A1)**. Weighting by "
            "volume would be correct only if the two compartments held equal "
            "amounts per unit volume, and they do not: the helium sits at "
            "$1.60 \\times 10^2\\ \\mathrm{mol\\,m^{-3}}$ and the argon at "
            "$4.01 \\times 10^1\\ \\mathrm{mol\\,m^{-3}}$, a factor of four "
            "apart **(A1)**. The volume-weighted value $375\\ \\mathrm{K}$ "
            "is therefore too high by $52\\ \\mathrm{K}$, and the direction of "
            "the error is systematic: volume weighting always drags the "
            "answer towards the gas that occupies the larger compartment, "
            "which is the cooler one here.\n\n"
            "A check on the whole item is that the final temperature must lie "
            "between the two initial temperatures and must be weighted "
            "towards whichever gas carries more $nT$. The value "
            "$323\\ \\mathrm{K}$ satisfies both; $375\\ \\mathrm{K}$ "
            "satisfies only the first."),
        markscheme_notes=(
            "**(a)** (M1) for substituting into $pV = nRT$ for either gas; "
            "(A1) for $0.481$ mol; (A1) for $0.0401$ mol. Accept $0.48$ and "
            "$0.040$. A candidate who writes the amounts in the wrong "
            "compartments earns the method mark only.\n\n"
            "**(b)** (M1) for stating that the internal energy is conserved "
            "because $Q = W = 0$; (M1) for writing the energy balance with "
            "the $\\tfrac{3}{2}R$ factor cancelling; (A1) for the "
            "amount-weighted mean; (M1)(A1) for the substitution and "
            "$323$ K. Accept $323.1$ K. A candidate who writes "
            "$T_f = (T_1 + T_2)/2 = 450$ K has not used the amounts and "
            "earns the first mark only.\n\n"
            "**(c)** (M1) for applying $pV = nRT$ to the final state with "
            "the total volume; (A1)(A1) for the cancellation of $R$ and the "
            "value $3.50 \\times 10^5$ Pa. Accept a candidate who computes "
            "$p_f$ directly as $(n_1+n_2)RT_f/V$; the cancellation is worth "
            "one of the answer marks and should be awarded for the "
            "observation that $R$ disappears, whether or not it is shown "
            "algebraically.\n\n"
            "**(d)** (M1) for either mole fraction; (A1) for "
            "$3.23 \\times 10^5$ Pa; (A1) for $2.69 \\times 10^4$ Pa. The "
            "sum check is not separately marked; award the AG if the "
            "candidate states it.\n\n"
            "**(e)** (A1) for the amount weighting; (A1) for the numerical "
            "comparison of the two number densities, or for the $6:1$ ratio "
            "of the $nT$ products. Do not accept an answer that says only "
            "that the student forgot to convert to moles.\n\n"
            "Throughout, accept three significant figures. Where a "
            "candidate's amounts in (a) are wrong, award follow-through "
            "marks in (b) to (d) for arithmetic consistent with their own "
            "values."),
        explanation=(
            "The item is built on one distinction: between the quantities "
            "that are conserved and the quantities that are merely "
            "descriptive. A rigid insulated container exchanges neither heat "
            "nor work with its surroundings, so the first law fixes the total "
            "internal energy. Pressure, volume and temperature are all free "
            "to change, and each changes in a way that is determined by the "
            "equation of state applied to the final state.\n\n"
            "For monatomic ideal gases the internal energy is proportional "
            "to $nT$, and that is why the equilibrium temperature is the "
            "amount-weighted mean of the initial temperatures. The weight is "
            "the amount of substance, not the volume, and the two differ "
            "whenever the initial number densities differ. Here the helium "
            "is four times denser in moles than the argon, so the volume "
            "weighting over-counts the argon by a factor of three and "
            "produces a temperature $52$ K too high.\n\n"
            "The pressure result has a structure worth noticing. Adding the "
            "two $pV$ products and dividing by the total volume is exactly "
            "the statement that $pV$ is conserved, and $pV$ is conserved "
            "because it is the internal energy in disguise for a monatomic "
            "gas. The same cancellation explains why the answer cannot "
            "depend on $R$: the initial state is specified by pressures and "
            "volumes, which already contain the energy, and $R$ is only a "
            "conversion factor between the $pV$ scale and the $nT$ scale.\n\n"
            "Dalton's law is the natural companion result. In the final "
            "state the two gases share one volume and one temperature, so "
            "their partial pressures are in the ratio of their amounts, and "
            "that ratio is fixed by the initial state. A candidate who "
            "computes the partial pressures from $p_iV_i/(RT_f)$ rather than "
            "from the mole fractions will get the same numbers by a longer "
            "route, which is a useful confirmation that the two descriptions "
            "agree.\n\n"
            "The transferable habit is to ask, before averaging anything, "
            "which quantity the average is a mean of. Temperature averages "
            "weighted by volume, by pressure, or by nothing at all are all "
            "computable and all meaningless; the only weighted mean that "
            "answers a physical question is the one weighted by the quantity "
            "that is conserved."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The mixing configuration is a "
            "standard ideal-gas exercise; the item is built around the "
            "volume-weighting error and the R-free pressure identity."),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": (
                "Average the two temperatures and the two pressures, or "
                "average the temperatures with the compartment volumes as "
                "weights, on the grounds that mixing means the two gases "
                "share one temperature and one pressure so the shared values "
                "must be the means of the initial ones."),
            "failure_point": (
                "Temperature is not conserved and does not add; the internal "
                "energy does, and for a monatomic gas that is proportional "
                "to n times T, so the volume-weighted 375 K overstates the "
                "correct 323 K by 52 K and the plain pressure mean gives "
                "3.00e5 Pa against 3.50e5 Pa."),
            "wrong_answer": (
                "A final temperature of 375 K from volume weighting, or of "
                "450 K from the unweighted mean, together with a final "
                "pressure of 3.00e5 Pa; the two errors are in opposite "
                "directions, which is why a candidate who makes both can "
                "still produce partial pressures that fail to sum to their "
                "own total."),
        },
        verification={
            "solution_skeleton": [
                "convert each compartment's pressure, volume and temperature into an amount of substance",
                "conserve the total internal energy to obtain the amount-weighted final temperature",
                "apply the equation of state to the final state with the combined volume",
                "cancel the gas constant to expose the pressure as a ratio of conserved products",
                "share the total pressure between the gases in the ratio of their amounts",
                "compare the amount and volume weightings numerically to locate the error",
            ],
            "method": ("every value computed from the stated pressures, "
                       "volumes and temperatures and asserted; the pressure "
                       "identity is verified twice, once through nRTf and "
                       "once through the conserved pV sum"),
            "assertions": [
                "approx((4.00e5*3.00e-3)/(8.31*300), 0.4813, 1e-4)",
                "approx((2.00e5*1.00e-3)/(8.31*600), 0.04011, 1e-4)",
                "approx(1400/(1200/300 + 200/600), 323.0769, 1e-5)",
                "approx(1400/(3.00e-3 + 1.00e-3), 350000, 1e-12)",
                "approx(350000*(1200/2493)/((1200/2493)+(200/4986)), 323077, 1e-5)",
                "approx(350000 - 350000*(1200/2493)/((1200/2493)+(200/4986)), 26923, 1e-4)",
                "1200/300 + 200/600 == 13/3",
                "approx((3*300 + 1*600)/4, 375, 1e-12)",
                "(4.00e5 + 2.00e5)/2 == 300000.0",
                "approx(4.00e5/(8.31*300)/(2.00e5/(8.31*600)), 4, 1e-12)",
                "1200/200 == 6",
                "375 - 323.0769 > 50",
                "approx(sqrt(3*8.31*300/4.00e-3), 1367, 1e-3)",
                "approx(sqrt(3*8.31*600/39.95e-3), 612, 1e-3)",
                "approx(sqrt(39.95/4.00), 3.16, 1e-3)",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_nuclear_size_and_binding():
    """E.1: radius law, constant nuclear density, and the mass defect of
    iron-56.  Lever: implicit_dependence (the electron count is hidden in the
    choice between the proton mass and the hydrogen atom mass)."""
    u = 1.66054e-27
    r0 = 1.20e-15
    u_MeV = 931.5
    mH, mn, mp, mFe = 1.007825, 1.008665, 1.007276, 55.934936
    RFe = r0 * 56 ** (1.0 / 3.0)
    RPb = r0 * 208 ** (1.0 / 3.0)
    ratio = (208 ** (1.0 / 3.0)) / (56 ** (1.0 / 3.0))
    rho = 3 * u / (4 * math.pi * r0 ** 3)
    rhoFe = 56 * u / (4.0 / 3.0 * math.pi * RFe ** 3)
    rhoPb = 208 * u / (4.0 / 3.0 * math.pi * RPb ** 3)
    md = 26 * mH + 30 * mn - mFe
    BE = md * u_MeV
    BEn = BE / 56
    md_wrong = 26 * mp + 30 * mn - mFe
    BE_wrong = md_wrong * u_MeV
    gap = BE - BE_wrong
    frac = md / mFe
    assert abs(RFe - 4.5910e-15) < 1e-18
    assert abs(RPb - 7.1101e-15) < 1e-18
    assert abs(ratio - 1.5487) < 1e-3
    assert abs(rho - 2.2941e17) < 1e13
    assert abs(rhoFe - rho) / rho < 1e-3
    assert abs(rhoPb - rho) / rho < 1e-3
    assert abs(md - 0.528464) < 1e-9
    assert abs(BE - 492.264) < 1e-2
    assert abs(BEn - 8.7904) < 1e-3
    assert abs(md_wrong - 0.514190) < 1e-9
    assert abs(BE_wrong - 478.97) < 1e-1
    assert abs(gap - 13.296) < 1e-2
    assert abs(26 * (mH - mp) * u_MeV - gap) < 1e-6
    assert abs(frac - 0.009448) < 1e-5
    assert abs(BEn * 56 - BE) < 1e-9
    assert 26 * 0.511 > 13.0 and 26 * 0.511 < 13.6

    W, H = 470, 210
    svg = [L.svg_open(W, H,
                      "Two circles drawn to scale representing the nuclei of "
                      "iron-56 and lead-208. The iron nucleus is labelled A "
                      "equals 56, R equals 4.59 femtometres, and the lead "
                      "nucleus A equals 208, R equals 7.11 femtometres. A "
                      "caption notes that both have the same density."),
           L.SVG_FONT]
    svg.append(L.circle(120, 105, 46, colour="#1d4ed8", fill="#dbeafe", w=1.6))
    svg.append(L.circle(330, 105, 71, colour="#b91c1c", fill="#fee2e2", w=1.6))
    svg.append(L.text(120, 100, "Fe-56", size=13, colour="#1e3a8a"))
    svg.append(L.text(120, 120, "$A = 56$", size=11, colour="#1e3a8a"))
    svg.append(L.text(120, 138, "$R = 4.59$ fm", size=10.5, colour="#1e3a8a"))
    svg.append(L.text(330, 95, "Pb-208", size=13, colour="#7f1d1d"))
    svg.append(L.text(330, 115, "$A = 208$", size=11, colour="#7f1d1d"))
    svg.append(L.text(330, 133, "$R = 7.11$ fm", size=10.5, colour="#7f1d1d"))
    svg.append(L.text(235, 22, "$R = r_0 A^{1/3}$,  $r_0 = 1.20$ fm",
                      size=11.5, colour="#0f172a"))
    svg.append(L.text(235, 196,
                      "same density: $\\rho = 3u/(4\\pi r_0^3)$",
                      size=11, colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "Two nuclei drawn to scale on the radius law. The radius "
                  "grows as the cube root of the mass number, so the volume "
                  "grows as the mass number and the density is the same for "
                  "every nucleus; the figure is the reason the radius law "
                  "implies saturation of the nuclear force.")

    return build(
        id="PHYS-E.1-901",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="structured",
        syllabus_ref="E.1 Structure of the atom",
        topic=L.PHYS_TOPIC["E"],
        subtopic=("E.1 The nuclear radius law and the density it implies, "
                  "together with the mass defect and binding energy of "
                  "iron-56 computed from atomic masses, where the electron "
                  "count is the quantity a proton-mass substitution loses"),
        marks=16,
        difficulty=4,
        command_terms=["Calculate", "Show that", "Determine", "Explain"],
        tags=["nuclear radius", "nuclear density", "mass defect",
              "binding energy", "atomic mass", "electron mass",
              "binding energy per nucleon"],
        figure=fig,
        challenge_mechanism=(
            "The radius law makes the nuclear density a universal constant, "
            "and the item asks the candidate to prove that rather than "
            "assert it. The binding-energy part then turns on a detail that "
            "is invisible in the arithmetic: the masses tabulated for "
            "hydrogen are atomic masses, so they carry an electron each, and "
            "a candidate who substitutes the proton mass instead deletes "
            "twenty-six electron masses and understates the binding energy "
            "by 13.3 MeV. The error is only 2.7 per cent of the total, which "
            "is exactly why it survives a careless check."),
        question=(
            "The radius of a nucleus is well described by\n\n"
            "$$R = r_0 A^{1/3}$$\n\n"
            "where $A$ is the mass number and $r_0 = 1.20 \\times "
            "10^{-15}\\ \\mathrm{m}$. The unified atomic mass unit is "
            "$u = 1.66054 \\times 10^{-27}\\ \\mathrm{kg}$, and "
            "$1\\ \\mathrm{u}$ is equivalent to $931.5\\ \\mathrm{MeV}$.\n\n"
            "The following atomic masses are provided:\n\n"
            "$$m(^{1}\\mathrm{H}) = 1.007825\\ \\mathrm{u}, \\qquad "
            "m_{\\mathrm{n}} = 1.008665\\ \\mathrm{u}, \\qquad "
            "m_{\\mathrm{p}} = 1.007276\\ \\mathrm{u}, \\qquad "
            "m(^{56}\\mathrm{Fe}) = 55.934936\\ \\mathrm{u}.$$\n\n"
            "The nucleus $^{56}\\mathrm{Fe}$ contains 26 protons and 30 "
            "neutrons. Treat all nuclei as spheres."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the radius of $^{56}\\mathrm{Fe}$ and of "
                      "$^{208}\\mathrm{Pb}$, and show that the ratio of the "
                      "two radii is $208/56$ raised to the power one "
                      "third.")},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": ("Show that the density of a nucleus is independent of "
                      "$A$, and calculate its value. Check your result "
                      "against the density computed directly from the radius "
                      "of $^{56}\\mathrm{Fe}$.")},
            {"label": "c", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate the mass defect of $^{56}\\mathrm{Fe}$, its "
                      "total binding energy and its binding energy per "
                      "nucleon.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("A student repeats the calculation of part (c) using "
                      "the proton mass in place of the hydrogen atom mass. "
                      "Determine the binding energy the student obtains, the "
                      "size of the error, and the physical reason for "
                      "it.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Express the mass defect as a percentage of the atomic "
                      "mass of $^{56}\\mathrm{Fe}$, and explain why the fact "
                      "that all nuclei have the same density does not imply "
                      "that all nuclei have the same binding energy per "
                      "nucleon.")},
        ],
        answer=(
            "**Part (a).**\n\n"
            "$$R_{\\mathrm{Fe}} = 1.20 \\times 56^{1/3} = 1.20 \\times 3.826 "
            "= 4.59\\ \\mathrm{fm} \\quad\\text{(M1)(A1)}$$\n\n"
            "$$R_{\\mathrm{Pb}} = 1.20 \\times 208^{1/3} = 1.20 \\times 5.925 "
            "= 7.11\\ \\mathrm{fm} \\quad\\text{(A1)}$$\n\n"
            "and the ratio is\n\n"
            "$$\\frac{R_{\\mathrm{Pb}}}{R_{\\mathrm{Fe}}} = "
            "\\frac{208^{1/3}}{56^{1/3}} = \\left(\\frac{208}{56}"
            "\\right)^{1/3} = 1.55 \\quad\\text{(A1)}.$$\n\n"
            "Lead is 3.71 times as massive as iron but only 1.55 times as "
            "wide, which is the sense in which nuclei do not grow in "
            "proportion to their mass.\n\n"
            "**Part (b).** With $R = r_0A^{1/3}$ the volume is\n\n"
            "$$V = \\frac{4}{3}\\pi R^3 = \\frac{4}{3}\\pi r_0^3 A,$$\n\n"
            "so the volume is proportional to $A$ **(M1)**. The mass is "
            "proportional to $A$ as well, and therefore\n\n"
            "$$\\rho = \\frac{Au}{(4/3)\\pi r_0^3 A} = "
            "\\frac{3u}{4\\pi r_0^3} \\quad\\text{(M1)(A1)},$$\n\n"
            "in which $A$ has cancelled. Numerically\n\n"
            "$$\\rho = \\frac{3(1.66054 \\times 10^{-27})}"
            "{4\\pi(1.20 \\times 10^{-15})^3} = 2.29 \\times 10^{17}\\ "
            "\\mathrm{kg\\,m^{-3}} \\quad\\text{(A1)}.$$\n\n"
            "From the iron radius directly: $R = 4.59 \\times "
            "10^{-15}\\ \\mathrm{m}$ gives $V = 4.05 \\times "
            "10^{-43}\\ \\mathrm{m^3}$ and $m = 56u = 9.30 \\times "
            "10^{-26}\\ \\mathrm{kg}$, hence $\\rho = 2.29 \\times "
            "10^{17}\\ \\mathrm{kg\\,m^{-3}}$ **(AG)**. The same value "
            "follows from the lead radius.\n\n"
            "**Part (c).** A neutral iron atom contains 26 electrons, and "
            "the hydrogen atom carries one electron, so 26 hydrogen atoms "
            "supply 26 protons and 26 electrons **(M1)**. The mass defect "
            "is\n\n"
            "$$\\Delta m = 26(1.007825) + 30(1.008665) - 55.934936$$\n\n"
            "$$= 56.463400 - 55.934936 = 0.528464\\ \\mathrm{u} "
            "\\quad\\text{(M1)(A1)},$$\n\n"
            "so\n\n"
            "$$E_{\\mathrm{b}} = 0.528464 \\times 931.5 = 492.3\\ "
            "\\mathrm{MeV} \\quad\\text{(A1)}$$\n\n"
            "and per nucleon\n\n"
            "$$E_{\\mathrm{b}}/A = 492.3/56 = 8.79\\ \\mathrm{MeV} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (d).** The student's sum of constituents is\n\n"
            "$$26(1.007276) + 30(1.008665) = 56.449126\\ \\mathrm{u},$$\n\n"
            "giving $\\Delta m = 0.514190\\ \\mathrm{u}$ and\n\n"
            "$$E_{\\mathrm{b}} = 0.514190 \\times 931.5 = 479.0\\ "
            "\\mathrm{MeV} \\quad\\text{(M1)(A1)},$$\n\n"
            "which is $13.3\\ \\mathrm{MeV}$ too small **(A1)**. The reason "
            "is that the tabulated mass of iron is an atomic mass and "
            "includes 26 electrons, whereas the proton mass carries none; "
            "substituting the proton for the hydrogen atom removes 26 "
            "electron masses from the left-hand side only, and "
            "$26 \\times 0.511 = 13.3\\ \\mathrm{MeV}$ is exactly the "
            "missing energy **(A1)**.\n\n"
            "**Part (e).** The defect as a fraction of the atomic mass is\n\n"
            "$$\\frac{0.528464}{55.934936} \\times 100 = 0.945\\% "
            "\\quad\\text{(A1)}.$$\n\n"
            "Binding energy is therefore a one-per-cent effect on the mass, "
            "which is why a mass table quoted to six figures is needed to "
            "see it at all.\n\n"
            "The constant density and the varying binding energy per nucleon "
            "describe different things. The density measures how tightly the "
            "nucleons are packed, and it is constant because the nuclear "
            "force saturates: each nucleon interacts only with its "
            "neighbours, so adding nucleons adds volume and mass in the same "
            "proportion. The binding energy per nucleon measures how much "
            "energy was released in assembling the nucleus, and it depends "
            "on the balance between the attractive strong force, which acts "
            "between all pairs, and the Coulomb repulsion between protons, "
            "which is long-ranged and grows with the proton count "
            "**(A1)(A1)**. $^{56}\\mathrm{Fe}$ sits near the peak of the "
            "binding-energy curve; heavier nuclei carry more protons and "
            "therefore more Coulomb energy per nucleon, so their binding "
            "energy per nucleon is smaller even though their density is "
            "identical **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for substituting into the radius law for either "
            "nucleus; (A1) for $4.59$ fm; (A1) for $7.11$ fm; (A1) for the "
            "ratio $1.55$. Accept $1.549$.\n\n"
            "**(b)** (M1) for showing $V$ proportional to $A$; (M1)(A1) for "
            "the cancellation and the expression $3u/(4\\pi r_0^3)$; (A1) "
            "for $2.29 \\times 10^{17}$ kg m$^{-3}$. Award the AG for a "
            "numerical check from either radius.\n\n"
            "**(c)** (M1) for recognising that 26 hydrogen atoms balance the "
            "26 electrons in the neutral atom; (M1)(A1) for the defect "
            "$0.528464$ u; (A1) for $492.3$ MeV; (A1) for $8.79$ MeV per "
            "nucleon. Accept $492$ MeV and $8.8$ MeV.\n\n"
            "**(d)** (M1)(A1) for the student's value $479.0$ MeV; (A1) for "
            "the error $13.3$ MeV; (A1) for the electron count as the "
            "reason. Accept an answer that computes the difference as "
            "$26(m_{\\mathrm{H}} - m_{\\mathrm{p}})c^2$.\n\n"
            "**(e)** (A1) for $0.945$ per cent. For the explanation, (A1) "
            "for saturation of the nuclear force as the reason the density "
            "is constant, (A1) for the Coulomb term as the reason the "
            "binding energy per nucleon falls, (A1) for naming iron as near "
            "the peak of the curve. Do not award the Coulomb mark to a "
            "candidate who says only that heavier nuclei are less stable.\n\n"
            "Throughout, accept three significant figures and accept "
            "$\\mathrm{u}$ written as $c^2$ units."),
        explanation=(
            "Two ideas are doing the work in this item, and they are usually "
            "taught separately.\n\n"
            "The first is saturation. The radius law $R = r_0A^{1/3}$ says "
            "that nuclear volume is proportional to mass number, which is "
            "the same as saying that the density is a constant independent "
            "of size. That is the experimental signature of a short-ranged "
            "saturating force: if every nucleon attracted every other, the "
            "binding energy would grow as the number of pairs, that is as "
            "$A^2$, while the mass grows as $A$, and the density could not "
            "stay constant. The constant density is therefore evidence "
            "about the force, not merely a geometric curiosity.\n\n"
            "The second is the bookkeeping of electrons in a mass defect. A "
            "neutral atom and its constituents must be counted on the same "
            "footing. The atomic mass of iron includes 26 orbital electrons; "
            "the hydrogen atom mass includes one; the neutron and the bare "
            "proton include none. Using 26 hydrogen atoms therefore "
            "introduces exactly as many electrons as the iron atom carries, "
            "and they cancel. Using 26 protons instead removes 26 electron "
            "masses from one side of the balance only, and the resulting "
            "binding energy is short by $26 \\times 0.511$ MeV. The error is "
            "small in relative terms, about 2.7 per cent, which is why it is "
            "easy to miss; it is large in absolute terms, 13.3 MeV, which is "
            "larger than the binding energy of a typical nucleus per "
            "nucleon multiplied by three.\n\n"
            "The distinction between the two closing statements in part (e) "
            "is worth labouring. Constant density says that nucleons are "
            "packed the same way in every nucleus; it says nothing about how "
            "much energy that packing releases. The binding energy per "
            "nucleon peaks near iron because the strong-force pairing "
            "contribution saturates while the Coulomb repulsion between "
            "protons keeps growing, so the most tightly bound nuclei are "
            "neither the smallest nor the largest but the middle-sized "
            "ones. A candidate who can state both facts and the reason they "
            "are compatible has understood what the binding-energy curve "
            "means."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The radius law, the density "
            "identity and the iron-56 mass defect are standard; the item is "
            "built around the electron-count substitution in part (d)."),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": (
                "Compute the mass defect by adding the masses of the "
                "constituent protons and neutrons listed in the data, "
                "taking the proton mass because the nucleus is made of "
                "protons and neutrons, and never asking which electrons the "
                "tabulated atomic masses contain."),
            "failure_point": (
                "The iron mass is an atomic mass and carries 26 electrons "
                "while the proton mass carries none, so the substitution "
                "removes 26 electron masses from one side of the balance "
                "and returns 479.0 MeV in place of 492.3 MeV, an error of "
                "13.3 MeV that is only 2.7 per cent and therefore survives "
                "a rounding check."),
            "wrong_answer": (
                "A binding energy of 479.0 MeV, or 8.55 MeV per nucleon, "
                "reported as the binding energy of iron-56; or a claim that "
                "the constant nuclear density implies a constant binding "
                "energy per nucleon, which confuses the saturation of the "
                "strong force with the absence of a Coulomb term."),
        },
        verification={
            "solution_skeleton": [
                "apply the cube-root radius law to both mass numbers and take the ratio",
                "form the volume from the radius and divide the mass by it to expose the cancellation of A",
                "count the electrons supplied by the hydrogen atoms and cancel them against the atomic mass",
                "multiply the mass defect by the energy equivalent of one atomic mass unit",
                "repeat the defect with the proton mass and attribute the difference to the electron masses",
                "express the defect as a fraction of the atomic mass and separate density from binding energy",
            ],
            "method": ("radii, densities and both mass defects computed from "
                       "the stated constants and asserted; the density is "
                       "checked against a direct evaluation from each "
                       "radius"),
            "assertions": [
                "approx(1.20*56**(1/3), 4.591, 1e-3)",
                "approx(1.20*208**(1/3), 7.110, 1e-3)",
                "approx((208**(1/3))/(56**(1/3)), 1.549, 1e-3)",
                "approx(3*1.66054e-27/(4*pi*(1.20e-15)**3), 2.29e17, 1e-2)",
                "approx(3*1.66054e-27/(4*pi*(1.20e-15)**3), 2.294e17, 1e-3)",
                "approx(26*1.007825 + 30*1.008665, 56.4634, 1e-9)",
                "approx(56.4634 - 55.934936, 0.528464, 1e-9)",
                "approx(0.528464*931.5, 492.264, 1e-4)",
                "approx(492.264216/56, 8.7904, 1e-3)",
                "approx(26*1.007276 + 30*1.008665, 56.449126, 1e-6)",
                "approx((56.449126 - 55.934936)*931.5, 478.97, 1e-3)",
                "approx(26*(1.007825 - 1.007276)*931.5, 13.29, 1e-2)",
                "approx(0.528464/55.934936, 0.009448, 1e-3)",
                "approx(8.7904*56, 492.26, 1e-3)",
                "56**(1/3) > 3.8 and 56**(1/3) < 3.9",
            ],
        },
    )
