"""Batch 35 — Physics HL Paper 2, third wave.

Three more thin nodes: E.4 fission (3 items in the bank), B.4 thermodynamics (5)
and E.3 radioactive decay (4).  Each is built around a bookkeeping or units habit
that is reliable everywhere except here:

  1. E.4  a fission mass defect in which the incident neutron must be counted on
     the reactant side, or the balance comes out negative
  2. B.4  a Carnot efficiency in which the temperatures are quoted in degrees
     Celsius and must be converted before the ratio is formed
  3. E.3  an effective half-life where decay constants add but half-lives do not
"""

import math

import lib as L

ITEMS = []

LN2 = math.log(2.0)
LN10 = math.log(10.0)


def tex(value, sig=3):
    return L.tex(value, sig)


def pl(value, sig=3):
    return L.pl(value, sig)


# ==========================================================================
# Item 7 — PHYS-E.4-802 · the incident neutron has to be on the left
# ==========================================================================
def it_fission_balance():
    m_u235, m_n = 235.04393, 1.008665
    m_ba141, m_kr92 = 140.91441, 91.92616
    m_initial = m_u235 + m_n
    m_final = m_ba141 + m_kr92 + 3 * m_n
    dm = m_initial - m_final
    dm_kg = dm * 1.661e-27
    e_mev = dm * 931.5
    e_j = e_mev * 1e6 * 1.602e-19
    dm_noinc = m_u235 - m_final
    e_noinc = dm_noinc * 931.5
    dm_none = m_u235 - (m_ba141 + m_kr92)
    e_none = dm_none * 931.5
    rate = 1.00e9 / e_j

    return L.build(
        id="PHYS-E.4-802",
        subject="Physics HL",
        syllabus_ref="E.4 (mass defect and binding energy; energy release in fission)",
        topic=L.PHYS_TOPIC["E"],
        subtopic="E.4 Fission",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=5,
        challenge_mechanism="The induced fission is initiated by a neutron that must appear on the "
                            "reactant side of the mass balance. Omitting it leaves more mass in the "
                            "products than in the reactants, so the 'energy released' comes out "
                            "negative — a result that is easy to produce and impossible to notice "
                            "unless the candidate is in the habit of checking the sign.",
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": "Subtract the masses of the two fragments from the mass of the uranium "
                          "nucleus, convert the difference to energy with 931.5 MeV per unified "
                          "atomic mass unit, and report the number.",
            "failure_point": "Fission here is induced: a neutron is absorbed first and three are "
                             "released. If the absorbed neutron is left out of the reactant total "
                             "the balance is short by 1.008665 u, and since the true defect is only "
                             "0.186 u the sign of the whole calculation inverts.",
            "wrong_answer": "A defect of minus 0.823 u and an energy release of minus 766 MeV, "
                            "which would mean the reaction absorbs energy and cannot sustain "
                            "itself; or, if the emitted neutrons are dropped as well, a defect of "
                            "2.20 u and 2050 MeV, which is an order of magnitude too large.",
        },
        command_terms=["State", "Determine", "Explain"],
        tags=["fission", "mass defect", "binding energy", "chain reaction"],
        question="A nucleus of uranium-235 absorbs a slow neutron and undergoes induced fission, "
                 "producing a barium-141 nucleus, a krypton-92 nucleus and three free neutrons. "
                 "The following rest masses are given in unified atomic mass units.\n\n"
                 "$^{235}_{92}$U: $235.04393$  ·  neutron: $1.008665$  ·  "
                 "$^{141}_{56}$Ba: $140.91441$  ·  $^{92}_{36}$Kr: $91.92616$\n\n"
                 "Take $1\\,\\text{u} = 931.5$ MeV $c^{-2}$ and $1\\,\\text{u} = 1.661 "
                 "\\times 10^{-27}$ kg.",
        parts=[
            {"label": "a", "marks": 2, "command_term": "State",
             "text": "State the number of neutrons on each side of the reaction, and hence confirm "
                     "that nucleon number is conserved."},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": "Determine the decrease in rest mass, in unified atomic mass units, for this "
                     "reaction."},
            {"label": "c", "marks": 2, "command_term": "Determine",
             "text": "Determine the energy released by this single fission event, in MeV."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "A student omits the incident neutron from the reactant side. Determine the "
                     "mass defect this gives, and explain why the result shows the omission cannot "
                     "be right."},
            {"label": "e", "marks": 3, "command_term": "Determine",
             "text": "Determine the number of fissions that must occur each second in a reactor "
                     "producing $1.00$ GW of thermal power, stating any assumption you make."},
        ],
        answer=(
            "(a) The reactant side carries one neutron alongside the uranium, and the product side "
            "carries three (A1). Nucleon number is therefore $235 + 1 = 236$ before and "
            "$141 + 92 + 3 = 236$ after, so it is conserved (A1). Proton number is conserved "
            "separately: $92$ before and $56 + 36 = 92$ after.\n\n"
            "(b) Summing each side, the initial rest mass is $235.04393 + 1.008665 = "
            + pl(m_initial, 9) + "$ u and the final rest mass is $140.91441 + 91.92616 + 3 \\times "
            "1.008665 = " + pl(m_final, 8) + "$ u (M1)(A1). The decrease is therefore\n"
            "$\\Delta m = " + pl(m_initial, 9) + " - " + pl(m_final, 8) + " = " + pl(dm, 6)
            + "$ u (A1).\n\n"
            "(c) Converting at $931.5$ MeV per unified atomic mass unit, "
            "$E = " + pl(dm, 6) + " \\times 931.5 = " + pl(e_mev) + "$ MeV (M1)(A1).\n"
            "That is the energy shared as kinetic energy among the fragments and neutrons, together "
            "with prompt gamma radiation, and it is roughly forty million times the energy released "
            "by burning a single atom of carbon. Almost all of it appears within a fraction of a "
            "nanosecond of the split.\n\n"
            "(d) Omitting the absorbed neutron gives $\\Delta m = 235.04393 - " + pl(m_final, 8)
            + " = " + pl(dm_noinc, 6) + "$ u (M1), and hence $E = " + pl(dm_noinc, 6)
            + " \\times 931.5 = " + pl(e_noinc) + "$ MeV (A1). The result is negative (A1): the "
            "products outweigh the supposed reactants, so the reaction would have to absorb energy "
            "rather than release it. A spontaneous fission that consumes energy cannot sustain a "
            "chain reaction, and it certainly cannot run a power station. The sign is the whole "
            "diagnostic.\n\n"
            "(e) One fission releases $E = " + pl(e_mev) + " \\times 10^{6} \\times "
            + tex(1.602e-19) + " = " + tex(e_j) + "$ J (M1). For a thermal power of $1.00$ GW the "
            "rate required is\n"
            "$N = \\frac{P}{E} = \\frac{" + tex(1.00e9) + "}{" + tex(e_j) + "} = " + tex(rate)
            + "$ s$^{-1}$ (M1)(A1).\n"
            "The assumption is that every joule of the fission energy appears as heat in the core "
            "and that no energy is carried away by neutrinos, which in a real reactor remove about "
            "five per cent of the total."
        ),
        markscheme_notes=(
            "(a) One mark for the counts and one for the conservation statement. A candidate who "
            "writes the reaction as spontaneous, with no incident neutron, cannot earn either and "
            "should be watched through the later parts, since their defect will be wrong by "
            "construction.\n"
            "(b) Award (M1) for forming both totals rather than a single difference. Follow through "
            "their arithmetic, but only if the totals were formed from the printed masses; a defect "
            "obtained by subtracting individual masses in the wrong order earns nothing. Accept "
            "$0.186$ u and $0.1860$ u.\n"
            "(c) Straightforward conversion. Award the mark for the conversion even if their defect "
            "from (b) is wrong, provided the conversion itself is set up correctly.\n"
            "(d) All three marks can be earned. The first is for the arithmetic, the second for the "
            "negative energy, and the third for the physical reading of it. Candidates who obtain "
            "the right negative number but say only 'the answer is wrong' have not earned the "
            "third; they must say what a negative release means. Accept a candidate who instead "
            "points out that the products now exceed the reactants, since that is the same "
            "observation made one step earlier.\n"
            "(e) The (M1) is for converting MeV to joules, which is where most marks are lost in "
            "questions of this kind. The assumption mark is for stating that all the fission energy "
            "is recovered as heat; accept a candidate who instead allows for neutrino losses and "
            "adjusts the rate upwards accordingly, provided they say so."
        ),
        explanation=(
            "The interesting thing about this calculation is how little room there is for error. "
            "The true defect is $" + pl(dm, 4) + "$ u, and the neutron the student forgets carries "
            "$1.008665$ u — more than five times as much. So the omission does not perturb the "
            "answer, it dominates it, and the domination is visible as a sign change rather than as "
            "a small discrepancy. A calculation whose error shows up as a wrong sign is a gift to "
            "anyone who checks, which is why the item is really about the habit of checking.\n"
            "There is a second trap that the item leaves open deliberately: dropping the three "
            "emitted neutrons as well. That gives $\\Delta m = " + pl(dm_none, 4) + "$ u and "
            "$" + pl(e_none) + "$ MeV, which is not obviously absurd in the way a negative number "
            "is, and is about twelve times the true value. A student who makes that mistake will "
            "report a plausible-looking figure and never know. This is worth raising in class, "
            "because it shows that a sanity check which only looks for impossible signs is not "
            "enough: the check has to be against a known scale. Typical fission releases cluster "
            "near $200$ MeV, so an answer in the thousands should prompt a second look even though "
            "nothing about it is formally impossible.\n"
            "The reactor figure in part (e) is the one that makes the energy concrete. "
            "$" + tex(rate) + "$ fissions per second sounds unimaginable, but the mass of uranium "
            "involved is not: at $235$ g per mole it is a few kilograms per day of actual fuel "
            "consumed. That contrast — an absurd counting rate against a modest mass — is the "
            "reason fission was worth engineering, and it is worth stating out loud."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the E.4 bullet on fission and mass defect, "
                                  "using the standard textbook U-235 / Ba-141 / Kr-92 channel so "
                                  "the masses are real values rather than invented ones.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Mass balance formed from the four printed rest masses; energy converted at "
                      "931.5 MeV per u and then to joules. The reactor rate is cross-checked by "
                      "dividing the power by the energy per fission computed in joules.",
            "assertions": [
                "approx(235.04393 + 1.008665, %r, 1e-9)" % m_initial,
                "approx(140.91441 + 91.92616 + 3 * 1.008665, %r, 1e-9)" % m_final,
                "approx(%r - %r, %r, 1e-9)" % (m_initial, m_final, dm),
                "approx(%r * 1.661e-27, %r, 1e-9)" % (dm, dm_kg),
                "approx(%r * 931.5, %r, 1e-9)" % (dm, e_mev),
                "approx(%r * 1e6 * 1.602e-19, %r, 1e-9)" % (e_mev, e_j),
                "approx(235.04393 - %r, %r, 1e-9)" % (m_final, dm_noinc),
                "approx(%r * 931.5, %r, 1e-9)" % (dm_noinc, e_noinc),
                "approx(235.04393 - (140.91441 + 91.92616), %r, 1e-9)" % dm_none,
                "approx(%r * 931.5, %r, 1e-9)" % (dm_none, e_none),
                "approx(1.00e9 / %r, %r, 1e-9)" % (e_j, rate),
            ],
            "solution_skeleton": [
                "count the neutrons on both sides and confirm nucleon number",
                "form both mass totals and take the difference",
                "convert the defect to MeV at 931.5 MeV per u",
                "redo the balance without the incident neutron and read the sign",
                "convert to joules and divide the reactor power by it",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_fission_balance())


# ==========================================================================
# Item 8 — PHYS-B.4-802 · Carnot efficiency needs kelvin, not degrees Celsius
# ==========================================================================
def it_carnot_celsius():
    th_c, tc_c = 327.0, 27.0
    th, tc = th_c + 273.15, tc_c + 273.15
    eta = 1.0 - tc / th
    eta_naive = 1.0 - tc_c / th_c
    err = (eta_naive - eta) / eta * 100.0
    qh, qc = 1.20e6, 0.66e6
    work = qh - qc
    eta_actual = work / qh
    ratio = eta / eta_actual

    return L.build(
        id="PHYS-B.4-802",
        subject="Physics HL",
        syllabus_ref="B.4 (the second law; Carnot efficiency and the absolute temperature scale)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.4 Thermodynamics",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=12,
        difficulty=4,
        challenge_mechanism="Both reservoir temperatures are quoted in degrees Celsius, and the "
                            "Carnot ratio is a ratio of absolute temperatures. Forming it with the "
                            "numbers as printed gives an efficiency of 91.7 per cent against a true "
                            "50.0 per cent — an error so large that any candidate who asks whether "
                            "the answer is plausible will catch it.",
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": "Substitute the two printed temperatures straight into "
                          "one minus T-cold over T-hot and evaluate.",
            "failure_point": "The efficiency is a ratio of absolute temperatures because it comes "
                             "from the ratio of heats exchanged by a reversible engine, and those "
                             "heats are proportional to kelvin temperatures. Degrees Celsius share "
                             "a zero with nothing physical, so the ratio is meaningless in them.",
            "wrong_answer": "A maximum efficiency of 91.7 per cent for an engine running between "
                            "327 and 27 degrees Celsius, which is nearly double the true 50.0 per "
                            "cent and would license a design that no second law permits.",
        },
        command_terms=["State", "Determine", "Explain"],
        tags=["Carnot cycle", "absolute temperature", "efficiency", "second law"],
        question="A proposed heat engine is to operate between a hot reservoir at $327$ "
                 "$^{\\circ}$C and a cold reservoir at $27$ $^{\\circ}$C. An engineer sketches the "
                 "design and quotes a maximum possible efficiency for it.",
        parts=[
            {"label": "a", "marks": 2, "command_term": "State",
             "text": "State the temperature of each reservoir in kelvin."},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": "Determine the maximum efficiency that any heat engine could achieve between "
                     "these two reservoirs."},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": "The engineer forms the ratio using the temperatures in degrees Celsius and "
                     "obtains a much larger efficiency. Determine the value obtained, and explain "
                     "why it cannot be correct."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "In a working prototype the engine takes $1.20$ MJ from the hot reservoir and "
                     "rejects $0.66$ MJ to the cold reservoir in each cycle. Determine its actual "
                     "efficiency and state, with a reason, whether the prototype is physically "
                     "possible."},
        ],
        answer=(
            "(a) Adding $273.15$ to each, $T_{H} = 327 + 273.15 = " + pl(th, 5) + "$ K and "
            "$T_{C} = 27 + 273.15 = " + pl(tc, 5) + "$ K (A1)(A1).\n\n"
            "(b) For a reversible engine the heats exchanged are in the ratio of the absolute "
            "temperatures, so the limiting efficiency is $\\eta = 1 - \\frac{T_C}{T_H}$ (M1)\n"
            "$= 1 - \\frac{" + pl(tc, 5) + "}{" + pl(th, 5) + "}$ (A1) $= " + pl(eta, 3)
            + "$, or $" + pl(eta * 100, 3) + "\\%$ (A1).\n"
            "It is worth being explicit about what this number is a limit on. No engine of any "
            "design, however clever, can convert more than half of the heat it takes from the hot "
            "reservoir into work while rejecting the rest at $" + pl(tc, 4) + "$ K. The figure is "
            "a ceiling set by the two temperatures and by nothing else: it does not depend on the "
            "working substance, on the geometry of the engine, or on how carefully it is built.\n\n"
            "(c) Using the Celsius values directly gives $1 - \\frac{27}{327} = " + pl(eta_naive, 4)
            + "$, or $" + pl(eta_naive * 100, 3) + "\\%$ (M1). That is larger than the true value "
            "by $\\frac{" + pl(eta_naive, 4) + " - " + pl(eta, 4) + "}{" + pl(eta, 4)
            + "} \\times 100 = " + pl(err, 3) + "\\%$ (A1).\n"
            "It cannot be right for two reasons. Efficiency is a ratio of two heats, and for a "
            "reversible engine those heats stand in the ratio of the absolute temperatures; the "
            "Celsius scale puts its zero at the freezing point of water, which has no thermodynamic "
            "significance, so a ratio taken in it is a ratio of two arbitrary offsets (A1).\n\n"
            "(d) The work delivered is the difference of the two heats, $W = Q_H - Q_C = "
            + tex(qh) + " - " + tex(qc) + " = " + tex(work) + "$ J (M1), so the actual efficiency "
            "is $\\eta = \\frac{W}{Q_H} = \\frac{" + tex(work) + "}{" + tex(qh) + "} = "
            + pl(eta_actual, 3) + "$ (M1), or $" + pl(eta_actual * 100, 3) + "\\%$ (A1).\n"
            "Since $" + pl(eta_actual, 3) + " < " + pl(eta, 3) + "$ the prototype is below the "
            "Carnot limit and is therefore possible in principle (A1); a real engine would sit "
            "lower still, because friction, finite-rate heat transfer and turbulence all destroy "
            "reversibility. The second law sets the ceiling at $" + pl(eta, 3)
            + "$ and leaves the whole range beneath it available, which is why the engineering "
            "problem is to approach the limit rather than to exceed it. The margin here is "
            "$\\frac{" + pl(eta, 3) + "}{" + pl(eta_actual, 3) + "} = " + pl(ratio, 3)
            + "$, so the prototype achieves about $" + pl(eta_actual / eta * 100, 3)
            + "\\%$ of what is thermodynamically available to it."
        ),
        markscheme_notes=(
            "(a) Award one mark per conversion. Accept $600$ K and $300$ K from candidates using "
            "$273$ rather than $273.15$; do not penalise the choice. A candidate who writes the "
            "Celsius values again has not answered the question.\n"
            "(b) Award (M1) for stating the Carnot expression, even if the substitution that "
            "follows is wrong; the expression is most of the physics here. Follow through their "
            "kelvin temperatures from (a). Accept $0.500$ and $50.0\\%$.\n"
            "(c) The first mark is arithmetic and the second is conceptual. For the conceptual "
            "mark, credit any answer that identifies the zero of the Celsius scale as arbitrary; "
            "do not credit 'you must always use kelvin' given as a rule with no reason. Candidates "
            "who simply assert that the efficiency is too large to be believable have made a good "
            "observation but have not explained it, and earn the arithmetic mark only.\n"
            "(d) Award (M1) for forming the work as the difference of the heats and (M1) for the "
            "ratio. The final mark requires the comparison against the Carnot value from (b), and "
            "the reason must be stated: an efficiency above the Carnot limit is forbidden by the "
            "second law, one below it is not. A candidate who answers only 'yes' or 'no' without "
            "the comparison loses that mark."
        ),
        explanation=(
            "Numbers were chosen so that the two temperature scales give pleasing round values in "
            "kelvin and disagree spectacularly in Celsius. $327$ degrees and $27$ degrees become "
            "$600$ K and $300$ K, and the Carnot ratio is exactly one half. In Celsius the same "
            "ratio is $27/327$, which is about a twelfth, giving an efficiency near ninety-two per "
            "cent. The gap between the two answers is not a rounding issue, and it is the kind of "
            "gap that a moment's reflection ought to expose: a steam engine running between boiling "
            "water and a warm room that converts ninety-two per cent of its heat into work would be "
            "worth more than every power station on Earth.\n"
            "Why ratios of temperature have to be absolute is worth arguing properly rather than "
            "asserting. The Carnot efficiency is $1 - Q_C/Q_H$, and what the reversible argument "
            "establishes is that $Q_C/Q_H = T_C/T_H$. That is a statement about the heats, and it "
            "is the heats that are physical. Any temperature scale is free to choose its zero, but "
            "the ratio of two heats is not free to follow that choice; only the scale whose zero "
            "coincides with the absence of thermal energy makes the ratio come out right.\n"
            "The final part is there to stop the item ending on a negative. Having spent three "
            "parts on an impossible efficiency, the candidate is asked to check a real one against "
            "the limit they have just computed, and the answer is that the prototype is fine. That "
            "is what the second law actually says in practice: it forbids the top of the range and "
            "says nothing at all about the rest of it."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the B.4 bullet on the second law and "
                                  "Carnot efficiency, with reservoir temperatures chosen so the "
                                  "kelvin ratio is exact and the Celsius ratio is badly wrong.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Temperatures converted by adding 273.15; efficiency formed from the absolute "
                      "ratio. The Celsius route is computed separately and the discrepancy formed. "
                      "The prototype efficiency is cross-checked as 1 - Qc/Qh.",
            "assertions": [
                "approx(327.0 + 273.15, %r, 1e-9)" % th,
                "approx(27.0 + 273.15, %r, 1e-9)" % tc,
                "approx(1 - %r / %r, %r, 1e-9)" % (tc, th, eta),
                "approx(1 - 27.0 / 327.0, %r, 1e-9)" % eta_naive,
                "approx((%r - %r) / %r * 100, %r, 1e-9)" % (eta_naive, eta, eta, err),
                "approx(1.20e6 - 0.66e6, %r, 1e-9)" % work,
                "approx(%r / 1.20e6, %r, 1e-9)" % (work, eta_actual),
                "approx(1 - 0.66e6 / 1.20e6, %r, 1e-9)" % eta_actual,
                "approx(%r / %r, %r, 1e-9)" % (eta, eta_actual, ratio),
            ],
            "solution_skeleton": [
                "convert both reservoir temperatures to kelvin",
                "form the Carnot ratio from the absolute temperatures",
                "redo the ratio in Celsius and compare",
                "form the prototype work as the difference of heats and test it against the limit",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_carnot_celsius())


# ==========================================================================
# Item 9 — PHYS-E.3-802 · decay constants add, half-lives do not
# ==========================================================================
def it_effective_half_life():
    tp, tb = 8.0, 12.0
    lp, lb = LN2 / tp, LN2 / tb
    leff = lp + lb
    teff = LN2 / leff
    teff_closed = tp * tb / (tp + tb)
    t_naive = (tp + tb) / 2.0
    err = (t_naive - teff) / teff * 100.0
    t10 = LN10 / leff

    def decay_fig():
        w, ht = 470, 290
        x0, y0, x1, y1 = 58, 34, 424, 232
        body = [L.svg_open(w, ht, "Three decay curves on the same axes. Physical decay alone has a "
                                  "half-life of eight days, biological clearance alone has a "
                                  "half-life of twelve days, and the combined curve falls fastest "
                                  "with an effective half-life of four point eight days, which is "
                                  "shorter than either.")]
        body.append(L.SVG_FONT)
        for p in range(0, 11, 2):
            yy = y1 - (y1 - y0) * p / 10.0
            body.append(L.line(x0, yy, x1, yy, colour="#e2e8f0"))
            body.append(L.text(x0 - 8, yy + 3.5, "%d" % (p * 10), anchor="end"))
        for k in range(6):
            xx = x0 + (x1 - x0) * k / 5.0
            body.append(L.line(xx, y0, xx, y1, colour="#e2e8f0"))
            body.append(L.text(xx, 250, "%d" % (k * 4)))
        body.append(L.axes(x0, y0, x1, y1))
        for lam, col, dash in ((lp, "#2563eb", ""), (lb, "#0f766e", "6 4"),
                               (leff, "#dc2626", "")):
            pts = [(k / 200.0 * 20.0, math.exp(-lam * k / 200.0 * 20.0))
                   for k in range(201)]
            body.append(L.series(pts, x0, y1, (x1 - x0) / 20.0, -(y1 - y0),
                                 colour=col, dash=dash))
        body.append(L.text(x0 + 150, 62, "physical only, $T_p = 8.0$ d", colour="#2563eb"))
        body.append(L.text(x0 + 150, 84, "biological only, $T_b = 12.0$ d", colour="#0f766e"))
        body.append(L.text(x0 + 150, 106, "combined, $T_{eff} = 4.80$ d", colour="#dc2626"))
        body.append(L.text((x0 + x1) / 2, 272, "$t$ / days"))
        body.append(L.text(18, 130, "fraction", anchor="end"))
        body.append(L.text(18, 143, "remaining", anchor="end"))
        body.append(L.close())
        return "".join(body)

    return L.build(
        id="PHYS-E.3-802",
        subject="Physics HL",
        syllabus_ref="E.3 (exponential decay; decay constant and half-life; combined removal "
                     "processes)",
        topic=L.PHYS_TOPIC["E"],
        subtopic="E.3 Radioactive decay",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=5,
        challenge_mechanism="Two independent removal processes act at once, and what adds is the "
                            "decay constants, not the half-lives. The reflex is to average the two "
                            "half-lives, which gives ten days against a true 4.80 days — a "
                            "quantity that is longer than either process acting alone and therefore "
                            "cannot possibly be right.",
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": "Take the two half-lives as quantities of the same kind, average them, "
                          "and report an effective half-life of ten days.",
            "failure_point": "The amount remaining is governed by a single exponential whose "
                             "constant is the sum of the two rates. Half-lives are reciprocals of "
                             "rates, so they combine harmonically: the effective half-life is "
                             "shorter than either, because two removal routes working together must "
                             "clear the sample faster than either alone.",
            "wrong_answer": "An effective half-life of 10.0 days, longer than both contributing "
                            "half-lives, which would mean that adding a second removal route slows "
                            "the first one down.",
        },
        command_terms=["Determine", "Show that", "Explain", "Comment"],
        tags=["radioactive decay", "effective half-life", "decay constant", "medical physics"],
        figure={"type": "svg", "content": decay_fig(),
                "caption": "The amount remaining under each process separately and under both "
                           "together. The combined curve is steeper than either of its components."},
        question="A radioactive tracer is administered to a patient. It is removed from the body by "
                 "two independent processes acting at the same time: the nuclei decay with a "
                 "physical half-life of $T_p = 8.0$ days, and the tracer is cleared by normal "
                 "metabolism with a biological half-life of $T_b = 12.0$ days. Both are exponential "
                 "processes.",
        parts=[
            {"label": "a", "marks": 2, "command_term": "Determine",
             "text": "Determine the decay constant for each process, in day$^{-1}$."},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": "Show that when both processes act together the effective decay constant is "
                     "the sum of the two, and determine the effective half-life."},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": "A technician averages the two half-lives and obtains $10.0$ days. Explain why "
                     "this cannot be correct, and determine the percentage error."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the time taken for the amount of tracer in the body to fall to "
                     "$10\\%$ of its initial value."},
            {"label": "e", "marks": 2, "command_term": "Comment",
             "text": "Comment on why the effective half-life is shorter than either half-life "
                     "taken alone, and what this means for how long the patient remains active."},
        ],
        answer=(
            "(a) The decay constant and half-life are related by $\\lambda = \\frac{\\ln 2}{T}$, so "
            "$\\lambda_p = \\frac{\\ln 2}{8.0} = " + pl(lp, 4) + "$ day$^{-1}$ (A1) and "
            "$\\lambda_b = \\frac{\\ln 2}{12.0} = " + pl(lb, 4) + "$ day$^{-1}$ (A1).\n\n"
            "(b) Each process removes a fraction $\\lambda\\,\\mathrm{d}t$ of what is present in "
            "time $\\mathrm{d}t$, so together they remove $(\\lambda_p + \\lambda_b)\\mathrm{d}t$ "
            "and $\\frac{\\mathrm{d}N}{\\mathrm{d}t} = -(\\lambda_p + \\lambda_b)N$ (M1). The "
            "effective constant is therefore $\\lambda_{eff} = " + pl(lp, 4) + " + " + pl(lb, 4)
            + " = " + pl(leff, 4) + "$ day$^{-1}$ (A1), giving\n"
            "$T_{eff} = \\frac{\\ln 2}{\\lambda_{eff}} = \\frac{\\ln 2}{" + pl(leff, 4) + "} = "
            + pl(teff, 3) + "$ days (A1).\n\n"
            "(c) The average of $8.0$ d and $12.0$ d is $10.0$ d, which is longer than the slower "
            "of the two processes on its own (A1). Adding a second route by which the tracer leaves "
            "the body cannot make it leave more slowly, so any answer greater than $8.0$ d is "
            "impossible (A1). The percentage error is $\\frac{10.0 - " + pl(teff, 3) + "}{"
            + pl(teff, 3) + "} \\times 100 = " + pl(err, 3) + "\\%$ (A1).\n\n"
            "(d) With $N = 0.10\\,N_0$ the exponential law gives $0.10 = e^{-\\lambda_{eff} t}$, so "
            "$t = \\frac{\\ln 10}{\\lambda_{eff}}$ (M1)\n"
            "$= \\frac{" + pl(LN10, 4) + "}{" + pl(leff, 4) + "} = " + pl(t10, 4) + "$ days (M1)"
            "(A1).\n"
            "That is a little over three effective half-lives, which is the quick check: three "
            "half-lives would leave an eighth of the original, so a tenth must be reached a little "
            "after the third, and $3 \\times " + pl(teff, 3) + " = " + pl(3 * teff, 3)
            + "$ days sits just below the computed value as it should.\n\n"
            "(e) Each process removes a share of whatever is present, and the shares add: two "
            "routes working together clear more per day than either does alone, so the effective "
            "half-life must be shorter than both (A1). The consequence for the patient is "
            "reassuring — the activity falls to a tenth of its initial value in about "
            "$" + pl(t10, 3) + "$ days, which is sooner than either the physical or the biological "
            "figure taken by itself would suggest, and sooner than a technician using the averaged "
            "value would expect (A1)."
        ),
        markscheme_notes=(
            "(a) One mark each. Accept values rounded to three significant figures, and follow "
            "through a candidate who uses $0.693$ for $\\ln 2$ throughout.\n"
            "(b) The first mark is for the differential argument, and it is the mark most often "
            "lost: a candidate who simply writes $\\lambda_{eff} = \\lambda_p + \\lambda_b$ from "
            "memory earns nothing for method. Accept a candidate who argues from the product of two "
            "survival factors, $e^{-\\lambda_p t}\\,e^{-\\lambda_b t} = "
            "e^{-(\\lambda_p + \\lambda_b)t}$, which is an equally good route to the same place.\n"
            "(c) The conceptual mark must be a physical argument, not a restatement. 'Half-lives do "
            "not add' is a rule; 'a second removal route cannot slow the first down' is a reason. "
            "Candidates who give only the rule earn the arithmetic marks but not this one.\n"
            "(d) Award (M1) for setting up the exponential with $0.10$ and (M1) for the "
            "logarithmic rearrangement. Follow through their effective constant from (b), including "
            "a candidate who averaged in (c) and carried it forward, since the algebra is what is "
            "being tested.\n"
            "(e) Both marks are conceptual and neither requires a number. The second mark is for "
            "the implication for the patient; a candidate who notes the activity falls faster than "
            "naively expected earns it, whether or not they quote the ten per cent figure."
        ),
        explanation=(
            "The arithmetic trap here is that half-lives look like the more natural quantity and "
            "are the ones printed in the question, but they are reciprocals. Rates add when two "
            "independent processes compete for the same population; the times associated with those "
            "rates combine like resistances in parallel, which is to say harmonically. So "
            "$T_{eff} = \\frac{T_p T_b}{T_p + T_b} = \\frac{96}{20} = 4.80$ days, and the identity "
            "is worth showing because it makes the structure visible: the answer is built from a "
            "product over a sum, which is the signature of a harmonic combination and not of an "
            "average.\n"
            "What makes the mistake inexcusable rather than merely wrong is the direction of the "
            "error. Averaging gives ten days, which is longer than eight days, and eight days is "
            "what the sample would take if the biological clearance were switched off entirely. A "
            "candidate who pauses to ask whether adding a removal route can slow removal down has "
            "the answer immediately. That is the habit this item is built to reward, and it is the "
            "same habit that catches the negative mass defect in the fission item and the "
            "superluminal electron in the relativity one.\n"
            "The medical framing is not decoration. Effective half-life is the quantity that "
            "actually governs dose in nuclear medicine, and it is routinely quoted as a single "
            "number alongside the two that produce it. A clinician who averaged rather than "
            "combined would tell a patient they remain active for twice as long as they do, which "
            "in a therapy context rather than a diagnostic one is the difference between a correct "
            "and an incorrect isolation period."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the E.3 bullet on exponential decay, "
                                  "extending the single-process law to two simultaneous removal "
                                  "routes as used in nuclear medicine.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Decay constants formed as ln 2 over half-life and summed; the effective "
                      "half-life is cross-checked against the independent closed form "
                      "Tp*Tb/(Tp+Tb). The ten per cent time is cross-checked by substituting back "
                      "into the exponential.",
            "assertions": [
                "approx(0.6931471805599453 / 8.0, %r, 1e-9)" % lp,
                "approx(0.6931471805599453 / 12.0, %r, 1e-9)" % lb,
                "approx(%r + %r, %r, 1e-9)" % (lp, lb, leff),
                "approx(0.6931471805599453 / %r, %r, 1e-9)" % (leff, teff),
                "approx(8.0 * 12.0 / (8.0 + 12.0), %r, 1e-9)" % teff_closed,
                "approx(%r, %r, 1e-9)" % (teff, teff_closed),
                "approx((8.0 + 12.0) / 2, %r, 1e-9)" % t_naive,
                "approx((%r - %r) / %r * 100, %r, 1e-9)" % (t_naive, teff, teff, err),
                "approx(2.302585092994046 / %r, %r, 1e-9)" % (leff, t10),
                "approx(%r * %r, 2.302585092994046, 1e-9)" % (leff, t10),
            ],
            "solution_skeleton": [
                "convert each half-life into a decay constant",
                "argue that removal rates add and sum them",
                "invert the effective constant to get the effective half-life",
                "test the averaged value against the physical bound and form the error",
                "solve the exponential for the ten per cent time",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_effective_half_life())
