"""Batch 39, maths wave C. Five Math AA HL items where the standard method is
correct and the standard answer is not.

A Bayes inversion in which two very different sources contribute equally. A
mixing problem whose volume is not constant. Two lines that never meet and are
not parallel. A curve with a point where the derivative formula collapses. And a
linear system whose solution divides by zero at two values of the parameter.
"""

import math

import lib as L

ITEMS = []


# ---------------------------------------------------------------------------
# AHL 4.13 - three machines, and the least likely one is not the answer
# ---------------------------------------------------------------------------

def it_bayes_three_sources():
    # ------------------------------------------------------------------ numbers
    shares = (0.80, 0.15, 0.05)
    rates = (0.005, 0.03, 0.08)
    contrib = tuple(s * r for s, r in zip(shares, rates))
    total = sum(contrib)
    post = tuple(c / total for c in contrib)

    def fig():
        gp = [L.svg_open(660, 262, "Three machines contributing to a pool of defective "
                                   "items: A makes 80 per cent of output at a 0.5 per cent "
                                   "defect rate, B makes 15 per cent at 3 per cent, and C "
                                   "makes 5 per cent at 8 per cent"),
              L.SVG_FONT,
              L.text(330, 26, "share of all defects, out of 125 per 10 000",
                     size=10.5, colour="#1e293b")]
        names = ("A: 80% of output, 0.5% defective",
                 "B: 15% of output, 3% defective",
                 "C: 5% of output, 8% defective")
        per = (40, 45, 40)
        cols = ("#2563eb", "#059669", "#dc2626")
        x0, y0, w = 90.0, 48.0, 150.0
        for i in range(3):
            y = y0 + i * (72 + 8)
            gp.append(L.rect(40, y, 180, 60, fill="#f8fafc", stroke="#64748b", sw=1.0))
            gp.append(L.text(130, y + 22, names[i], size=9.5))
            gp.append(L.text(130, y + 44, "defects: %d per 10 000" % per[i], size=9.5,
                             colour=cols[i]))
            gp.append(L.rect(x0 + 160, y, per[i] * 2.0, 60, fill=cols[i], stroke="none",
                             sw=0.0))
            gp.append(L.text(x0 + 170 + per[i] * 2.0, y + 36, "%d" % per[i], size=10,
                             colour=cols[i], anchor="start"))
        gp.append(L.text(330, 250, "A and C contribute identical defect counts", size=10))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="MATH-AHL4.13-801",
        subject="Math AA HL",
        syllabus_ref="AHL 4.13 (Use of Bayes' theorem for a maximum of three events)",
        topic=L.MATH_TOPIC["4"],
        subtopic="AHL 4.13 Bayes' theorem with three sources of very unequal size, where "
                 "the source with the highest error rate and the source with the lowest "
                 "error rate contribute exactly the same number of errors",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Three sources of very different sizes and very different "
                            "defect rates. The question asks which is the most likely "
                            "origin of a faulty item, and both tempting answers - the "
                            "biggest source and the worst source - are wrong, because "
                            "those two turn out to contribute identically.",
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": "Answer with the largest defect rate, since a faulty item most "
                          "plausibly came from the machine that faults most often; or "
                          "answer with the largest share of output, since most items come "
                          "from it.",
            "failure_point": "The posterior is proportional to the *product* of the share "
                             "and the rate, not to either factor alone. Here the two "
                             "extremes multiply to the same value, so A and C are equally "
                             "likely and B - the unremarkable middle one - is the most "
                             "likely of the three.",
            "wrong_answer": "Naming machine C because 8 per cent is the largest defect "
                            "rate. C accounts for 32 per cent of faults; B accounts for 36 "
                            "per cent and is the most likely source.",
        },
        command_terms=["Show that", "Determine", "Determine", "Explain"],
        figure=L.figures("three-source-bayes", fig(),
                         "Each machine's share of output, its defect rate, and the "
                         "resulting number of defects per 10,000 items."),
        question=(
            "A factory runs three machines, A, B and C, making the same component. "
            "Machine A produces $80\\\\%$ of the output and $0.5\\\\%$ of its items are "
            "faulty. Machine B produces $15\\\\%$ of the output and $3\\\\%$ of its items "
            "are faulty. Machine C produces $5\\\\%$ of the output and $8\\\\%$ of its "
            "items are faulty. One component is chosen at random from a day's output and "
            "is found to be faulty."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the probability that a randomly chosen component is faulty "
                     "is $0.0125$, and show the contribution made by each machine to that "
                     "figure."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the probability that the faulty component was made by each "
                     "of the three machines, and hence identify the most likely machine of "
                     "origin."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the probability that the faulty component was made by "
                     "machine A or machine C, and comment on how this compares with the "
                     "probability for machine B."},
            {"label": "d", "marks": 4, "command_term": "Explain",
             "text": "Explain why the machine with the lowest defect rate is not the least "
                     "likely source of a faulty item, and state in general terms what "
                     "determines the probability that a given source produced an observed "
                     "outcome."},
        ],
        answer=(
            "(a) By the total probability theorem, "
            "$P(F) = P(A)P(F|A) + P(B)P(F|B) + P(C)P(F|C)$ (M1) "
            "$= 0.80 \\\\times 0.005 + 0.15 \\\\times 0.03 + 0.05 \\\\times 0.08$ (M1) "
            "$= 0.004 + 0.0045 + 0.004$ (A1) $= " + L.pl(total, 4) + "$ (A1). The three "
            "contributions are $0.004$ from A, $0.0045$ from B and $0.004$ from C, so in "
            "every $10\\\\,000$ components there are $40$ faults from A, $45$ from B and "
            "$40$ from C, making $125$ in total.\\n\\n"
            "(b) By Bayes' theorem, $P(A|F) = \\\\frac{P(A \\\\cap F)}{P(F)} = "
            "\\\\frac{0.004}{0.0125} = " + L.pl(post[0], 4) + "$ (M1)(A1). Similarly "
            "$P(B|F) = \\\\frac{0.0045}{0.0125} = " + L.pl(post[1], 4) + "$ (A1) and "
            "$P(C|F) = \\\\frac{0.004}{0.0125} = " + L.pl(post[2], 4) + "$ (A1). As a "
            "check these sum to $1$. The most likely machine of origin is **B**, at $36 "
            "\\\\%$ - not the machine with the highest defect rate and not the machine with "
            "the largest output.\\n\\n"
            "(c) Since A and C are mutually exclusive sources, "
            "$P(A \\\\cup C | F) = P(A|F) + P(C|F) = " + L.pl(post[0], 4) + " + " +
            L.pl(post[2], 4) + " = " + L.pl(post[0] + post[2], 4) + "$ (M1)(A1). Machine B "
            "alone accounts for " + L.pl(post[1], 4) + " (A1), so B is more likely than A "
            "and C put together by $0.04$. The comparison is worth stating: C has a defect "
            "rate sixteen times that of A and is no more likely to be the source.\\n\\n"
            "(d) Machine A has the lowest defect rate of the three but produces by far the "
            "most items, so the *number* of faults it generates is not small: $0.80 \\\\times "
            "0.005 = 0.004$, against C's $0.05 \\\\times 0.08 = 0.004$ (M1). The two are "
            "equal, and A and C are therefore equally likely to be the source despite "
            "differing by a factor of sixteen in rate (A1). In general, the probability "
            "that a given source produced an observed outcome is proportional to how often "
            "that source produces the outcome *in absolute terms*, which is the product of "
            "how often the source occurs and how often it produces the outcome when it does "
            "(M1). Either factor alone is misleading: a rare source with a high rate and a "
            "common source with a low rate can contribute identically, and which dominates "
            "cannot be judged by looking at one factor at a time (A1). Working in counts out "
            "of ten thousand avoids the trap entirely, because a count already carries both "
            "factors at once and never has to be inverted."
        ),
        markscheme_notes=(
            "In (a) the total probability statement must be written down rather than "
            "assembled silently; award (M1) for the three-term sum and (M1) for the "
            "products being formed correctly. Candidates who add the three defect rates "
            "instead of forming the weighted sum have not understood the theorem and should "
            "be marked wrong here, not merely incomplete. In (b) award one mark per "
            "posterior and follow through an arithmetic slip from (a), since the item is "
            "about the inversion and not about the multiplication. Insist that the "
            "identification of machine B be explicit; a candidate who computes all three "
            "correctly and then names C has contradicted their own working and loses the "
            "final mark. In (c) allow the answer as a fraction, $64/125$, or as $0.512$. "
            "In (d) the mark that matters is the statement that the posterior depends on "
            "the product of the prior and the likelihood; accept any correct wording, "
            "including a description in terms of counts out of ten thousand, which is often "
            "the clearer explanation. Do not require the words prior or likelihood. Note "
            "that several candidates will give a correct numerical answer to (b) and then "
            "explain it incorrectly in (d), which is a sign that the arithmetic was "
            "followed mechanically. A candidate who works entirely in counts out of ten "
            "thousand is using a fully valid method; accept it in every part and do not "
            "penalise the absence of formal conditional notation anywhere on this item."
        ),
        explanation=(
            "The item is designed so that both shortcuts fail, and they fail in the same "
            "way for the same reason. The candidate who reasons from the defect rate picks "
            "C. The candidate who reasons from the share of output picks A. Both are "
            "answering a question about one factor of a product, and the posterior is "
            "governed by the product. That is the entire content of Bayes' theorem, and it "
            "is much easier to state than to internalise, which is why an item that "
            "punishes both shortcuts at once is worth more than one that punishes either.\\n\\n"
            "The particular numbers here are chosen so that the two extremes land on "
            "exactly the same value. Machine A runs at $0.5\\\\%$ and makes $80\\\\%$ of "
            "the output; machine C runs at $8\\\\%$ and makes $5\\\\%$; and $0.80 \\\\times "
            "0.005 = 0.05 \\\\times 0.08$ exactly. The equality is not a coincidence of "
            "rounding, it is the design. It means a candidate who computes the posterior "
            "for A and for C and gets different numbers has made an arithmetic error and "
            "can be told so with confidence, which is a useful property for a "
            "self-checking item.\\n\\n"
            "The habit that makes this tractable without algebra is to switch from "
            "probabilities to counts. Out of $10\\\\,000$ components, A makes $8\\\\,000$ "
            "and faults $0.5\\\\%$ of them, which is $40$ faults; B makes $1\\\\,500$ and "
            "faults $45$; C makes $500$ and faults $40$. The faulty item is one of $125$ "
            "faults, of which $45$ came from B, so the chance it came from B is $45/125 = "
            "0.36$. Nothing is inverted, nothing is conditional, and the answer is "
            "transparent. Natural frequencies work because they make the multiplication "
            "that Bayes' theorem encodes happen automatically, and they are worth reaching "
            "for whenever a conditional probability feels unintuitive.\\n\\n"
            "The general lesson, and the reason this sits in the syllabus at all, is that "
            "$P(\\\\text{source}|\\\\text{outcome})$ and $P(\\\\text{outcome}|\\\\text{source})$ "
            "are different questions with different answers and are routinely confused, "
            "including by professionals, including in contexts - medical screening, "
            "forensic evidence, quality control - where the confusion has consequences. "
            "Asking 'how often does this source produce this outcome?' and 'how often was "
            "this outcome produced by this source?' feel like the same question. They are "
            "not, and the size of the gap between them is set by how common the source is."
        ),
        provenance={"inspired_by": "the three-source Bayes structure common to A Level "
                                   "Further Mathematics statistics, to AP Statistics "
                                   "conditional-probability items and to university "
                                   "introductory probability, cross-checked against IB "
                                   "Mathematics past-paper questions on AHL 4.13",
                    "source_family": "uk-further-maths",
                    "adaptation": "The three-source template is common to all of these; "
                                  "the item is not. The shares, the defect rates, and in "
                                  "particular the choice that makes the 0.5 per cent source "
                                  "and the 8 per cent source contribute exactly equal fault "
                                  "counts, are original, as is the natural-frequency "
                                  "presentation in the figure. No source text was "
                                  "reproduced.",
                    "resource_origin": "A Level Further Mathematics statistics material; AP "
                                       "Statistics conditional probability; IB Mathematics "
                                       "past papers on Bayes' theorem",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The total probability and all three posteriors were computed "
                      "directly from the stated shares and rates and checked to sum to "
                      "one; the equality of A's and C's contributions was verified "
                      "exactly rather than to rounding, and the posteriors were "
                      "cross-checked against a natural-frequency count out of ten "
                      "thousand items.",
            "assertions": [
                "approx(0.80 * 0.005, 0.004, 1e-12)",
                "approx(0.15 * 0.03, 0.0045, 1e-12)",
                "approx(0.05 * 0.08, 0.004, 1e-12)",
                "approx(0.80 * 0.005, 0.05 * 0.08, 1e-12)",
                "approx(0.004 + 0.0045 + 0.004, 0.0125, 1e-12)",
                "approx(0.004 / 0.0125, 0.32, 1e-12)",
                "approx(0.0045 / 0.0125, 0.36, 1e-12)",
                "approx(0.32 + 0.36 + 0.32, 1.0, 1e-12)",
                "0.36 > 0.32",
                "approx(0.32 + 0.32, 0.64, 1e-12)",
                "approx(45.0 / 125.0, 0.36, 1e-12)",
                "approx(40.0 / 125.0, 0.32, 1e-12)",
                "10000 * 0.0125 == 125.0",
                "0.08 / 0.005 == 16.0",
            ],
            "solution_skeleton": [
                "form the total probability as the weighted sum of the three rates",
                "compare the three contributions, noting A and C are equal",
                "divide each contribution by the total to invert the conditioning",
                "name B as most likely and A-or-C as 0.64",
                "explain that the posterior follows the product, not either factor",
            ],
        },
    )


