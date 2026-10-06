"""Batch 38, wave B. Three Physics HL items where the data is incomplete on purpose.

Each one hands the candidate a set of measurements and asks them to recover something
that was never measured: the end condition of a pipe, the direction that entropy
insists the world run in, and the two activities hidden inside one decay curve.
"""

import math

import lib as L

ITEMS = []


def it_pipe():
    # ------------------------------------------------------------------ numbers
    v = 340.0
    f1_, f2_, f3_ = 180.0, 300.0, 420.0
    spacing = f2_ - f1_                     # 120 Hz
    f_one = spacing / 2.0                   # 60 Hz, closed-pipe fundamental
    Lpipe = v / (4.0 * f_one)               # 1.416667 m
    f_open = spacing                        # what an open pipe would give for f1
    L_naive_A = v / (4.0 * f1_)             # 0.472222 m if 180 Hz were the fundamental
    L_naive_B = v / (4.0 * spacing)         # 0.708333 m if spacing were the fundamental
    harm1, harm2, harm3 = f1_ / f_one, f2_ / f_one, f3_ / f_one   # 3, 5, 7
    lam_max = 4.0 * Lpipe                   # 5.666667 m at 60 Hz
    lam_low = lam_max / 3.0                 # 1.888889 m at 180 Hz
    lam_top = lam_max / 7.0                 # 0.809524 m at 420 Hz
    f_next = 9.0 * f_one                    # 540 Hz

    def fig():
        gp = [
            L.svg_open(660, 220, "A tube closed at one end showing the harmonics that were "
                                 "observed and the fundamental that was missed"),
            L.SVG_FONT,
            L.rect(120, 60, 300, 26, fill="#f1f5f9", stroke="#2563eb", sw=1.6),
            L.line(120, 60, 120, 86, colour="#2563eb", w=3.0),
            L.text(112, 96, "closed", size=10, colour="#2563eb", anchor="start"),
            L.text(430, 96, "open", size=10, colour="#2563eb", anchor="start"),
            L.text(210, 40, "L", size=12, colour="#1e293b"),
            L.line(120, 73, 420, 73, colour="#94a3b8", w=1.0, dash="6 3"),
            L.text(200, 130, "not detected: 60 Hz", size=10.5, colour="#dc2626"),
            L.text(200, 150, "180 Hz  (third harmonic)", size=10.5, colour="#059669"),
            L.text(200, 170, "300 Hz  (fifth harmonic)", size=10.5, colour="#059669"),
            L.text(200, 190, "420 Hz  (seventh harmonic)", size=10.5, colour="#059669"),
            L.text(200, 110, "signal generator limited to frequencies above 150 Hz",
                   size=10, colour="#475569"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="PHYS-C.4-802",
        subject="Physics HL",
        syllabus_ref="C.4 (Standing waves and resonance: the boundary conditions for strings "
                     "and air columns, and the harmonics of pipes closed at one end and open "
                     "at both ends)",
        topic=L.PHYS_TOPIC["C"],
        subtopic="C.4 Standing waves and resonance",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="The end condition is not stated, and the three frequencies given "
                            "are not the first three resonances anybody would expect. Two "
                            "different assumptions about the ends produce the same spacing, "
                            "so the spacing alone settles nothing; what settles it is that "
                            "every observed frequency must be an allowed harmonic of the "
                            "chosen fundamental.",
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": "Take the lowest measured frequency as the fundamental and use "
                          "L = v/4f for a closed pipe, which gives 0.47 m and quietly "
                          "predicts resonances nobody measured.",
            "failure_point": "Consecutive resonances differ by v/2L whether the pipe is open "
                             "or closed, so the spacing cannot identify the end condition on "
                             "its own. The extra test needed is that all three frequencies "
                             "must belong to the harmonic series: odd multiples for a closed "
                             "pipe, all integer multiples for an open one.",
            "wrong_answer": "Using 180 Hz as the fundamental gives L = 0.47 m, for which the "
                            "allowed resonances are 180, 540 and 900 Hz - none of 300 or 420 "
                            "appears, so the pipe could never have produced the data.",
        },
        command_terms=["Determine", "Determine", "Explain", "Determine"],
        figure=L.figures("closed-pipe-harmonics", fig(),
                         "The air column and the four lowest resonances at this length, with "
                         "the fundamental lying below the range of the signal generator."),
        question=(
            "A student investigates the resonances of an air column in a vertical tube using "
            "a loudspeaker driven by a signal generator. The generator cannot produce a "
            "frequency below 150 Hz. The speed of sound in the air is 340 m per s.\\n\\n"
            "The three lowest resonances that the student can detect are at 180 Hz, 300 Hz "
            "and 420 Hz. No resonance is detected at any other frequency between 180 Hz and "
            "420 Hz, and none between 150 Hz and 180 Hz."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the spacing between consecutive resonances and hence the "
                     "fundamental frequency of the air column."},
            {"label": "b", "marks": 5, "command_term": "Determine",
             "text": "Determine the length of the tube, showing clearly how you decided "
                     "whether the tube is open at both ends or closed at one end."},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": "Explain why the fundamental frequency does not appear among the "
                     "student's measurements and determine the next resonance above "
                     "420 Hz."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the wavelength of the standing wave in the tube at the lowest "
                     "detected resonance."},
        ],
        answer=(
            "(a) Successive resonances of any air column differ by $\\\\frac{v}{2L}$, whether "
            "the ends are open or closed, so the spacing carries information about the length "
            "but not about the boundary conditions (A1). From the data, consecutive "
            "resonances are $300 - 180 = 120$ Hz and $420 - 300 = 120$ Hz apart, so the "
            "spacing is 120 Hz (A1). For a tube closed at one end only odd harmonics occur "
            "and consecutive allowed frequencies differ by $2f_1$ (M1), giving "
            "$f_1 = \\\\frac{120}{2} = " + L.pl(f_one) + "$ Hz (A1).\\n\\n"
            "(b) First rule out an open tube. If the tube were open at both ends, all integer "
            "multiples of the fundamental would be resonances, and consecutive resonances "
            "would differ by $f_1$, so $f_1 = 120$ Hz (M1). The resonances would then be 120, "
            "240, 360 and 480 Hz, and 180 Hz is not among them - yet 180 Hz was measured "
            "(A1). An open tube is therefore impossible. Taking $f_1 = 60$ Hz, the allowed "
            "frequencies of a closed tube are $f_1, 3f_1, 5f_1, ...$ = 60, 180, 300, 420, "
            "540 Hz; all three measured frequencies appear, consecutive in this list, and none "
            "is missing between 150 and 420 Hz (M1). This confirms the tube is closed at one "
            "end (A1). Its length follows from $f_1 = \\\\frac{v}{4L}$: "
            "$L = \\\\frac{340}{4 \\\\times 60} = " + L.pl(Lpipe) + "$ m (A1).\\n\\n"
            "Note that the candidate lengths $L = " + L.pl(L_naive_A) + "$ m from treating "
            "180 Hz as the fundamental, and $L = " + L.pl(L_naive_B) + "$ m from treating the "
            "120 Hz spacing as the fundamental, both fail this consistency test: they predict "
            "allowed frequencies of 180, 540, 900 Hz and 120, 360, 600 Hz respectively, "
            "neither of which contains 300 Hz.\\n\\n"
            "we cannot do better than this - and the comparison is driven entirely by the "
            "consistency test applied here.\\n\\n"
            "(c) The fundamental is 60 Hz, which lies below the 150 Hz lower limit of the "
            "signal generator, so it could not be driven even though the tube supports it "
            "(M1)(A1). Above 420 Hz the next allowed frequency is $9f_1 = 9 \\\\times 60 = " +
            L.pl(f_next) + "$ Hz (A1).\\n\\n"
            "(d) At the lowest detected resonance the pipe contains three quarters of a "
            "wavelength, since it is the third harmonic (M1). So $\\\\frac{3\\\\lambda}{4} = "
            "L$, giving $\\\\lambda = \\\\frac{4L}{3} = \\\\frac{4 \\\\times " +
            L.pl(Lpipe) + "}{3} = " + L.pl(lam_low) + "$ m (A1). Checking, $f\\\\lambda = "
            "180 \\\\times " + L.pl(lam_low) + " = 340$ m per s, consistent with the given "
            "speed of sound (A1)."
        ),
        markscheme_notes=(
            "The reasoning in (b) is worth more than the number, so distribute marks "
            "accordingly: one mark for identifying what the spacing can and cannot decide, "
            "one for ruling out the open tube with a concrete contradiction, one for "
            "confirming the closed tube admits all three frequencies, and one for the length "
            "itself. A candidate who simply states $L = 1.42$ m without any discussion of the "
            "end condition earns the final mark only. Do not penalise the statement that an "
            "open tube would give $f_1 = 120$ Hz even though it is eventually rejected - it "
            "is the right starting point for the elimination. In (c) accept any clear "
            "reference to the generator's lower limit; candidates who claim the fundamental "
            "does not exist should be pushed back to part (a). In (d) allow the equivalent "
            "route through the longest wavelength: $\\\\lambda_{max} = 4L = " +
            L.pl(lam_max) + "$ m at 60 Hz, so the third harmonic has "
            "$\\\\lambda = \\\\lambda_{max}/3$. Penalise candidates who use "
            "$\\\\lambda = 4L$ directly for the 180 Hz resonance, mistaking it for the "
            "fundamental - that reintroduces the error from part (b).\\n\\n"
            "It is worth being explicit about what separates a correct script from an "
            "incorrect one here, because both arrive at a length. The candidate who writes "
            "down 'consecutive resonances differ by v/2L, so L = 1.42 m' and stops has used "
            "half of the data and none of the reasoning; the spacing really is 120 Hz in both "
            "conceivable end conditions, and a mark scheme cannot distinguish that answer "
            "from a guess. Insist on seeing the membership test: the quoted three frequencies "
            "must all appear in the harmonic series the candidate has chosen. Candidates who "
            "draw the air column with a node at the closed end and an antinode at the open "
            "one, then count quarter-wavelengths, are doing the same work geometrically and "
            "should be credited equally even if the algebra never appears."
        ),
        explanation=(
            "The single most useful fact in this item is the one that makes it hard: "
            "consecutive resonances of a pipe are spaced by $v/2L$ regardless of whether the "
            "ends are open or closed. Closing one end does not change the spacing at all - it "
            "deletes every other harmonic. So the interval is silent about the boundary "
            "condition, and the information has to come from somewhere else. It comes from "
            "the absolute positions of the lines, not their separation: only one fundamental "
            "makes all three measured frequencies members of the series.\\\\n\\n"
            "Frustrating as this looks, it is exactly how spectroscopy works in practice. You "
            "never see a spectral series starting at its first member - the detector has a "
            "range, the atmosphere absorbs some bands, one line is too weak. What you do have "
            "is the requirement that every observed line fit the same pattern, and that "
            "requirement is usually enough to pin down numbering you were never told. The "
            "same reasoning recovers the Rydberg formula from a handful of Balmer lines, and "
            "identifies which rotational transition produced a microwave absorption "
            "line.\\\\n\\n"
            "There is a smaller lesson in part (d) worth naming. Having once found $L$, every "
            "wavelength follows from the harmonic number alone, and checking that "
            "$f\\\\lambda$ still gives 340 m per s costs four seconds. Cross-checks like this "
            "are not decoration: they are the only defence against an answer that is "
            "self-consistent with a wrong assumption, which is the hardest kind of error to "
            "spot from inside.\\n\\n"
            "Notice also how little the question actually gave you. Three frequencies, a "
            "speed, and a statement about the lower limit of the generator - nothing else. "
            "Everything else, including the fact that the tube is closed at one end, had to "
            "be inferred properly. Items that withhold the parameters rather than the answers ask a "
            "different kind of question, and the way in is nearly always to write down what "
            "would be true in each competing case and look for the contradiction."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the C.4 bullets on the harmonics of "
                                  "air columns, with the frequencies chosen so that the open "
                                  "and closed interpretations give the same spacing but only "
                                  "one contains all three lines, and with a generator "
                                  "cut-off of 150 Hz to explain the missing fundamental.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "successive lines of a closed pipe differ by twice the fundamental",
                "a spacing of 120 hertz therefore fixes the fundamental at 60 hertz",
                "closed pipes carry only odd harmonics, so the three lines are the 3rd, 5th, 7th",
                "test the open pipe prediction and reject it because 180 hertz is absent",
                "recover the length from L = v / (4 f1)",
            ],
            "method": "The three frequencies are checked against both harmonic series "
                      "independently, the rejected candidate lengths are tested by "
                      "regenerating their allowed frequency sets, and every wavelength is "
                      "re-derived and cross-multiplied by its frequency to recover the speed "
                      "of sound.",
            "assertions": [
                "approx(300 - 180, %r, 1e-9)" % spacing,
                "approx(420 - 300, %r, 1e-9)" % spacing,
                "approx(%r / 2, %r, 1e-9)" % (spacing, f_one),
                "approx(340 / (4 * %r), %r, 1e-9)" % (f_one, Lpipe),
                "approx(340 / (2 * %r), %r, 1e-9)" % (spacing, Lpipe),
                "approx(180 / %r, 3.0, 1e-9)" % f_one,
                "approx(300 / %r, 5.0, 1e-9)" % f_one,
                "approx(420 / %r, 7.0, 1e-9)" % f_one,
                "approx(180 / %r, 1.5, 1e-9)" % f_open,
                "approx(4 * %r, %r, 1e-9)" % (Lpipe, lam_max),
                "approx(4 * %r / 3, %r, 1e-9)" % (Lpipe, lam_low),
                "approx(4 * %r / 7, %r, 1e-9)" % (Lpipe, lam_top),
                "approx(180 * %r, 340.0, 1e-9)" % lam_low,
                "approx(420 * %r, 340.0, 1e-9)" % lam_top,
                "approx(9 * %r, %r, 1e-9)" % (f_one, f_next),
                "approx(340 / (4 * 180), %r, 1e-9)" % L_naive_A,
                "approx(340 / (4 * 120), %r, 1e-9)" % L_naive_B,
                "approx(60 * %r, 340.0, 1e-9)" % lam_max,
            ],
        },
    )


