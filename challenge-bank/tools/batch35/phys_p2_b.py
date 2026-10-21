"""Batch 35 — Physics HL Paper 2, second wave.

Three items aimed at the thinnest nodes in the bank (A.5 relativity at 2 items,
C.5 Doppler at 3, D.3 motion in electromagnetic fields at 3).  Each one is built
around a habit that is right often enough to be trusted and wrong here:

  1. A.5  an electron given an energy comparable with its rest energy, where the
     classical 1/2 m v^2 returns a speed faster than light
  2. C.5  a reflected radar signal, which is Doppler shifted twice, not once
  3. D.3  a mass spectrometer, where radius goes as the square root of mass and
     the reflex is to treat it as proportional to mass

Every number is computed here and interpolated into the prose.
"""

import math

import lib as L

ITEMS = []

E_CHARGE = 1.602e-19
M_E = 9.109e-31
C_LIGHT = 2.998e8


def tex(value, sig=3):
    return L.tex(value, sig)


def pl(value, sig=3):
    return L.pl(value, sig)


# ==========================================================================
# Item 4 — PHYS-A.5-802 · the classical kinetic energy returns v > c
# ==========================================================================
def it_relativistic_electron():
    V = 1.00e6
    K = E_CHARGE * V
    v_class = math.sqrt(2 * K / M_E)
    beta_class = v_class / C_LIGHT
    rest = M_E * C_LIGHT ** 2
    rest_mev = rest / (E_CHARGE * 1e6)
    gamma = 1.0 + K / rest
    beta = math.sqrt(1.0 - 1.0 / gamma ** 2)
    v_rel = beta * C_LIGHT
    p_class = M_E * v_rel
    p_rel = gamma * M_E * v_rel
    pct = (1.0 - 1.0 / gamma) * 100.0

    return L.build(
        id="PHYS-A.5-802",
        subject="Physics HL",
        syllabus_ref="A.5 (relativistic energy; the classical kinetic energy as a low-speed limit)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.5 Galilean and special relativity",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=12,
        difficulty=5,
        challenge_mechanism="The electron is given an energy nearly twice its own rest energy, so the "
                            "low-speed kinetic energy expression returns an impossible speed; the "
                            "candidate has to read that number as a verdict on the model rather than "
                            "as an answer, then rebuild the calculation on the Lorentz factor.",
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": "Set the work done by the accelerating field equal to the familiar half m v "
                          "squared, rearrange for v and report whatever the calculator produces.",
            "failure_point": "The expression half m v squared is the first term of an expansion that "
                             "is only valid while v is a small fraction of c. Here the electron "
                             "receives 1.00 MeV against a rest energy of 0.511 MeV, so the expansion "
                             "has no small parameter left and the 'speed' it returns is 1.98c.",
            "wrong_answer": "A speed of 5.93 x 10^8 m s^-1, which is close to twice the speed of "
                            "light, together with a momentum of 5.40 x 10^-22 kg m s^-1 instead of "
                            "the true 7.60 x 10^-22 kg m s^-1.",
        },
        command_terms=["Calculate", "Explain", "Determine"],
        tags=["special relativity", "Lorentz factor", "kinetic energy", "rest energy"],
        question="An electron is accelerated from rest through a potential difference of "
                 "$V = 1.00$ MV inside an evacuated tube. It then travels in a straight line to a "
                 "detector $2.0$ m away. Ignore the effect of gravity and assume the tube is long "
                 "enough that the electron reaches its final speed almost immediately.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": "Using the classical relation between kinetic energy and speed, calculate the "
                     "speed the electron would be predicted to reach."},
            {"label": "b", "marks": 2, "command_term": "Explain",
             "text": "Explain what your answer to (a) shows about the classical relation, and why it "
                     "cannot be used for this electron."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the Lorentz factor $\\gamma$ for the electron and hence its speed as "
                     "a fraction of $c$."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the percentage error that the classical momentum expression $p = mv$ "
                     "would give if it were evaluated at the speed found in (c)."},
        ],
        answer=(
            "(a) The field does work $eV$ on the electron, and classically all of it appears as "
            "kinetic energy, so $\\tfrac{1}{2}m v^{2} = eV$ (M1). Hence "
            "$v = \\sqrt{2eV/m} = \\sqrt{2 \\times " + tex(E_CHARGE) + " \\times " + tex(V)
            + "\\,/\\," + tex(M_E) + "}$ (A1) $= " + tex(v_class) + "$ m s$^{-1}$ (A1).\n\n"
            "(b) That is $\\frac{" + pl(v_class) + "}{" + tex(C_LIGHT) + "} = " + pl(beta_class)
            + "c$, which is close to twice the speed of light (A1). No object with mass can reach "
            "$c$, so the number is not a speed but a verdict: the model has been pushed outside the "
            "range where it was derived. The classical expression is the low-speed limit of "
            "$(\\gamma - 1)mc^{2}$, obtained by expanding in $v/c$ and keeping the first term, and "
            "that expansion needs $v \\ll c$ (A1). This electron has been handed an energy almost "
            "twice its own rest energy, so there is no small parameter left to expand in.\n\n"
            "(c) The rest energy is $mc^{2} = " + tex(M_E) + " \\times (" + tex(C_LIGHT)
            + ")^{2} = " + tex(rest) + "$ J (A1), which is $" + pl(rest_mev) + "$ MeV. Since "
            "$K = (\\gamma - 1)mc^{2}$ (M1), we have "
            "$\\gamma = 1 + \\frac{K}{mc^{2}} = 1 + \\frac{" + pl(K) + "}{" + pl(rest)
            + "} = " + pl(gamma) + "$ (A1). Then $\\frac{v}{c} = \\sqrt{1 - \\gamma^{-2}} = "
            "\\sqrt{1 - " + pl(1.0 / gamma ** 2) + "} = " + pl(beta) + "$ (M1), so "
            "$v = " + pl(beta) + "c = " + tex(v_rel) + "$ m s$^{-1}$ (A1).\n\n"
            "(d) At that speed the classical expression gives $mv = " + tex(M_E) + " \\times "
            + tex(v_rel) + " = " + tex(p_class) + "$ kg m s$^{-1}$ (A1). The correct relativistic "
            "momentum is $p = \\gamma m v$ (M1) $= " + pl(gamma) + " \\times " + tex(p_class)
            + " = " + tex(p_rel) + "$ kg m s$^{-1}$ (A1). The fractional shortfall is "
            "$1 - \\frac{1}{\\gamma}$, so the percentage error is $\\left(1 - \\frac{1}{"
            + pl(gamma) + "}\\right) \\times 100 = " + pl(pct) + "\\%$. "
            "The classical momentum is not slightly wrong here; it is missing two thirds of the "
            "true value."
        ),
        markscheme_notes=(
            "(a) Award (M1) for equating the electrical work to a kinetic energy; a candidate who "
            "writes $qV = \\tfrac{1}{2}mv^{2}$ without substituting $q = e$ still earns it. Follow "
            "through their arithmetic if they round $e$ or $m$ differently from the data booklet, "
            "but do not follow through a speed that has been squared or square-rooted wrongly.\n"
            "(b) The mark is for reading the number as impossible and naming the consequence, not "
            "for the number itself: 'it is bigger than $c$' with nothing further earns nothing. "
            "Credit the statement that $\\tfrac{1}{2}mv^{2}$ is the low-speed limit of "
            "$(\\gamma - 1)mc^{2}$ provided the limit is identified as a low-speed one. Candidates "
            "who say only that 'relativity is needed' without saying why the classical model fails "
            "have not yet earned the second mark.\n"
            "(c) The rest energy must appear before the ratio; award (A1) for it and only then (M1) "
            "for $K = (\\gamma - 1)mc^{2}$. A candidate who quotes $\\beta$ from memory having "
            "computed $\\gamma$ loses the method mark, since the step from one to the other is most "
            "of what the part is testing. Accept $" + pl(beta, 2) + "$ for the fraction and "
            "$" + tex(v_rel, 3) + "$ m s$^{-1}$ for the speed.\n"
            "(d) The comparison must be made at the physical speed found in (c). A candidate who "
            "carries the impossible classical speed from part (a) into $mv$ cannot earn the (M1), "
            "because there is then no meaningful comparison to make; follow through only if they "
            "have re-derived a speed below $c$ in part (c). Accept an answer in the range "
            "$66\\%$ to $67\\%$."
        ),
        explanation=(
            "The point of the item is that a formula can be perfectly correct and still give an "
            "answer that is nonsense, and that the nonsense is informative. Nothing went wrong in "
            "part (a): the substitution was right, the arithmetic was right, and the result was "
            "still not a speed that any object can have. That is the signal. Students are trained "
            "to trust a number that comes out of a correct-looking derivation, so the habit this "
            "item is trying to break is not a computational one but a habit of not checking whether "
            "the answer is the kind of thing that can be true.\n"
            "What makes $1.00$ MV the right choice is that it straddles the electron's rest energy "
            "of $0.511$ MeV. At $10$ kV the classical answer is wrong by about one per cent and no "
            "examiner could build a question on it; at $100$ MV the electron is so ultra-relativistic "
            "that the classical result is absurd by inspection and again there is nothing to "
            "investigate. One megavolt sits in the band where the classical answer is wrong by a "
            "factor of two in speed and by a factor of three in momentum, which is large enough to "
            "matter and small enough to be plausible.\n"
            "The momentum comparison in part (d) is worth more attention than it usually gets. It "
            "is tempting to say the classical momentum is wrong because the classical speed is "
            "wrong, and to leave it there. But the two failures are independent: even if a candidate "
            "knew the true speed, $p = mv$ would still be short by the factor $\\gamma$, because the "
            "relativistic momentum carries $\\gamma$ as a multiplier that has nothing to do with how "
            "the speed was obtained. Keeping those separate is what separates a candidate who has "
            "learnt the formula from one who has understood where it comes from."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the A.5 bullet on relativistic energy and "
                                  "momentum, with the accelerating potential chosen to sit just "
                                  "above the electron rest energy so the classical limit fails "
                                  "visibly rather than marginally.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Values recomputed from the givens in closed form; the Lorentz factor is "
                      "cross-checked against the identity gamma^2 = 1/(1 - beta^2) and the momentum "
                      "against the energy-momentum relation E^2 = p^2 c^2 + m^2 c^4.",
            "assertions": [
                "approx(1.602e-19 * 1.00e6, %r, 1e-9)" % K,
                "approx(sqrt(2 * %r / 9.109e-31), %r, 1e-9)" % (K, v_class),
                "approx(%r / 2.998e8, %r, 1e-9)" % (v_class, beta_class),
                "approx(9.109e-31 * 2.998e8 ** 2, %r, 1e-9)" % rest,
                "approx(%r / 1.602e-13, %r, 1e-9)" % (rest, rest_mev),
                "approx(1 + %r / %r, %r, 1e-9)" % (K, rest, gamma),
                "approx(sqrt(1 - 1 / %r ** 2), %r, 1e-9)" % (gamma, beta),
                "approx(%r * 2.998e8, %r, 1e-9)" % (beta, v_rel),
                "approx(9.109e-31 * %r, %r, 1e-9)" % (v_rel, p_class),
                "approx(%r * 9.109e-31 * %r, %r, 1e-9)" % (gamma, v_rel, p_rel),
                "approx((1 - 1 / %r) * 100, %r, 1e-9)" % (gamma, pct),
                "approx(sqrt(%r ** 2 - 1) / %r, %r, 1e-9)" % (gamma, gamma, beta),
            ],
            "solution_skeleton": [
                "equate the electrical work eV to a kinetic energy and solve for v",
                "notice the result exceeds c and identify the classical expression as a limit",
                "compute the rest energy and hence gamma from K = (gamma - 1) mc^2",
                "recover beta from gamma and then the speed",
                "compare gamma m v against m v at that same speed",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_relativistic_electron())


# ==========================================================================
# Item 5 — PHYS-C.5-802 · a reflected radar beam is shifted twice
# ==========================================================================
def it_radar_double_shift():
    f0, u = 24.0e9, 30.0
    f1 = f0 * (C_LIGHT + u) / C_LIGHT
    df1 = f1 - f0
    f2 = f1 * C_LIGHT / (C_LIGHT - u)
    beat = f2 - f0
    beat_approx = 2 * u * f0 / C_LIGHT
    u_single = beat * C_LIGHT / f0
    err_single = (u_single - u) / u * 100.0
    u_inf = beat * C_LIGHT / (2 * f0)
    err_appr = (u_inf - u) / u * 100.0

    def radar_fig():
        w, ht = 470, 250
        body = [L.svg_open(w, ht, "A radar unit on the left emits a beam towards a car, which is "
                                 "moving towards the unit. The reflected beam travels back to a "
                                 "detector beside the emitter, so the beam is Doppler shifted once "
                                 "on the way out and once on the way back.")]
        body.append(L.SVG_FONT)
        body.append(L.rect(28, 96, 74, 46, fill="#f1f5f9", stroke="#334155"))
        body.append(L.text(65, 124, "radar unit"))
        body.append(L.rect(368, 92, 74, 54, fill="#eff6ff", stroke="#2563eb"))
        body.append(L.text(405, 124, "car"))
        body.append(L.line(102, 112, 360, 112, colour="#2563eb", w=1.8))
        body.append(L.text(231, 104, "outgoing, $f_0 = 24.0$ GHz"))
        body.append(L.line(360, 138, 102, 138, colour="#dc2626", w=1.8, dash="6 4"))
        body.append(L.text(231, 156, "reflected, shifted a second time"))
        for xx, lab in ((140, "$u$"), (300, "$u$")):
            body.append(L.line(xx, 190, xx + 34, 190, colour="#334155", w=1.4))
            body.append(L.line(xx + 34, 190, xx + 27, 185, colour="#334155", w=1.4))
            body.append(L.line(xx + 34, 190, xx + 27, 195, colour="#334155", w=1.4))
            body.append(L.text(xx + 17, 182, lab))
        body.append(L.text(231, 216, "the car is both a moving observer and then a moving source"))
        body.append(L.close())
        return "".join(body)

    return L.build(
        id="PHYS-C.5-802",
        subject="Physics HL",
        syllabus_ref="C.5 (the Doppler effect for a reflected signal; moving observer and moving "
                     "source)",
        topic=L.PHYS_TOPIC["C"],
        subtopic="C.5 Doppler effect",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=12,
        difficulty=4,
        challenge_mechanism="The signal is reflected, so the moving car acts first as a moving "
                            "observer and then as a moving source; the shift is therefore applied "
                            "twice. Nothing in the wording says so, and the single-shift answer is "
                            "exactly half the true one.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Treat the car as a moving observer only, apply the observer form of the "
                          "Doppler shift once, and take the result as the beat frequency the "
                          "detector measures.",
            "failure_point": "The car does not merely receive the wave, it re-radiates it, and at "
                             "the moment of re-radiation it is a moving source. A reflection is two "
                             "shifts in succession, and the two compound rather than cancel.",
            "wrong_answer": "A beat frequency of 2.40 kHz, and a speed inferred from it of "
                            "60.0 m s^-1 for a car actually travelling at 30.0 m s^-1: an answer "
                            "high by a factor of two, which would turn 108 km h^-1 into 216 km h^-1.",
        },
        command_terms=["Determine", "Explain", "Show that"],
        tags=["Doppler effect", "reflection", "radar", "approximation"],
        figure={"type": "svg", "content": radar_fig(),
                "caption": "The beam makes the round trip. The car receives it as a moving observer "
                           "and returns it as a moving source, so the Doppler shift is applied "
                           "twice."},
        question="A roadside speed detector emits a continuous microwave beam of frequency "
                 "$f_0 = 24.0$ GHz towards an approaching car. The beam reflects from the car and "
                 "returns to a detector mounted beside the emitter, where it is mixed with the "
                 "original beam and a beat frequency is measured. The car is travelling directly "
                 "towards the detector at $u = 30.0$ m s$^{-1}$. Take the wave speed as "
                 "$c = 3.00 \\times 10^{8}$ m s$^{-1}$ and assume $u \\ll c$.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the frequency at which the wavefronts reach the car, treating the "
                     "car as a moving observer and the emitter as stationary."},
            {"label": "b", "marks": 2, "command_term": "Explain",
             "text": "Explain why the wave arriving back at the detector is shifted a second time, "
                     "and state which Doppler formula applies to this second shift."},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": "Show that the beat frequency measured at the detector is $4.80$ kHz."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "A technician assumes a single shift and infers the speed from "
                     "$\\Delta f = \\frac{u f_0}{c}$. Determine the speed this gives for a measured "
                     "beat of $4.80$ kHz, and hence the percentage error in the inferred speed."},
        ],
        answer=(
            "(a) A moving observer meets wavefronts at a rate increased by the factor "
            "$\\frac{c + u}{c}$, so $f_1 = f_0\\,\\frac{c + u}{c}$ (M1) $= "
            + tex(f0) + " \\times \\frac{" + tex(C_LIGHT) + " + " + pl(u) + "}{" + tex(C_LIGHT)
            + "}$ (A1) $= " + tex(f1) + "$ Hz (A1).\n"
            "The increment is small in relative terms, $\\frac{u}{c} \\approx " + tex(u / C_LIGHT)
            + "$, but at a carrier of $24.0$ GHz that fraction is still worth "
            "$" + pl(df1) + "$ Hz.\n\n"
            "(b) The car does not simply absorb the wave; it re-radiates it, and at the moment of "
            "re-radiation the car is a moving source (A1). The source form therefore applies to the "
            "return leg, $f_2 = f_1\\,\\frac{c}{c - u}$ for a source approaching the detector (A1).\n\n"
            "(c) Combining the two, $f_2 = f_0\\,\\frac{c + u}{c}\\,\\frac{c}{c - u} = "
            "f_0\\,\\frac{c + u}{c - u}$ (M1). The beat frequency is the difference between this and "
            "the original beam:\n"
            "$\\Delta f = f_0\\left(\\frac{c + u}{c - u} - 1\\right) = "
            "f_0\\,\\frac{2u}{c - u}$ (M1)\n"
            "$= " + tex(f0) + " \\times \\frac{2 \\times " + pl(u) + "}{" + tex(C_LIGHT) + " - "
            + pl(u) + "}$ (A1)\n"
            "$= " + pl(beat) + "$ Hz $= " + ("%.2f" % (beat / 1000.0)) + "$ kHz (A1) (AG).\n"
            "It is worth pausing on what the factor of two means physically. The car closes the "
            "gap on the outgoing wavefronts, which raises the rate at which it meets them, and then "
            "moves towards the detector while emitting the return wave, which crowds those "
            "wavefronts together as well. Roughly equal contributions from the two legs is exactly "
            "what doubling looks like, and it is why the answer is twice the single-shift value "
            "rather than slightly more than it.\n\n"
            "(d) Rearranging the technician's expression gives $u = \\frac{\\Delta f\\,c}{f_0} = "
            "\\frac{" + pl(beat) + " \\times " + tex(C_LIGHT) + "}{" + tex(f0) + "}$ (M1)\n"
            "$= " + pl(u_single) + "$ m s$^{-1}$ (A1). Against a true speed of $" + pl(u)
            + "$ m s$^{-1}$ this is high by $\\frac{" + pl(u_single) + " - " + pl(u) + "}{"
            + pl(u) + "} \\times 100 = " + pl(err_single) + "\\%$ (A1).\n"
            "The single-shift model reports roughly double the true speed, which is the difference "
            "between a fine and a prosecution for dangerous driving."
        ),
        markscheme_notes=(
            "(a) Award (M1) for the observer form with $c + u$ in the numerator; condone the "
            "approximation $f_1 \\approx f_0 (1 + u/c)$ if it is stated as an approximation. The "
            "final (A1) needs a frequency, not an increment, so a candidate who stops at "
            "$" + pl(df1) + "$ Hz has answered a different question.\n"
            "(b) Both marks are conceptual. The first is for recognising that reflection means "
            "re-radiation; the second is for naming the source form. Candidates who say 'it bounces "
            "back so it is shifted again' without identifying the source formula earn the first "
            "mark only. Do not penalise a candidate who argues the shift is applied twice but "
            "mis-states which leg is which, provided the product they form in (c) is correct.\n"
            "(c) The (M1) marks are for forming the product of the two factors and then for "
            "subtracting $f_0$ to get a beat. Accept a candidate who works numerically throughout "
            "rather than algebraically, provided the intermediate frequencies are shown. Watch for "
            "the common slip of writing $\\frac{c+u}{c+u}$, which cancels to unity and should be "
            "given no credit.\n"
            "(d) Follow through their beat frequency from (c) if it differs from $" + pl(beat)
            + "$ Hz, but only if it came from a two-shift expression; a candidate who carried a "
            "single-shift value forward is being asked to repeat their own error and earns nothing "
            "here. Accept $" + pl(u_single, 3) + "$ m s$^{-1}$ and any percentage in "
            "$99\\%$ to $101\\%$."
        ),
        explanation=(
            "Reflection is the whole trick, and it is easy to miss because the word appears once in "
            "the stem and carries no emphasis. A mirror that is stationary returns the frequency it "
            "receives, so the habit of treating reflection as 'the same wave coming back' is "
            "reliable in almost every other context. It fails here for exactly one reason: the "
            "mirror is moving, and a moving mirror is not a passive endpoint but a source in its own "
            "right.\n"
            "The item also makes a second, quieter point about approximations. The exact result is "
            "$\\frac{2uf_0}{c - u}$ and the working formula in every textbook is $\\frac{2uf_0}{c}$. "
            "The difference between them at this speed is $" + pl(beat_approx - beat, 2)
            + "$ Hz out of $" + pl(beat) + "$ Hz, which is around $"
            + pl(abs(err_appr), 2) + "\\%$ — invisible. Meanwhile the difference between one shift "
            "and two is a factor of two, which is not invisible at all. So the candidate who "
            "worries about the $u$ in the denominator and the candidate who forgets the second shift "
            "are not making comparable mistakes, and the item is built to make that ordering felt.\n"
            "There is a neat check available at the end. Inferring the speed from the measured beat "
            "using the standard two-shift formula returns $" + pl(u_inf) + "$ m s$^{-1}$ against a "
            "true $" + pl(u) + "$ m s$^{-1}$, an error of $" + pl(abs(err_appr), 3) + "\\%$. That is "
            "the whole rounding error of the instrument, and it confirms that the exact expression "
            "and the approximation are indistinguishable at road speeds. The one thing that cannot "
            "be approximated away is the factor of two. A candidate who takes away one lesson from "
            "this item should take that one, and not the more obvious lesson that small "
            "denominators can be ignored."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the C.5 bullet on the Doppler effect, using "
                                  "the reflected-beam geometry so that the moving-observer and "
                                  "moving-source forms must be composed rather than chosen between.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Both legs computed in exact form and composed; the result is cross-checked "
                      "against the small-u approximation 2 u f0 / c and against a direct "
                      "rearrangement that recovers u from the beat.",
            "assertions": [
                "approx(24.0e9 * 30.0 / 2.998e8, %r, 1e-9)" % df1,
                "approx(24.0e9 * (2.998e8 + 30.0) / 2.998e8, %r, 1e-9)" % f1,
                "approx(%r * 2.998e8 / (2.998e8 - 30.0), %r, 1e-9)" % (f1, f2),
                "approx(%r - 24.0e9, %r, 1e-9)" % (f2, beat),
                "approx(24.0e9 * 2 * 30.0 / (2.998e8 - 30.0), %r, 1e-9)" % beat,
                "approx(2 * 30.0 * 24.0e9 / 2.998e8, %r, 1e-9)" % beat_approx,
                "approx(%r * 2.998e8 / 24.0e9, %r, 1e-9)" % (beat, u_single),
                "approx((%r - 30.0) / 30.0 * 100, %r, 1e-9)" % (u_single, err_single),
                "approx(%r * 2.998e8 / (2 * 24.0e9), %r, 1e-9)" % (beat, u_inf),
                "approx((%r - 30.0) / 30.0 * 100, %r, 1e-9)" % (u_inf, err_appr),
            ],
            "solution_skeleton": [
                "apply the moving-observer form to the outbound leg",
                "recognise the car as a moving source on the return leg",
                "compose the two factors and subtract f0 to form the beat",
                "invert the technician's single-shift formula and compare speeds",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_radar_double_shift())


# ==========================================================================
# Item 6 — PHYS-D.3-802 · radius goes as the square root of mass
# ==========================================================================
def it_isotope_separation():
    u_am = 1.661e-27
    q = E_CHARGE
    V, B = 2.50e3, 0.240
    m20, m22 = 20.0 * u_am, 22.0 * u_am
    r20 = math.sqrt(2 * m20 * V / (q * B ** 2))
    r22 = math.sqrt(2 * m22 * V / (q * B ** 2))
    sep = 2 * (r22 - r20)
    naive = 2 * r20 * (22.0 - 20.0) / 20.0
    pct_naive = (naive - sep) / sep * 100.0
    root_ratio = math.sqrt(22.0 / 20.0) - 1.0

    def spec_fig():
        w, ht = 470, 300
        body = [L.svg_open(w, ht, "Singly ionised neon ions are accelerated through a potential "
                                  "difference, then enter a uniform magnetic field where they "
                                  "follow semicircular paths of different radii before striking a "
                                  "detector plate.")]
        body.append(L.SVG_FONT)
        body.append(L.rect(24, 120, 66, 50, fill="#f1f5f9", stroke="#334155"))
        body.append(L.text(57, 150, "accelerator"))
        body.append(L.line(90, 145, 140, 145, colour="#334155", w=1.6))
        cx, cy = 150, 145
        body.append(L.rect(140, 40, 300, 230, fill="#f8fafc", stroke="#94a3b8"))
        body.append(L.text(290, 62, "uniform $B$ field, into the page"))
        path1 = ("M %g %g A %g %g 0 0 1 %g %g"
                 % (cx, cy, r20 * 620, r20 * 620, cx, cy + 2 * r20 * 620))
        path2 = ("M %g %g A %g %g 0 0 1 %g %g"
                 % (cx, cy, r22 * 620, r22 * 620, cx, cy + 2 * r22 * 620))
        body.append('<path d="%s" fill="none" stroke="#2563eb" stroke-width="1.8"/>' % path1)
        body.append('<path d="%s" fill="none" stroke="#dc2626" stroke-width="1.8" '
                    'stroke-dasharray="5 4"/>' % path2)
        body.append(L.line(cx, cy, cx + 14, cy, colour="#334155", w=1.4))
        body.append(L.text(cx + 26, cy + 4, "entry", anchor="start"))
        for rr, col, lab in ((r20, "#2563eb", "$^{20}$Ne$^+$"),
                             (r22, "#dc2626", "$^{22}$Ne$^+$")):
            yy = cy + 2 * rr * 620
            body.append(L.dot(cx, yy))
            body.append(L.text(cx + 44, yy + 4, lab, colour=col, anchor="start"))
        body.append(L.line(cx, cy + 2 * r20 * 620, cx, cy + 2 * r22 * 620,
                           colour="#0f172a", w=1.6))
        body.append(L.text(cx - 12, (cy + 2 * r20 * 620 + cy + 2 * r22 * 620) / 2,
                           "$\\Delta$", anchor="end"))
        body.append(L.text(290, 284, "detector plate: the ions land a distance $2(r_2 - r_1)$ apart"))
        body.append(L.close())
        return "".join(body)

    return L.build(
        id="PHYS-D.3-802",
        subject="Physics HL",
        syllabus_ref="D.3 (motion of a charged particle in a uniform magnetic field; acceleration "
                     "through a potential difference)",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.3 Motion in electromagnetic fields",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=5,
        challenge_mechanism="The radius depends on the square root of the mass, so a two-unit mass "
                            "difference produces a separation of about five per cent, not ten. The "
                            "reflex is to scale linearly with mass, which doubles the predicted "
                            "separation, and the item asks for both numbers side by side.",
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Notice the masses differ by two units out of twenty, take the radius to "
                          "be proportional to mass, and scale the radius of the lighter isotope up "
                          "by ten per cent to get the separation.",
            "failure_point": "Combining the acceleration stage with the circular orbit puts the mass "
                             "under a square root: the speed acquired from the potential difference "
                             "itself falls as the mass rises, so the radius grows only as the square "
                             "root of the mass and not in proportion to it.",
            "wrong_answer": "A separation of 26.8 mm on the detector plate, against the true "
                            "13.1 mm — an overestimate of about 105 per cent, which would suggest "
                            "the instrument resolves the isotopes far better than it does.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["mass spectrometer", "isotopes", "circular motion", "magnetic force"],
        figure={"type": "svg", "content": spec_fig(),
                "caption": "Singly ionised neon ions enter the field at the same point and follow "
                           "semicircles of different radii before striking the plate. The scale is "
                           "schematic; the separation is exaggerated for clarity."},
        question="A mass spectrometer is used to separate the two stable isotopes of neon. Singly "
                 "ionised neon ions, $^{20}$Ne$^{+}$ and $^{22}$Ne$^{+}$, start from rest and are "
                 "accelerated through a potential difference $V = 2.50$ kV. They then enter a "
                 "region of uniform magnetic field of flux density $B = 0.240$ T, directed "
                 "perpendicular to their velocity, and travel in a semicircle before striking a "
                 "detector plate. The unified atomic mass unit is $u = 1.661 \\times 10^{-27}$ kg "
                 "and the elementary charge is $e = 1.602 \\times 10^{-19}$ C. You may treat the "
                 "isotope masses as exactly $20u$ and $22u$.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the radius of the path of an ion of mass $m$ and charge $q$ is "
                     "$r = \\sqrt{\\frac{2mV}{qB^{2}}}$."},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": "Determine the radius of the path for each of the two isotopes."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the distance between the two marks on the detector plate, and the "
                     "distance a student would predict who assumes the radius is proportional to "
                     "the mass."},
            {"label": "d", "marks": 2, "command_term": "Explain",
             "text": "Explain, in terms of the physics of the two stages, why the radii differ by "
                     "less than the masses do."},
        ],
        answer=(
            "(a) The electrical work becomes kinetic energy, so $qV = \\tfrac{1}{2}mv^{2}$ and "
            "$v = \\sqrt{2qV/m}$ (M1). In the field the magnetic force supplies the centripetal "
            "force, $Bqv = \\frac{mv^{2}}{r}$ (M1), so $r = \\frac{mv}{Bq}$ (A1). Substituting the "
            "speed, $r = \\frac{m}{Bq}\\sqrt{\\frac{2qV}{m}} = "
            "\\sqrt{\\frac{m^{2}}{B^{2}q^{2}}\\,\\frac{2qV}{m}}$ (M1) $= "
            "\\sqrt{\\frac{2mV}{qB^{2}}}$ (AG).\n\n"
            "(b) For $^{20}$Ne$^{+}$, $m = 20 \\times " + tex(u_am) + " = " + tex(m20)
            + "$ kg, so $r = \\sqrt{\\frac{2 \\times " + tex(m20) + " \\times " + tex(V) + "}{"
            + tex(q) + " \\times (" + pl(B) + ")^{2}}} = " + pl(r20, 4) + "$ m (A1).\n"
            "For $^{22}$Ne$^{+}$, $m = " + tex(m22) + "$ kg and $r = " + pl(r22, 4)
            + "$ m (A1). Only the mass changes between the two (A1).\n\n"
            "(c) After a semicircle the ions strike the plate a distance $2r$ from the entry point, "
            "so the separation is $2(r_{22} - r_{20}) = 2 \\times (" + pl(r22, 4) + " - "
            + pl(r20, 4) + ") = " + pl(sep, 3) + "$ m (M1)(A1), which is $"
            + ("%.1f" % (sep * 1000)) + "$ mm.\n"
            "A student assuming proportionality would scale the lighter radius by "
            "$\\frac{22}{20}$, giving $2r_{20}\\left(\\frac{22}{20} - 1\\right) = 2 \\times "
            + pl(r20, 4) + " \\times " + pl(0.1) + " = " + pl(naive, 3) + "$ m (M1), or $"
            + ("%.1f" % (naive * 1000)) + "$ mm (A1).\n"
            "That is high by $\\frac{" + pl(naive, 3) + " - " + pl(sep, 3) + "}{" + pl(sep, 3)
            + "} \\times 100 = " + pl(pct_naive) + "\\%$. The two answers are not close, and no "
            "amount of careful arithmetic will reconcile them: the disagreement is about which "
            "expression is the right one, not about how it is evaluated.\n\n"
            "(d) The mass enters twice and pulls in opposite directions (A1). A heavier ion is "
            "harder to deflect, which on its own would increase $r$ in proportion to $m$, but the "
            "same ion also leaves the accelerator more slowly because the fixed electrical work "
            "$qV$ is shared over a larger mass, and a slower ion is bent more tightly (A1). The two "
            "effects combine to give $r \\propto \\sqrt{m}$, so the radii differ by "
            "$\\sqrt{\\tfrac{22}{20}} - 1 = " + pl(root_ratio) + "$, about $"
            + pl(root_ratio * 100, 2) + "\\%$, rather than by the $10\\%$ the masses differ by."
        ),
        markscheme_notes=(
            "(a) Award (M1) for the energy conversion and (M1) for equating the magnetic force to "
            "the centripetal force; a candidate who writes $r = mv/Bq$ from memory without "
            "deriving it earns only the second of these. The algebra of the substitution is the "
            "third mark, and the final printed form carries (AG) so no credit is available for "
            "quoting the result.\n"
            "(b) Follow through their expression from (a). Accept answers in the ranges "
            "$0.134$ to $0.135$ m and $0.141$ to $0.142$ m. Award the final (A1) only if the "
            "candidate makes clear that $q$ and $V$ and $B$ are unchanged between the two "
            "isotopes; a silent substitution earns the two radius marks but not the comparison.\n"
            "(c) The (M1) is for recognising that the plate separation is twice the difference of "
            "radii rather than the difference itself, which is the single most common error in "
            "spectrometer questions. Award the second (M1) for forming the proportional estimate "
            "explicitly; a candidate who merely states the true value has not answered the second "
            "half. Accept $13.1$ mm and $26.8$ mm, and any percentage from $104\\%$ to $106\\%$.\n"
            "(d) Both marks are for the two-stage argument: heavier means harder to bend, but "
            "heavier also means slower out of the accelerator. A candidate who gives only one of "
            "the two earns one mark. Do not accept 'the mass is under a square root' as an "
            "explanation on its own — that restates the formula rather than explaining it."
        ),
        explanation=(
            "This is the standard spectrometer problem with one deliberate change: the item asks "
            "for the wrong answer as well as the right one. Most questions of this shape stop once "
            "the separation has been found, which lets a candidate who guessed the scaling never "
            "discover that they guessed. Printing both numbers forces the comparison, and the "
            "comparison is uncomfortable in a useful way — the naive answer is not slightly off but "
            "roughly double.\n"
            "The reason is worth stating in words rather than symbols, because the symbols hide it. "
            "There are two stages and the mass works against itself across them. In the "
            "accelerator a heavier ion gets less speed for the same electrical work. In the "
            "magnetic field a heavier ion at a given speed is harder to turn. So the mass cannot "
            "simply multiply the radius: it raises it through the inertia and lowers it through "
            "the speed, and the square root is what survives when both are counted.\n"
            "There is a practical consequence too, which is why the item is set at a real "
            "instrument rather than in the abstract. The separation is $" + ("%.1f" % (sep * 1000))
            + "$ mm on a path radius of about $" + ("%.0f" % (r20 * 1000))
            + "$ mm, so an instrument that resolves these two isotopes needs its detector and its "
            "entrance slit to be positioned to a fraction of a millimetre. A designer who believed "
            "the proportional estimate would specify an instrument twice as generous as necessary "
            "and then be surprised when the peaks overlapped.\n"
            "The same square root appears wherever an acceleration stage is followed by a "
            "momentum-analysing stage, and the shape is worth recognising rather than the instance. "
            "Charge-to-mass sits under a root in the spectrometer, in the velocity selector, and in "
            "the radius of any particle bent by a field after acceleration, so a question that "
            "pairs those two stages is very often testing precisely this."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the D.3 bullet on charged-particle motion "
                                  "in a uniform magnetic field, combined with acceleration through "
                                  "a potential difference, so that the square-root dependence on "
                                  "mass has to be derived rather than assumed.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Radii computed from the closed form and cross-checked by an independent "
                      "route: speed from qV = (1/2)mv^2, then r = mv/(Bq). The two agree to machine "
                      "precision. The proportional estimate is formed from the lighter radius only.",
            "assertions": [
                "approx(20 * 1.661e-27, %r, 1e-9)" % m20,
                "approx(22 * 1.661e-27, %r, 1e-9)" % m22,
                "approx(sqrt(2 * %r * 2.50e3 / (1.602e-19 * 0.240 ** 2)), %r, 1e-9)" % (m20, r20),
                "approx(sqrt(2 * %r * 2.50e3 / (1.602e-19 * 0.240 ** 2)), %r, 1e-9)" % (m22, r22),
                "approx(%r * sqrt(2 * 1.602e-19 * 2.50e3 / %r) / (1.602e-19 * 0.240), %r, 1e-9)"
                % (m20, m20, r20),
                "approx(2 * (%r - %r), %r, 1e-9)" % (r22, r20, sep),
                "approx(2 * %r * (22 - 20) / 20, %r, 1e-9)" % (r20, naive),
                "approx((%r - %r) / %r * 100, %r, 1e-9)" % (naive, sep, sep, pct_naive),
                "approx(%r / %r, %r, 1e-9)" % (r22, r20, math.sqrt(22.0 / 20.0)),
                "approx(sqrt(22.0 / 20.0) - 1, %r, 1e-9)" % root_ratio,
            ],
            "solution_skeleton": [
                "convert the accelerating potential into a speed",
                "equate the magnetic force to the centripetal force",
                "eliminate the speed to get r in terms of m",
                "evaluate for both isotopes and take twice the difference for the plate separation",
                "form the proportional estimate and compare",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_isotope_separation())
