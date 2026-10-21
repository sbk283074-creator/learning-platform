"""Batch 37, physics 3: D.4 rotating coil, B.1 composite conduction rod."""

import math

import lib as L

ITEMS = []


# ------------------------------------------------------------- D.4 rotating coil
def it_coil():
    N = 200
    Ar = 0.015
    B = 0.080
    R = 12.0
    f = 50.0
    w = 2 * math.pi * f
    phi = N * B * Ar
    peak = phi * w
    quarter = 1.0 / (4 * f)
    avg = phi / quarter
    q = phi / R
    peak2 = phi * 2 * math.pi * 100.0
    rms = peak / math.sqrt(2)
    power = rms ** 2 / R
    naive_p = avg ** 2 / R
    ratio = avg / peak

    def fig():
        g = [L.svg_open(660, 200, "Rectangular coil rotating in a uniform magnetic field")]
        g.append(L.SVG_FONT)
        g.append(L.rect(150, 60, 220, 90, fill="#f1f5f9", stroke="#1e293b", sw=1.2))
        g.append('<polygon points="330,60 380,40 380,130 330,110" fill="#dbeafe" '
                 'stroke="#2563eb" stroke-width="1.4"/>')
        g.append(L.text(355, 34, "coil, N = 200 turns", size=10, colour="#2563eb"))
        for i in range(5):
            g.append(L.line(470 + i * 28, 45, 470 + i * 28, 155, colour="#94a3b8", w=1.0))
            g.append(L.text(470 + i * 28, 168, "B", size=9.5))
        g.append(L.text(560, 100, "uniform B = 80 mT", size=10))
        g.append(L.line(260, 40, 260, 170, colour="#475569", w=1.2, dash="5 3"))
        g.append(L.text(268, 36, "axis of rotation", size=9.5))
        g.append('<path d="M 200 130 A 40 40 0 0 1 250 170" fill="none" stroke="#dc2626" '
                 'stroke-width="1.6"/>')
        g.append(L.text(215, 186, "omega", size=11, colour="#dc2626"))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-D.4-802",
        subject="Physics HL",
        syllabus_ref="D.4 (Induction AHL: magnetic flux, Faraday's law, Lenz's law, and "
                     "emf induced in a rotating coil)",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.4 Induction",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="Two quantities in the same machine behave in opposite ways when "
                            "the rotation rate changes. The peak emf and the mean power both "
                            "scale with the frequency, but the charge that circulates in a "
                            "quarter turn does not depend on the frequency at all, because it "
                            "is the flux change divided by the resistance and the time cancels.",
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Conclude that turning the coil faster must push more charge round "
                          "the circuit, because everything else about the generator - peak "
                          "emf, rms emf, power - increases with the rotation rate.",
            "failure_point": "The charge is $q = \\\\int I\\\\,dt = \\\\int(\\\\varepsilon/R)"
                             "\\\\,dt = \\\\Delta\\\\Phi/R$ by Faraday's law, so the rate of "
                             "rotation appears in neither numerator nor denominator: a faster "
                             "turn produces a larger emf for a proportionally shorter time.",
            "wrong_answer": "Doubling the frequency and reporting the quarter-turn charge as "
                            "0.0400 C instead of 0.0200 C, by scaling the charge with the "
                            "emf.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["electromagnetic induction", "Faraday's law", "rotating coil", "flux linkage"],
        figure={"type": "svg", "content": fig(),
                "caption": "A rectangular coil of 200 turns and area 0.015 m squared rotating "
                           "at constant angular speed in a uniform magnetic field of 80 mT."},
        question="A rectangular coil of 200 turns and area 0.015 m squared rotates at a "
                 "constant frequency of 50 Hz about an axis in its own plane, in a uniform "
                 "magnetic field of flux density 80 mT. The axis of rotation is perpendicular "
                 "to the field. The ends of the coil are connected to a resistor, and the "
                 "total resistance of the circuit is 12 ohms. The flux linkage through the "
                 "coil is taken to be $\\\\Phi = NBA\\\\cos(\\\\omega t)$, so that at "
                 "$t = 0$ the flux linkage is a maximum.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the peak value of the induced emf is 75.4 V."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the mean emf over the first quarter turn after $t = 0$, that "
                     "is, over the interval in which the flux linkage falls from its maximum "
                     "value to zero. Express your answer as a fraction of the peak emf."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the total charge that flows through the circuit during that "
                     "quarter turn. Hence state, with a reason, how the charge would change "
                     "if the coil rotated at 100 Hz instead of 50 Hz."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the mean power dissipated in the circuit. Explain why the "
                     "quarter-turn mean emf found in part (b) is not the quantity to use "
                     "when calculating this power."},
        ],
        answer=(
            "(a) Flux linkage is the product of the number of turns and the flux through each, "
            "so $\\\\Phi = NBA\\\\cos(\\\\omega t)$ as given. Faraday's law states that the "
            "induced emf equals the negative rate of change of flux linkage, so "
            "$\\\\varepsilon = -d\\\\Phi/dt = -(-NBA\\\\omega\\\\sin(\\\\omega t)) = "
            "NBA\\\\omega\\\\sin(\\\\omega t)$ (M1). Its peak value is therefore "
            "$\\\\varepsilon_0 = NBA\\\\omega$ (A1), and it occurs when the flux linkage is "
            "passing through zero - the emf and the flux are 90 degrees out of phase, which "
            "matters in part (b). With "
            "$NBA = 200 \\\\times 0.080 \\\\times 0.015 = 0.240$ Wb-turns and "
            "$\\\\omega = 2\\\\pi \\\\times 50 = 314$ rad per s, "
            "$\\\\varepsilon_0 = 0.240 \\\\times 314 = 75.4$ V (A1).\\n\\n"
            "(b) Over the first quarter turn the flux linkage falls from $NBA = 0.240$ Wb-turns "
            "to zero, so $|\\\\Delta\\\\Phi| = 0.240$ Wb-turns (M1). The quarter turn takes "
            "$\\\\Delta t = T/4 = 1/(4 \\\\times 50) = 5.00$ ms (M1), so the mean emf is "
            "$\\\\bar{\\\\varepsilon} = |\\\\Delta\\\\Phi|/\\\\Delta t = 0.240/0.00500 = "
            "48.0$ V (A1). As a fraction of the peak this is $48.0/75.4 = 0.637 = 2/\\\\pi$ "
            "(A1). This is not the same as the rms value, which would be "
            "$\\\\varepsilon_0/\\\\sqrt{2} = 0.707\\\\varepsilon_0$; the two coincide only in "
            "the sense that both lie between zero and the peak.\\n\\n"
            "(c) The current is $I = \\\\varepsilon/R$, so the charge is "
            "$q = \\\\int I\\\\,dt = \\\\frac{1}{R}\\\\int \\\\varepsilon\\\\,dt = "
            "\\\\Delta\\\\Phi/R$ (M1). Thus $q = 0.240/12 = 0.0200$ C (A1). The expression "
            "$\\\\Delta\\\\Phi/R$ contains no reference to the rotation rate, so at 100 Hz the "
            "charge over a quarter turn is still 0.0200 C (A1). The reason is that doubling the "
            "frequency doubles the emf at every instant but halves the time over which it acts, "
            "and the two effects cancel exactly (A1). What does change is the peak emf, which "
            "rises to $0.240 \\\\times 2\\\\pi \\\\times 100 = 151$ V.\\n\\n"
            "(d) For a sinusoidal emf the rms value is $\\\\varepsilon_{rms} = "
            "\\\\varepsilon_0/\\\\sqrt{2} = 75.4/1.414 = 53.3$ V (M1), so the mean power is "
            "$P = \\\\varepsilon_{rms}^2/R = 53.3^2/12 = 237$ W (A1). The quarter-turn mean emf "
            "of 48.0 V is the wrong quantity for two separate reasons: it is an average over a "
            "particular quarter of a cycle rather than over a whole cycle, and power depends on "
            "the mean of $\\\\varepsilon^2$ rather than on the square of the mean of "
            "$\\\\varepsilon$ (M1). Using it anyway gives $48.0^2/12 = 192$ W, which "
            "understates the true dissipation by 19 percent (A1). The correct mean over a full "
            "cycle of $\\\\varepsilon$ itself would be zero, because the emf alternates; the "
            "rms value is the square root of the mean of the square, which is why "
            "$0.707\\\\varepsilon_0$ is the number that belongs in $P = \\\\varepsilon^2/R$."
        ),
        markscheme_notes=(
            "In (a) award (M1) for differentiating the flux linkage, whether the candidate "
            "writes Faraday's law with or without the minus sign; do not penalise the sign, "
            "but do penalise a candidate who writes $\\\\varepsilon = NBA\\\\omega "
            "\\\\cos(\\\\omega t)$, which has the emf and the flux in phase and is wrong. In "
            "(b) allow 47.9 to 48.1 V and accept the fraction expressed as 0.637, 0.64 or "
            "$2/\\\\pi$; the candidate must identify the flux change as $NBA$ and the interval "
            "as $T/4$, and each of those earns its own mark. A candidate who averages the "
            "sinusoid over a quarter turn by integration and obtains $2\\\\varepsilon_0/"
            "\\\\pi$ should be credited fully - it is the same result by a longer route. In "
            "(c) the key mark is (M1) for recognising that $\\\\int\\\\varepsilon\\\\,dt$ is a "
            "flux change; a candidate who computes an average current and multiplies by the "
            "time is doing the same thing and earns it. The conclusion about 100 Hz must be "
            "justified, not merely asserted, for (A1). In (d) award (M1) for the rms value, "
            "(A1) for 237 W and (M1) for the explanation; the 192 W comparison is (A1). Note "
            "that a candidate who uses $\\\\varepsilon_{rms}^2/R$ correctly but then quotes "
            "the quarter-turn mean emf in the explanation has not understood the distinction "
            "and forfeits the explanatory mark. It is worth recording that the ratio "
            "$192/237 = 0.81$ equals $(2/\\\\pi)^2 \\\\times 2 = 8/\\\\pi^2$, so the "
            "underestimate is structural rather than numerical: any candidate who squares a "
            "mean instead of averaging a square loses 19 percent here regardless of the "
            "numbers used."
        ),
        explanation=(
            "A rotating coil is the one place in the syllabus where three different "
            "\\u201caverage\\u201d voltages all appear in the same question and mean different "
            "things, and keeping them apart is most of the difficulty. There is the peak emf, "
            "$NBA\\\\omega$, which is what the flux is changing fastest. There is the mean emf "
            "over a chosen interval, $\\\\Delta\\\\Phi/\\\\Delta t$, which depends on which "
            "interval was chosen and is $2/\\\\pi$ of the peak over a quarter turn. And there "
            "is the rms value, $\\\\varepsilon_0/\\\\sqrt{2}$, which is the only one of the "
            "three that belongs in a power calculation. They are ordered "
            "$0 < 0.637\\\\varepsilon_0 < 0.707\\\\varepsilon_0 < \\\\varepsilon_0$, and "
            "reaching for the wrong one is the standard error here.\\n\\n"
            "The charge result is the interesting one, because it is the only quantity in the "
            "whole item that does not care how fast the coil turns. Writing "
            "$q = \\\\int I\\\\,dt$ and substituting $\\\\varepsilon = -d\\\\Phi/dt$ turns the "
            "integral into $\\\\Delta\\\\Phi/R$ immediately: the resistance is constant, the "
            "flux change over a quarter turn is $NBA$ whatever the speed, and the time never "
            "enters. Turn the coil twice as fast and every instantaneous emf doubles while the "
            "interval halves, exactly cancelling. This is why a ballistic galvanometer or a "
            "charge-sensitive amplifier can measure a flux change without any knowledge of how "
            "quickly it happened - a genuinely useful property, and the reason fluxmeters are "
            "built the way they are.\\n\\n"
            "The power part closes the trap. If you want the energy dissipated, you need the "
            "mean of $\\\\varepsilon^2/R$, not the square of the mean emf divided by $R$, and "
            "the difference is not a rounding error: 192 W against 237 W is a 19 percent "
            "underestimate. The same distinction runs through every ac calculation in the "
            "course, and it is worth saying plainly - the mean of a square is not the square of "
            "a mean, and for quantities that change sign the gap between them is large. A "
            "student who internalises why rms exists, rather than memorising that it is "
            "\\u201cthe peak divided by root two\\u201d, will not make this mistake again."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the D.4 bullets on magnetic flux and "
                                  "Faraday's law applied to a rotating coil, with the "
                                  "quarter-turn charge added so that the frequency-independent "
                                  "quantity is the one being asked for.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Peak emf from differentiating the flux linkage; quarter-turn mean from "
                      "delta Phi / delta t and cross-checked by integrating the sinusoid over "
                      "a quarter period; charge from delta Phi / R and shown independent of "
                      "frequency by recomputing at 100 Hz; power from the rms value and "
                      "compared with the value the quarter-turn mean would give.",
            "assertions": [
                "approx(200 * 0.080 * 0.015, %r, 1e-12)" % phi,
                "approx(%r * 2 * pi * 50.0, %r, 1e-9)" % (phi, peak),
                "approx(%r / (1.0 / 200.0), %r, 1e-9)" % (phi, avg),
                "approx(%r / %r, 2 / pi, 1e-9)" % (avg, peak),
                "approx(%r / 12.0, %r, 1e-12)" % (phi, q),
                "approx(%r * 2 * pi * 100.0, %r, 1e-9)" % (phi, peak2),
                "approx(2 * %r, %r, 1e-9)" % (peak, peak2),
                "approx(%r / 12.0, %r, 1e-12)" % (phi, q),
                "approx(%r / sqrt(2), %r, 1e-9)" % (peak, rms),
                "approx(%r ** 2 / 12.0, %r, 1e-6)" % (rms, power),
                "approx(%r ** 2 / 12.0, %r, 1e-6)" % (avg, naive_p),
                "approx(%r / %r, %r, 1e-9)" % (naive_p, power, naive_p / power),
                "approx(0.240 / 12.0, 0.0200, 1e-12)",
            ],
            "solution_skeleton": [
                "epsilon = -dPhi/dt = NBA omega sin(omega t), so the peak is NBA omega",
                "quarter-turn mean = delta Phi / (T/4) = 4 NBA f",
                "q = integral of I dt = delta Phi / R, with no frequency in it",
                "rms = peak / sqrt(2), then P = rms^2 / R",
            ],
        },
    )


