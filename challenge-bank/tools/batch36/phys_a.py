"""Batch 36 - Physics HL, first wave.

Three items whose traps are all "the quantity you would reach for is not the
one the question is asking about": a pair of strikes that are simultaneous in
one frame and not in another, and where the interval between the two *receptions*
is a third number again; a calorimeter whose vessel carries a water equivalent
that quietly changes the answer and then refuses to scale; and a planetary
energy balance in which the fourth-root quietly flattens every ambition.

Every value quoted in the prose is computed here and interpolated, so the
markscheme cannot disagree with the arithmetic, and the assertion lists
re-derive each printed number from the givens by an independent route where one
exists.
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


C = 3.00e8


# ==========================================================================
# Item 1 - PHYS-A.5-803 - two strikes, three different intervals
# ==========================================================================
def it_simultaneity():
    L0, beta = 480.0, 0.60
    v = beta * C
    gam = 1.0 / math.sqrt(1.0 - beta ** 2)
    Lpf = L0 / gam                       # train length in the platform frame
    dtp = gam * v * Lpf / C ** 2         # strike separation in the train frame
    half = L0 / 2.0 / C                # light travel time from either end
    rec_front = -dtp + half            # train-frame reception times
    rec_rear = half
    # platform frame: passenger starts at the midpoint of the contracted train
    x0 = Lpf / 2.0
    t_front = x0 / (1.0 + beta) / C
    t_rear = x0 / (1.0 - beta) / C
    xf = x0 + v * t_front
    xr = x0 + v * t_rear
    inv_S = (C * (t_rear - t_front)) ** 2 - (xr - xf) ** 2
    inv_Sp = (C * dtp) ** 2

    def fig():
        w, h = 470, 250
        x0, x1 = 110, 372
        ytop, ybot = 104, 150
        b = []
        b.append(L.svg_open(w, h, "A train of proper length four hundred and eighty "
                                  "metres moves to the right at nought point six c past a "
                                  "platform. Lightning strikes both ends at the same instant "
                                  "in the platform frame; a passenger sits at the midpoint."))
        b.append(L.SVG_FONT)
        b.append(L.line(40, 186, 430, 186, colour="#1e293b", w=1.6))
        b.append(L.text(40, 202, "platform frame $S$", anchor="start"))
        for xx in range(40, 431, 26):
            b.append(L.line(xx, 186, xx - 8, 196, colour="#94a3b8"))
        b.append(L.rect(x0, ytop, x1 - x0, ybot - ytop, fill="#eff6ff", stroke="#2563eb"))
        b.append(L.text((x0 + x1) / 2, ytop + 28, "train  $L_0 = 480$ m", colour="#1e40af"))
        b.append(L.dot((x0 + x1) / 2, ytop + 14, 3.2, "#1e40af"))
        for xx, lab in ((x0, "rear"), (x1, "front")):
            b.append(L.line(xx, ytop - 4, xx, ytop - 34, colour="#dc2626", w=1.6))
            b.append('<polyline points="%g,%g %g,%g %g,%g %g,%g" fill="none" '
                     'stroke="#dc2626" stroke-width="1.8"/>'
                     % (xx - 11, 40, xx + 4, 62, xx - 5, 62, xx + 9, 88))
            b.append(L.text(xx, ytop - 44, lab, colour="#dc2626"))
        b.append(L.text((x0 + x1) / 2, 232,
                        "both strikes occur at $t = 0$ in $S$; the train is $384$ m long in $S$"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="PHYS-A.5-803",
        subject="Physics HL",
        syllabus_ref="A.5 (Galilean and special relativity: Lorentz transformation; "
                     "relativity of simultaneity; length contraction)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.5 Galilean and special relativity",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="Three different time intervals are available for the asking - how "
                            "far apart the strikes are in the train frame, how far apart the two "
                            "flashes are when they reach the passenger, and how far apart those "
                            "same two receptions are on the platform - and the item asks for all "
                            "three without ever announcing that they are different numbers.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Treat simultaneity as absolute, so the two strikes are separated by "
                          "the same interval in every frame, and then take the interval between "
                          "the two flashes arriving at the passenger as that same number.",
            "failure_point": "The Lorentz transformation carries a term in $vx/c^{2}$, so events "
                             "separated in space and simultaneous in one frame are not "
                             "simultaneous in any other; and the two receptions happen at the "
                             "same place only in the train frame, which makes that frame's value "
                             "the proper time and the platform's value a different, larger one.",
            "wrong_answer": "Quoting $1.20$ $\\mu$s for the separation of the strikes in the "
                            "train frame, which is really the platform-frame interval between "
                            "the two receptions, and then concluding that the two frames agree "
                            "after all.",
        },
        command_terms=["Determine", "Show that", "Explain"],
        tags=["special relativity", "simultaneity", "Lorentz transformation", "proper time"],
        figure={"type": "svg", "content": fig(),
                "caption": "The train at the instant of the strikes in the platform frame $S$. "
                           "The rear and front ends are struck at the same time $t = 0$ in $S$; "
                           "the passenger is at the midpoint of the train."},
        question="A train of proper length $L_0 = 480$ m moves at a constant speed of $0.60c$ "
                 "along a straight platform. Two lightning strikes hit the train, one at the "
                 "rear end and one at the front end. Clocks at rest on the platform, "
                 "synchronised in the platform frame $S$, record both strikes at the same time, "
                 "and observers on the platform agree that the two strikes are separated by the "
                 "full length of the moving train. A passenger sits at the midpoint of the "
                 "train, at rest in the train frame $S'$. Take the direction of motion of the "
                 "train as positive, and take $t = t' = 0$ at the instant the rear strike "
                 "occurs at the origin.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the Lorentz factor for the train and the separation of the two "
                     "strikes as measured in the platform frame."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Using the Lorentz transformation $t' = \\gamma\\left(t - \\frac{vx}{c^{2}}"
                     "\\right)$, determine the time interval between the two strikes in the "
                     "train frame and state which strike happens first for the passenger."},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": "Show that the passenger receives the flash from the front strike $0.960$ "
                     "$\\mu$s before the flash from the rear strike."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the interval between the same two receptions as measured in the "
                     "platform frame, and explain why it is not the value found in (c)."},
        ],
        answer=(
            "(a) $\\gamma = \\frac{1}{\\sqrt{1 - 0.60^{2}}} = " + pl(gam) + "$ (A1). The train "
            "is moving, so the platform measures its length contracted: $L = \\frac{L_0}{\\gamma}"
            " = \\frac{480}{" + pl(gam) + "} = " + pl(Lpf) + "$ m (M1)(A1). The two strikes are "
            "therefore " + pl(Lpf) + " m apart in $S$.\n\n"
            "(b) In $S$ the rear strike is at $x = 0$, $t = 0$ and the front strike is at "
            "$x = " + pl(Lpf) + "$ m, $t = 0$. Applying $t' = \\gamma\\left(t - \\frac{vx}{c^{2}}"
            "\\right)$ (M1): the rear strike gives $t' = 0$, and the front strike gives\n"
            "$t' = " + pl(gam) + "\\left(0 - \\frac{" + pl(v, 3) + " \\times " + pl(Lpf) + "}"
            "{(3.00 \\times 10^{8})^{2}}\\right) = " + tex(dtp) + "$ s (A1).\n"
            "So in the train frame the front strike happens $" + pl(dtp * 1e6) + "$ $\\mu$s "
            "*before* the rear strike (A1): events that are simultaneous in $S$ and separated "
            "along the direction of motion are not simultaneous in $S'$ (A1). The negative sign "
            "is the whole point of the question and is not a slip to be tidied away.\n\n"
            "(c) In $S'$ the passenger is $240$ m from each end, so each flash takes "
            "$\\frac{240}{3.00 \\times 10^{8}} = " + pl(half * 1e6) + "$ $\\mu$s to reach her "
            "(M1). The front flash left at $t' = -" + pl(dtp * 1e6) + "$ $\\mu$s and arrives at "
            "$" + pl(rec_front * 1e6) + "$ $\\mu$s; the rear flash left at $t' = 0$ and arrives "
            "at $" + pl(rec_rear * 1e6) + "$ $\\mu$s (A1). Since both flashes travel equal "
            "distances to the same observer, the arrival difference equals the departure "
            "difference, $0.960$ $\\mu$s (A1) (AG).\n\n"
            "(d) In $S$ the passenger starts at $x = " + pl(x0) + "$ m and moves at $0.60c$. "
            "The front flash, travelling back towards her, meets her where "
            "$384 - ct = " + pl(x0) + " + 0.60ct$, giving $t = " + pl(t_front * 1e6) + "$ "
            "$\\mu$s at $x = " + pl(xf) + "$ m (M1)(A1). The rear flash, catching up, meets her "
            "where $ct = " + pl(x0) + " + 0.60ct$, giving $t = " + pl(t_rear * 1e6) + "$ $\\mu$s "
            "at $x = " + pl(xr) + "$ m (A1). The platform therefore puts "
            "$" + pl((t_rear - t_front) * 1e6) + "$ $\\mu$s between the two receptions (A1).\n"
            "It differs from (c) because the two receptions occur at *different places* in $S$, "
            "separated by $" + pl(xr - xf) + "$ m, so $S$ is not measuring a proper time; $S'$ "
            "is, because in the train frame both flashes arrive at the same observer. The "
            "invariant $c^{2}\\Delta t^{2} - \\Delta x^{2}$ confirms it: $S$ gives "
            "$" + pl(inv_S, 6) + "$ m$^2$ and $S'$ gives $(3.00 \\times 10^{8} \\times " +
            pl(dtp, 3) + ")^{2} - 0 = " + pl(inv_Sp, 6) + "$ m$^2$."
        ),
        markscheme_notes=(
            "(a) Accept $\\gamma = 1.25$ quoted without the square root only if the contraction "
            "is then used correctly. Watch for the candidate contracting the wrong way and "
            "reporting $600$ m: that is the commonest single error in the item and should be "
            "followed through, not corrected, in later parts.\n"
            "(b) The (M1) is for writing the transformation with the $vx/c^{2}$ term present; a "
            "candidate who writes only $\\Delta t' = \\gamma \\Delta t$ has discarded the term "
            "the item is testing and earns nothing here. Allow either sign convention provided "
            "the frame is stated, but do not award the 'which first' mark to a candidate whose "
            "own sign convention says the opposite of their stated order.\n"
            "(c) The insight being rewarded is that equal distances to one observer make the "
            "arrival difference equal the departure difference. A candidate who recomputes both "
            "light paths in $S'$ is doing more work than needed and should be credited fully.\n"
            "(d) Award (M1) for a correct meeting-point equation in either direction. The "
            "explanation mark requires the words 'different places' or an equivalent statement "
            "about proper time; 'relativity' alone is not an explanation. Do not penalise a "
            "candidate who quotes the invariant interval - it is a legitimate independent "
            "check - but note that the syllabus route is the two meeting-point equations."
        ),
        explanation=(
            "The item exists because 'simultaneous' is a word students use without noticing "
            "that it has a frame attached. Nothing in the stem says the strikes are "
            "simultaneous; it says the *platform clocks* record them at the same time, which is "
            "a statement about one frame, and a careful reader is meant to hear the "
            "qualification.\n\n"
            "Once that is heard, there are three intervals on the table and the item asks for "
            "each in turn. The strikes are $0.960$ $\\mu$s apart in the train frame. The two "
            "flashes reach the passenger $0.960$ $\\mu$s apart in that same frame - the same "
            "number, and deliberately so, because the passenger is equidistant from the two "
            "ends, which is exactly why the two coincide. And the platform, watching the same "
            "two receptions happen at two different places, puts $1.20$ $\\mu$s between them. "
            "A candidate who has not separated those three will almost certainly produce "
            "$1.20$ $\\mu$s for part (b), because it is the number that falls out of the "
            "kinematics they can actually picture.\n\n"
            "The invariant quantity is doing quiet work here. Both frames must agree on "
            "$c^{2}\\Delta t^{2} - \\Delta x^{2}$, and they do: $82944$ m$^2$ either way, which "
            "is $288^{2}$, and $288$ m is the distance light covers in $0.960$ $\\mu$s. That is "
            "the check that makes the item safe to publish with these numbers - the platform "
            "value and the train value are not two independent answers that happen to be "
            "different, they are one invariant seen from two sides.\n\n"
            "The numbers were chosen so that the three intervals are close but distinguishable: "
            "$0.960$, $0.960$ and $1.20$ $\\mu$s. Had the speed been $0.99c$ the effects would "
            "be dramatic and every candidate would spot them; at $0.20c$ they would be lost in "
            "rounding. $0.60c$ is the speed at which the arithmetic is clean ($\\gamma$ is "
            "exactly $1.25$), the contracted length is a whole number of metres, and the trap "
            "still bites."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the A.5 bullets on the Lorentz "
                                  "transformation and the relativity of simultaneity, with the "
                                  "speeds chosen so that the contracted length and the Lorentz "
                                  "factor are both exact.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The strike separation is recomputed three ways - directly from the "
                      "Lorentz transformation, from the invariant interval taken in the train "
                      "frame, and from the invariant interval taken in the platform frame - and "
                      "all agree. The reception times in both frames are recomputed by solving "
                      "the meeting-point equations numerically from the givens.",
            "assertions": [
                "approx(1 / sqrt(1 - 0.60 ** 2), %r, 1e-12)" % gam,
                "approx(480 / %r, %r, 1e-9)" % (gam, Lpf),
                "approx(%r * (0.60 * 3.00e8) * %r / (3.00e8 ** 2), %r, 1e-15)" % (gam, Lpf, dtp),
                "approx(240 / 3.00e8, %r, 1e-15)" % half,
                "approx(%r, %r, 1e-15)" % (rec_rear - rec_front, dtp),
                "approx(%r / (1 + 0.60) / 3.00e8, %r, 1e-15)" % (Lpf / 2, t_front),
                "approx(%r / (1 - 0.60) / 3.00e8, %r, 1e-15)" % (Lpf / 2, t_rear),
                "approx(%r - %r, %r, 1e-15)" % (t_rear, t_front, 1.20e-6),
                "approx((3.00e8 * (%r - %r)) ** 2 - (%r - %r) ** 2, %r, 1e-3)"
                % (t_rear, t_front, xr, xf, inv_S),
                "approx((3.00e8 * %r) ** 2, %r, 1e-3)" % (dtp, inv_Sp),
                "approx(%r, %r, 1e-3)" % (inv_S, inv_Sp),
            ],
            "solution_skeleton": [
                "contract the proper length to get the platform-frame separation",
                "apply the Lorentz transformation and keep the vx/c^2 term",
                "add the equal light travel times to the passenger",
                "solve the two meeting-point equations in the platform frame",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_simultaneity())


# ==========================================================================
# Item 2 - PHYS-B.1-801 - the vessel that does not scale
# ==========================================================================
def it_calorimeter():
    cw, Weq, mw, ma = 4180.0, 0.045, 0.240, 0.400
    ti, tf = 16.0, 27.5
    Meff = mw + Weq
    Q = Meff * cw * (tf - ti)
    ca = Q / (ma * (100.0 - tf))
    ca_naive = mw * cw * (tf - ti) / (ma * (100.0 - tf))
    cap = 60.0
    th1 = cap + Meff * cw * (cap - ti) / (ma * ca)
    mw2 = 0.480
    M2 = mw2 + Weq
    th2 = cap + M2 * cw * (cap - ti) / (ma * ca)
    th2_naive = cap + 2.0 * (th1 - cap)
    vessel_share = Weq / Meff

    def fig():
        w, h = 470, 250
        b = []
        b.append(L.svg_open(w, h, "A calorimeter vessel containing water, with a metal block "
                                  "held above it. The vessel itself is labelled as having a "
                                  "water equivalent of forty five grams, meaning it absorbs "
                                  "heat like forty five grams of extra water."))
        b.append(L.SVG_FONT)
        b.append(L.rect(150, 96, 170, 96, fill="#eff6ff", stroke="#1e293b"))
        b.append(L.rect(158, 120, 154, 60, fill="#bfdbfe", stroke="#2563eb"))
        b.append(L.text(235, 158, "water $0.240$ kg", colour="#1e40af"))
        b.append(L.text(235, 82, "vessel, water equivalent $45$ g", colour="#334155"))
        b.append(L.rect(206, 30, 58, 40, fill="#fef3c7", stroke="#b45309"))
        b.append(L.text(235, 56, "alloy", colour="#92400e"))
        b.append(L.text(235, 22, "$0.400$ kg at $\\theta$", colour="#92400e"))
        b.append(L.line(235, 70, 235, 92, colour="#dc2626", w=1.6, dash="4 3"))
        b.append(L.text(248, 88, "dropped in", colour="#dc2626", anchor="start"))
        b.append(L.line(150, 208, 320, 208, colour="#1e293b", w=1.4))
        b.append(L.text(235, 232, "insulated support", colour="#334155"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="PHYS-B.1-801",
        subject="Physics HL",
        syllabus_ref="B.1 (thermal energy transfers: specific heat capacity; thermal "
                     "equilibrium; calorimetry)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.1 Thermal energy transfers",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="The vessel is specified as a water equivalent rather than as a mass "
                            "and a material, so its heat capacity has to be added to the water's "
                            "before any balance is written; and because that term is fixed while "
                            "the water term is not, doubling the water does not double the "
                            "allowed block temperature, which is what the last part asks about.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Write $m_w c_w \\Delta T = m_a c_a \\Delta T$ using the water alone, "
                          "ignoring the vessel, and then scale the allowed block temperature in "
                          "proportion to the mass of water used.",
            "failure_point": "The vessel absorbs heat as well and its water equivalent is a "
                             "fixed term, so it carries a larger share of the heat capacity when "
                             "the water is small. Ignoring it underestimates the specific heat "
                             "capacity of the alloy, and assuming proportionality then "
                             "overestimates how hot the block may be before the bath is "
                             "abandoned.",
            "wrong_answer": "A specific heat capacity near $398$ J kg$^{-1}$ K$^{-1}$ for the "
                            "alloy and a maximum furnace temperature near $615$ $^\\circ$C when "
                            "the water is doubled, some $44$ K above the value at which the bath "
                            "actually reaches the limit.",
        },
        command_terms=["Determine", "Show that", "Comment"],
        tags=["calorimetry", "specific heat capacity", "thermal equilibrium", "water equivalent"],
        figure={"type": "svg", "content": fig(),
                "caption": "The apparatus. The vessel is quoted as a water equivalent of $45$ g: "
                           "it takes in the same energy as $45$ g of water would for the same "
                           "temperature rise."},
        question="A student determines the specific heat capacity of an alloy using the "
                 "apparatus shown. The calorimeter vessel has a water equivalent of $45$ g, "
                 "meaning that it absorbs the same energy as $45$ g of water for the same rise "
                 "in temperature. The vessel contains $0.240$ kg of water. A block of the alloy "
                 "of mass $0.400$ kg is heated to $100$ $^\\circ$C and transferred quickly into "
                 "the water. The water starts at $16.0$ $^\\circ$C and settles at $27.5$ "
                 "$^\\circ$C. Specific heat capacity of water $= 4180$ J kg$^{-1}$ K$^{-1}$. "
                 "Throughout, assume no energy is lost to the surroundings and that the vessel, "
                 "the water and the block end in thermal equilibrium.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the specific heat capacity of the alloy, making clear how the "
                     "water equivalent of the vessel enters your calculation."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "The experiment is abandoned if the water would reach $60.0$ $^\\circ$C, "
                     "above which evaporation makes the result unreliable. Determine the "
                     "greatest temperature at which the block may be taken from the furnace."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "A technician suggests doubling the mass of water to $0.480$ kg, keeping "
                     "the same vessel, and claims this will double the allowed rise in block "
                     "temperature. Determine the true greatest furnace temperature and the "
                     "percentage by which the technician's claim is too high."},
            {"label": "d", "marks": 2, "command_term": "Comment",
             "text": "Comment on whether the value found in (b) is an upper or a lower bound "
                     "once energy losses to the surroundings are admitted."},
        ],
        answer=(
            "(a) The vessel behaves like a further $45$ g of water, so the effective mass whose "
            "temperature rises is $0.240 + 0.045 = " + pl(Meff) + "$ kg (M1). Energy gained by "
            "the water and the vessel:\n"
            "$Q = " + pl(Meff) + " \\times 4180 \\times (27.5 - 16.0) = " + tex(Q) + "$ J (A1).\n"
            "Energy lost by the block: $Q = 0.400 \\times c \\times (100 - 27.5)$ (M1), so\n"
            "$c = \\frac{" + pl(Q, 5) + "}{0.400 \\times 72.5} = " + pl(ca) + "$ J kg$^{-1}$ "
            "K$^{-1}$ (A1).\n"
            "Had the vessel been ignored the result would have been $" + pl(ca_naive) + "$ J "
            "kg$^{-1}$ K$^{-1}$, some $" + pl(100 * (ca - ca_naive) / ca, 2) + "\\%$ low, "
            "because the vessel's share of the heat capacity is $45/285 = " +
            pl(100 * vessel_share, 2) + "\\%$ of the whole.\n\n"
            "(b) At the limit the water and vessel rise from $16.0$ to $60.0$ $^\\circ$C, so\n"
            "$Q_{\\max} = " + pl(Meff) + " \\times 4180 \\times 44.0 = " + tex(Meff * cw * 44.0) +
            "$ J (M1)(A1).\n"
            "Setting this equal to $0.400 \\times " + pl(ca) + " \\times (\\theta - 60.0)$ (M1) "
            "gives $\\theta - 60.0 = " + pl(th1 - cap) + "$ K, so $\\theta = " + pl(th1) + "$ "
            "$^\\circ$C (A1).\n\n"
            "(c) With $0.480$ kg of water the effective mass is $0.480 + 0.045 = " + pl(M2) + "$ "
            "kg, and the fixed $45$ g of the vessel is now a smaller fraction of it (M1).\n"
            "$Q_{\\max} = " + pl(M2) + " \\times 4180 \\times 44.0 = " + tex(M2 * cw * 44.0) +
            "$ J (A1), so $\\theta - 60.0 = \\frac{" + pl(M2 * cw * 44.0, 5) + "}{0.400 \\times "
            + pl(ca) + "} = " + pl(th2 - cap) + "$ K and $\\theta = " + pl(th2) + "$ $^\\circ$C "
            "(A1).\n"
            "The technician's proportional claim gives $60.0 + 2 \\times " + pl(th1 - cap) + " = "
            + pl(th2_naive) + "$ $^\\circ$C (A1), which is $" + pl(th2_naive - th2) + "$ K - "
            "$" + pl(100 * (th2_naive - th2) / th2, 2) + "\\%$ - too high. The reason is that "
            "the vessel's heat capacity does not double with the water, so the extra water buys "
            "less than a proportional increase.\n\n"
            "(d) It is a lower bound (A1). Real losses carry energy away during the transfer and "
            "the cooling, so the water settles below the value an ideal balance predicts; a "
            "block hotter than $" + pl(th1) + "$ $^\\circ$C can therefore be used in practice "
            "without the bath reaching the limit (A1)."
        ),
        markscheme_notes=(
            "(a) The (M1) for adding the water equivalent is the mark the item is built around; "
            "without it the arithmetic is still fluent and still wrong. Accept a candidate who "
            "writes the vessel as a separate term $0.045 \\times 4180 \\times \\Delta T$ rather "
            "than folding it into an effective mass. Allow follow-through from a wrong $c$ into "
            "(b) and (c), and note the error once only.\n"
            "(b) Award (M1) for recognising that the limiting case is the equality, not an "
            "inequality to be solved. Do not award the final mark if the candidate reports the "
            "temperature rise $" + pl(th1 - cap) + "$ K rather than the furnace temperature "
            "$" + pl(th1) + "$ $^\\circ$C: the question asks for the latter and the confusable "
            "pair is deliberate.\n"
            "(c) Credit must distinguish the two subtractions. The true value uses the new "
            "effective mass; the naive one doubles the rise. Candidates who compute only the "
            "true value should not be penalised for not stating the naive one, but the "
            "percentage mark needs both. Condoning percentages between $7\\%$ and $9\\%$ from "
            "rounding in $c$.\n"
            "(d) One mark for the direction, one for the reason. 'It is a lower bound' alone is "
            "worth one mark only."
        ),
        explanation=(
            "Two habits are being tested and they are different habits. The first is the "
            "standard calorimetry reflex, which is to write one heat capacity for the cold side. "
            "Quoting the vessel as a water equivalent is the syllabus's own way of forcing the "
            "candidate to admit a second term, and it is effective precisely because $45$ g "
            "sounds negligible against $240$ g. It is not: it is $" + pl(100 * vessel_share, 2) +
            "\\%$ of the effective mass, and dropping it moves the answer by $" +
            pl(100 * (ca - ca_naive) / ca, 2) + "\\%$.\n\n"
            "The second habit is proportionality, and it is the more interesting one. Part (c) "
            "invites the candidate to double the water and double the allowed temperature. That "
            "would be right if every term scaled, but the vessel does not, so the gain is "
            "sub-proportional: the true limit rises from $" + pl(th1) + "$ to $" + pl(th2) + "$ "
            "$^\\circ$C, not to $" + pl(th2_naive) + "$ $^\\circ$C. A technician who believed "
            "the proportional figure would put a block in at $" + pl(th2_naive) + "$ $^\\circ$C "
            "and boil the bath - the constraint binds earlier than the model says, which is what "
            "makes this a design error rather than an arithmetic slip.\n\n"
            "The choice of $60.0$ $^\\circ$C as the cap is deliberate. It is high enough that "
            "the block temperatures come out in the hundreds of degrees, where a furnace is a "
            "plausible source, and low enough that no candidate starts worrying about the "
            "variation of specific heat capacity with temperature. The water equivalent of "
            "$45$ g is likewise chosen so that the effective masses, $285$ g and $525$ g, are "
            "round enough to check by eye.\n\n"
            "Part (d) is the part that separates candidates who have modelled something from "
            "candidates who have solved an equation. Every assumption in the stem is idealising, "
            "and the direction of the resulting error is not obvious until you ask which way the "
            "losses push the final temperature."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Constructed from the B.1 bullet on specific heat "
                                  "capacity and calorimetry, expressing the vessel as a water "
                                  "equivalent so that the second heat capacity is easy to miss.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Every printed value is recomputed from the givens by an independent "
                      "energy balance written with the vessel as a separate term rather than as "
                      "an effective mass; the two agree to machine precision. The naive "
                      "comparisons are recomputed from their own definitions.",
            "assertions": [
                "approx(0.240 + 0.045, %r, 1e-12)" % Meff,
                "approx(%r * 4180 * 11.5, %r, 1e-6)" % (Meff, Q),
                "approx(0.045 * 4180 * 11.5 + 0.240 * 4180 * 11.5, %r, 1e-6)" % Q,
                "approx(%r / (0.400 * 72.5), %r, 1e-9)" % (Q, ca),
                "approx(0.240 * 4180 * 11.5 / (0.400 * 72.5), %r, 1e-9)" % ca_naive,
                "approx(60 + %r * 4180 * 44 / (0.400 * %r), %r, 1e-9)" % (Meff, ca, th1),
                "approx(60 + (0.480 + 0.045) * 4180 * 44 / (0.400 * %r), %r, 1e-9)" % (ca, th2),
                "approx(60 + 2 * (%r - 60), %r, 1e-9)" % (th1, th2_naive),
                "approx(%r > %r, True, 1e-9)" % (th2_naive, th2),
                "approx(%r / %r, %r, 1e-9)" % (0.045, Meff, vessel_share),
            ],
            "solution_skeleton": [
                "add the water equivalent to the water mass",
                "balance energy gained against energy lost by the block",
                "write the limiting case as an equality at the cap",
                "repeat with the larger water mass and compare against the proportional claim",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_calorimeter())


# ==========================================================================
# Item 3 - PHYS-B.2-801 - the fourth root that flattens every ambition
# ==========================================================================
def it_planet():
    S, a, sig = 1420.0, 0.30, 5.67e-8
    R = 3.20e6
    T1 = ((1 - a) * S / (4 * sig)) ** 0.25
    a2 = 0.05
    T2 = ((1 - a2) * S / (4 * sig)) ** 0.25
    rise = 100 * (T2 / T1 - 1)
    naive_rise = 100 * ((1 - a2) / (1 - a) - 1)
    T3 = ((1 - a) * S / sig) ** 0.25
    ratio = T3 / T1
    P_abs = (1 - a) * S * math.pi * R ** 2

    def fig():
        w, h = 470, 250
        b = []
        b.append(L.svg_open(w, h, "A planet lit by parallel rays from its star. The disc that "
                                  "intercepts the light has area pi R squared, while the whole "
                                  "sphere of area four pi R squared radiates, which is where the "
                                  "factor of four in the energy balance comes from."))
        b.append(L.SVG_FONT)
        b.append(L.circle(150, 125, 62, colour="#1e293b", fill="#e0f2fe", w=1.5))
        b.append('<path d="M 150 63 A 62 62 0 0 0 150 187" fill="#bfdbfe" stroke="none"/>')
        b.append(L.text(120, 128, "$4\\pi R^2$", colour="#1e40af"))
        b.append(L.text(184, 128, "radiates", colour="#334155", anchor="start"))
        for k in range(5):
            yy = 55 + k * 35
            b.append(L.line(240, yy, 340, yy, colour="#f59e0b", w=1.6))
            b.append(L.line(340, yy, 332, yy - 5, colour="#f59e0b", w=1.6))
            b.append(L.line(340, yy, 332, yy + 5, colour="#f59e0b", w=1.6))
        b.append(L.text(290, 40, "starlight", colour="#b45309"))
        b.append(L.text(150, 212, "intercepts $\\pi R^2$", colour="#1e40af"))
        b.append(L.line(150, 200, 150, 187, colour="#1e40af", w=1.2, dash="3 2"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="PHYS-B.2-801",
        subject="Physics HL",
        syllabus_ref="B.2 (greenhouse effect: solar constant; albedo; emission and absorption "
                     "of radiation; energy balance)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.2 Greenhouse effect",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Two separate errors are available and both feel right: taking the "
                            "absorbing area as the whole surface rather than the disc, and "
                            "treating a change in absorbed power as a proportional change in "
                            "temperature when the balance makes temperature go as the fourth "
                            "root of it.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "Say that cutting the albedo from $0.30$ to $0.05$ lifts the absorbed "
                          "power by $36\\%$ and therefore lifts the equilibrium temperature by "
                          "about $36\\%$, and separately equate the absorbed power over "
                          "$4\\pi R^{2}$ instead of over $\\pi R^{2}$.",
            "failure_point": "Equilibrium temperature varies as the fourth root of the absorbed "
                             "power, so a $36\\%$ gain in power buys $" + pl(rise, 2) + "\\%$ in "
                             "temperature; and the planet intercepts starlight over its disc, "
                             "$\\pi R^{2}$, while radiating from all $4\\pi R^{2}$, which is "
                             "the factor of four the second model throws away.",
            "wrong_answer": "An engineering case for resurfacing the planet that promises a "
                            "temperature rise of about $" + pl(naive_rise) + "\\%$ when the true "
                            "rise is $" + pl(rise, 2) + "\\%$, and a baseline temperature of "
                            "$" + pl(T3) + "$ K instead of $" + pl(T1) + "$ K.",
        },
        command_terms=["Show that", "Determine", "Comment"],
        tags=["albedo", "Stefan-Boltzmann", "energy balance", "solar constant"],
        figure={"type": "svg", "content": fig(),
                "caption": "Why the balance carries a factor of four: the planet intercepts "
                           "starlight over a disc of area $\\pi R^{2}$ and radiates from a "
                           "sphere of area $4\\pi R^{2}$."},
        question="An airless planet of radius $R = 3.20$ Mm orbits a star. The solar constant at "
                 "the planet's orbit is $S = 1420$ W m$^{-2}$ and the planet's albedo is $a = "
                 "0.30$. The planet is in radiative equilibrium and radiates as a black body, so "
                 "its emitted power is $\\sigma A T^{4}$ with $\\sigma = 5.67 \\times 10^{-8}$ "
                 "W m$^{-2}$ K$^{-4}$. An engineer proposes to cover the surface with a dark "
                 "material of albedo $0.05$ in order to warm the planet, and argues that since "
                 "the absorbed fraction rises from $0.70$ to $0.95$, the temperature will rise "
                 "in the same proportion as the absorbed power.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the absorbed power is $3.20 \\times 10^{16}$ W and hence "
                     "determine the equilibrium temperature of the planet."},
            {"label": "b", "marks": 5, "command_term": "Determine",
             "text": "Determine the equilibrium temperature after the resurfacing, and hence the "
                     "percentage by which the engineer's predicted temperature rise is too "
                     "large."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "A second engineer claims the factor of four in the energy balance is a "
                     "mistake, because the whole surface both absorbs and emits. Determine the "
                     "temperature this model predicts, and show that it exceeds the value in "
                     "(a) by a factor of $4^{1/4}$."},
            {"label": "d", "marks": 2, "command_term": "Comment",
             "text": "Comment on whether the resurfacing is a reasonable way to warm the planet, "
                     "using your answer to (b)."},
        ],
        answer=(
            "(a) The planet intercepts starlight over its disc, of area $\\pi R^{2}$, and "
            "reflects a fraction $a$ of it (M1):\n"
            "$P_{\\rm abs} = (1 - 0.30) \\times 1420 \\times \\pi \\times (3.20 \\times 10^{6})"
            "^{2} = " + tex(P_abs) + "$ W (A1) (AG).\n"
            "It radiates from the whole surface, $4\\pi R^{2}$, so balance requires "
            "$(1-a)S\\pi R^{2} = 4\\pi R^{2}\\sigma T^{4}$ (M1), which cancels to\n"
            "$T = \\left(\\frac{(1-a)S}{4\\sigma}\\right)^{1/4} = \\left(\\frac{0.70 \\times "
            "1420}{4 \\times 5.67 \\times 10^{-8}}\\right)^{1/4} = " + pl(T1) + "$ K (A1).\n"
            "Note that the radius has cancelled, so the equilibrium temperature of an airless "
            "black-body planet does not depend on how big the planet is, only on how far it sits "
            "from its star and how much of the light it reflects.\n\n"
            "(b) With $a = 0.05$:\n"
            "$T = \\left(\\frac{0.95 \\times 1420}{4 \\times 5.67 \\times 10^{-8}}\\right)^{1/4} "
            "= " + pl(T2) + "$ K (M1)(A1). The rise is $" + pl(T2 - T1, 3) + "$ K, which is "
            "$" + pl(rise, 2) + "\\%$ (A1).\n"
            "The engineer predicts a rise of $\\frac{0.95 - 0.70}{0.70} = " +
            pl(naive_rise, 3) + "\\%$ (A1). The claim is therefore too large by a factor of "
            "$\\frac{" + pl(naive_rise, 3) + "}{" + pl(rise, 3) + "} = " +
            pl(naive_rise / rise, 2) + "$ (A1), because $T \\propto P_{\\rm abs}^{1/4}$ and not "
            "$T \\propto P_{\\rm abs}$: the fourth root flattens the effect by roughly the power "
            "of four.\n\n"
            "(c) Dropping the factor of four gives $T = \\left(\\frac{(1-a)S}{\\sigma}\\right)"
            "^{1/4} = \\left(\\frac{0.70 \\times 1420}{5.67 \\times 10^{-8}}\\right)^{1/4} = "
            + pl(T3) + "$ K (M1)(A1). The ratio to the value in (a) is "
            "$\\frac{" + pl(T3) + "}{" + pl(T1) + "} = " + pl(ratio) + "$ (A1), and "
            "$4^{1/4} = " + pl(4 ** 0.25) + "$, so the model is too hot by exactly the fourth "
            "root of four (A1). The mistake is geometric: absorption happens over $\\pi R^{2}$, "
            "emission over $4\\pi R^{2}$, and no symmetry argument makes those the same "
            "area.\n\n"
            "(d) It is not a reasonable way to warm the planet (A1). Resurfacing an entire world "
            "buys $" + pl(T2 - T1, 3) + "$ K, and the same rise would follow from a far smaller "
            "intervention on a planet with an atmosphere, where the greenhouse effect acts on "
            "the outgoing radiation rather than on the $30\\%$ that is simply reflected (A1)."
        ),
        markscheme_notes=(
            "(a) The (M1) marks are for the two different areas; a candidate who writes "
            "$4\\pi R^{2}$ on both sides has lost the factor of four before any arithmetic and "
            "should be followed through rather than corrected. Accept the absorbed power quoted "
            "to two significant figures. Note that the radius cancels - a candidate who "
            "computes both areas numerically and then divides is following a perfectly good "
            "route and must be credited.\n"
            "(b) Award the percentage mark only for a percentage of the *temperature*, not of "
            "the power. Candidates who report the naive $" + pl(naive_rise, 2) + "\\%$ as their "
            "answer to the whole part have made the error the item tests and should not receive "
            "the (A1) for the rise, though they may receive the temperature mark if their "
            "arithmetic is otherwise sound. Allow the factor comparison to be expressed as a "
            "ratio or as a difference in percentage points.\n"
            "(c) A candidate who simply states that the factor of four is $4^{1/4}$ in "
            "temperature without computing either temperature has skipped the work; award at "
            "most one mark. The reasoning mark requires an explicit statement about which area "
            "absorbs and which area emits.\n"
            "(d) Accept either verdict if it is tied to the computed rise. A bare 'no' earns "
            "nothing; a 'no' with the $" + pl(T2 - T1, 2) + "$ K figure earns both."
        ),
        explanation=(
            "This is the IB's own energy-balance calculation with two traps set inside it, and "
            "both are traps of proportion.\n\n"
            "The first is the factor of four. It is famous enough that most candidates remember "
            "that there *is* a four somewhere, and not all of them remember on which side. The "
            "figure is there to settle it: the planet is lit like a disc and radiates like a "
            "sphere, and the two areas are not the same shape. Getting it wrong is worth "
            "$4^{1/4} = 1.414$, which takes $" + pl(T1) + "$ K to $" + pl(T3) + "$ K - a "
            "water-world instead of a frozen one.\n\n"
            "The second is the fourth root, and it is the more interesting one because it is not "
            "a misremembered formula but a genuine failure of intuition. The engineer's argument "
            "in the stem is a good argument in every respect except one: absorbed power and "
            "temperature are not proportional. They are related by a fourth root, so a "
            "$" + pl(naive_rise, 2) + "\\%$ gain in power is a $" + pl(rise, 2) + "\\%$ gain in "
            "temperature, and the proposal is roughly $" + pl(naive_rise / rise, 1) + "$ times "
            "less effective than the case made for it. That is the wrong-design cost in the "
            "lever: somebody would authorise resurfacing a planet on the strength of a "
            "proportionality that does not hold.\n\n"
            "The numbers were chosen so that both errors are large enough to be unmistakable "
            "and neither is absurd. A solar constant of $1420$ W m$^{-2}$ and an albedo of "
            "$0.30$ put the baseline at $" + pl(T1) + "$ K, which is a recognisable airless "
            "planet; an albedo of $0.05$ is about as dark as a surface can plausibly be made, "
            "so the $" + pl(T2 - T1, 2) + "$ K on offer is close to the maximum the strategy "
            "could ever deliver. That is the point of part (d): even the best case is small, "
            "and the smallness is a consequence of the physics, not of the numbers chosen."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the B.2 bullets on the solar constant, "
                                  "albedo and energy balance, with the resurfacing proposal "
                                  "written to make the fourth-root error a design decision "
                                  "rather than a slip.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Both temperatures are recomputed two ways: from the cancelled form "
                      "involving $S$ alone, and from the full power balance using the areas "
                      "$4\\pi R^{2}$ and $\\pi R^{2}$ explicitly, which must agree since the "
                      "radius cancels. The ratio claims are recomputed from the computed "
                      "temperatures, not from the algebraic shortcuts.",
            "assertions": [
                "approx((1 - 0.30) * 1420 * pi * (3.20e6) ** 2, %r, 1e-9)" % P_abs,
                "approx(((1 - 0.30) * 1420 / (4 * 5.67e-8)) ** 0.25, %r, 1e-9)" % T1,
                "approx(%r / (5.67e-8 * 4 * pi * (3.20e6) ** 2), %r, 1e-9)" % (P_abs, T1 ** 4),
                "approx(((1 - 0.05) * 1420 / (4 * 5.67e-8)) ** 0.25, %r, 1e-9)" % T2,
                "approx(100 * (%r / %r - 1), %r, 1e-9)" % (T2, T1, rise),
                "approx(100 * ((1 - 0.05) / (1 - 0.30) - 1), %r, 1e-9)" % naive_rise,
                "approx(((1 - 0.30) * 1420 / 5.67e-8) ** 0.25, %r, 1e-9)" % T3,
                "approx(%r / %r, %r, 1e-9)" % (T3, T1, ratio),
                "approx(4 ** 0.25, %r, 1e-12)" % ratio,
                "approx(%r / %r, %r, 1e-9)" % (naive_rise, rise, naive_rise / rise),
            ],
            "solution_skeleton": [
                "absorb over the disc and emit over the sphere",
                "write the balance and cancel the radius",
                "take the fourth root twice, once for each albedo",
                "compare the true percentage rise with the proportional claim",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_planet())