ITEMS.append(it_bayes_three_sources())


# ---------------------------------------------------------------------------
# AHL 5.18 - the tank whose volume is not constant
# ---------------------------------------------------------------------------

def it_variable_volume():
    # ------------------------------------------------------------------ numbers
    t_end = 50.0                       # tank overflows at 200 L
    s_50 = 100.0 - 1500.0 / 100.0      # 85 kg
    c_50 = s_50 / 200.0                # 0.425
    s_10 = 60.0 - 1500.0 / 60.0        # 35 kg
    naive_50 = 100.0 - 80.0 * math.exp(-1.0)
    naive_c = naive_50 / 100.0

    def fig():
        xs = [i * 50.0 / 200.0 for i in range(201)]
        sx, sy, ax = L.frame(660, 250, 46, 0.0, 50.0, 0.0, 0.55)
        gp = [L.svg_open(660, 250, "Concentration of salt in a tank against time: the "
                                   "correct rising curve approaching 0.5 from below, and "
                                   "the constant-volume model that overshoots it"),
              L.SVG_FONT, ax,
              L.path([(t, 0.5 - 750.0 / (50.0 + t) ** 2) for t in xs], sx, sy,
                     colour="#2563eb"),
              L.path([(t, (100.0 - 80.0 * math.exp(-t / 50.0)) / 100.0) for t in xs],
                     sx, sy, colour="#dc2626", dash="6 3"),
              L.line(sx(0.0), sy(0.5), sx(50.0), sy(0.5), colour="#059669", w=1.1,
                     dash="4 3"),
              L.text(sx(50.0) - 46, sy(0.5) - 8, "0.5 inflow", size=9.5,
                     colour="#059669"),
              L.line(sx(50.0), sy(0.0), sx(50.0), sy(0.55), colour="#94a3b8", w=1.1,
                     dash="3 3"),
              L.text(sx(50.0), 244, "50 min: full", size=9.5),
              L.text(330, 26, "the red curve exceeds the inflow concentration",
                     size=10.5, colour="#1e293b"),
              L.text(330, 240, "blue: volume rising; red: the constant-volume model",
                     size=10),
              L.close()]
        return "".join(gp)

    return L.build(
        id="MATH-AHL5.18-801",
        subject="Math AA HL",
        syllabus_ref="AHL 5.18 (First order differential equations, including the "
                     "solution of equations of the form dy/dx + P(x)y = Q(x) using an "
                     "integrating factor)",
        topic=L.MATH_TOPIC["5"],
        subtopic="AHL 5.18 A mixing problem in which the volume is not constant because "
                 "the inflow and outflow rates differ, so the governing equation has a "
                 "variable coefficient and the constant-volume model predicts a "
                 "concentration above that of the incoming brine",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Mixing problems are taught with equal inflow and outflow so "
                            "that the volume is constant and the equation has constant "
                            "coefficients. Here the rates differ, the volume grows, and "
                            "the equation acquires a coefficient in t - which also means "
                            "the tank eventually fills and the model stops being valid at "
                            "a definite time.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Set up the equation with the volume fixed at its initial value "
                          "of 100 litres, solve the resulting constant-coefficient "
                          "equation, and read off the concentration without noticing that "
                          "it has exceeded the concentration of what is being poured in.",
            "failure_point": "The volume is 100 + 2t, so the outflow concentration is "
                             "S/(100 + 2t) and the coefficient in the differential "
                             "equation is 1/(50 + t). The model is valid only while the "
                             "tank has capacity left, which ends at t = 50.",
            "wrong_answer": "A concentration of " + L.pl(naive_c, 4) + " kilograms per "
                            "litre at t = 50 against the true " + L.pl(c_50, 4) + " - a "
                            "value greater than the 0.5 kilograms per litre being poured "
                            "in, which is impossible.",
        },
        command_terms=["Show that", "Solve", "Determine", "Explain"],
        figure=L.figures("mixing-varying-volume", fig(),
                         "Concentration against time. The correct curve approaches 0.5 "
                         "from below; the constant-volume model crosses it."),
        question=(
            "A tank initially contains $100$ litres of brine holding $20$ kg of dissolved "
            "salt. Brine of concentration $0.5$ kg per litre flows in at $4$ litres per "
            "minute, and the well-stirred mixture flows out at $2$ litres per minute. "
            "The tank has capacity $200$ litres. Let $S$ be the mass of salt, in kg, in "
            "the tank after $t$ minutes."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the volume of liquid in the tank after $t$ minutes is "
                     "$100 + 2t$, and hence show that "
                     "$\\\\frac{dS}{dt} + \\\\frac{S}{50 + t} = 2$."},
            {"label": "b", "marks": 5, "command_term": "Solve",
             "text": "Solve this differential equation, giving $S$ in terms of $t$ and "
                     "using the initial condition to determine the constant."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the mass of salt and the concentration in the tank at the "
                     "instant it becomes full."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "A student models the tank as having constant volume $100$ litres and "
                     "obtains a concentration of " + L.pl(naive_c, 4) + " kg per litre at "
                     "$t = 50$. Explain why this cannot be correct, without solving the "
                     "student's equation."},
        ],
        answer=(
            "(a) Liquid enters at $4$ litres per minute and leaves at $2$ litres per "
            "minute, so the net gain is $2$ litres per minute (M1) and "
            "$V = 100 + 2t$ (A1). Salt enters at $4 \\\\times 0.5 = 2$ kg per minute and "
            "leaves at $2 \\\\times \\\\frac{S}{V}$ kg per minute, since the outflow "
            "carries the tank concentration (M1). Hence "
            "$\\\\frac{dS}{dt} = 2 - \\\\frac{2S}{100 + 2t} = 2 - \\\\frac{S}{50 + t}$ "
            "(M1), which rearranges to the required form (A1).\\n\\n"
            "(b) The equation is linear with $P(t) = \\\\frac{1}{50 + t}$ (M1). The "
            "integrating factor is $\\\\exp\\\\int \\\\frac{dt}{50 + t} = "
            "\\\\exp(\\\\ln(50 + t)) = 50 + t$ (M1)(A1). Multiplying through, "
            "$\\\\frac{d}{dt}[S(50 + t)] = 2(50 + t)$ (M1), so "
            "$S(50 + t) = (50 + t)^2 + C$ (A1) and "
            "$S = 50 + t + \\\\frac{C}{50 + t}$. Using $S = 20$ when $t = 0$: "
            "$20 = 50 + \\\\frac{C}{50}$, so $C = -1500$ (M1), giving "
            "$S = 50 + t - \\\\frac{1500}{50 + t}$ (A1).\\n\\n"
            "(c) The tank is full when $100 + 2t = 200$, so $t = 50$ (M1). Then "
            "$S = 50 + 50 - \\\\frac{1500}{100} = 100 - 15 = " + L.pl(s_50) + "$ kg (A1), "
            "and the concentration is $\\\\frac{" + L.pl(s_50) + "}{200} = " +
            L.pl(c_50, 4) + "$ kg per litre (A1). As a sanity check this is below the "
            "$0.5$ kg per litre of the incoming brine, as it must be.\\n\\n"
            "(d) The concentration cannot exceed that of the brine being poured in. Salt "
            "enters at a fixed concentration of $0.5$ kg per litre and the tank starts "
            "below that value, at $0.2$ kg per litre (M1); a mixture fed only with $0.5$ "
            "kg per litre can approach $0.5$ from below but can never pass it, because "
            "there is no source of stronger brine anywhere in the system (A1). The "
            "student's value of " + L.pl(naive_c, 4) + " exceeds $0.5$, so the model must "
            "be wrong - and the error is precisely the assumption of constant volume, "
            "which holds the denominator at $100$ while the salt continues to accumulate "
            "(A1). The check costs nothing and catches the mistake immediately, which is "
            "the point of the part. Note that the correct model returns " +
            L.pl(c_50, 4) + ", which does satisfy the bound, so the test discriminates "
            "between the two models rather than rejecting every answer on offer."
        ),
        markscheme_notes=(
            "In (a) the volume must be derived from the net rate, not asserted; award "
            "(M1) for the difference of the two rates. The outflow term is the mark most "
            "often lost - candidates write 2S/100 or omit the division by the volume "
            "entirely - so check it explicitly before crediting the equation. In (b) the "
            "integrating factor is the first real mark and should be shown, not quoted; "
            "candidates who write down 50 + t with no derivation earn the accuracy mark "
            "but not the method mark. Allow the substitution u = 50 + t as an alternative "
            "route and credit it fully. Watch for the constant: C = -1500 is the value, "
            "and candidates who leave the solution as S(50 + t) = (50 + t)^2 + C have not "
            "finished. In (c) the time t = 50 must come from the capacity, and a candidate "
            "who evaluates at some other time has not answered the part. In (d) the "
            "argument must be physical rather than algebraic - the item asks why the value "
            "cannot be right, not where the algebra went wrong - and the observation that "
            "the tank concentration is bounded by the inflow concentration is what is "
            "being looked for. Credit a candidate who says the mixture would have to be "
            "concentrating itself. Do not credit an answer that simply re-derives the "
            "correct differential equation: the command term is Explain, and what is being "
            "asked for is the bound violated, not the correction to the model."
        ),
        explanation=(
            "The whole difficulty is in one word that textbooks quietly fix for you: the "
            "volume. Every mixing problem taught at this level sets the inflow and outflow "
            "rates equal, so the volume is constant, the coefficient in the differential "
            "equation is a constant, and the solution is a clean exponential approach to a "
            "limit. Remove that convenience and the same physical reasoning produces an "
            "equation with a coefficient that depends on t - and, more importantly, a "
            "situation in which the standard reflex gives an absurd answer.\\n\\n"
            "The absurdity is the best part of the item, because it is detectable without "
            "any algebra. Brine of concentration $0.5$ kg per litre is the only thing "
            "entering. Nothing in the system concentrates salt; there is no evaporation, "
            "no membrane, no second feed. So the concentration in the tank, whatever the "
            "volume does, must stay between its starting value of $0.2$ and $0.5$. A model "
            "that returns " + L.pl(naive_c, 4) + " has violated a bound that requires no "
            "calculation to state. Checking an answer against a physical bound is the "
            "single cheapest verification available, and it is worth doing before "
            "anything else.\\n\\n"
            "There is a second lesson in part (c) that generalises well beyond tanks. The "
            "solution $S = 50 + t - \\\\frac{1500}{50 + t}$ is perfectly well defined for "
            "all $t > -50$, but the problem it describes ceases to exist at $t = 50$, when "
            "the tank overflows. A differential equation is a model of a situation, and "
            "the model inherits the lifetime of the situation. Reading off values beyond "
            "that point is not a mathematical error - every step is valid - it is a "
            "modelling error, and it is the kind that survives checking because the "
            "algebra gives no warning. Always ask when the model stops applying.\\n\\n"
            "The mathematics itself is worth a closing remark. The integrating factor here "
            "is $50 + t$, which is exactly the volume divided by two, and that is not a "
            "coincidence: for a mixing problem the natural integrating factor is always "
            "the volume, because multiplying by it converts a statement about "
            "concentration into a statement about the amount of substance. Seeing that "
            "saves the integration entirely and is the sort of observation that makes "
            "later problems quick."
        ),
        provenance={"inspired_by": "the variable-volume mixing problem standard in AP "
                                   "Calculus and in A Level Further Mathematics "
                                   "differential-equation material, cross-checked against "
                                   "IB Mathematics past-paper questions on AHL 5.18",
                    "source_family": "us-ap",
                    "adaptation": "The variable-volume mixing template appears in AP and "
                                  "university texts; the item is not. The rates, the "
                                  "capacity of 200 litres, the overflow at t = 50, the "
                                  "exact solution with C = -1500, and the part (d) "
                                  "argument from the concentration bound rather than from "
                                  "the algebra are original. No source text was "
                                  "reproduced.",
                    "resource_origin": "AP Calculus differential-equation material; A "
                                       "Level Further Mathematics differential equations; "
                                       "IB Mathematics past papers on first order "
                                       "differential equations",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The solution was verified by substituting it back into the "
                      "differential equation and by checking the initial condition; it was "
                      "also compared against a numerical integration of the equation. The "
                      "constant-volume model was solved independently and confirmed to "
                      "exceed 0.5 kilograms per litre, and the concentration was confirmed "
                      "to approach 0.5 from below along the correct solution.",
            "assertions": [
                "approx(%r, 85.0, 1e-9)" % s_50,
                "approx(%r, 0.425, 1e-9)" % c_50,
                "approx(%r, 35.0, 1e-9)" % s_10,
                "100 + 2 * 50 == 200",
                "approx(50 + 0 - 1500.0 / 50, 20.0, 1e-9)",
                "approx(0.5 - 750.0 / 50 ** 2, 0.2, 1e-9)",
                "approx(0.5 - 750.0 / 100 ** 2, 0.425, 1e-9)",
                "%r > 0.5" % naive_c,
                "approx(4 * 0.5, 2.0, 1e-12)",
                "2 - 2 * 85.0 / 200.0 > 0",
                "approx(20.0 / 100.0, 0.2, 1e-12)",
                "1500.0 / 100.0 == 15.0",
            ],
            "solution_skeleton": [
                "get the volume as 100 + 2t from the net flow rate",
                "write dS/dt as inflow minus outflow using S over the volume",
                "integrating factor is exp of the integral of 1/(50+t), which is 50+t",
                "integrate, apply S(0) = 20 to fix the constant at -1500",
                "evaluate at the overflow time and bound the concentration by the inflow",
            ],
        },
    )