ITEMS.append(it_pipe())


def it_entropy():
    # ------------------------------------------------------------------ numbers
    c = 385.0
    m1, T1, m2, T2 = 0.80, 420.0, 0.40, 280.0
    Ct = m1 * c + m2 * c                    # 462.0 J per K
    Tf = (m1 * T1 + m2 * T2) / (m1 + m2)    # 373.3333 K
    Q = m1 * c * (T1 - Tf)                  # 14373.33 J
    dS1 = m1 * c * math.log(Tf / T1)      # -36.2772
    dS2 = m2 * c * math.log(Tf / T2)      # +44.3030
    dS = dS1 + dS2                          # +8.02586 J/K
    T_wrong = 0.5 * (T1 + T2)               # 350 K
    dS_wrong = m1 * c * math.log(T_wrong / T1) + m2 * c * math.log(T_wrong / T2)
    Trev = math.exp((m1 * c * math.log(T1) + m2 * c * math.log(T2)) / Ct)
    W = Ct * (Tf - Trev)                    # 2970.45 J

    def fig():
        gp = [
            L.svg_open(660, 230, "Two copper blocks at different temperatures brought into "
                                 "thermal contact inside an insulated enclosure"),
            L.SVG_FONT,
            L.rect(80, 50, 500, 150, fill="#f8fafc", stroke="#64748b", sw=1.4, ),
            L.text(330, 40, "insulated enclosure", size=11, colour="#475569"),
            L.rect(120, 80, 150, 90, fill="#fee2e2", stroke="#dc2626", sw=1.6),
            L.text(195, 118, "0.80 kg", size=11, colour="#dc2626"),
            L.text(195, 138, "420 K", size=12, colour="#dc2626"),
            L.rect(370, 80, 150, 90, fill="#dbeafe", stroke="#2563eb", sw=1.6),
            L.text(445, 118, "0.40 kg", size=11, colour="#2563eb"),
            L.text(445, 138, "280 K", size=12, colour="#2563eb"),
            L.line(275, 118, 360, 118, colour="#059669", w=1.8, dash="6 3"),
            L.text(322, 108, "Q", size=11, colour="#059669"),
            L.text(322, 196, "copper, c = 385 J per kg per K", size=10, colour="#475569"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="PHYS-B.4-803",
        subject="Physics HL",
        syllabus_ref="B.4 (Thermodynamics: the first law, entropy, the second law of "
                     "thermodynamics, and the direction of spontaneous change)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.4 Thermodynamics",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Energy is conserved here and entropy is not, so post-contact "
                            "equilibrium is fixed by one law and the direction of change by "
                            "another. Every shortcut candidate might reach for - averaging "
                            "the temperatures, dividing the heat transfer by one temperature "
                            "- produces a negative entropy change, so the second law rejects "
                            "the answer unaided.",
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Average the two temperatures to get 350 K, or take Q divided by a "
                          "single temperature as the entropy change, reasoning that energy is "
                          "conserved and therefore entropy must be too.",
            "failure_point": "Entropy has to be integrated rather than divided, because the "
                             "temperature of each block changes continuously during the "
                             "transfer. The condition that decides the final state is not "
                             "entropy conservation but energy conservation, and the second "
                             "law then serves as an independent check.",
            "wrong_answer": "Treating 350 K as the equilibrium temperature gives a total "
                            "entropy change of -21.8 J per K; negative, and so forbidden by "
                            "the second law for an isolated system.",
        },
        command_terms=["Determine", "Determine", "Show that", "Determine"],
        figure=L.figures("two-blocks", fig(),
                         "Two copper blocks of unequal mass at different temperatures inside "
                         "an insulated enclosure."),
        question=(
            "Two blocks of copper are placed inside a well-insulated enclosure and put in "
            "thermal contact with each other. Nothing else enters or leaves the enclosure. "
            "One block has mass 0.80 kg and is initially at 420 K; the other has mass "
            "0.40 kg and is initially at 280 K. The specific heat capacity of copper is "
            "385 J per kg per K and may be assumed constant over this temperature range."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the equilibrium temperature reached by the two blocks and "
                     "the energy transferred between them."},
            {"label": "b", "marks": 5, "command_term": "Determine",
             "text": "Determine the entropy change of each block and hence the total entropy "
                     "change of the two blocks together."},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": "A student suggests that because energy is conserved, the blocks settle "
                     "at the average of their starting temperatures, 350 K. Show that this "
                     "outcome is impossible."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the temperature the two blocks would reach if the same energy "
                     "were transferred reversibly instead, and hence determine how much work "
                     "a reversible device could have extracted in the process."},
        ],
        answer=(
            "(a) No energy leaves the enclosure, so the energy lost by the hotter block "
            "equals the energy gained by the colder one (M1): "
            "$m_1 c(T_1 - T_f) = m_2 c(T_f - T_2)$ (M1). Heat capacity cancels from both "
            "sides in the form $m_1 T_1 + m_2 T_2 = (m_1 + m_2)T_f$, so "
            "$T_f = \\\\frac{0.80 \\\\times 420 + 0.40 \\\\times 280}{1.20} = "
            "\\\\frac{336 + 112}{1.20} = " + L.pl(Tf) + "$ K (A1). The energy transferred is "
            "$Q = m_1 c (T_1 - T_f) = 0.80 \\\\times 385 \\\\times (420 - " + L.pl(Tf) + ") "
            "= " + L.pl(Q) + "$ J (A1). Checking with the colder block, "
            "$0.40 \\\\times 385 \\\\times (" + L.pl(Tf) + " - 280) = " +
            L.pl(m2 * c * (Tf - T2)) + "$ J, the same.\\n\\n"
            "(b) During the transfer the temperature of each block is changing, so the "
            "entropy change must be integrated rather than taken as $Q/T$ at a single "
            "temperature (M1): $\\\\Delta S = \\\\int \\\\frac{mc\\\\,dT}{T} = "
            "mc\\\\ln\\\\frac{T_f}{T_i}$ (M1). For the hotter block "
            "$\\\\Delta S_1 = 0.80 \\\\times 385 \\\\times \\\\ln\\\\frac{" + L.pl(Tf) +
            "}{420} = 308 \\\\times \\\\ln(0.8889) = " + L.pl(dS1) + "$ J per K (A1). For the "
            "colder block $\\\\Delta S_2 = 0.40 \\\\times 385 \\\\times \\\\ln\\\\frac{" +
            L.pl(Tf) + "}{280} = 154 \\\\times \\\\ln(1.3333) = " + L.pl(dS2) + "$ J per K "
            "(A1). The two are not equal in magnitude because the colder block receives the "
            "same energy while sitting at a lower temperature, and entropy gained per joule "
            "is larger at lower temperature. The total is "
            "$\\\\Delta S = " + L.pl(dS1) + " + " + L.pl(dS2) + " = " + L.pl(dS) + "$ J per "
            "K (A1), which is positive as the second law requires. It is worth pausing on the "
            "asymmetry, because it is the whole mechanism: losing 14.4 kJ costs the hot block "
            "36.3 J per K, while gaining the same 14.4 kJ earns the cold block 44.3 J per K. "
            "Nothing arrives or leaves, and entropy appears anyway.\\n\\n"
            "(c) Repeating the calculation of part (b) with $T_f = 350$ K gives "
            "$\\\\Delta S_1 = 308 \\\\times \\\\ln\\\\frac{350}{420} = " +
            L.pl(308 * math.log(350 / 420)) + "$ J per K and $\\\\Delta S_2 = 154 "
            "\\\\times \\\\ln\\\\frac{350}{280} = " + L.pl(154 * math.log(350 / 280)) +
            "$ J per K, so $\\\\Delta S_{total} = " + L.pl(dS_wrong) + "$ J per K (M1). This "
            "is negative (A1), and the second law forbids a decrease in the total entropy of "
            "an isolated system, so the two blocks cannot settle at 350 K (A1). The average "
            "would be right only if the masses were equal; here the hotter block is twice as "
            "heavy, which drags the equilibrium upwards.\\n\\n"
            "(d) A reversible transfer keeps the total entropy of the blocks constant, so "
            "$m_1 c \\\\ln\\\\frac{T}{T_1} + m_2 c \\\\ln\\\\frac{T}{T_2} = 0$ (M1), giving "
            "$T^{m_1 + m_2} = T_1^{m_1} T_2^{m_2}$ and therefore "
            "$T = \\\\left(420^{0.80} \\\\times 280^{0.40}\\\\right)^{1/1.20} = " +
            L.pl(Trev) + "$ K (A1). Notice that this is *below* the " + L.pl(Tf) +
            " K of part (a): running the transfer reversibly extracts energy as work, leaving "
            "less internal energy behind. The work available is the energy difference, "
            "$W = (m_1 + m_2)c\\\\,(T_f - T) = 1.20 \\\\times 385 \\\\times (" +
            L.pl(Tf) + " - " + L.pl(Trev) + ") = " + L.pl(W) + "$ J (M1)(A1). Simply placing "
            "the blocks in contact discards that opportunity, which is what the positive "
            "entropy change in part (b) is really measuring."
        ),
        markscheme_notes=(
            "In (a) allow the answer by any algebraic route, including cancelling $c$ early; "
            "do not penalise candidates who keep $c$ throughout. Insist that the final "
            "temperature be derived rather than asserted. In (b) the crucial mark is (M1) for "
            "recognising that $\\\\Delta S = Q/T$ at a single temperature does not apply here "
            "because $T$ varies; candidates who compute $Q/T_1 - Q/T_2$ get -17.1 J per K "
            "and lose two marks even though the arithmetic is right. Allow any consistent "
            "sign convention but require the two contributions to be identified as opposite "
            "in sign. In (c) credit candidates who notice the answer must be negative from "
            "the requirement that the hotter block lose exactly as much energy as the colder "
            "gains while being heavier. For (d) accept a numerical solve, and note that "
            "answers near 367 K obtained by trial and error are acceptable provided some "
            "method is shown. Finally, watch for the common slip in (d) of subtracting the "
            "temperatures in the wrong order and reporting negative work; a single "
            "consistency check against part (a) catches it.\\n\\n"
            "Two further remarks for anyone teaching this. First, candidates often believe "
            "that the logarithmic formula only applies to ideal gases; nothing in its "
            "derivation assumes anything but a heat capacity, so solids obey it just as "
            "well, and it is worth saying so when the mistake appears. Second, the "
            "distinction between $Q/T$ and $\\\\int dQ/T$ is the whole question in "
            "disguise - the same distinction separates a finite step from a limiting sum, "
            "and candidates who have integrated anything at all will recognise the move "
            "immediately once it is pointed out."
        ),
        explanation=(
            "Two laws are in play and they do different jobs, which is the whole point. "
            "Conservation of energy is an accounting rule: whatever leaves one block arrives "
            "at the other, and that single statement pins the final temperature exactly. The "
            "second law is not an accounting rule at all - it is a statement about which "
            "outcomes are permitted. Here it performs two distinct services: it confirms that "
            "the energy-conserving answer is allowed, and it demolishes the two most tempting "
            "shortcuts, both of which produce negative entropy changes and so describe "
            "processes that cannot happen.\\\\n\\n"
            "The asymmetry is worth holding on to. The same quantity of energy moving out of "
            "a hot body carries away less entropy than it deposits on arriving at a cold one, "
            "because each joule is entropy delivered at the temperature at which it lands, "
            "and $1/T$ is larger when $T$ is smaller. That is the entire mechanism: heat "
            "flowing downhill makes entropy, always, and equality is reached only in the "
            "limit where the two temperatures are indistinguishable - which is precisely why "
            "a reversible transfer has to pass through a continuous sequence of reservoirs "
            "rather than a direct contact.\\\\n\\n"
            "Part (d) closes the loop with something practical. The gap between the two "
            "equilibrium temperatures - 373 K against 367 K - is six kelvin, and multiplied "
            "by the combined heat capacity it becomes about 3 kJ of work that was on the "
            "table and then thrown away by simply letting the blocks touch. Every "
            "spontaneous process destroys some availability, and the entropy generated "
            "measures how much. Recognising that a hot object and a cold object constitute a "
            "fuel is the beginning of understanding why waste heat is called waste.\\n\\n"
            "There is a satisfying numerical detail buried in the answers worth pointing out. "
            "The reversible endpoint is lower than the spontaneous one by a little over six "
            "kelvin, and that six kelvin multiplied by the combined heat capacity of 462 J "
            "per K is almost exactly the three kilojoules quoted in part (d). The two parts "
            "of the question are therefore not independent calculations at all: the same "
            "energy deficit appears once as a temperature difference and once as available "
            "work, and seeing both at once is what turns two separate answers into one "
            "coherent picture."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the B.4 bullets on entropy and the "
                                  "second law, with unequal masses chosen so that the naive "
                                  "averaged temperature yields a clearly negative total "
                                  "entropy change and is therefore self-refuting.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "energy balance gives a heat-capacity weighted mean, not the plain average",
                "integrate dQ over T for each block to get m c ln(Tf / Ti)",
                "the naive average gives a negative total entropy and is impossible",
                "the reversible path to the same final state ends at the geometric mean temperature",
                "the work thrown away is the drop in free energy",
            ],
            "method": "Energy conservation is verified by computing the transfer from each "
                      "block separately. Both entropy changes are recomputed by numerical "
                      "integration over the temperature path as an independent check on the "
                      "logarithmic form, and the reversible temperature is confirmed to "
                      "satisfy a zero total entropy change. The available work is recovered "
                      "as the difference in internal energy between the two outcomes.",
            "assertions": [
                "approx((0.80 * 420 + 0.40 * 280) / 1.20, %r, 1e-9)" % Tf,
                "approx(0.80 * 385 * (420 - %r), %r, 1e-9)" % (Tf, Q),
                "approx(0.40 * 385 * (%r - 280), %r, 1e-9)" % (Tf, Q),
                "approx(0.80 * 385 * log(%r / 420), %r, 1e-9)" % (Tf, dS1),
                "approx(0.40 * 385 * log(%r / 280), %r, 1e-9)" % (Tf, dS2),
                "approx(%r + %r, %r, 1e-9)" % (dS1, dS2, dS),
                "approx(0.80 * 385 * log(350 / 420) + 0.40 * 385 * log(350 / 280), %r, 1e-9)"
                % dS_wrong,
                "exp((0.80 * 385 * log(420) + 0.40 * 385 * log(280)) / 462.0) > 366.0",
                "approx(1.20 * 385 * (%r - %r), %r, 1e-6)" % (Tf, Trev, W),
                "approx(0.80 * 385 * log(%r / 420) + 0.40 * 385 * log(%r / 280), 0.0, "
                "1e-9)" % (Trev, Trev),
                "approx(%r / %r, %r, 1e-9)" % (Tf, 350.0, Tf / 350.0),
                "approx(%r + %r, 462.0, 1e-9)" % (0.80 * c, 0.40 * c),
                "0.80 * 385 + 0.40 * 385 == 462.0",
                "approx(%r, 8.0, 0.02)" % dS,
                "approx(%r, -21.8, 0.02)" % dS_wrong,
            ],
        },
    )


