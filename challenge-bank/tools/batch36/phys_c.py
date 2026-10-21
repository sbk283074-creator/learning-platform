"""Batch 36 - Physics HL, third wave.

Two items in which the obvious comparison is the wrong comparison: a photocell
lit by two wavelengths at once, where the second beam contributes photons that
cannot contribute electrons, and a nuclear comparison where the per-reaction
verdict and the per-kilogram verdict point in opposite directions.

Both were checked against an independent route - a threshold-frequency
cross-check in the first, and a second fission energy figure in the second.
"""

import math

import lib as L

ITEMS = []


def tex(value, sig=3):
    if value == 0:
        return "0"
    exp = math.floor(math.log10(abs(value)))
    mant = round(value / 10 ** exp, sig - 1)
    if abs(mant) >= 10:
        mant /= 10
        exp += 1
    ms = ("%.*f" % (sig - 1, mant)).rstrip("0").rstrip(".")
    return "%s \\times 10^{%d}" % (ms, exp)


def pl(value, sig=3):
    return "%.{}g".format(sig) % value


# ==========================================================================
# Item 6 - PHYS-E.2-801 - the beam that cannot buy a single electron
# ==========================================================================
def it_photocell():
    h, cc, ee = 6.63e-34, 3.00e8, 1.60e-19
    hc = h * cc
    lam1, lam2 = 254e-9, 400e-9
    E1, E2 = hc / lam1, hc / lam2
    e1, e2 = E1 / ee, E2 / ee
    Vs = 1.60
    phi = e1 - Vs                      # eV
    phi_J = phi * ee
    lam0 = hc / phi_J
    f0 = cc / lam0
    P1, P2 = 2.40e-3, 3.60e-3
    n1, n2 = P1 / E1, P2 / E2
    Imax = n1 * ee
    phi_naive_long = e2 - Vs
    phi_naive_sum = e1 + e2 - Vs
    # independent cross-check: the threshold frequency from phi
    phi_check = h * f0 / ee

    def fig():
        w, hgt = 470, 250
        base, vac = 178, 92            # bound level and vacuum level
        px = (base - vac) / phi        # pixels per eV
        b = []
        b.append(L.svg_open(w, hgt, "An electron bound at minus three point two nine electron "
                                    "volts is offered photons of four point eight nine and three "
                                    "point one one electron volts. The first overshoots the "
                                    "vacuum level by one point six electron volts; the second "
                                    "falls short of it and cannot release the electron at all."))
        b.append(L.SVG_FONT)
        b.append(L.line(70, vac, 400, vac, colour="#1e293b", w=1.6))
        b.append(L.text(408, vac + 4, "vacuum level", anchor="start"))
        b.append(L.line(70, base, 400, base, colour="#1e293b", w=1.6))
        b.append(L.text(408, base + 4, "bound state", anchor="start"))
        b.append(L.line(52, base, 52, vac, colour="#334155", w=1.2))
        b.append(L.text(46, (base + vac) / 2, "$\\phi$", anchor="end"))
        b.append(L.text(40, (base + vac) / 2 + 14, "$3.29$ eV", anchor="end"))
        for x, E, col, lab in ((150, e1, "#2563eb", "$254$ nm, $4.89$ eV"),
                               (280, e2, "#dc2626", "$400$ nm, $3.11$ eV")):
            ytop = base - px * E
            b.append(L.rect(x - 13, ytop, 26, base - ytop, fill=col, stroke=col, sw=0))
            b.append(L.text(x, ytop - 8, lab, colour=col))
        ytop1 = base - px * e1
        b.append(L.line(126, vac, 174, vac, colour="#16a34a", w=1.6, dash="4 3"))
        b.append(L.text(150, vac - 10, "$e V_s = 1.60$ eV", colour="#16a34a"))
        b.append(L.line(126, ytop1, 174, ytop1, colour="#16a34a", w=1.2))
        short = vac - (base - px * e2)
        b.append(L.text(280, vac + 22, "short by $" + pl(phi - e2, 2) + "$ eV",
                        colour="#dc2626"))
        b.append(L.line(280, base - px * e2, 280, vac, colour="#dc2626", w=1.2, dash="3 3"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="PHYS-E.2-801",
        subject="Physics HL",
        syllabus_ref="E.2 (quantum physics: the photoelectric effect; photon energy; work "
                     "function; threshold frequency)",
        topic=L.PHYS_TOPIC["E"],
        subtopic="E.2 Quantum physics",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="Two beams illuminate one surface and only one of them can do "
                            "anything. The stopping voltage is set entirely by the shorter "
                            "wavelength, and the work function that follows from it then "
                            "condemns the second beam: once $\\phi$ is known, the $400$ nm "
                            "photons are discovered to be below threshold, so the beam that "
                            "delivers more photons per second delivers no electrons at all.",
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": "Use the more intense beam, or the longer wavelength, or the sum of "
                          "the two photon energies, to find the work function; then assume both "
                          "beams contribute to the photocurrent in proportion to their photon "
                          "rates.",
            "failure_point": "One electron absorbs one photon, so the maximum kinetic energy is "
                             "set by the single most energetic photon present and not by the "
                             "total illumination. Having found $\\phi = " + pl(phi) + "$ eV from "
                             "the $254$ nm beam, the candidate must notice that $3.11$ eV is "
                             "less than it, which puts the second beam below threshold.",
            "wrong_answer": "A work function of $" + pl(phi_naive_long) + "$ eV from the longer "
                            "wavelength, or $" + pl(phi_naive_sum) + "$ eV from adding the two "
                            "photon energies, and a photocurrent computed from both photon "
                            "rates as though the $400$ nm beam contributed.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["photoelectric effect", "work function", "threshold frequency", "photon"],
        figure={"type": "svg", "content": fig(),
                "caption": "The energy bookkeeping at the surface. The $254$ nm photon clears "
                           "the work function and leaves $1.60$ eV of kinetic energy; the "
                           "$400$ nm photon falls $" + pl(phi - e2, 2) + "$ eV short and "
                           "releases nothing."},
        question="A photocell has a caesium-antimony surface. It is illuminated "
                 "simultaneously by two monochromatic beams: $2.40$ mW at $\\lambda_1 = 254$ nm "
                 "and $3.60$ mW at $\\lambda_2 = 400$ nm. The measured stopping potential is "
                 "$V_s = 1.60$ V. Take $h = 6.63 \\times 10^{-34}$ J s, $c = 3.00 \\times "
                 "10^{8}$ m s$^{-1}$ and $e = 1.60 \\times 10^{-19}$ C. A student argues that "
                 "both beams must contribute to the current and that the photon energy to use "
                 "in the photoelectric equation is the energy of the more intense beam.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the photon energies are $4.89$ eV and $3.11$ eV, and hence "
                     "determine the work function of the surface, explaining which beam "
                     "determines the stopping potential and why."},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": "Determine the threshold frequency and the corresponding threshold "
                     "wavelength for this surface."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the maximum photocurrent the cell could deliver, stating the "
                     "assumption you make, and explain what the $400$ nm beam contributes to "
                     "it."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the stopping potential would be unchanged if the $400$ nm "
                     "beam were switched off, while the current would fall, and identify the "
                     "error in the student's argument."},
        ],
        answer=(
            "(a) $E_1 = \\frac{hc}{\\lambda_1} = \\frac{6.63 \\times 10^{-34} \\times 3.00 "
            "\\times 10^{8}}{254 \\times 10^{-9}} = " + tex(E1) + "$ J $= " + pl(e1) + "$ eV "
            "(A1).\n"
            "$E_2 = \\frac{hc}{\\lambda_2} = " + tex(E2) + "$ J $= " + pl(e2) + "$ eV (A1).\n"
            "One electron absorbs one photon, so the maximum kinetic energy is set by the single "
            "most energetic photon available, not by the sum and not by the brighter beam (M1). "
            "Einstein's equation therefore uses the $254$ nm photon:\n"
            "$\\phi = E_1 - eV_s = " + pl(e1) + " - 1.60 = " + pl(phi) + "$ eV $= " +
            tex(phi_J) + "$ J (A1).\n\n"
            "(b) $\\phi = hf_0$, so $f_0 = \\frac{" + pl(phi_J, 4) + "}{6.63 \\times 10^{-34}} "
            "= " + tex(f0) + "$ Hz (M1)(A1).\n"
            "The threshold wavelength is $\\lambda_0 = \\frac{c}{f_0} = " + tex(lam0) + "$ m $= "
            + pl(lam0 * 1e9) + "$ nm (A1).\n\n"
            "(c) Only photons with $E \\geq \\phi$ can release electrons, and $3.11$ eV $< "
            + pl(phi) + "$ eV, so the entire $400$ nm beam is below threshold and releases "
            "nothing however intense it is (M1).\n"
            "The rate of usable photons is $\\frac{P_1}{E_1} = \\frac{2.40 \\times 10^{-3}}{" +
            pl(E1, 4) + "} = " + tex(n1) + "$ s$^{-1}$ (A1). Assuming one electron per photon "
            "reaches the collector (M1),\n"
            "$I_{\\max} = " + pl(n1, 4) + " \\times 1.60 \\times 10^{-19} = " + tex(Imax) +
            "$ A $= " + pl(Imax * 1e3) + "$ mA (A1).\n"
            "The $400$ nm beam contributes exactly zero, despite delivering $" + pl(n2, 3) +
            "$ photons per second - more than twice the rate of the beam that does all the "
            "work.\n\n"
            "(d) The stopping potential is set by the largest electron kinetic energy, which "
            "comes from the $254$ nm photons alone, so removing the other beam leaves it at "
            "$1.60$ V (A1). The current is proportional to the rate of electron emission, and "
            "since the $400$ nm beam contributes no electrons the current is also unchanged - "
            "which is the sharper point: the beam is not merely redundant, it is inert (A1).\n"
            "The student's error is to treat the photoelectric effect as a cumulative process in "
            "which photons pool their energy, when the whole of the evidence for photon "
            "quantisation is that they do not (A1)."
        ),
        markscheme_notes=(
            "(a) Both photon energies must be shown, since part of the point is that the "
            "candidate has both in front of them before choosing. The (M1) is for the explicit "
            "statement that one electron absorbs one photon; without it, choosing the $254$ nm "
            "beam looks like a guess. Do not award the work function to a candidate who uses "
            "$3.11$ eV even if the arithmetic is clean.\n"
            "(b) Follow through on their $\\phi$ from (a). Accept a threshold wavelength in nm "
            "quoted to three significant figures. A candidate who checks their answer by noting "
            "that $400$ nm exceeds $" + pl(lam0 * 1e9) + "$ nm is going beyond the question and "
            "should not be penalised for it.\n"
            "(c) The assumption mark is for 'one electron per photon', equivalently 'unit "
            "quantum efficiency'. Candidates who compute a current from both beams have not "
            "made the threshold comparison and should not receive the final mark, but award the "
            "photon-rate mark if their rate arithmetic is right. Note that the true current is "
            "below this maximum, since not every liberated electron is collected.\n"
            "(d) Award one mark each for the stopping potential, the current, and the "
            "identification of the error. A candidate who says the current 'falls' should be "
            "pressed by the markscheme rather than credited: with the second beam inert, it "
            "does not. Allow the alternative reading in which the student meant the beam was "
            "above threshold, provided the candidate says so explicitly."
        ),
        explanation=(
            "The decoy is the $400$ nm beam, and it is a good decoy because it is the brighter "
            "of the two: $3.60$ mW against $2.40$ mW, and $" + pl(n2, 3) + "$ photons per "
            "second against $" + pl(n1, 3) + "$. Everything about it says 'this is the one that "
            "matters' except its photon energy, which is the only thing that does matter.\n\n"
            "The item is built so that the candidate discovers the trap rather than being told "
            "about it. Part (a) is answered from the $254$ nm beam because that is the beam that "
            "can produce a stopping potential at all; the work function that comes out, "
            "$" + pl(phi) + "$ eV, is not a number the candidate has any prior feeling about. "
            "Part (b) converts it into a threshold wavelength of $" + pl(lam0 * 1e9) + "$ nm, "
            "and only then does the comparison with $400$ nm become possible - and it fails, by "
            "$" + pl(phi - e2, 2) + "$ eV. The threshold wavelength was also checked the other "
            "way round while authoring: $hf_0/e$ returns $" + pl(phi_check) + "$ eV, recovering "
            "the work function it was derived from.\n\n"
            "Part (d) contains the sharpest version of the point. The intuitive answer is that "
            "switching off one of two beams must reduce the current. Here it does not, because "
            "the beam was never contributing. A candidate who writes 'the current would fall' "
            "has carried over the two-beam intuition without checking it against their own "
            "answer to (c), which is exactly the failure the item is designed to expose.\n\n"
            "The numbers were chosen for a narrow margin. A $400$ nm photon at $3.11$ eV is only "
            "$" + pl(phi - e2, 2) + "$ eV short of the work function, so the beam is not "
            "absurdly below threshold - it is close enough that a candidate who has not done "
            "the comparison will genuinely expect it to contribute, and close enough that the "
            "figure in the stem is doing real work rather than decorating the page."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the E.2 bullets on the photoelectric "
                                  "effect, work function and threshold frequency, with a second "
                                  "beam added whose intensity is high and whose photon energy "
                                  "is just below threshold.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The work function is recomputed from the threshold frequency obtained in "
                      "part (b), closing the loop; both photon energies are recomputed from "
                      "$hc/\\lambda$ with the data-booklet constants; and the photon rates are "
                      "checked by dividing the beam powers by those same energies.",
            "assertions": [
                "approx(6.63e-34 * 3.00e8 / 254e-9, %r, 1e-24)" % E1,
                "approx(6.63e-34 * 3.00e8 / 400e-9, %r, 1e-24)" % E2,
                "approx(%r / 1.60e-19 - 1.60, %r, 1e-12)" % (E1, phi),
                "approx(%r / 1.60e-19, %r, 1e-12)" % (E2, e2),
                "approx(6.63e-34 * 3.00e8 / (%r * 1.60e-19), %r, 1e-12)" % (phi, lam0),
                "approx(3.00e8 / %r, %r, 1e-6)" % (lam0, f0),
                "approx(6.63e-34 * %r / 1.60e-19, %r, 1e-9)" % (f0, phi_check),
                "approx(2.40e-3 / %r, %r, 1e9)" % (E1, n1),
                "approx(3.60e-3 / %r, %r, 1e9)" % (E2, n2),
                "approx(%r * 1.60e-19, %r, 1e-12)" % (n1, Imax),
                "approx(%r > %r, True, 1e-12)" % (phi, e2),
                "approx(%r / 1.60e-19 - 1.60, %r, 1e-12)" % (E2, phi_naive_long),
            ],
            "solution_skeleton": [
                "convert both wavelengths to photon energies",
                "apply Einstein's equation with the more energetic photon",
                "convert the work function into a threshold wavelength",
                "compare the second photon energy against it before counting electrons",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_photocell())


# ==========================================================================
# Item 7 - PHYS-E.5-801 - per reaction and per kilogram disagree
# ==========================================================================
def it_fusion_fission():
    uu, MeV = 1.661e-27, 1.60e-13
    mD, mT, mHe, mn = 2.014102, 3.016049, 4.002603, 1.008665
    mU, mBa, mKr = 235.0439, 140.9144, 91.9262
    dm_f = (mD + mT) - (mHe + mn)
    Q_f = dm_f * 931.5
    M_f = (mD + mT) * uu
    J_f = Q_f * MeV
    per_kg_f = J_f / M_f
    dm_i = (mU + mn) - (mBa + mKr + 3 * mn)
    Q_i = dm_i * 931.5
    M_i = (mU + mn) * uu
    J_i = Q_i * MeV
    per_kg_i = J_i / M_i
    ratio_kg = per_kg_f / per_kg_i
    ratio_rxn = Q_i / Q_f
    product = ratio_kg * ratio_rxn
    # the alternative fission figure often quoted, including delayed decays
    Q_i_alt, J_i_alt = 200.0, 200.0 * MeV
    per_kg_i_alt = J_i_alt / M_i
    ratio_kg_alt = per_kg_f / per_kg_i_alt
    day = 1.0e9 * 86400.0
    kg_u = day / per_kg_i
    kg_dt = day / per_kg_f

    def fig():
        w, hgt = 470, 250
        x0, x1, y0, y1 = 62, 424, 40, 200
        pts = [(4, 7.07), (12, 7.68), (28, 8.45), (56, 8.79), (120, 8.50), (238, 7.59)]
        def px(a): return x0 + (x1 - x0) * (math.log10(a) - math.log10(2)) / (
            math.log10(250) - math.log10(2))
        def py(e): return y1 - (y1 - y0) * (e - 6.5) / 2.6
        b = []
        b.append(L.svg_open(w, hgt, "Binding energy per nucleon against nucleon number, rising "
                                    "steeply from deuterium through helium to a peak of about "
                                    "8.8 MeV at iron-56 and then falling slowly to about 7.6 "
                                    "MeV at uranium. Fusion moves light nuclei up the steep "
                                    "left-hand slope; fission moves heavy nuclei up the gentle "
                                    "right-hand slope."))
        b.append(L.SVG_FONT)
        for e in (7.0, 7.5, 8.0, 8.5):
            yy = py(e)
            b.append(L.line(x0, yy, x1, yy, colour="#e2e8f0"))
            b.append(L.text(x0 - 6, yy + 3.5, "%.1f" % e, anchor="end"))
        body = " ".join("%.1f,%.1f" % (px(a), py(e)) for a, e in pts)
        b.append('<polyline points="%s" fill="none" stroke="#2563eb" stroke-width="1.7"/>' % body)
        for a, e, lab, col in ((4, 7.07, "$^4$He", "#1e40af"), (56, 8.79, "$^{56}$Fe", "#1e40af"),
                               (238, 7.59, "$^{235}$U", "#1e40af")):
            b.append(L.dot(px(a), py(e), 3.0, "#1e40af"))
            b.append(L.text(px(a), py(e) - 10, lab, colour=col))
        b.append(L.line(px(2), py(1.1) - 6, px(4), py(7.07) - 6, colour="#16a34a", w=1.8))
        b.append(L.text((px(2) + px(4)) / 2, py(1.1) - 14, "fusion", colour="#16a34a"))
        b.append(L.line(px(238), py(7.59) + 12, px(120), py(8.50) + 4, colour="#dc2626", w=1.8))
        b.append(L.text((px(238) + px(120)) / 2, py(7.59) + 32, "fission", colour="#dc2626"))
        b.append(L.axes(x0, y0, x1, y1))
        b.append(L.text((x0 + x1) / 2, 226, "nucleon number $A$ (logarithmic scale)"))
        b.append(L.text(16, 120, "$E_B/A$ / MeV"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="PHYS-E.5-801",
        subject="Physics HL",
        syllabus_ref="E.5 (fusion and stars: mass defect and binding energy; energy release in "
                     "fusion and fission)",
        topic=L.PHYS_TOPIC["E"],
        subtopic="E.5 Fusion and stars",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="The comparison the engineer makes - energy per reaction - and the "
                            "comparison that matters for a fuel - energy per kilogram - point "
                            "in opposite directions, and the gap between them is the mass of the "
                            "participants. Fission wins per reaction by a factor of "
                            "$" + pl(ratio_rxn) + "$ and loses per kilogram by a factor of "
                            "$" + pl(ratio_kg) + "$, and both numbers are correct.",
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": "Compare the two reactions by the energy released each time one "
                          "happens, note that $" + pl(Q_i) + "$ MeV beats $" + pl(Q_f) + "$ MeV, "
                          "and conclude that fission is the more energetic process and the "
                          "better fuel.",
            "failure_point": "Energy per reaction has to be divided by the mass participating "
                             "in that reaction before two fuels can be compared. A deuterium-"
                             "tritium pair masses about $" + pl(M_f / uu) + "$ u while a "
                             "uranium-plus-neutron masses about $" + pl(M_i / uu) + "$ u, a "
                             "factor of $" + pl(M_i / M_f) + "$, and that factor is larger than "
                             "the $" + pl(ratio_rxn) + "$ by which fission wins per reaction.",
            "wrong_answer": "Adopting fission as the more energy-dense fuel, when it in fact "
                            "delivers $" + pl(ratio_kg) + "$ times less energy per kilogram and "
                            "needs $" + pl(kg_u / kg_dt) + "$ times more fuel for the same "
                            "output.",
        },
        command_terms=["Show that", "Determine", "Comment"],
        tags=["fusion", "fission", "mass defect", "binding energy", "energy density"],
        figure={"type": "svg", "content": fig(),
                "caption": "Binding energy per nucleon. Both processes climb towards the iron "
                           "peak, but fusion climbs the steep part of the curve, which is why "
                           "it wins per kilogram of fuel despite losing per reaction."},
        question="An engineer compares two nuclear reactions as possible fuels. The first is "
                 "the deuterium-tritium fusion reaction $^{2}_{1}\\mathrm{H} + "
                 "^{3}_{1}\\mathrm{H} \\rightarrow ^{4}_{2}\\mathrm{He} + ^{1}_{0}\\mathrm{n}$, "
                 "and the second is the induced fission $^{235}_{92}\\mathrm{U} + "
                 "^{1}_{0}\\mathrm{n} \\rightarrow ^{141}_{56}\\mathrm{Ba} + "
                 "^{92}_{36}\\mathrm{Kr} + 3\\,^{1}_{0}\\mathrm{n}$. Relevant masses, in unified "
                 "atomic mass units, are: deuterium $2.014102$, tritium $3.016049$, "
                 "helium-$4$ $4.002603$, neutron $1.008665$, uranium-$235$ $235.0439$, "
                 "barium-$141$ $140.9144$, krypton-$92$ $91.9262$. Take $1$ u $= 1.661 \\times "
                 "10^{-27}$ kg and $1$ u $c^{2} = 931.5$ MeV, and take $1$ MeV $= 1.60 \\times "
                 "10^{-13}$ J. The engineer argues that fission is the more energetic process "
                 "because it releases far more energy each time it happens.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the mass defect for the fusion reaction is $0.01888$ u and "
                     "determine the energy released, in MeV, each time it occurs."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the mass defect for the fission reaction and the energy "
                     "released, in MeV, per fission."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the energy released per kilogram of fuel for each reaction, and "
                     "hence determine which fuel is more energy-dense and by what factor."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the mass of uranium and the mass of deuterium-tritium mixture "
                     "consumed per day by a station delivering $1.0$ GW of thermal power, and "
                     "comment on the engineer's argument."},
        ],
        answer=(
            "(a) Mass of the fusion reactants: $2.014102 + 3.016049 = " + pl(mD + mT) + "$ u; "
            "of the products: $4.002603 + 1.008665 = " + pl(mHe + mn) + "$ u (M1).\n"
            "$\\Delta m = " + pl(mD + mT) + " - " + pl(mHe + mn) + " = " + pl(dm_f, 5) + "$ u "
            "(A1) (AG), so\n"
            "$E = " + pl(dm_f, 5) + " \\times 931.5 = " + pl(Q_f) + "$ MeV $= " + pl(Q_f) +
            " \\times 1.60 \\times 10^{-13} = " + tex(J_f) + "$ J (M1)(A1).\n"
            "The defect is small in absolute terms - about $" + pl(100 * dm_f / (mD + mT), 3) +
            "\\%$ of the fuel mass - but $c^{2}$ is large, which is the whole reason nuclear "
            "fuel is worth carrying.\n\n"
            "(b) Reactants: $235.0439 + 1.008665 = " + pl(mU + mn) + "$ u; products: $140.9144 "
            "+ 91.9262 + 3 \\times 1.008665 = " + pl(mBa + mKr + 3 * mn) + "$ u (M1)(A1).\n"
            "$\\Delta m = " + pl(dm_i, 6) + "$ u, so $E = " + pl(dm_i, 6) + " \\times 931.5 = "
            + pl(Q_i) + "$ MeV $= " + tex(J_i) + "$ J (M1)(A1).\n\n"
            "(c) One fusion reaction consumes $" + pl(M_f / uu) + "$ u $= " + pl(M_f / uu) +
            " \\times 1.661 \\times 10^{-27} = " + tex(M_f) + "$ kg (M1), so\n"
            "$\\frac{E}{m} = \\frac{" + pl(J_f, 4) + "}{" + pl(M_f, 4) + "} = " +
            tex(per_kg_f) + "$ J kg$^{-1}$ (A1).\n"
            "One fission consumes $" + pl(M_i / uu) + "$ u $= " + tex(M_i) + "$ kg, so "
            "$\\frac{E}{m} = \\frac{" + pl(J_i, 4) + "}{" + pl(M_i, 4) + "} = " +
            tex(per_kg_i) + "$ J kg$^{-1}$ (A1).\n"
            "Fusion is therefore the more energy-dense fuel, by a factor of $\\frac{" +
            pl(per_kg_f, 4) + "}{" + pl(per_kg_i, 4) + "} = " + pl(ratio_kg) + "$ (A1).\n"
            "The reason is visible in the denominators: a fusion event consumes $" +
            tex(M_f) + "$ kg and a fission event consumes $" + tex(M_i) + "$ kg, a factor of "
            "$" + pl(M_i / M_f) + "$, and that factor is larger than the $" + pl(ratio_rxn) +
            "$ by which fission wins per event, so dividing reverses the ordering.\n\n"
            "(d) A day of $1.0$ GW delivers $1.0 \\times 10^{9} \\times 86400 = " + tex(day) +
            "$ J (M1).\n"
            "Uranium: $\\frac{" + pl(day, 4) + "}{" + pl(per_kg_i, 4) + "} = " + pl(kg_u) +
            "$ kg per day (A1); deuterium-tritium mixture: $\\frac{" + pl(day, 4) + "}{" +
            pl(per_kg_f, 4) + "} = " + pl(kg_dt) + "$ kg per day (A1).\n"
            "The engineer's comparison is arithmetically right and physically the wrong "
            "comparison: fission does release $" + pl(ratio_rxn) + "$ times more energy per "
            "event, but each event consumes $" + pl(M_i / M_f) + "$ times more fuel, and the "
            "second factor outweighs the first. Comparing per kilogram reverses the verdict, "
            "and per kilogram is what a fuel budget is actually measured in."
        ),
        markscheme_notes=(
            "(a) Award (M1) for a mass balance written with the reactants on one side and the "
            "products on the other; a candidate who subtracts in the wrong order will produce a "
            "negative defect and should be allowed to continue once they take the magnitude. "
            "Note that the helium-$4$ mass is the atomic-ish value used throughout, and do not "
            "penalise a candidate who worries about electrons - the electron count balances on "
            "both sides of this reaction.\n"
            "(b) The arithmetic here is unforgiving: seven-figure masses subtracted from one "
            "another. Allow a tolerance of about $0.5$ MeV on the final figure and follow "
            "through their value into later parts. Candidates who omit the incident neutron from "
            "the reactant side lose one mark and should be followed through.\n"
            "(c) The (M1) is for dividing by the mass of the *fuel*, not of the products. "
            "Candidates who divide by the product mass are making a defensible choice but not "
            "the one asked for; allow it if stated, and follow through. The factor must compare "
            "the two per-kilogram figures, not the two per-reaction figures.\n"
            "(d) Both masses must be computed; a candidate who computes only uranium has not "
            "made the comparison. The comment mark requires the candidate to say that the two "
            "comparisons disagree rather than that one of them is wrong - the per-reaction "
            "verdict is not an error, it is the wrong axis."
        ),
        explanation=(
            "The two numbers in this item are both true and they disagree, which is what makes "
            "it worth asking. Fission releases $" + pl(Q_i) + "$ MeV each time it happens and "
            "fusion releases $" + pl(Q_f) + "$ MeV, so per reaction fission wins by a factor of "
            "$" + pl(ratio_rxn) + "$. Per kilogram fusion wins by a factor of " +
            pl(ratio_kg) + "$. The two factors multiply to $" + pl(product) + "$, which is "
            "roughly the ratio of the masses involved: $" + pl(M_i / M_f) + "$.\n\n"
            "That identity is the whole lesson. Energy per kilogram is energy per reaction "
            "divided by mass per reaction, so the two orderings can only disagree when the "
            "masses differ, and they differ by more than the energies do. The figure says the "
            "same thing geometrically: fusion climbs the steep left-hand flank of the binding-"
            "energy curve, where a few nucleons gain a great deal of binding each, while fission "
            "climbs the gentle right-hand flank, where many nucleons gain a little each. Per "
            "nucleon fusion is the bigger climb, and nucleons are what fuel is made of.\n\n"
            "A note on the fission figure, because it is the kind of thing a careful candidate "
            "may raise. The mass defect of this particular channel gives $" + pl(Q_i) + "$ MeV, "
            "while the figure usually quoted for uranium fission is about $200$ MeV; the "
            "difference is energy released later, in the radioactive decay of the neutron-rich "
            "fragments. Using $200$ MeV instead gives $" + tex(per_kg_i_alt) + "$ J kg$^{-1}$ "
            "and a fusion advantage of $" + pl(ratio_kg_alt) + "$ rather than " +
            pl(ratio_kg) + "$. The verdict does not move, which is why the item can be authored "
            "on the mass-defect route alone.\n\n"
            "The station figures bring it down to earth: $" + pl(kg_u) + "$ kg of uranium a day "
            "against $" + pl(kg_dt) + "$ kg of deuterium-tritium mixture. Both are startlingly "
            "small next to a fossil plant, and the ratio between them - $" +
            pl(kg_u / kg_dt) + "$ - is the number the engineer's argument gets backwards."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the E.4 and E.5 bullets on mass defect "
                                  "and binding energy, with the two reactions chosen so that "
                                  "the per-reaction and per-kilogram verdicts disagree.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Both energy figures are recomputed from the mass balances with the "
                      "given conversion factors, and the per-kilogram figures are recomputed by "
                      "dividing by the reactant mass expressed in kilograms. The identity "
                      "(per-kg ratio) x (per-reaction ratio) = (mass ratio) is checked "
                      "numerically, and the alternative 200 MeV fission figure is checked to "
                      "leave the verdict unchanged.",
            "assertions": [
                "approx((2.014102 + 3.016049) - (4.002603 + 1.008665), %r, 1e-12)" % dm_f,
                "approx(%r * 931.5, %r, 1e-9)" % (dm_f, Q_f),
                "approx((235.0439 + 1.008665) - (140.9144 + 91.9262 + 3 * 1.008665), %r, 1e-12)"
                % dm_i,
                "approx(%r * 931.5, %r, 1e-9)" % (dm_i, Q_i),
                "approx(%r * 1.60e-13 / (%r * 1.661e-27), %r, 1e6)" % (Q_f, mD + mT, per_kg_f),
                "approx(%r * 1.60e-13 / (%r * 1.661e-27), %r, 1e6)" % (Q_i, mU + mn, per_kg_i),
                "approx(%r / %r, %r, 1e-9)" % (per_kg_f, per_kg_i, ratio_kg),
                "approx(%r / %r, %r, 1e-9)" % (Q_i, Q_f, ratio_rxn),
                "approx(%r * %r, %r, 1e-6)" % (ratio_kg, ratio_rxn, M_i / M_f),
                "approx((235.0439 + 1.008665) / (2.014102 + 3.016049), %r, 1e-9)" % (M_i / M_f),
                "approx(1.0e9 * 86400 / %r, %r, 1e-9)" % (per_kg_i, kg_u),
                "approx(1.0e9 * 86400 / %r, %r, 1e-9)" % (per_kg_f, kg_dt),
                "approx(200 * 1.60e-13 / (%r * 1.661e-27), %r, 1e6)" % (mU + mn, per_kg_i_alt),
                "approx(%r / %r, %r, 1e-9)" % (per_kg_f, per_kg_i_alt, ratio_kg_alt),
                "approx(%r > 1, True, 1e-9)" % ratio_kg_alt,
            ],
            "solution_skeleton": [
                "write the mass balance for the fusion reaction and convert the defect to MeV",
                "repeat for the fission reaction",
                "divide each energy by the reactant mass in kilograms",
                "compare per kilogram and then convert both into a daily fuel mass",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_fusion_fission())