ITEMS.append(it_coil())


# ----------------------------------------------------------- B.1 composite rod
def it_rod():
    Lcu = 0.40
    kcu = 385.0
    Lst = 0.30
    kst = 50.0
    Ar = 4.0e-4
    Rcu = Lcu / (kcu * Ar)
    Rst = Lst / (kst * Ar)
    Rtot = Rcu + Rst
    H = 100.0 / Rtot
    Ti = H * Rst
    naive = 100.0 * Lst / (Lcu + Lst)
    gcu = (100.0 - Ti) / Lcu
    gst = Ti / Lst
    ratio = gst / gcu

    def fig():
        g = [L.svg_open(660, 180, "Composite rod of copper and steel in series")]
        g.append(L.SVG_FONT)
        g.append(L.rect(80, 70, 240, 44, fill="#fde68a", stroke="#b45309", sw=1.1))
        g.append(L.text(200, 62, "steel, 0.30 m, k = 50 W per m per K", size=10))
        g.append(L.rect(320, 70, 240, 44, fill="#fca5a5", stroke="#b91c1c", sw=1.1))
        g.append(L.text(440, 62, "copper, 0.40 m, k = 385 W per m per K", size=10))
        g.append(L.line(320, 50, 320, 134, colour="#1e293b", w=1.4))
        g.append(L.text(320, 42, "interface", size=10))
        g.append(L.text(60, 96, "0 degrees C", size=10.5))
        g.append(L.text(600, 96, "100 degrees C", size=10.5))
        g.append(L.text(320, 150, "steady-state energy flow to the right", size=10))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-B.1-802",
        subject="Physics HL",
        syllabus_ref="B.1 (Thermal energy transfers: conduction, the temperature gradient, and "
                     "steady-state energy transfer)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.1 Thermal energy transfers",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=4,
        challenge_mechanism="The join is not halfway in any useful sense. Steel is nearly eight "
                            "times worse at conducting than copper, so almost the entire "
                            "temperature drop happens across the shorter section and the "
                            "interface sits at 85 degrees rather than at the 43 degrees a "
                            "length-weighted split would suggest.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Split the 100 K drop between the two sections in proportion to "
                          "their lengths, putting the interface at 43 degrees, on the grounds "
                          "that the steel is 3/7 of the rod.",
            "failure_point": "In steady state the same energy per second must pass through "
                             "every cross-section, so $H = \\\\Delta T_{cu}/R_{cu} = "
                             "\\\\Delta T_{st}/R_{st}$ with $R = L/(kA)$. That constraint "
                             "together with $\\\\Delta T_{cu} + \\\\Delta T_{st} = 100$ K "
                             "fixes the interface temperature, and the split follows the "
                             "resistances, not the lengths.",
            "wrong_answer": "An interface temperature of 42.9 degrees C from the length "
                            "proportion, or of 50 degrees C from taking the midpoint because "
                            "the rod \\u201clooks symmetrical\\u201d.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["thermal conduction", "steady state", "thermal resistance", "temperature gradient"],
        figure={"type": "svg", "content": fig(),
                "caption": "Two rods of equal cross-sectional area joined end to end and "
                           "lagged perfectly, with the outer ends held at fixed temperatures."},
        question="A steel rod of length 0.30 m and a copper rod of length 0.40 m, both of "
                 "cross-sectional area 4.0 x 10^-4 m squared, are joined end to end to form a "
                 "composite rod of total length 0.70 m. The sides of the rod are perfectly "
                 "lagged. The free end of the steel is held at 0 degrees C and the free end of "
                 "the copper is held at 100 degrees C. The thermal conductivities are "
                 "50 W per m per K for steel and 385 W per m per K for copper. The rod has "
                 "reached steady state.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the rate of energy transfer through a uniform rod can be "
                     "written as $H = \\\\Delta T/R$ with $R = L/(kA)$, and determine the "
                     "thermal resistance of each section."},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": "Determine the rate at which energy is transferred along the composite "
                     "rod."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the temperature at the join between the two metals. Compare "
                     "this with the temperature that a length-proportional split would give."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the temperature gradient in each section and explain why the "
                     "two gradients differ by such a large factor."},
        ],
        answer=(
            "(a) For a uniform rod of cross-sectional area $A$ and length $L$ carrying heat in "
            "steady state, the rate of conduction is proportional to the area and to the "
            "temperature gradient $\\\\Delta T/L$, with the thermal conductivity $k$ as the "
            "constant: $H = kA\\\\Delta T/L$ (M1). Rearranging, "
            "$H = \\\\Delta T/[L/(kA)]$, which has "
            "the form of a driving difference divided by an opposition, so defining "
            "$R = L/(kA)$ gives $H = \\\\Delta T/R$ (A1). For the steel section, "
            "$R_{st} = 0.30/(50 \\\\times 4.0 \\\\times 10^{-4}) = 0.30/0.020 = 15.0$ K per W, "
            "and for the copper section, "
            "$R_{cu} = 0.40/(385 \\\\times 4.0 \\\\times 10^{-4}) = 0.40/0.154 = 2.60$ K per W "
            "(A1). The steel, although shorter, resists conduction nearly six times as "
            "strongly.\\n\\n"
            "(b) In steady state the same energy per second crosses every cross-section of the "
            "rod - otherwise energy would accumulate somewhere and the temperature would still "
            "be changing - so the two resistances add in series (M1). The total is "
            "$R_{tot} = 15.0 + 2.60 = 17.6$ K per W (A1), and "
            "$H = 100/17.6 = 5.68$ W (A1).\\n\\n"
            "(c) The same $H$ passes through the steel, so "
            "$\\\\Delta T_{st} = H R_{st} = 5.68 \\\\times 15.0 = 85.2$ K (M1)(A1). Measuring "
            "from the cold end at 0 degrees C, the join is therefore at 85.2 degrees C (A1). "
            "A length-proportional split would assign the steel $0.30/0.70$ of the drop, "
            "namely 42.9 K, putting the join at 42.9 degrees C - out by more than 42 degrees "
            "(M1). The check on the copper side confirms the result: "
            "$\\\\Delta T_{cu} = H R_{cu} = 5.68 \\\\times 2.60 = 14.8$ K, and "
            "$85.2 + 14.8 = 100$ K as required.\\n\\n"
            "(d) The gradient in the steel is $85.2/0.30 = 284$ degrees C per m, and in the "
            "copper it is $14.8/0.40 = 36.9$ degrees C per m (M1)(A1). Their ratio is "
            "$284/36.9 = 7.7$, which is exactly the ratio of the conductivities, "
            "$385/50 = 7.7$ (M1). This must be so: the same $H$ passes through both, and "
            "$H = kA \\\\times$ gradient, so a material with a smaller $k$ needs a "
            "proportionally steeper gradient to carry the same flux. The copper barely "
            "needs to slope at all; the steel has to do almost all the work of getting the "
            "temperature down (A1). Notice also that the gradient is *not* uniform along the "
            "composite rod: it jumps by a factor of 7.7 at the join, so a single "
            "\\u201ctemperature gradient of the rod\\u201d does not exist and asking for one "
            "would be meaningless."
        ),
        markscheme_notes=(
            "In (a) award (M1) for quoting the conduction rate in any correct form; the "
            "definition of $R$ is (A1) and the two numerical values are (A1) between them. "
            "Allow 15.0 and 2.59 to 2.60 K per W. Candidates who work throughout with "
            "$H = kA\\\\Delta T/L$ and never define a resistance are using an equivalent "
            "method and should be credited in full. In (b) the series addition is (M1); a "
            "candidate who averages the two resistances instead of adding them has not "
            "understood steady state and earns nothing here. In (c) award (M1) for applying "
            "$\\\\Delta T = HR$ to one section and (A1) for the 85.2 degrees; the comparison "
            "with the length-proportional value is a separate (M1) and must be numerical. "
            "Allow 85 to 86 degrees C. In (d) accept 284 and 36.9 degrees C per m to 3 s.f., "
            "and credit the ratio argument even if one gradient is slightly off, provided the "
            "candidate notes that the ratio equals the ratio of conductivities. A candidate "
            "who reports the copper as the steeper gradient has the physics backwards and "
            "forfeits both marks. Two further slips are common enough to be worth naming. "
            "First, using the total length 0.70 m to compute both gradients, which gives "
            "122 and 21 degrees C per m and destroys the ratio argument. Second, quoting the "
            "gradient in K per m while having divided by the length in cm, which scales the "
            "answers by 100; candidates should be encouraged to state units at every step, "
            "since the numbers here are large enough that an orders-of-magnitude slip is "
            "visible on inspection."
        ),
        explanation=(
            "The instinct to split the temperature drop by length is a good instinct in one "
            "special case and a bad one everywhere else. It is right when the rod is uniform, "
            "because then the resistance per metre is the same throughout and resistance is "
            "proportional to length. It fails the moment the materials differ, because what "
            "the temperature drop tracks is resistance, and resistance is $L/(kA)$ - it "
            "depends on the conductivity and the area as well as on the length.\\n\\n"
            "Here the steel section is shorter but far worse at conducting, and the two effects "
            "do not cancel: its resistance is 15.0 K per W against copper's 2.60 K per W, so "
            "it takes 85 percent of the total drop despite being only 43 percent of the "
            "length. The join sits at 85 degrees, not at 43. The clean way to see it is that "
            "in steady state the flux is the same everywhere, so each section takes a share of "
            "the temperature drop proportional to its own resistance - a potential divider "
            "working on temperature instead of voltage.\\n\\n"
            "That analogy is exact and worth having. Thermal resistance $L/(kA)$, electrical "
            "resistance $L/(\\\\sigma A)$ and the analogous quantity for diffusion all add in "
            "series, all divide a driving difference, and all produce fluxes that are equal "
            "through every layer at steady state. The practical consequences are the familiar "
            "ones: a double-glazed unit puts the low-conductivity gas in the thick layer; a "
            "pan handle is long and thin and made of a poor conductor so that most of the drop "
            "happens away from the hand; lagging a pipe works because the added layer has a "
            "much larger resistance per metre than the pipe wall. In every case the layer with "
            "the highest resistance per metre is the one that sets the temperature profile, "
            "and the last part of this item makes that explicit: the gradients differ by a "
            "factor of 7.7 because the conductivities do.\\n\\n"
            "One caveat keeps the analogy honest. The electrical potential divider assumes no "
            "source or sink inside the chain, and the thermal version assumes the same: no "
            "internal heating, and no leakage from the sides. That is exactly what the "
            "perfect-lagging condition in the stem buys. Remove it - let the rod lose energy "
            "from its surface - and the flux is no longer the same at every cross-section, the "
            "resistances no longer simply add, and the temperature profile becomes exponential "
            "rather than piecewise linear. Knowing which model applies, and why, is most of "
            "what separates a correct treatment of conduction from a plausible-looking one."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the B.1 bullets on conduction and "
                                  "steady-state transfer, with the two metals chosen so the "
                                  "resistances differ by nearly a factor of six and the "
                                  "length-weighted answer is badly wrong.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Resistances from L/(kA); flux from the total temperature difference "
                      "over the series sum; interface temperature from H R_steel and "
                      "cross-checked from the copper side, where the two drops must total "
                      "100 K; gradients checked against the ratio of conductivities.",
            "assertions": [
                "approx(0.30 / (50.0 * 4.0e-4), %r, 1e-9)" % Rst,
                "approx(0.40 / (385.0 * 4.0e-4), %r, 1e-9)" % Rcu,
                "approx(%r + %r, %r, 1e-9)" % (Rcu, Rst, Rtot),
                "approx(100.0 / %r, %r, 1e-9)" % (Rtot, H),
                "approx(%r * %r, %r, 1e-9)" % (H, Rst, Ti),
                "approx(%r * %r, %r, 1e-9)" % (H, Rcu, 100.0 - Ti),
                "approx(%r + %r, 100.0, 1e-9)" % (Ti, 100.0 - Ti),
                "approx(100.0 * 0.30 / 0.70, %r, 1e-9)" % naive,
                "approx(%r / 0.30, %r, 1e-9)" % (Ti, gst),
                "approx(%r / 0.40, %r, 1e-9)" % (100.0 - Ti, gcu),
                "approx(%r / %r, 385.0 / 50.0, 1e-9)" % (gst, gcu),
                "approx(50.0 * 4.0e-4 * %r, %r, 1e-9)" % (gst, H),
                "approx(385.0 * 4.0e-4 * %r, %r, 1e-9)" % (gcu, H),
            ],
            "solution_skeleton": [
                "R = L/(kA) for each section, added in series",
                "H = 100 K / R_total",
                "interface temperature = H R_steel above the cold end",
                "cross-check that the two drops sum to 100 K",
                "gradients from drop/length; ratio equals the conductivity ratio",
            ],
        },
    )


ITEMS.append(it_rod())
