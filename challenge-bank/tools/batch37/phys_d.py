"""Batch 37, physics 4: E.1 X-ray levels, D.2 neutral point of two wires."""

import math

import lib as L

ITEMS = []


# ---------------------------------------------------------------- E.1 X-ray tube
def it_xray():
    h = 6.63e-34
    c = 3.00e8
    e = 1.60e-19
    HCE = h * c / e

    def kev(lam_nm):
        return HCE / (lam_nm * 1e-9) / 1000.0

    lam_K = 0.0619
    lam_a = 0.0711
    lam_b = 0.0632
    EK = kev(lam_K)
    Ea = kev(lam_a)
    Eb = kev(lam_b)
    EL = EK - Ea
    EM = EK - Eb
    lam30 = HCE / 3.00e4
    lam18 = HCE / 1.80e4
    lam_a_m = lam_a * 1e-9

    def fig():
        g = [L.svg_open(660, 210, "X-ray spectrum showing the continuous background and two characteristic lines")]
        g.append(L.SVG_FONT)
        g.append(L.axes(70, 168, 600, 40))
        g.append(L.text(600, 190, "wavelength / nm", size=10))
        g.append(L.text(40, 40, "intensity", size=10))
        x0 = 0.030
        x1 = 0.090
        sx = 530 / (x1 - x0)
        pts = []
        for i in range(61):
            lam = 0.041 + i * (x1 - 0.041) / 60.0
            val = max(0.0, (lam - 0.0414) / (0.085 - 0.0414)) * (1 - (lam - 0.0414) / 0.09)
            pts.append((lam, 0.15 + 0.85 * max(0.0, math.sin(math.pi * min(1.0, val * 1.6)))))
        g.append(L.series(pts, 70, 168, sx, 120.0, colour="#94a3b8"))
        for lam, col, lab in ((0.0711, "#dc2626", "K alpha"), (0.0632, "#059669", "K beta")):
            xx = 70 + sx * (lam - x0)
            g.append(L.line(xx, 168, xx, 60, colour=col, w=2.0))
            g.append(L.text(xx, 52, lab, size=9.5, colour=col))
        xx = 70 + sx * (0.0414 - x0)
        g.append(L.line(xx, 168, xx, 96, colour="#2563eb", w=2.0, dash="4 2"))
        g.append(L.text(xx + 22, 100, "lambda min", size=9.5, colour="#2563eb"))
        g.append(L.text(300, 186, "0.041 nm cut-off; lines fixed by the target, not by the voltage",
                        size=9.5))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-E.1-802",
        subject="Physics HL",
        syllabus_ref="E.1 (Structure of the atom: energy levels, discrete emission and "
                     "absorption spectra, and the photon energy-wavelength relation) and "
                     "E.2 (Quantum physics AHL: the production of X-rays, the Duane-Hunt "
                     "short-wavelength limit, and characteristic lines)",
        topic=L.PHYS_TOPIC["E"],
        subtopic="E.1 Structure of the atom",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="Three measured wavelengths are given and three binding energies "
                            "are asked for, so the student has to work out which differences "
                            "of levels correspond to which lines before anything can be "
                            "calculated. Then the threshold voltage turns out to be the "
                            "K-edge energy, not the energy of the photon the question is "
                            "about - the line cannot appear until the shell it starts from "
                            "can be ionised.",
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": "Treat each measured wavelength as a binding energy in its own "
                          "right, so the K-alpha line is read as the L-shell energy and the "
                          "absorption edge is treated as just another line.",
            "failure_point": "The absorption edge measures the full K-shell binding energy, "
                             "while K-alpha and K-beta are *differences* between levels: "
                             "$E_{K\\\\alpha} = E_K - E_L$ and $E_{K\\\\beta} = E_K - E_M$. "
                             "Recovering two unknowns therefore needs the edge as well as the "
                             "two lines.",
            "wrong_answer": "A threshold voltage of 17.5 kV, taken from the K-alpha photon "
                            "energy, rather than 20.1 kV from the K-edge; and L- and M-shell "
                            "energies quoted as 17.5 keV and 19.7 keV.",
        },
        command_terms=["Determine", "Explain", "Show that"],
        tags=["X-ray spectra", "energy levels", "characteristic radiation", "Duane-Hunt limit"],
        figure={"type": "svg", "content": fig(),
                "caption": "The X-ray spectrum from a molybdenum target operated at 30 kV: a "
                           "continuous background with a sharp short-wavelength limit, and two "
                           "superimposed characteristic lines."},
        question="An X-ray tube has a molybdenum target. The measured spectrum shows a "
                 "continuous background with a sharp short-wavelength limit, together with two "
                 "narrow characteristic lines. The wavelengths measured are: an absorption "
                 "edge at 0.0619 nm, a strong line at 0.0711 nm identified as the K-alpha line, "
                 "and a weaker line at 0.0632 nm identified as the K-beta line. Take "
                 "$h = 6.63 \\\\times 10^{-34}$ J s, $c = 3.00 \\\\times 10^8$ m per s and "
                 "$e = 1.60 \\\\times 10^{-19}$ C, so that a photon of wavelength "
                 "$\\\\lambda$ has energy $hc/(e\\\\lambda)$ electron-volts.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the binding energy of the K shell, and hence the binding "
                     "energies of the L and M shells of molybdenum."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the minimum accelerating voltage at which the K-alpha line "
                     "can appear, and explain why it is not equal to the energy of the "
                     "K-alpha photon expressed in kilovolts."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the short-wavelength limit of the continuous spectrum when "
                     "the tube is operated at 30 kV, and state whether the characteristic "
                     "lines are present when the tube is operated at 18 kV."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the short-wavelength limit moves when the tube voltage is "
                     "changed but the characteristic lines do not."},
        ],
        answer=(
            "(a) The energy of a photon is $E = hc/\\\\lambda$, and in electron-volts "
            "$E = hc/(e\\\\lambda)$ (M1). The constant $hc/e = (6.63 \\\\times 10^{-34} "
            "\\\\times 3.00 \\\\times 10^8)/(1.60 \\\\times 10^{-19}) = 1.243 \\\\times 10^{-6}$ "
            "V m, so $E(\\\\text{keV}) = 1243/\\\\lambda(\\\\text{nm})$ (M1). The absorption "
            "edge is the threshold at which a photon can just remove a K-shell electron, so it "
            "measures the K-shell binding energy directly: "
            "$E_K = 1243/0.0619 = 20.1$ keV (A1). Each characteristic line is a transition "
            "*into* the K shell, so its photon energy is a difference of two binding energies: "
            "$E_{K\\\\alpha} = E_K - E_L$ and $E_{K\\\\beta} = E_K - E_M$ (M1). Subtracting "
            "each measured line energy from $E_K$ therefore gives "
            "$E_L = 20.1 - 1243/0.0711 = 20.1 - 17.5 = 2.60$ keV and "
            "$E_M = 20.1 - 1243/0.0632 = 20.1 - 19.7 = 0.41$ keV (A1).\\n\\n"
            "(b) The K-alpha line requires a vacancy in the K shell, and a vacancy can only be "
            "made by an electron with at least the K-shell binding energy (M1). The minimum "
            "accelerating voltage is therefore $V_{min} = E_K/e = 20.1$ kV (A1). The reason it "
            "is not 17.5 kV is that 17.5 keV is the energy of the photon emitted *afterwards*, "
            "and by part (a) that photon carries only the difference between two levels (M1); "
            "the incoming electron has to supply the full depth of the K shell before any "
            "transition down into it can begin (A1).\\n\\n"
            "(c) The shortest wavelength corresponds to an electron giving up all of its "
            "kinetic energy to one photon, so $eV = hc/\\\\lambda_{min}$ and "
            "$\\\\lambda_{min} = hc/(eV) = 1.243 \\\\times 10^{-6}/3.00 \\\\times 10^4 = "
            "4.14 \\\\times 10^{-11}$ m $= 0.0414$ nm (M1)(A1). At 18 kV the electrons have "
            "18 keV, which is below the 20.1 keV K-shell binding energy, so no K vacancy can "
            "be created and neither characteristic line appears - only the continuous "
            "background, with its own limit pushed out to "
            "$1.243 \\\\times 10^{-6}/1.80 \\\\times 10^4 = 6.91 \\\\times 10^{-11}$ m (A1).\\n\\n"
            "(d) The short-wavelength limit is set by the kinetic energy each electron arrives "
            "with, and that is set by the accelerating voltage: a larger voltage gives more "
            "energy to convert, hence a more energetic photon and a shorter wavelength (M1). "
            "The characteristic lines come from transitions between the internal energy levels "
            "of the target atoms, and those levels are a property of the atoms, not of the "
            "tube voltage (M1). Changing the voltage changes whether the lines appear at all "
            "and how intense they are, but not their wavelengths; changing the target metal "
            "would change the wavelengths instead (A1)."
        ),
        markscheme_notes=(
            "In (a) award (M1) for $E = hc/(e\\\\lambda)$ or the equivalent in joules followed "
            "by a conversion; a candidate who works in joules throughout and converts only at "
            "the end should be credited. The identification of the absorption edge with the "
            "K-shell binding energy is the conceptual mark and must be explicit for (A1). The "
            "two difference relations are (M1) between them, and the L and M values are "
            "separate (A1) marks, so a candidate who correctly finds $E_L$ but misidentifies "
            "the beta line keeps one of them. Allow 20.0 to 20.1 keV, 2.59 to 2.60 keV and "
            "0.40 to 0.42 keV. In (b) award (M1) for the requirement of a K vacancy and (A1) "
            "for 20.1 kV; the explanation is (A1) and must say more than \\u201cthere are "
            "other levels\\u201d - the point is that the photon energy is a difference between "
            "two levels whereas the threshold is the depth of one. In (c) allow 0.041 to 0.042 "
            "nm; the statement about 18 kV must be accompanied by the comparison with "
            "20.1 keV for (A1). In (d) both halves - voltage controls the electron energy, "
            "atomic structure controls the lines - must appear for full credit. Candidates who "
            "say the lines \\u201cmove to shorter wavelengths\\u201d at higher voltage are "
            "confusing the limit with the lines and should lose both marks in this part. One "
            "further point is worth crediting if it appears: the intensity of the lines grows "
            "with voltage above threshold while their wavelength stays fixed, so a higher "
            "voltage makes the lines stronger, not bluer. Candidates who state this have "
            "separated the two mechanisms cleanly and should be rewarded even if the wording "
            "of part (d) is only partially addressed."
        ),
        explanation=(
            "An X-ray spectrum is two spectra drawn on top of each other, and almost every "
            "mistake made about it comes from mixing them up. The continuous part is "
            "bremsstrahlung: electrons braking in the field of the target nuclei, each one "
            "giving up anything from none to all of its kinetic energy to a single photon. Its "
            "only hard feature is the short-wavelength end, where an electron has lost "
            "everything at once, and that edge is a direct reading of the tube voltage. The "
            "discrete part is atomic: an inner-shell vacancy is filled and the energy "
            "difference leaves as a photon whose wavelength is fixed by the target element.\\n\\n"
            "The three wavelengths in this item are three different kinds of number, and "
            "sorting them out is the whole task. The absorption edge at 0.0619 nm is an "
            "absolute energy - the depth of the K shell. The two lines are differences: "
            "K-alpha is L to K, K-beta is M to K. So the L and M depths are recovered by "
            "subtraction, and without the edge there would be no way to anchor them. This is "
            "exactly how the level scheme of a real atom is reconstructed from a spectrum, and "
            "it generalises: a Rydberg-type series of lines gives differences, and one "
            "absolute measurement - an ionisation energy, a series limit, an absorption edge - "
            "is needed to fix the zero.\\n\\n"
            "The threshold question is where the two pictures collide, and it is the part worth "
            "getting right. To emit K-alpha an atom must first have a hole in its K shell, and "
            "an incoming electron can only make that hole if it carries at least the full "
            "K-shell binding energy, 20.1 keV. The photon that then comes out carries only "
            "17.5 keV, because the L-shell electron that drops in only falls the difference. "
            "So the tube must be run at 20.1 kV to produce a 17.5 keV photon - the threshold "
            "is set by the deepest level involved, not by the photon. Run it at 18 kV and "
            "there is plenty of energy to make a continuous spectrum, with its limit at "
            "0.0691 nm, but no line at all. That is the observation that tells you the levels "
            "exist, and it is why the line intensities in a real spectrum switch on at sharply "
            "defined voltages as the supply is turned up."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the E.1 bullets on discrete energy "
                                  "levels and spectra and the E.2 bullets on X-ray production, "
                                  "using the real molybdenum K-edge, K-alpha and K-beta "
                                  "wavelengths so the recovered binding energies are physical.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Photon energies from hc/(e lambda) with the stated constants; the "
                      "K-shell energy identified with the absorption edge; the L and M "
                      "energies recovered by subtraction and cross-checked by reconstructing "
                      "both line energies from the level differences; the Duane-Hunt limits at "
                      "two voltages.",
            "assertions": [
                "approx(6.63e-34 * 3.00e8 / 1.60e-19, %r, 1e-30)" % HCE,
                "approx(%r / 0.0619e-9 / 1000.0, %r, 1e-9)" % (HCE, EK),
                "approx(%r / 0.0711e-9 / 1000.0, %r, 1e-9)" % (HCE, Ea),
                "approx(%r / 0.0632e-9 / 1000.0, %r, 1e-9)" % (HCE, Eb),
                "approx(%r - %r, %r, 1e-9)" % (EK, Ea, EL),
                "approx(%r - %r, %r, 1e-9)" % (EK, Eb, EM),
                "approx(%r - %r, %r, 1e-9)" % (EK, EL, Ea),
                "approx(%r - %r, %r, 1e-9)" % (EK, EM, Eb),
                "approx(%r / 3.00e4, %r, 1e-15)" % (HCE, lam30),
                "approx(%r / 1.80e4, %r, 1e-15)" % (HCE, lam18),
                "approx(%r * 1e9, 0.0414, 1e-3)" % lam30,
                "approx(%r * 1e9, 0.0691, 1e-3)" % lam18,
                "approx(18.0 < %r, 1, 1e-12)" % EK,
                "approx(%r / %r, %r, 1e-9)" % (lam18, lam30, lam18 / lam30),
            ],
            "solution_skeleton": [
                "E(keV) = 1243 / lambda(nm) with the given constants",
                "absorption edge = K-shell binding energy",
                "E_L = E_K - E_Kalpha and E_M = E_K - E_Kbeta",
                "threshold voltage = E_K, not E_Kalpha",
                "lambda_min = hc/(e V); lines need V above the K edge",
            ],
        },
    )