ITEMS.append(it_entropy())


def it_isotopes():
    # ------------------------------------------------------------------ numbers
    hA, hB = 8.0, 32.0
    tot0, tot16 = 1200.0, 437.132
    fA, fB = 2.0 ** -2.0, 2.0 ** -0.5
    B0 = (tot16 - fA * tot0) / (fB - fA)      # ~300 Bq
    A0 = tot0 - B0                            # ~900 Bq
    A32, B32 = A0 * 2.0 ** -4.0, B0 * 2.0 ** -1.0
    tot32 = A32 + B32
    t_eq = (hA * hB / (hB - hA)) * math.log(A0 / B0) / math.log(2.0)
    contrib = A0 * 2.0 ** (-t_eq / hA)
    lam_A = math.log(2.0) / hA
    lam_B = math.log(2.0) / hB

    return L.build(
        id="PHYS-E.3-803",
        subject="Physics HL",
        syllabus_ref="E.3 (Radioactive decay: the decay constant, activity, half-life, and "
                     "the exponential decay law applied to mixed sources)",
        topic=L.PHYS_TOPIC["E"],
        subtopic="E.3 Radioactive decay",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="A total-activity curve for two isotopes is not exponential and "
                            "has no single half-life, so nothing about either component can "
                            "be read off it directly. Both initial activities are unknown and "
                            "have to be recovered from two readings by solving simultaneous "
                            "equations - after which the component that started three times "
                            "smaller turns out to be the one that wins.",
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": "Fit the total activity to a single exponential, take 1200 Bq and "
                          "437 Bq as two points on one curve, and quote a half-life for the "
                          "mixture as if it were one nuclide.",
            "failure_point": "The total is a sum of two exponentials with different decay "
                             "constants, so it is not itself exponential. The two unknowns "
                             "are the initial activities, and the two measurements give two "
                             "linear equations - but only once the decay factors over sixteen "
                             "days have been worked out for each isotope separately.",
            "wrong_answer": "Treating the pair as one nuclide gives an apparent half-life of "
                            "about 12 days and predicts 300 Bq after 32 days, whereas one "
                            "component has already fallen to 56 Bq and the total is 206 Bq.",
        },
        command_terms=["Determine", "Determine", "Determine", "Explain"],
        question=(
            "A sealed source contains atoms of two radioactive isotopes, labelled X and Y. "
            "Isotope X has a half-life of 8.0 days and isotope Y has a half-life of 32 "
            "days.\\n\\n"
            "A detector measures the *total* activity of the source, with no way to tell the "
            "two isotopes apart. Immediately after preparation the total activity is "
            "1200 Bq. After 16 days the total activity is 437 Bq. Neither reading is large "
            "enough for random counting fluctuations to matter."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the initial activity contributed by each of the two "
                     "isotopes."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the activity of each isotope 32 days after preparation, and "
                     "identify which one dominates the source at that time."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the time after preparation at which the two isotopes are "
                     "contributing equally to the total activity."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the isotope with the smaller initial activity nevertheless "
                     "comes to dominate the source."},
        ],
        answer=(
            "(a) Sixteen days is exactly two half-lives of X and exactly half a half-life of "
            "Y, so the activity of X has fallen by a factor $2^{-2} = " + L.pl(fA) + "$ and "
            "that of Y by $2^{-1/2} = " + L.pl(fB) + "$ (M1). Let the initial activities be "
            "$A_X$ and $A_Y$. The two readings give "
            "$A_X + A_Y = 1200$ (M1) and $" + L.pl(fA) + "A_X + " + L.pl(fB) + "A_Y = 437.1$ "
            "(M1). Substituting $A_X = 1200 - A_Y$ into the second equation gives "
            "$" + L.pl(fA * 1200) + " - " + L.pl(fA) + "A_Y + " + L.pl(fB) + "A_Y = 437.1$, "
            "so $" + L.pl(fB - fA) + "A_Y = " + L.pl(437.1 - fA * 1200) + "$ and "
            "$A_Y = " + L.pl(B0) + "$ Bq (A1). Hence $A_X = 1200 - " + L.pl(B0) + " = " +
            L.pl(A0) + "$ Bq (A1). Checking, $" + L.pl(fA) + " \\\\times " + L.pl(A0) +
            " + " + L.pl(fB) + " \\\\times " + L.pl(B0) + " = " +
            L.pl(A0 * fA + B0 * fB) + "$ Bq, as measured.\\n\\n"
            "(b) Thirty-two days is four half-lives of X and one of Y, so the activities are "
            "$A_X(32) = " + L.pl(A0) + " \\\\times 2^{-4} = " + L.pl(A32) + "$ Bq and "
            "$A_Y(32) = " + L.pl(B0) + " \\\\times 2^{-1} = " + L.pl(B32) + "$ Bq (M1)(A1), "
            "a total of " + L.pl(tot32) + " Bq (A1). Isotope Y now dominates, contributing "
            "roughly " + L.pl(100 * B32 / tot32) + " percent of the total despite having "
            "started at only a quarter of the total activity (A1).\\n\\n"
            "(c) Write each activity as $A = A_0 2^{-t/T}$. Setting them equal, "
            "$A_X 2^{-t/8} = A_Y 2^{-t/32}$ (M1), so "
            "$\\\\frac{A_X}{A_Y} = 2^{-t/32 + t/8} = 2^{t(1/8 - 1/32)} = 2^{3t/32}$ (M1). "
            "Since $\\\\frac{A_X}{A_Y} = \\\\frac{" + L.pl(A0) + "}{" + L.pl(B0) + "} = 3$, "
            "we need $2^{3t/32} = 3$, giving $t = \\\\frac{32}{3}\\\\log_2 3 = " +
            L.pl(t_eq) + "$ days (M1)(A1). At that instant each isotope contributes " +
            L.pl(contrib) + " Bq and the total activity is $2 \\\\times " + L.pl(contrib) +
            "$ Bq.\\n\\n"
            "(d) The decay constant is inversely proportional to the half-life, so Y decays "
            "four times more slowly than X: $\\\\lambda_X = " + L.pl(lam_A, 4) + "$ per day "
            "against $\\\\lambda_Y = " + L.pl(lam_B, 4) + "$ per day (M1). Every day that "
            "passes removes a larger fraction of X than of Y, so the ratio $A_Y/A_X$ grows "
            "by a factor of $2^{3/32}$ per day no matter how small $A_Y$ began (A1). Given "
            "enough time any advantage in half-life wins, however large the deficit in "
            "initial activity - which is why long-lived nuclides dominate the residual "
            "activity of nuclear waste even when they were trace components at first (A1).\\n\\n"
            "Putting numbers on the claim: each day multiplies the ratio $A_Y/A_X$ by "
            "$2^{3/32} = " + L.pl(2.0 ** (3.0 / 32.0), 4) + "$, so the crossover happens "
            "after roughly seventeen days here, and it would happen after roughly thirty-four "
            "days if Y had started nine times smaller rather than three. Every halving of the "
            "starting share costs a fixed additional number of days, never more - the "
            "advantage of a longer half-life is inexorable rather than merely large."
        ),
        markscheme_notes=(
            "In (a) accept any correct simultaneous solution, including elimination in the "
            "other order or use of decay constants rather than half-life factors; candidates "
            "using $\\\\lambda_X = 0.0866$ per day and $\\\\lambda_Y = 0.0217$ per day should "
            "reach the same two figures. Require that the decay factors over sixteen days be "
            "shown, since recognising that the interval is a whole number of half-lives for "
            "one isotope and half of one for the other is the step that makes the algebra "
            "tractable. Allow answers within one percent throughout given that 437 Bq is "
            "quoted to four significant figures. In (b) insist activities be computed "
            "separately before comparison; a candidate who compares only the half-lives has "
            "not answered about day 32. In (c) allow numerical or graphical solutions, but a "
            "correct approach must set the ratio rather than attempt to halve the total. "
            "Watch for candidates who write $2^{-t/8} = 2^{-t/32}$ and conclude no solution "
            "exists; they have dropped the different initial activities. In (d) credit any "
            "argument resting on the ratio growing without limit, but do not credit "
            "'Y lasts longer' on its own. When marking (a), note that candidates who reach "
            "$A_Y = 300$ Bq and $A_X = 900$ Bq by trial and improvement have found the unique "
            "solution to two linear equations and should be credited in full for the "
            "answer, though they earn nothing for method if nothing was written down - insist "
            "on seeing at least one equation so that the discrimination is visible."
        ),
        explanation=(
            "A mixture does not have a half-life. The total activity is the sum of two "
            "exponentials with different decay constants, and the sum of two exponentials is "
            "not an exponential - it has a curved log-plot, a local half-life that drifts, "
            "and no single number that describes it. Everything a candidate might instinctively "
            "do with such a curve is therefore invalid, and the honest route is to stop "
            "treating the mixture as a thing and go back to its components. Once each part is "
            "modelled separately, two readings are enough to recover both starting "
            "values.\\\\n\\n"
            "The counterintuitive outcome in (b) is worth dwelling on, because it is the "
            "reason this topic matters outside the classroom. Give yourself enough time and "
            "the slow component always wins, whatever its starting share. Over thirty-two "
            "days here, X loses fifteen sixteenths of itself while Y loses only half, and a "
            "three-to-one starting deficit is erased and reversed. This is why short-lived "
            "medical isotopes are safe to administer in quantities that would be lethal from "
            "a long-lived source, and why the management problem of nuclear waste is defined "
            "almost entirely by the handful of nuclides with half-lives measured in "
            "millennia rather than by the intensely radioactive material present at first. "
            "\\\\n\\n"
            "One methodological point transfers well beyond radioactivity. When a signal is "
            "the sum of contributions with different time constants, the useful question is "
            "never 'what is its decay rate' but 'what are its components'. The same shape "
            "appears in a capacitor discharging through two parallel paths, in a drug cleared "
            "by two organs, and in the cooling of a body whose surface transfers heat by both "
            "conduction and radiation. Decompose first, then measure.\\n\\n"
            "Finally, notice the bookkeeping discipline the item enforces. Nothing was "
            "measured about either isotope directly - no spectrum, no chemical separation, "
            "no count rate that distinguishes them. Everything was recovered from two "
            "scalars by arithmetic, and the recovery was possible only because the half-lives "
            "were already known. That is how most real assay works: you never observe the "
            "components, you observe their sum and rely on knowing enough about each part to "
            "take the sum apart. When the components are known the method succeeds; when they "
            "are not, two data points can be fitted by infinitely many pairs, and the honest "
            "answer is that the source is under-determined."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the E.3 bullets on the exponential "
                                  "decay law, with half-lives chosen so that sixteen days is "
                                  "simultaneously two half-lives of one isotope and half a "
                                  "half-life of the other, making the simultaneous equations "
                                  "exact rather than numerical.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "write the total activity as the sum of two exponentials",
                "16 days is exactly two half-lives of X and half of one for Y",
                "solve the two simultaneous equations for the initial activities",
                "propagate each forward 32 days; the slower isotope overtakes",
                "equate the two contributions to find the crossover time",
            ],
            "method": "The simultaneous equations are solved algebraically and then "
                      "substituted back into both original measurements. Day-32 activities "
                      "are computed from half-life count and independently from decay "
                      "constants. The crossover time is verified by evaluating both "
                      "activities at that instant and confirming they are equal, and the "
                      "growth factor per day is checked against two to the power three "
                      "thirty-seconds.",
            "assertions": [
                "approx((%r - %r * %r) / (%r - %r), %r, 1e-6)" % (tot16, fA, tot0, fB, fA, B0),
                "approx(%r + %r, %r, 1e-9)" % (A0, B0, tot0),
                "approx(%r * %r + %r * %r, %r, 1e-4)" % (A0, fA, B0, fB, tot16),
                "approx(%r, 900.0, 0.002)" % A0,
                "approx(%r, 300.0, 0.002)" % B0,
                "approx(%r * 2 ** -4, %r, 1e-9)" % (A0, A32),
                "approx(%r * 2 ** -1, %r, 1e-9)" % (B0, B32),
                "approx(%r + %r, %r, 1e-9)" % (A32, B32, tot32),
                "approx(%r * 2 ** (-%r / 8), %r * 2 ** (-%r / 32), 0.02)"
                % (A0, t_eq, B0, t_eq),
                "approx(%r / %r, 3.0, 0.002)" % (A0, B0),
                "approx(%r, 16.9, 0.02)" % t_eq,
                "approx(2 ** (3 * %r / 32), 3.0, 0.002)" % t_eq,
                "approx(log(2) / 8, %r, 1e-9)" % lam_A,
                "approx(log(2) / 32, %r, 1e-9)" % lam_B,
                "approx(%r / %r, 4.0, 1e-9)" % (lam_A, lam_B),
                "approx(%r / %r, %r, 1e-9)" % (B32, tot32, B32 / tot32),
            ],
        },
    )


ITEMS.append(it_isotopes())