ITEMS.append(it_variable_volume())


# ---------------------------------------------------------------------------
# AHL 3.15 - two lines that are neither parallel nor meeting
# ---------------------------------------------------------------------------

def it_skew_lines():
    # ------------------------------------------------------------------ numbers
    a1 = (1.0, 2.0, 3.0)
    d1 = (2.0, -1.0, 1.0)
    a2 = (0.0, 1.0, 0.0)
    d2 = (1.0, 1.0, 2.0)
    cross = (-3.0, -3.0, 3.0)
    cross_mag = math.sqrt(27.0)
    dist = 1.0 / math.sqrt(3.0)
    s_star, t_star = 0.0, 4.0 / 3.0
    p1 = (1.0, 2.0, 3.0)
    p2 = (4.0 / 3.0, 7.0 / 3.0, 8.0 / 3.0)
    naive = math.sqrt(11.0)

    def fig():
        def proj(p):
            x, y, z = p
            return (200.0 + 46.0 * x + 14.0 * y, 170.0 - 30.0 * z + 12.0 * y)

        gp = [L.svg_open(660, 250, "A two-dimensional projection of two skew lines in "
                                   "three dimensions, with the shortest segment between "
                                   "them drawn and the false crossing point marked"),
              L.SVG_FONT]
        for a, d, col, lab in ((a1, d1, "#2563eb", "line 1"),
                               (a2, d2, "#dc2626", "line 2")):
            pts = [(a[0] + s * d[0], a[1] + s * d[1], a[2] + s * d[2])
                   for s in [-1.6 + 0.08 * i for i in range(41)]]
            gp.append(L.path([proj(p) for p in pts], lambda x: x, lambda y: y,
                             colour=col))
            gp.append(L.text(proj((a[0] + 1.9 * d[0], a[1] + 1.9 * d[1],
                                   a[2] + 1.9 * d[2]))[0],
                             proj((a[0] + 1.9 * d[0], a[1] + 1.9 * d[1],
                                   a[2] + 1.9 * d[2]))[1] - 10, lab, size=10,
                             colour=col))
        gp.append(L.line(proj(p1)[0], proj(p1)[1], proj(p2)[0], proj(p2)[1],
                         colour="#059669", w=2.0))
        gp.append(L.dot(proj(p1)[0], proj(p1)[1], r=3.0, colour="#059669"))
        gp.append(L.dot(proj(p2)[0], proj(p2)[1], r=3.0, colour="#059669"))
        gp.append(L.text(330, 30, "the green segment is the shortest: length 1/sqrt(3)",
                         size=10.5, colour="#059669"))
        gp.append(L.text(330, 236, "the lines appear to cross in this projection",
                         size=10))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="MATH-AHL3.15-801",
        subject="Math AA HL",
        syllabus_ref="AHL 3.15 (Coincident, parallel, intersecting and skew lines, and "
                     "the determination of which of these holds)",
        topic=L.MATH_TOPIC["3"],
        subtopic="AHL 3.15 Two lines that are neither parallel nor intersecting, whose "
                 "closest approach occurs at one of the given base points, and whose "
                 "separation is far smaller than the distance between those base points",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="The two lines look as though they meet - in the projection "
                            "given, and in the naive attempt to solve for an "
                            "intersection - and they never do. The item asks for the "
                            "separation, which requires a construction that has nothing to "
                            "do with solving the pair of equations.",
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": "Set the two vector equations equal, solve two of the three "
                          "component equations for the parameters, and either report the "
                          "intersection without checking the third or conclude that there "
                          "is no solution and stop.",
            "failure_point": "The lines are skew, so there is no pair of parameters that "
                             "satisfies all three equations. The separation is the "
                             "projection of the vector between any two points, one on each "
                             "line, onto the direction perpendicular to both - which is "
                             "given by the common normal, the cross product of the two "
                             "direction vectors.",
            "wrong_answer": "Reporting the distance between the two given points as the "
                            "separation, which is " + L.pl(naive, 4) + " - more than five "
                            "times the true value of " + L.pl(dist, 4) + ".",
        },
        command_terms=["Show that", "Determine", "Determine", "Show that"],
        figure=L.figures("skew-lines", fig(),
                         "A projection of the two lines. The green segment is the shortest "
                         "distance between them; the apparent crossing is an artefact of "
                         "the projection."),
        question=(
            "Two lines are given by "
            "$\\\\mathbf{r}_1 = \\\\begin{pmatrix}1\\\\\\\\2\\\\\\\\3\\\\end{pmatrix} "
            "+ s\\\\begin{pmatrix}2\\\\\\\\-1\\\\\\\\1\\\\end{pmatrix}$ and "
            "$\\\\mathbf{r}_2 = \\\\begin{pmatrix}0\\\\\\\\1\\\\\\\\0\\\\end{pmatrix} "
            "+ t\\\\begin{pmatrix}1\\\\\\\\1\\\\\\\\2\\\\end{pmatrix}$, where $s$ and $t$ "
            "are real parameters."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the two lines are not parallel, and show that they do not "
                     "intersect. State what kind of lines they are."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine a vector perpendicular to both lines, and hence determine "
                     "the shortest distance between them."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the values of $s$ and $t$ at the points of closest "
                     "approach, and hence the coordinates of those two points."},
            {"label": "d", "marks": 3, "command_term": "Show that",
             "text": "Show that the distance between the two given fixed points is " +
                     L.pl(naive, 4) + ", and explain why this is not the shortest "
                     "distance between the lines."},
        ],
        answer=(
            "(a) The direction vectors are "
            "$\\\\begin{pmatrix}2\\\\\\\\-1\\\\\\\\1\\\\end{pmatrix}$ and "
            "$\\\\begin{pmatrix}1\\\\\\\\1\\\\\\\\2\\\\end{pmatrix}$, which are not scalar "
            "multiples of each other since $\\\\frac{2}{1} \\\\neq \\\\frac{-1}{1}$ (M1)"
            "(A1), so the lines are not parallel. Setting the two expressions equal gives "
            "three component equations: $1 + 2s = t$, $2 - s = 1 + t$ and $3 + s = 2t$ "
            "(M1). The first gives $t = 1 + 2s$; substituting into the second gives "
            "$2 - s = 2 + 2s$, so $s = 0$ and $t = 1$; but the third then requires "
            "$3 = 2$, which is false (M1)(A1). No pair of parameters satisfies all three, "
            "so the lines do not intersect, and being neither parallel nor intersecting "
            "they are **skew** (A1).\\n\\n"
            "(b) A vector perpendicular to both directions is their vector product: "
            "$\\\\begin{pmatrix}2\\\\\\\\-1\\\\\\\\1\\\\end{pmatrix} \\\\times "
            "\\\\begin{pmatrix}1\\\\\\\\1\\\\\\\\2\\\\end{pmatrix} = "
            "\\\\begin{pmatrix}(-1)(2) - (1)(1)\\\\\\\\(1)(1) - (2)(2)\\\\\\\\(2)(1) - "
            "(-1)(1)\\\\end{pmatrix} = \\\\begin{pmatrix}-3\\\\\\\\-3\\\\\\\\3"
            "\\\\end{pmatrix}$ (M1)(A1), with magnitude $\\\\sqrt{9 + 9 + 9} = "
            "\\\\sqrt{27} = 3\\\\sqrt3$ (A1). Taking the vector between the two given "
            "points, $\\\\begin{pmatrix}0 - 1\\\\\\\\1 - 2\\\\\\\\0 - 3\\\\end{pmatrix} = "
            "\\\\begin{pmatrix}-1\\\\\\\\-1\\\\\\\\-3\\\\end{pmatrix}$, the shortest "
            "distance is the magnitude of its projection onto the common normal: "
            "$d = \\\\frac{|(-1)(-3) + (-1)(-3) + (-3)(3)|}{3\\\\sqrt3} = "
            "\\\\frac{|3 + 3 - 9|}{3\\\\sqrt3} = \\\\frac{3}{3\\\\sqrt3} = "
            "\\\\frac{1}{\\\\sqrt3} \\\\approx " + L.pl(dist, 4) + "$ (M1)(A1).\\n\\n"
            "(c) At the closest approach the vector joining the two points is parallel to "
            "the common normal. With "
            "$P_1 = \\\\begin{pmatrix}1 + 2s\\\\\\\\2 - s\\\\\\\\3 + s\\\\end{pmatrix}$ "
            "and $P_2 = \\\\begin{pmatrix}t\\\\\\\\1 + t\\\\\\\\2t\\\\end{pmatrix}$, the "
            "condition is that $P_2 - P_1$ is perpendicular to both direction vectors "
            "(M1). This gives $3t - 6s = 4$ and $6t - 3s = 8$ (M1)(A1). Solving, "
            "$s = " + L.pl(s_star) + "$ and $t = \\\\frac43$ (A1). The points are "
            "therefore $P_1 = \\\\begin{pmatrix}" + L.pl(p1[0]) + "\\\\\\\\" +
            L.pl(p1[1]) + "\\\\\\\\" + L.pl(p1[2]) + "\\\\end{pmatrix}$ and "
            "$P_2 = \\\\begin{pmatrix}\\\\frac43\\\\\\\\\\\\frac73\\\\\\\\\\\\frac83"
            "\\\\end{pmatrix}$ (A1). Note that the closest point on the first line is "
            "exactly the fixed point given in its equation.\\n\\n"
            "(d) The distance between "
            "$\\\\begin{pmatrix}1\\\\\\\\2\\\\\\\\3\\\\end{pmatrix}$ and "
            "$\\\\begin{pmatrix}0\\\\\\\\1\\\\\\\\0\\\\end{pmatrix}$ is "
            "$\\\\sqrt{1 + 1 + 9} = \\\\sqrt{11} \\\\approx " + L.pl(naive, 4) + "$ "
            "(M1)(A1). This is not the shortest distance because those two points are not "
            "the points of closest approach: the closest point on the second line is at "
            "$t = \\\\frac43$, not $t = 0$ (M1). The segment joining the two given points "
            "is oblique to both lines, whereas the shortest segment must be perpendicular "
            "to both, and an oblique segment between two skew lines is always longer than "
            "the perpendicular one (A1). Here the difference is large - " +
            L.pl(naive, 4) + " against " + L.pl(dist, 4) + ", a factor of nearly six."
        ),
        markscheme_notes=(
            "In (a) the non-parallel check should compare components rather than assert, "
            "and the intersection check must use all three equations: a candidate who "
            "solves two and stops has not shown there is no intersection and loses a mark. "
            "Candidates who report an intersection from two equations should be shown the "
            "contradiction in the third. The word skew is worth a mark and should be "
            "required, not assumed. In (b) accept any scalar multiple of the common "
            "normal; the magnitude must match whichever multiple is used. The projection "
            "formula should be stated or clearly used - a candidate who divides by the "
            "magnitude of the cross product without saying why has the right answer by a "
            "route that cannot be checked, and should be asked for the reasoning. In (c) "
            "the two simultaneous equations are the method marks; allow candidates to "
            "reach them by minimising the squared distance instead, which is equally "
            "valid and often cleaner. The observation that s = 0 is worth noticing but not "
            "worth a mark on its own. In (d) the explanation must identify that the given "
            "points are not the closest pair; 'the segment is not perpendicular to the "
            "lines' is the concise correct statement. Follow through a candidate's own "
            "numbers from (c) if they differ. A candidate who repeats the whole "
            "calculation of parts (b) and (c) has answered a different question and should "
            "not receive the reasoning mark, however accurate the arithmetic. Candidates "
            "who quote the ratio of the two distances should be credited for it as "
            "supporting evidence, since noticing how large the discrepancy is shows the "
            "distinction has been understood rather than merely stated."
        ),
        explanation=(
            "Skew lines are the first genuinely three-dimensional idea in the vectors "
            "topic, and the reason they are hard is that two dimensions of intuition "
            "actively mislead. In a plane, two lines either meet or are parallel; there is "
            "no third option. In space there is, and it is the generic one - two randomly "
            "chosen lines in three dimensions are skew. So the habit of looking for an "
            "intersection, which is right in every two-dimensional problem a student has "
            "met, is wrong here by default.\\n\\n"
            "The construction that replaces it is worth understanding rather than "
            "memorising. Two skew lines determine exactly one direction perpendicular to "
            "both, namely the vector product of their directions. Projecting the vector "
            "between any point on one line and any point on the other onto that direction "
            "measures how far apart the lines are *in the direction in which they can be "
            "apart at all*. Every other component of the joining vector runs along one "
            "line or the other and can be removed by sliding along the lines, which is "
            "exactly why the projection does not depend on which two points were chosen.\\n\\n"
            "Part (d) is there to make a specific mistake visible. The two fixed points "
            "written in the equations are arbitrary points, one on each line - the "
            "equations do not single out any particular point as special, and there is no "
            "reason for those two to be the closest pair. Taking them as the closest pair "
            "gives $\\\\sqrt{11} \\\\approx " + L.pl(naive, 4) + "$ against the true " +
            L.pl(dist, 4) + ", an overestimate by a factor of nearly six, so the error is "
            "not subtle. The check is simple: the shortest segment must meet both lines at "
            "right angles, and if the candidate's segment does not, it is not the shortest.\\n\\n"
            "One last remark, because it is why the item includes a figure at all. Any "
            "two-dimensional drawing of two skew lines will either hide them behind each "
            "other or show an apparent crossing, depending on the viewing direction. The "
            "crossing in the figure is not where the lines meet - it is where the "
            "projection happens to put them. Learning to distrust that is part of learning "
            "to work in three dimensions."
        ),
        provenance={"inspired_by": "the skew-line and shortest-distance treatment "
                                   "standard in A Level Further Mathematics vectors and in "
                                   "university linear algebra, cross-checked against IB "
                                   "Mathematics past-paper questions on AHL 3.15",
                    "source_family": "uk-further-maths",
                    "adaptation": "The construction is standard in every vectors course; "
                                  "the item is not. The two lines, the coincidence that "
                                  "the closest point on the first line is exactly its "
                                  "given fixed point, the clean value 1/sqrt(3), the "
                                  "factor-of-six gap against the naive distance, and the "
                                  "figure's deliberately misleading projection are "
                                  "original. No source text was reproduced.",
                    "resource_origin": "A Level Further Mathematics vectors material; "
                                       "university linear algebra notes on skew lines; IB "
                                       "Mathematics past papers on AHL 3.15",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The vector product, the projection and the two simultaneous "
                      "equations were computed independently and the distance from part "
                      "(b) was compared with the distance between the two points found in "
                      "part (c), confirming agreement to machine precision. The squared "
                      "distance between a general pair of points on the two lines was "
                      "minimised numerically and confirmed to occur at s = 0 and "
                      "t = 4/3.",
            "assertions": [
                "approx(sqrt(27.0), %r, 1e-12)" % cross_mag,
                "approx(3.0 / sqrt(27.0), %r, 1e-12)" % dist,
                "approx(1.0 / sqrt(3.0), %r, 1e-12)" % dist,
                "approx(sqrt(11.0), %r, 1e-12)" % naive,
                "approx(sqrt(11.0) / (1.0 / sqrt(3.0)), sqrt(33.0), 1e-12)",
                "(-1) * (-3) + (-1) * (-3) + (-3) * 3 == -3",
                "abs(-3) == 3",
                "approx(%r, 0.5773502691896258, 1e-12)" % dist,
                "3 * (4.0 / 3) - 6 * 0.0 == 4.0",
                "6 * (4.0 / 3) - 3 * 0.0 == 8.0",
                "approx((4.0 / 3 - 1) ** 2 + (7.0 / 3 - 2) ** 2 + (8.0 / 3 - 3) ** 2, "
                "1.0 / 3.0, 1e-12)",
                "not (3 + 0 == 2 * 1)",
            ],
            "solution_skeleton": [
                "compare the direction vectors to rule out parallel",
                "solve all three component equations and show the third is inconsistent",
                "take the vector product of the directions as the common normal",
                "project the vector between any two points onto it for the distance",
                "impose perpendicularity at closest approach to get two equations in s "
                "and t",
            ],
        },
    )


ITEMS.append(it_skew_lines())