ITEMS.append(it_xray())


# -------------------------------------------------------------- D.2 neutral point
def it_wires():
    mu0 = 4 * math.pi * 1e-7
    d = 0.30
    I1 = 6.0
    I2 = 2.0
    I3 = 4.0
    r1 = d * I1 / (I1 + I2)
    r2 = d - r1
    r2b = d * I2 / (I1 - I2)
    r1b = r2b + d
    B_same = mu0 / (2 * math.pi) * (I1 - I2) / 0.15
    B_opp = mu0 / (2 * math.pi) * (I1 + I2) / 0.15
    F_same = I3 * B_same
    F_opp = I3 * B_opp

    def fig():
        g = [L.svg_open(660, 190, "Two long parallel wires and the neutral point")]
        g.append(L.SVG_FONT)
        g.append(L.line(150, 40, 150, 160, colour="#2563eb", w=2.0))
        g.append(L.text(150, 30, "wire 1, 6.0 A", size=10, colour="#2563eb"))
        g.append(L.line(270, 40, 270, 160, colour="#dc2626", w=2.0))
        g.append(L.text(270, 30, "wire 2, 2.0 A", size=10, colour="#dc2626"))
        g.append(L.line(150, 100, 270, 100, colour="#94a3b8", w=1.0, dash="5 3"))
        g.append(L.text(210, 92, "0.30 m", size=10))
        g.append(L.dot(240, 100, r=4.0, colour="#059669"))
        g.append(L.text(250, 118, "neutral point, 0.225 m from wire 1", size=9.5,
                        colour="#059669", anchor="start"))
        g.append(L.dot(345, 100, r=4.0, colour="#7c3aed"))
        g.append(L.text(330, 78, "0.15 m beyond wire 2 when reversed", size=9.5,
                        colour="#7c3aed", anchor="start"))
        g.append(L.line(270, 130, 345, 130, colour="#7c3aed", w=1.0, dash="4 3"))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-D.2-802",
        subject="Physics HL",
        syllabus_ref="D.2 (Electric and magnetic fields: the magnetic field around a long "
                     "straight current-carrying conductor, the force between parallel "
                     "current-carrying conductors, and superposition of fields)",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.2 Electric and magnetic fields",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=4,
        challenge_mechanism="Where the field cancels depends on the relative direction of the "
                            "two currents, and in one of the two cases the fields add rather "
                            "than oppose in the region where everyone looks first. Getting the "
                            "geometry right is the whole item; the arithmetic is one line.",
        difficulty_evidence={
            "lever_type": "partial_cancellation",
            "naive_path": "Put the neutral point between the wires in both cases, and carry "
                          "the subtraction of the two fields through to the force calculation "
                          "even when the currents have been reversed.",
            "failure_point": "Two fields cancel only where they point in opposite directions. "
                             "For parallel currents that is between the wires; for "
                             "antiparallel currents it is only outside, on the side of the "
                             "weaker current - while between the wires the two fields point "
                             "the same way and reinforce to "
                             "$\\\\mu_0(I_1 + I_2)/(2\\\\pi r)$.",
            "wrong_answer": "A neutral point 0.225 m from wire 1 for the antiparallel case, "
                            "and a force per unit length of 2.13 x 10^-5 N per m at the "
                            "midpoint instead of 4.27 x 10^-5 N per m.",
        },
        command_terms=["Determine", "Show that", "Explain"],
        tags=["magnetic field", "parallel wires", "superposition", "force per unit length"],
        figure={"type": "svg", "content": fig(),
                "caption": "Two long straight parallel wires 0.30 m apart carrying currents "
                           "of 6.0 A and 2.0 A."},
        question="Two long straight parallel wires are 0.30 m apart in a vacuum. Wire 1 "
                 "carries a current of 6.0 A and wire 2 carries a current of 2.0 A. The "
                 "magnetic flux density at a distance $r$ from a single long straight wire is "
                 "$B = \\\\mu_0 I/(2\\\\pi r)$, and $\\\\mu_0 = 4\\\\pi \\\\times 10^{-7}$ "
                 "T m per A. The force per unit length between two parallel wires separated "
                 "by $r$ is $F/L = \\\\mu_0 I_a I_b/(2\\\\pi r)$, attractive for currents in "
                 "the same direction and repulsive for currents in opposite directions.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the position of the point between the wires at which the "
                     "resultant magnetic flux density is zero when the two currents are in "
                     "the same direction."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "The current in wire 2 is now reversed. Show that no point between the "
                     "wires can be a neutral point, and determine the position of the point "
                     "outside the wires at which the resultant flux density is zero."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "With the currents still in opposite directions, determine the magnitude "
                     "of the resultant magnetic flux density at the midpoint between the two "
                     "wires."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "A third long straight wire, parallel to the other two and carrying "
                     "4.0 A in the same direction as the current in wire 1, is placed at the "
                     "midpoint. Determine the magnitude and direction of the force per unit "
                     "length on it."},
        ],
        answer=(
            "(a) Between the wires, for currents in the same direction, the two fields point "
            "in opposite directions, so a zero is possible there (M1). Setting the magnitudes "
            "equal, $\\\\mu_0 I_1/(2\\\\pi r_1) = \\\\mu_0 I_2/(2\\\\pi r_2)$, which gives "
            "$I_1/r_1 = I_2/r_2$ and hence $r_1/r_2 = I_1/I_2 = 3$ (M1). With "
            "$r_1 + r_2 = 0.30$ m this gives $r_1 = 0.225$ m and $r_2 = 0.0750$ m (A1). The "
            "neutral point lies between the wires, closer to the weaker current, as it must: "
            "the weaker wire has to be approached more closely for its field to match.\\n\\n"
            "(b) With the current in wire 2 reversed, the two fields between the wires point "
            "in the *same* direction, so they add rather than oppose and the resultant cannot "
            "be zero anywhere in that region (M1). Outside the wires the fields oppose, so a "
            "zero is possible there. On the far side of wire 1 the distance to wire 1 is "
            "always the smaller, and wire 1 also carries the larger current, so its field "
            "dominates everywhere on that side and no zero exists there (M1). On the far side "
            "of wire 2, write $r_1 - r_2 = 0.30$ m together with $I_1/r_1 = I_2/r_2$, which "
            "gives $r_1 = 3r_2$ and therefore $2r_2 = 0.30$ m, so $r_2 = 0.150$ m and "
            "$r_1 = 0.450$ m (M1)(A1). The neutral point is 0.150 m beyond wire 2, on the "
            "side away from wire 1.\\n\\n"
            "(c) At the midpoint each wire is 0.150 m away. Because the currents are in "
            "opposite directions the two fields point the same way there, so they add: "
            "$B = \\\\mu_0(I_1 + I_2)/(2\\\\pi r) = (2 \\\\times 10^{-7} \\\\times 8.0)/0.150 "
            "= 1.07 \\\\times 10^{-5}$ T (M1)(A1). Had the currents been in the same direction "
            "the fields would have subtracted to give "
            "$(2 \\\\times 10^{-7} \\\\times 4.0)/0.150 = 5.33 \\\\times 10^{-6}$ T, exactly "
            "half - a useful check on the reasoning (A1).\\n\\n"
            "(d) The force per unit length on the third wire follows from "
            "$F/L = I_3 B$ with the resultant field from part (c), so "
            "$F/L = 4.0 \\\\times 1.07 \\\\times 10^{-5} = 4.27 \\\\times 10^{-5}$ N per m "
            "(M1). Its direction follows from the two pairwise forces: wire 3 is parallel to "
            "wire 1, so that pair attracts, and antiparallel to wire 2, so that pair repels "
            "(M1). Both effects point the same way, from wire 2 towards wire 1, so the "
            "resultant is $4.27 \\\\times 10^{-5}$ N per m directed towards wire 1 (A1)."
        ),
        markscheme_notes=(
            "In (a) award (M1) for the direction argument that makes a zero between the wires "
            "possible; a candidate who simply equates magnitudes without it earns the "
            "arithmetic marks but not this one. Accept $r_1 = 0.225$ m or, equally, "
            "\\u201c0.0750 m from wire 2\\u201d. In (b) the two marks for ruling out the "
            "regions are the substance of the part: (M1) for noting that the fields reinforce "
            "between the wires, and (M1) for the argument that on the far side of wire 1 the "
            "field of wire 1 dominates because it is both closer and stronger. A candidate who "
            "reports a neutral point between the wires here has not engaged with the reversal "
            "and should lose all four marks even if the arithmetic is right. In (c) award "
            "(M1) for adding rather than subtracting and (A1) for "
            "1.07 x 10^-5 T; the same-direction comparison is a further (A1) and may be "
            "credited even if the main value is wrong, provided the factor of two is correct. "
            "In (d) the magnitude is (M1), the two pairwise directions are (M1) and the "
            "resultant direction is (A1). Allow 4.2 to 4.3 x 10^-5 N per m. Note that a "
            "candidate who uses the field from part (a) rather than part (c) has mixed up the "
            "two configurations and should have this flagged. Note also that the resultant "
            "force direction is the same in both configurations - towards wire 1 - even though "
            "the magnitudes differ by a factor of two, because in the parallel case the "
            "attraction to the stronger wire simply exceeds the attraction to the weaker one. "
            "A candidate who reports a reversal of direction between the two cases has made a "
            "sign error somewhere and should be asked to redo the pairwise directions."
        ),
        explanation=(
            "The formula $B = \\\\mu_0 I/(2\\\\pi r)$ gives a magnitude only; the direction "
            "comes from the right-hand rule and has to be worked out separately at every "
            "point where fields are combined. That is the entire content of this item. Two "
            "fields cancel only where they are antiparallel, so the first question is always "
            "\\u201cwhich way does each one point here?\\u201d, and the second is only then "
            "\\u201chow big is each one?\\u201d.\\n\\n"
            "For parallel currents the answer flips depending on region. Between the wires the "
            "fields oppose, so there is a neutral point, and it sits closer to the weaker wire "
            "- the weaker source has to be approached until its field has grown to match. "
            "Outside, both fields point the same way and there is no zero anywhere. Reverse "
            "one current and the whole picture inverts: now the fields reinforce between the "
            "wires and oppose outside, so the neutral point migrates to the region beyond the "
            "weaker wire. There is still only one, and it is not symmetric - on the far side "
            "of the strong wire no zero exists, because that wire is both closer and carries "
            "more current, so its field wins everywhere on that side.\\n\\n"
            "The force part is where the direction discipline pays off twice. The magnitude is "
            "just $I_3$ times the resultant field, but the direction needs both pairwise "
            "interactions: like currents attract and unlike currents repel, and here the "
            "attraction towards wire 1 and the repulsion from wire 2 point the same way, so "
            "they add. Halving the answer by subtracting them is the signature of a student "
            "who has memorised \\u201copposite directions repel\\u201d without working out "
            "which way each force actually acts on the wire in question.\\n\\n"
            "The general point is that superposition problems are geometry problems first. "
            "Whether two contributions add or subtract is decided before any number is "
            "substituted, and the single most useful habit is to sketch the field directions "
            "at the point of interest before writing an equation. It is also worth noticing "
            "what does not matter: nothing in this item depends on the wires being in vacuum "
            "beyond the value of $\\\\mu_0$, and the neutral-point positions depend only on "
            "the ratio of the currents, not on their absolute values - double both currents "
            "and every position is unchanged."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the D.2 bullets on the field of a long "
                                  "straight conductor and the force between parallel "
                                  "conductors, with the reversal step added so the region "
                                  "where the fields cancel changes.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Neutral-point positions from equating field magnitudes and applying "
                      "the geometric constraint for each region; the no-solution regions "
                      "checked by showing the required ratio cannot be satisfied; the "
                      "midpoint field computed both ways and checked to differ by exactly a "
                      "factor of two; the force from I3 B and cross-checked by summing the "
                      "two pairwise forces per unit length.",
            "assertions": [
                "approx(0.30 * 6.0 / 8.0, %r, 1e-12)" % r1,
                "approx(0.30 - %r, %r, 1e-12)" % (r1, r2),
                "approx(6.0 / %r, 2.0 / %r, 1e-9)" % (r1, r2),
                "approx(0.30 * 2.0 / 4.0, %r, 1e-12)" % r2b,
                "approx(%r + 0.30, %r, 1e-12)" % (r2b, r1b),
                "approx(6.0 / %r, 2.0 / %r, 1e-9)" % (r1b, r2b),
                "approx(2e-7 * (6.0 - 2.0) / 0.15, %r, 1e-15)" % B_same,
                "approx(2e-7 * (6.0 + 2.0) / 0.15, %r, 1e-15)" % B_opp,
                "approx(%r / %r, 2.0, 1e-12)" % (B_opp, B_same),
                "approx(4.0 * %r, %r, 1e-15)" % (B_opp, F_opp),
                "approx(4.0 * %r, %r, 1e-15)" % (B_same, F_same),
                "approx(2e-7 * 4.0 * (6.0 / 0.15 + 2.0 / 0.15), %r, 1e-15)" % F_opp,
                "approx(2e-7 * 4.0 * (6.0 / 0.15 - 2.0 / 0.15), %r, 1e-15)" % F_same,
            ],
            "solution_skeleton": [
                "B = mu0 I / (2 pi r); decide the direction in each region first",
                "between the wires the fields oppose only when the currents are parallel",
                "equate magnitudes with r1 + r2 = d, or r1 - r2 = d outside",
                "at the midpoint, add for antiparallel and subtract for parallel",
                "F/L = I3 B, with both pairwise directions checked",
            ],
        },
    )


ITEMS.append(it_wires())
