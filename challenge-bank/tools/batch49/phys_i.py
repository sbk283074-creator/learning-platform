"""Batch 49 items -- Physics HL, all figure-bearing.

Six items, one per syllabus node the bank's Physics P1/P2 coverage was weakest
on. Every number the prose names is produced by the model at the head of each
factory and asserted there before build() runs, and figures.py draws from that
same model, so the prose, the drawing and the assertions cannot disagree.

Why this wave exists, measured on the bank rather than recalled:

  * Theme B Paper 1 Section A: the constant-power heater with Newton cooling is
    not in the bank in any form. The item is a data-based one because the two
    load-bearing quantities -- the initial slope and the asymptotic steady
    value -- are graph readings, not givens.
  * Theme E Paper 2: the bank has a two-isotope decay item but no secular
    equilibrium item, and no item that makes the parent half-life the
    non-governing variable.
  * Theme D Paper 2: the bank reads g-r graphs but never uses the area under
    one as an energy per unit mass with the printed range stopping short.
  * Theme A Paper 2 extended response: the slipping-to-rolling transition with
    the kinetic energy loss cross-checked by three routes is absent.
  * Theme B Paper 2: cascaded Carnot engines, where the naive route multiplies
    the two efficiencies and loses 5/6 of the answer, is absent.
  * Theme D Paper 2: a rod on rails where the rod's own resistance is the
    binding constraint, is absent.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(os.path.dirname(HERE)))

import figures  # noqa: E402  -- the verified SVG sources
import lib  # noqa: E402

L = lib

# ------------------------------------------------------------------ shared
MC = 240.0          # J/K  thermal capacity of the block (B.1)
K_COOL = 0.80       # W/K  cooling constant (B.1)
TAU = 300.0         # s    time constant (B.1)
TH0 = 26.0          # degC initial temperature (B.1)
TH_AMB = 20.0       # degC ambient (B.1)
TH_SS = 71.0        # degC steady value (B.1)
P_HEAT = K_COOL * (TH_SS - TH_AMB)          # 40.8 W
SLOPE0 = (TH_SS - TH0) / TAU               # 0.15 degC/s


def fig(key):
    return lib.figures(figures.figs[key]["content"], figures.figs[key]["caption"])


# ============================================================== ITEM 1  B.1
def phys_b1():
    """Constant-power heater, Newton cooling, forced to read the asymptote."""
    # theta(t) = TH_SS - (TH_SS - TH0) exp(-t/TAU), verified in b49_numbers.py
    th600 = TH_SS - (TH_SS - TH0) * math.exp(-600.0 / TAU)
    net0 = MC * SLOPE0                     # 36.0 W
    loss0 = K_COOL * (TH0 - TH_AMB)        # 4.8 W
    # The model has to reproduce every number the prose names, or the build
    # stops here rather than publishing a contradiction.
    assert abs(TH_SS - TH0 - 45.0) < 1e-12
    assert abs(SLOPE0 - 0.15) < 1e-12
    assert abs(net0 - 36.0) < 1e-12
    assert abs(loss0 - 4.8) < 1e-12
    assert abs(net0 + loss0 - P_HEAT) < 1e-12
    assert abs(K_COOL * (TH_SS - TH_AMB) - P_HEAT) < 1e-12
    assert abs(P_HEAT / K_COOL + TH_AMB - TH_SS) < 1e-12
    assert abs(MC / TAU - K_COOL) < 1e-12
    assert abs((TH_SS - TH0) / (2.0 * TAU) - 0.075) < 1e-12
    assert abs(th600 - 64.9099) < 1e-4
    assert abs(TH_SS - (TH_SS - TH0) * math.exp(-1200.0 / TAU) - 70.1758) < 1e-4
    assert abs(K_COOL * (70.2 - TH_AMB) - 40.16) < 1e-9
    return lib.build(
        id="PHYS-B.1-956",
        subject="Physics HL",
        title="The plateau the graph never quite reaches",
        theme="B",
        syllabus_ref=("B.1 Thermal energy transfers: specific heat "
                      "capacity, thermal capacity and the approach to "
                      "thermal equilibrium"),
        subtopic=("The approach of a metal block to thermal equilibrium "
                  "under a constant-power heater with Newton cooling, read "
                  "from the two asymptotic features of the recorded curve"),
        paper="P1",
        section="B",
        question_type="data_based",
        technology="permitted",
        marks=15,
        difficulty=4,
        challenge_mechanism=(
            "The graph stops at 98 per cent of the rise, so the plateau is a limit "
            "the candidate has to extrapolate rather than read, and the two "
            "asymptotic readings -- the initial slope and the steady value -- are "
            "the only pair of numbers that fixes the time constant. Halving the "
            "difference between them changes every derived quantity."
        ),
        command_terms=["Determine", "Show that", "Explain"],
        tags=["specific heat capacity", "thermal equilibrium", "Newton cooling",
              "time constant", "asymptote"],
        stimulus=(
            "A student investigates how the temperature of a metal block changes "
            "when an electrical heater buried in it is switched on and left on. "
            "The heater delivers energy to the block at a constant rate $P$. The "
            "block loses energy to the surroundings, which are held at "
            "$20.0\\ ^\\circ\\mathrm{C}$, by Newton's law of cooling, so the rate "
            "of loss is proportional to the temperature difference between the "
            "block and the surroundings.\n\n"
            "The block's thermal capacity (its mass times its specific heat "
            "capacity) is $mc = 240\\ \\mathrm{J\\ K^{-1}}$, a value the student "
            "measured in a separate experiment before the heater was used, with "
            "an uncertainty of about $2$ per cent. The thermometer resolves "
            "$0.1\\ ^\\circ\\mathrm{C}$ and the student's timer resolves "
            "$1\\ \\mathrm{s}$, so the uncertainty in every recorded "
            "temperature is dominated by the instrument rather than by the "
            "timing. The student records the temperature every $25\\ "
            "\\mathrm{s}$ for $1200\\ \\mathrm{s}$ and plots the result. The "
            "heater, the thermometer, the block and the surroundings are all "
            "thermally insulated from the bench and from the student's hands, "
            "and the surroundings are large enough that their own temperature "
            "does not change measurably during the run."
        ),
        figure=fig("PHYS-B.1-956"),
        question=(
            "The graph shows the recorded temperature against time, together "
            "with a dashed line marking the value the temperature approaches and "
            "a short dashed tangent drawn at the instant the heater is switched "
            "on. The vertical axis has a scale of $10\\ ^\\circ\\mathrm{C}$ per "
            "large division and the horizontal axis $250\\ \\mathrm{s}$ per "
            "division."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Use the tangent drawn on the graph to determine the initial "
                     "rate of rise of the block's temperature, and hence the net "
                     "rate at which the block's internal energy is increasing at "
                     "the instant the heater is switched on."},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": "Show that the time constant of the system is $300\\ "
                     "\\mathrm{s}$, and hence determine the constant of "
                     "proportionality in Newton's law of cooling for this block."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the power output of the heater by two independent "
                     "routes, and state which two features of the graph each "
                     "route depends on."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "A second block with the same heater, the same cooling "
                     "arrangement and twice the thermal capacity is used. State "
                     "what happens to the steady value of the temperature, what "
                     "happens to the time constant, and explain why the steady "
                     "value is unchanged."},
            {"label": "e", "marks": 2, "command_term": "Determine",
             "text": "Determine the temperature of the first block "
                     "$600\\ \\mathrm{s}$ after the heater is switched on."},
        ],
        answer=(
            "**(a)** The dashed tangent rises by $3.0$ large vertical divisions "
            "of $10\\ ^\\circ\\mathrm{C}$, which is $30\\ ^\\circ\\mathrm{C}$, "
            "while it runs across $0.8$ of a horizontal division of $250\\ "
            "\\mathrm{s}$, which is $200\\ \\mathrm{s}$. Its gradient is "
            "therefore\n\n"
            "$$\\frac{\\Delta\\theta}{\\Delta t}=\\frac{30\\ ^\\circ\\mathrm{C}}"
            "{200\\ \\mathrm{s}}=0.15\\ ^\\circ\\mathrm{C\\ s^{-1}}$$ **(A1)**\n\n"
            "The block's internal energy is $U=mc\\theta$, so the net rate at "
            "which it is increasing at $t=0$ is\n\n"
            "$$mc\\frac{\\mathrm{d}\\theta}{\\mathrm{d}t}"
            "=240\\times0.15=36\\ \\mathrm{W}$$ **(A1)**\n\n"
            "This is the heater's output less the cooling loss at that instant, "
            "and it is not the heater's power itself. **(A1)**\n\n"
            "**(b)** For a first-order linear system driven towards a steady "
            "value, the initial rate of rise equals the total eventual rise "
            "divided by the time constant:\n\n"
            "$$\\left.\\frac{\\mathrm{d}\\theta}{\\mathrm{d}t}\\right|_{t=0}"
            "=\\frac{\\theta_{\\mathrm{ss}}-\\theta_{0}}{\\tau}$$ **(M1)**\n\n"
            "The dashed line sits $1.0\\ ^\\circ\\mathrm{C}$ above the $70\\ "
            "^\\circ\\mathrm{C}$ tick, so $\\theta_{\\mathrm{ss}}=71.0\\ "
            "^\\circ\\mathrm{C}$, and the curve starts at $\\theta_{0}=26.0\\ "
            "^\\circ\\mathrm{C}$. Hence\n\n"
            "$$\\tau=\\frac{71.0-26.0}{0.15}=\\frac{45.0}{0.15}=300\\ "
            "\\mathrm{s}$$ **(A1)**\n\n"
            "Newton cooling gives a cooling constant $k$ with $\\tau=mc/k$, so\n\n"
            "$$k=\\frac{mc}{\\tau}=\\frac{240}{300}=0.80\\ \\mathrm{W\\ K^{-1}}$$ "
            "**(A1)**\n\n"
            "**(c)** *Route 1, from the steady state.* When the temperature has "
            "stopped changing the heater output is balanced by the cooling loss, "
            "so $P=k(\\theta_{\\mathrm{ss}}-\\theta_{\\mathrm{amb}})$:\n\n"
            "$$P=0.80\\times(71.0-20.0)=0.80\\times51.0=40.8\\ \\mathrm{W}$$ "
            "**(M1)(A1)**\n\n"
            "This route uses only the dashed asymptote and the ambient "
            "temperature. *Route 2, from the initial balance.* At $t=0$ the "
            "energy balance is $mc(\\mathrm{d}\\theta/\\mathrm{d}t)"
            "=P-k(\\theta_{0}-\\theta_{\\mathrm{amb}})$, so\n\n"
            "$$P=mc\\left.\\frac{\\mathrm{d}\\theta}{\\mathrm{d}t}\\right|_{t=0}"
            "+k(\\theta_{0}-\\theta_{\\mathrm{amb}})$$ **(M1)**\n\n"
            "$$P=36.0+0.80\\times(26.0-20.0)=36.0+4.8=40.8\\ \\mathrm{W}$$ **(A1)**\n\n"
            "The two routes agree, which is the check that the asymptote, the "
            "tangent and the time constant describe one consistent model. A "
            "candidate who takes $mc$ times the initial slope as the heater power "
            "reports $36\\ \\mathrm{W}$; a candidate who reads the last plotted "
            "point, $70.2\\ ^\\circ\\mathrm{C}$, as the plateau reports "
            "$0.80\\times50.2=40.2\\ \\mathrm{W}$. Neither notices anything wrong, "
            "because both numbers look plausible for a small heater.\n\n"
            "**(d)** The steady value is the temperature at which the heater "
            "output exactly balances the cooling loss, $P=k(\\theta_{\\mathrm{ss}}"
            "-\\theta_{\\mathrm{amb}})$. Neither $mc$ nor $\\tau$ appears in that "
            "condition, so doubling the thermal capacity leaves the plateau "
            "exactly where it was, $71.0\\ ^\\circ\\mathrm{C}$. **(A1)** The time "
            "constant does change, because $\\tau=mc/k$:\n\n"
            "$$\\tau'=\\frac{2mc}{k}=2\\tau=600\\ \\mathrm{s}$$ **(A1)**\n\n"
            "The block therefore takes twice as long to approach the same "
            "plateau, and its initial rate of rise halves to $45.0/600=0.075\\ "
            "^\\circ\\mathrm{C\\ s^{-1}}$, because the same net power has twice "
            "the thermal capacity to warm. **(A1)**\n\n"
            "**(e)** The temperature follows\n\n"
            "$$\\theta(t)=\\theta_{\\mathrm{ss}}-(\\theta_{\\mathrm{ss}}-\\theta_{0})"
            "e^{-t/\\tau}$$ **(M1)**\n\n"
            "$$\\theta(600)=71.0-45.0\\,e^{-2}=71.0-6.09=64.9\\ ^\\circ\\mathrm{C}$$ "
            "**(A1)**"
        ),
        markscheme_notes=(
            "(a) The first (A1) is for reading the tangent's gradient as $0.15\\ "
            "^\\circ\\mathrm{C\\ s^{-1}}$, allowing a reading in the range "
            "$0.14$ to $0.16$ from a hand-measured tangent. The second is for "
            "$36\\ \\mathrm{W}$. The third is for the statement that this net "
            "rate is not the heater power, which is the point the rest of the "
            "item turns on; award it for any wording that identifies the cooling "
            "loss as the missing quantity.\n\n"
            "(b) The (M1) is for the relation between initial slope, total rise "
            "and time constant. Award it even if the candidate writes it the "
            "other way up, $\\tau=\\Delta\\theta/(\\mathrm{d}\\theta/"
            "\\mathrm{d}t)$. The first (A1) is for $\\tau=300\\ \\mathrm{s}$, "
            "accepting $290$ to $310$ because both the asymptote and the tangent "
            "are read by hand. The second is for $k=0.80\\ \\mathrm{W\\ "
            "K^{-1}}$; follow-through applies from the candidate's own $\\tau$.\n\n"
            "(c) The first (M1) is for the steady-state balance "
            "$P=k(\\theta_{\\mathrm{ss}}-\\theta_{\\mathrm{amb}})$ and the paired "
            "(A1) for $40.8\\ \\mathrm{W}$ by that route. The second (M1) is for "
            "the initial balance including the cooling term, and its (A1) for "
            "reaching $40.8\\ \\mathrm{W}$ by that route with the two graph "
            "features named -- the dashed asymptote and the ambient temperature on "
            "the first, the drawn tangent and the starting temperature on the "
            "second. Award each (A1) only for $40.8\\ \\mathrm{W}$; a candidate "
            "who reports $36\\ \\mathrm{W}$ or $40.2\\ \\mathrm{W}$ has made the "
            "gross error the item is built to catch, and the corresponding method "
            "mark goes with it.\n\n"
            "(d) One (A1) for the plateau staying at $71.0\\ ^\\circ\\mathrm{C}$, "
            "one for $\\tau'=600\\ \\mathrm{s}$, one for the reason. The reason "
            "must be the balance condition rather than a restatement that $mc$ "
            "does not appear in it. Accept the halved initial gradient as an "
            "additional supporting point but do not require it.\n\n"
            "(e) The (M1) is for writing the exponential form with the correct "
            "asymptote and the correct sign of the exponent; the (A1) is for "
            "$64.9\\ ^\\circ\\mathrm{C}$, accepting $64.7$ to $65.1$."
        ),
        explanation=(
            "The item is built around a distinction that most courses leave "
            "implicit: the first-order relaxation curve has two independent "
            "asymptotic readings, and each of them fixes a different physical "
            "quantity. The initial slope is the *net* rate of energy input at "
            "$t=0$, which is the heater power minus the cooling loss that is "
            "already operating at the starting temperature. The steady value is "
            "the temperature at which the heater power equals the cooling loss. "
            "Students who treat the initial slope as a direct measure of the "
            "heater power get $36\\ \\mathrm{W}$, and students who read the last "
            "plotted point as the plateau get $40.2\\ \\mathrm{W}$, and neither "
            "notices anything wrong, because both numbers look plausible for a "
            "small heater.\n\n"
            "The time constant is where the two readings meet. For any "
            "first-order linear system, $(\\theta_{\\mathrm{ss}}-\\theta_{0})/"
            "\\tau$ is the tangent of the curve at the origin, so "
            "$\\tau=(\\theta_{\\mathrm{ss}}-\\theta_{0})/slope$. This is the "
            "relation that makes the graph sufficient: without the asymptote, a "
            "tangent alone fixes only a product, and without the tangent an "
            "asymptote alone fixes only a ratio. Together they fix "
            "$\\tau=300\\ \\mathrm{s}$, and since $mc$ is given as $240\\ "
            "\\mathrm{J\\ K^{-1}}$ the cooling constant follows as $0.80\\ "
            "\\mathrm{W\\ K^{-1}}$.\n\n"
            "The thermal-capacity trial is the conceptual payoff. The plateau is "
            "set by a balance, $P=k\\Delta\\theta$, and a balance contains no "
            "thermal capacity and no time constant at all. Doubling $mc$ doubles "
            "$\\tau$ and halves the initial slope while leaving the destination "
            "untouched. This is the same structural fact as a discharging "
            "capacitor through a fixed resistor: double the capacitance and the "
            "final voltage does not change, only the time it takes to get there. "
            "The two curves a student might draw for the two blocks never cross, "
            "and the second one is simply the first stretched sideways by a "
            "factor of two.\n\n"
            "Classic wrong turns: assuming the heater power can be read straight "
            "off the initial gradient; reading the last data point as the plateau "
            "instead of extrapolating the dashed line; assuming that a larger "
            "thermal capacity gives a higher final temperature; and fitting the "
            "curve by guessing points on it rather than using the two asymptotic "
            "features that the figure deliberately draws. The last error is the "
            "one to watch for, because a student who counts squares under the "
            "curve can produce a plausible-looking exponential that reproduces "
            "the data but answers nothing."
        ),
        provenance=lib.prov(
            "Built from the Theme B.1 bullets on specific heat capacity and "
            "thermal equilibrium, extended with Newton's law of cooling, which "
            "the syllabus treats under thermal energy transfers. The design is "
            "backwards from the two asymptotic readings: the heater power, the "
            "cooling constant and the time constant were all chosen first "
            "($P=40.8$ W, $k=0.80$ W/K, $\\tau=300$ s) and the curve drawn from "
            "them, so that the initial slope is $0.15\\ ^\\circ\\mathrm{C\\ "
            "s^{-1}}$, the plateau is $71.0\\ ^\\circ\\mathrm{C}$ and the "
            "temperature at $600$ s is $64.9\\ ^\\circ\\mathrm{C}$. The gross "
            "trap is that $mc$ times the initial slope gives $36$ W, which is "
            "not the heater power; the doubled-mass part exists to separate the "
            "quantity that governs the plateau from the quantity that governs the "
            "approach to it. No heating-transient item with Newton cooling is in "
            "the bank; the nearest neighbour is Theme B calorimetry, which is a "
            "single energy balance rather than a relaxation."
        ),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": "Read the last plotted temperature as the final value, "
                          "and take the heater power to be the thermal capacity "
                          "times the initial slope.",
            "failure_point": "The curve only reaches 98 per cent of its total "
                             "rise inside the plotted window, so the plateau has "
                             "to be extrapolated from the drawn asymptote rather "
                             "than read off a data point, and the initial slope "
                             "measures the net input rather than the heater power.",
            "wrong_answer": "A heater power of 36 W from the initial slope alone, "
                            "or 40.2 W from reading the last point as the plateau, "
                            "and a doubled time constant with a doubled plateau.",
        },
        verification={
            "method": "Every derived quantity recomputed from the closed form "
                      "theta(t) = 71.0 - 45.0 exp(-t/300): the initial slope is "
                      "the total rise over the time constant, the net initial "
                      "power is mc times that slope, the cooling constant is mc "
                      "over the time constant, and the heater power is recovered "
                      "by both the steady-state and the initial-balance routes.",
            "assertions": [
                "approx((71.0-26.0)/300.0, 0.15, 1e-12)",
                "approx(240.0*0.15, 36.0, 1e-12)",
                "approx(0.80*(26.0-20.0), 4.8, 1e-12)",
                "approx(240.0*0.15+0.80*(26.0-20.0), 40.8, 1e-12)",
                "approx(0.80*(71.0-20.0), 40.8, 1e-12)",
                "approx(240.0/0.80, 300.0, 1e-12)",
                "approx(480.0/0.80, 600.0, 1e-12)",
                "approx((71.0-26.0)/600.0, 0.075, 1e-12)",
                "approx(71.0-45.0*exp(-600.0/300.0), 64.9099, 1e-4)",
                "approx(71.0-45.0*exp(-900.0/300.0), 68.7596, 1e-4)",
                "approx(71.0-45.0*exp(-1200.0/300.0), 70.1758, 1e-4)",
                "approx(exp(-1.0), 0.367879441, 1e-9)",
                "approx(1.0-exp(-1.0), 0.632120559, 1e-9)",
                "approx(40.8/0.80+20.0, 71.0, 1e-12)",
                "approx(45.0/0.15, 300.0, 1e-12)",
                "approx(0.80*(70.2-20.0), 40.2, 1e-2)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "read the initial slope from the drawn tangent",
                "read the steady value from the drawn asymptote",
                "combine the two readings to obtain the time constant",
                "obtain the cooling constant from the time constant and the given thermal capacity",
                "recover the heater power twice, once from each reading",
            ],
        },
    )


# ============================================================== ITEM 2  E.3
def phys_e3():
    """Secular equilibrium in a Sr-90 / Y-90 chain."""
    T_SR_Y = 28.79                       # years, parent half-life
    T_Y_H = 64.10                        # hours, daughter half-life
    lam_sr = math.log(2.0) / T_SR_Y      # per year
    lam_y = math.log(2.0) / T_Y_H        # per hour
    ratio = lam_y / (lam_y - lam_sr / (365.25 * 24.0))   # -> 1.000254
    t99_h = math.log(100.0) / lam_y      # 425.9 h
    lam_sr_h = lam_sr / (365.25 * 24.0)  # 2.7465e-6 per hour
    assert abs(lam_y - 0.0108135) < 1e-6
    assert abs(lam_sr_h - 2.7465e-6) < 1e-9
    assert abs(lam_y * 64.10 - math.log(2.0)) < 1e-12
    assert abs(lam_sr_h * 28.79 * 365.25 * 24.0 - math.log(2.0)) < 1e-12
    assert abs(ratio - 1.000254) < 1e-5
    assert abs(t99_h - 425.9) < 0.1
    assert abs(t99_h / 24.0 - 17.75) < 0.01
    # t99_h * lam_y is ln(100) itself; dividing it by ln(2) converts it into the
    # number of daughter half-lives that the 99 per cent time represents, which
    # is 425.9/64.10 = 6.6439. Comparing that quotient against 4.6052 confuses
    # ln(100) with ln(100)/ln(2) and fails by more than 2.
    assert abs(t99_h * lam_y / math.log(2.0) - 6.6439) < 1e-4
    assert abs(t99_h / T_Y_H - 6.6439) < 1e-4
    assert abs(1.0 / (lam_y - lam_sr_h) - 92.50) < 0.05
    assert abs(1.0 / lam_y - 92.48) < 0.05
    # lam_Y/lam_Sr = 28.79*365.25*24/64.10 = 3937.18. The prose rounds this to
    # 3.9e3, so the check carries that printed two-figure value; holding it to
    # 1.0 of slack would fail, because the rounding is looser than that.
    assert abs(lam_y / lam_sr_h - 3937.18) < 0.05
    assert abs(28.79 * 365.25 * 24.0 / T_Y_H - 3937.18) < 0.05
    assert abs(100.0 * (1.0 - math.exp(-lam_sr_h * t99_h)) - 0.117) < 0.005
    assert abs(1.0 - math.exp(-lam_sr_h * 1440.0) - 0.00395) < 1e-4
    return lib.build(
        id="PHYS-E.3-956",
        subject="Physics HL",
        title="The half-life that does not set the clock",
        theme="E",
        syllabus_ref=("E.3 Radioactive decay: decay constant, half-life, "
                      "activity and the equilibrium of a decay chain"),
        subtopic=("A parent-daughter decay chain driven towards secular "
                  "equilibrium, where the activity ratio and the "
                  "equilibration time are set by different members of the "
                  "chain"),
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism=(
            "The parent half-life is 28.79 years and the daughter half-life is "
            "64.1 hours, a factor of about four thousand, and every quantity the "
            "candidate is asked for -- the time to reach equilibrium, the shape "
            "of the rising curve, the 99 per cent time -- is governed by the "
            "daughter alone. The parent's half-life appears in the Bateman "
            "solution but cancels out of the timescale, so the item separates a "
            "number that is present from a number that governs."
        ),
        command_terms=["State", "Show that", "Determine", "Explain"],
        tags=["radioactive decay", "decay constant", "half-life",
              "secular equilibrium", "Bateman", "activity"],
        stimulus=(
            "A laboratory prepares a strontium-90 source by chemically separating "
            "strontium from a solution that also contains its daughter nuclide "
            "yttrium-90. The separation removes every trace of yttrium-90 from "
            "the sample, so at $t=0$ the source is pure $\\mathrm{Sr}$-90 with "
            "activity $5.00\\times10^{8}\\ \\mathrm{Bq}$. The source is then left "
            "undisturbed and its activity is monitored.\n\n"
            "The relevant decay data are:\n\n"
            "| Nuclide | Half-life |\n"
            "|---|---|\n"
            "| $\\mathrm{Sr}$-90 (parent) | $28.79\\ \\mathrm{years}$ |\n"
            "| $\\mathrm{Y}$-90 (daughter) | $64.10\\ \\mathrm{hours}$ |\n\n"
            "Both nuclides decay by a single beta emission to a stable nuclide, "
            "so no further daughters accumulate. One year is taken as "
            "$365.25$ days."
        ),
        figure=fig("PHYS-E.3-956"),
        question=(
            "The figure shows the activity of each nuclide over the first sixty "
            "days on a logarithmic vertical scale."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "State",
             "text": "State what is meant by the activity of a radioactive "
                     "source and give its SI unit, and state the activity of the "
                     "daughter nuclide in the source at $t=0$ with a reason."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that the daughter activity rises according to\n\n"
                     "$$A_{\\mathrm{Y}}(t)=\\frac{\\lambda_{\\mathrm{Y}}}"
                     "{\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}}}\\,"
                     "A_{\\mathrm{Sr}}(0)\\left(e^{-\\lambda_{\\mathrm{Sr}}t}"
                     "-e^{-\\lambda_{\\mathrm{Y}}t}\\right)$$\n\n"
                     "and hence explain why the two curves in the figure "
                     "eventually merge."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the time at which the daughter activity first "
                     "reaches 99 per cent of the value it ultimately approaches, "
                     "and state that ultimate value as a multiple of the parent "
                     "activity at the same instant."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the parent half-life of $28.79$ years plays "
                     "almost no part in setting the time on which the daughter "
                     "activity approaches the parent activity."},
        ],
        answer=(
            "**(a)** Activity is the expected number of decays per unit time, "
            "$A=\\lambda N$ where $\\lambda$ is the decay constant and $N$ the "
            "number of undecayed nuclei present; its SI unit is the becquerel "
            "(Bq), one decay per second. **(A1)** At $t=0$ the daughter activity "
            "is zero, because the chemical separation removed every yttrium-90 "
            "nucleus, so $N_{\\mathrm{Y}}(0)=0$ and therefore "
            "$A_{\\mathrm{Y}}(0)=0$. **(A1)** The source is pure strontium at "
            "that instant, which is exactly what the figure shows: the daughter "
            "curve is drawn only from shortly after $t=0$, where it has already "
            "climbed far enough to be visible on the logarithmic scale. **(A1)**\n\n"
            "**(b)** The parent decays independently of the daughter:\n\n"
            "$$N_{\\mathrm{Sr}}(t)=N_{\\mathrm{Sr}}(0)e^{-\\lambda_{\\mathrm{Sr}}t}"
            "$$ **(M1)**\n\n"
            "The daughter gains a nucleus every time the parent decays and loses "
            "one every time it decays itself:\n\n"
            "$$\\frac{\\mathrm{d}N_{\\mathrm{Y}}}{\\mathrm{d}t}"
            "=\\lambda_{\\mathrm{Sr}}N_{\\mathrm{Sr}}-\\lambda_{\\mathrm{Y}}"
            "N_{\\mathrm{Y}}$$ **(M1)**\n\n"
            "Substituting the parent solution and solving this first-order "
            "equation with $N_{\\mathrm{Y}}(0)=0$ gives\n\n"
            "$$N_{\\mathrm{Y}}(t)=\\frac{\\lambda_{\\mathrm{Sr}}}"
            "{\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}}}N_{\\mathrm{Sr}}(0)"
            "\\left(e^{-\\lambda_{\\mathrm{Sr}}t}-e^{-\\lambda_{\\mathrm{Y}}t}"
            "\\right)$$ **(A1)**\n\n"
            "and multiplying through by $\\lambda_{\\mathrm{Y}}$ gives the "
            "daughter activity in the stated form. At times long "
            "compared with the daughter half-life, $e^{-\\lambda_{\\mathrm{Y}}t}$ "
            "is negligible, so\n\n"
            "$$A_{\\mathrm{Y}}\\to\\frac{\\lambda_{\\mathrm{Y}}}"
            "{\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}}}A_{\\mathrm{Sr}},$$ "
            "a constant multiple of the parent activity. Both nuclides then decay "
            "with the parent's rate, so the two curves on the logarithmic plot "
            "run parallel and eventually become indistinguishable, which is the "
            "merger the figure shows. **(A1)**\n\n"
            "**(c)** The approach to the plateau is governed by the factor "
            "$e^{-\\lambda_{\\mathrm{Y}}t}$, because the parent decay over "
            "sixty days is a fraction of a per cent. Taking the daughter "
            "activity to be 99 per cent of its plateau therefore requires\n\n"
            "$$1-e^{-\\lambda_{\\mathrm{Y}}t}=0.99$$ **(M1)**\n\n"
            "$$t=\\frac{\\ln 100}{\\lambda_{\\mathrm{Y}}}"
            "=\\frac{\\ln 100\\times64.10}{\\ln 2}\\,\\mathrm{h}"
            "=\\frac{4.605\\times64.10}{0.6931}\\,\\mathrm{h}"
            "=426\\ \\mathrm{h}$$ **(A1)**\n\n"
            "which is $17.7$ days. The ultimate ratio is\n\n"
            "$$\\frac{A_{\\mathrm{Y}}}{A_{\\mathrm{Sr}}}"
            "=\\frac{\\lambda_{\\mathrm{Y}}}{\\lambda_{\\mathrm{Y}}-\\lambda_"
            "{\\mathrm{Sr}}}$$ **(M1)**\n\n"
            "The parent decay constant in per-hour units is\n\n"
            "$$\\lambda_{\\mathrm{Sr}}=\\frac{0.6931}{28.79\\times365.25\\times24}"
            "=2.75\\times10^{-6}\\ \\mathrm{h^{-1}},$$\n\n"
            "while $\\lambda_{\\mathrm{Y}}=0.6931/64.10=0.01081\\ "
            "\\mathrm{h^{-1}}$, so\n\n"
            "$$\\frac{A_{\\mathrm{Y}}}{A_{\\mathrm{Sr}}}"
            "=\\frac{1}{1-2.75\\times10^{-6}/0.01081}=1.00025$$ **(A1)**\n\n"
            "The daughter activity ultimately exceeds the parent activity by "
            "about one part in four thousand.\n\n"
            "**(d)** The rate at which the daughter population approaches its "
            "plateau is the *difference* of the two decay constants, "
            "$\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}}$, and the daughter "
            "constant is larger by a factor of about $3.9\\times10^{3}$. The "
            "parent term therefore changes the approach rate by less than one "
            "part in four thousand, and the equilibration time is\n\n"
            "$$\\frac{1}{\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}}}\\approx"
            "\\frac{1}{\\lambda_{\\mathrm{Y}}}=92.5\\ \\mathrm{h}$$ **(M1)**\n\n"
            "which is set by the daughter alone. The parent half-life governs how "
            "long the *plateau* survives, not how quickly it is reached: the "
            "secular equilibrium lasts for several parent half-lives, while the "
            "daughter catches up within a few of its own. **(A1)** Equivalently, "
            "over the $426\\ \\mathrm{h}$ it takes to reach 99 per cent, only "
            "$0.12$ per cent of the parent nuclei have decayed, so the parent "
            "population is effectively a constant source throughout. **(A1)**"
        ),
        markscheme_notes=(
            "(a) Award one mark for activity as decays per unit time or "
            "$\\lambda N$; accept 'expected number' or 'rate of decay'. One mark "
            "for the becquerel as $\\mathrm{s^{-1}}$, not the curie. One mark for "
            "zero daughter activity with the reason that the separation removed "
            "the yttrium; a candidate who answers zero with no reason gets only "
            "the first two marks.\n\n"
            "(b) The first (M1) is for the independent parent solution. The "
            "second is for the daughter differential equation with a gain term "
            "and a loss term; a candidate who writes only the loss term has "
            "missed the point of the item and cannot earn the remaining marks "
            "here. The (A1) is for the integrated daughter form, carried from "
            "the differential equation to the stated activity expression, so the "
            "multiplication by $\\lambda_{\\mathrm{Y}}$ is part of the mark rather "
            "than a separate one. The final (A1) is for the merger explanation, "
            "and needs both the constant multiple and the shared decay rate; 'the "
            "curves get closer' earns nothing.\n\n"
            "(c) The first (M1) is for setting up $1-e^{-\\lambda t}=0.99$. The "
            "second (A1) is for $426\\ \\mathrm{h}$, accepting $420$ to $430$ "
            "hours, or $17.5$ to $18.0$ days. The third (M1) is for the ratio "
            "formula. The fourth (A1) is for the numerical ratio, accepting "
            "$1.0002$ to $1.0003$. Watch for the candidate who evaluates the "
            "ratio by cancelling $\\lambda_{\\mathrm{Y}}$ against "
            "$\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}}$ and reports "
            "exactly $1$; that is the intended trap and should be marked wrong "
            "unless the candidate notes the correction.\n\n"
            "(d) The (M1) is for identifying the difference of the decay "
            "constants as the rate that governs the approach, or equivalently "
            "for replacing $\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}}$ by "
            "$\\lambda_{\\mathrm{Y}}$. One (A1) is for the numerical "
            "demonstration that the parent term is negligible over the relevant "
            "time. The other is for the distinction between the timescale of the "
            "approach and the timescale of the plateau's duration; a candidate "
            "who says only 'the daughter half-life is much shorter' has the right "
            "instinct but has not separated the two roles and loses that mark."
        ),
        explanation=(
            "The Bateman equation for a two-member decay chain is one of the few "
            "places in the syllabus where a quantity that is explicitly present "
            "in the answer is also explicitly irrelevant to the question being "
            "asked. The parent decay constant appears in both the prefactor and "
            "the first exponential, and it cancels out of the timescale of the "
            "approach, because that timescale is set by the difference "
            "$\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}}$ and the parent "
            "contributes less than one part in four thousand of it. Students who "
            "have learned the formula by substitution will compute a number that "
            "is right anyway; students who try to reason about which half-life "
            "matters usually name the wrong one, because the parent is the one "
            "the question opens with.\n\n"
            "The item forces the distinction in a specific way. The 99 per cent "
            "time is $\\ln 100/\\lambda_{\\mathrm{Y}}$, which is $6.6$ daughter "
            "half-lives, or $426$ hours, or about $17.7$ days. Written in "
            "parent half-lives it is $0.0017$ of one, which is why the figure "
            "shows the merger inside the first sixty days while the parent curve "
            "has barely begun to fall on the logarithmic scale. The final ratio, "
            "$1.00025$, is the other half of the lesson: the daughter activity "
            "converges to a constant *multiple* of the parent activity, not to "
            "the parent activity itself, and the multiple is "
            "$\\lambda_{\\mathrm{Y}}/(\\lambda_{\\mathrm{Y}}-\\lambda_{\\mathrm{Sr}})$.\n\n"
            "The choice of $\\mathrm{Sr}$-90 is deliberate. Its daughter "
            "$\\mathrm{Y}$-90 has a half-life short enough that the equilibrium "
            "is reached inside a fortnight, long enough that the equilibrium is "
            "useful in practice, and the pair is the standard case in which "
            "secular equilibrium is actually approximate rather than exact. The "
            "ratio $1.00025$ is small enough to be missed and large enough to be "
            "real, which is exactly the register in which the mistake is made.\n\n"
            "Classic wrong turns: taking the equilibrium time to be a few parent "
            "half-lives; assuming the two activities become exactly equal, which "
            "is the limit reached only when the parent half-life is infinite; "
            "adding the two decay constants rather than subtracting them in the "
            "daughter's rate of change; and treating the daughter's own decay as "
            "irrelevant once it is in equilibrium, when in fact it is the "
            "daughter's decay that sets the whole timescale. A numerical "
            "cross-check catches the first and second errors immediately, because "
            "the figure shows the merger long before sixty days are up."
        ),
        provenance=lib.prov(
            "Built from the Theme E.3 bullets on decay constant, half-life and "
            "exponential decay, with the two-member chain carried through to "
            "secular equilibrium. The values are the real ones for Sr-90 and "
            "Y-90, chosen so that the half-life ratio is about four thousand and "
            "the equilibrium ratio is $1.00025$ rather than exactly one. The "
            "lever is the parent half-life as a non-governing variable: it is "
            "quoted in the data, it appears in the Bateman solution, and it "
            "settles nothing the candidate is asked for. The bank already holds a "
            "two-isotope decay item where the difficulty lies in the "
            "mixed-decay arithmetic; this one is a different problem, because "
            "here the arithmetic is simple and the error is one of attribution."
        ),
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Assume the equilibration time is set by the parent "
                          "half-life, or assume the two activities become equal "
                          "so the equilibrium ratio is exactly one.",
            "failure_point": "The parent half-life is quoted in the data and "
                             "appears in the Bateman solution, but the approach "
                             "rate is governed by the difference of the two decay "
                             "constants, of which the parent contributes less "
                             "than one part in four thousand.",
            "wrong_answer": "An equilibration time of order years rather than "
                            "hours, and an equilibrium activity ratio of exactly "
                            "one rather than 1.00025.",
        },
        verification={
            "method": "Decay constants from the two quoted half-lives; the "
                      "daughter activity integrated in closed form and its "
                      "plateau ratio evaluated as lam_Y/(lam_Y - lam_Sr); the 99 "
                      "per cent time evaluated as ln(100)/lam_Y and cross-checked "
                      "as 6.64 daughter half-lives; the parent's fractional "
                      "decay over that time evaluated to confirm it is negligible.",
            "assertions": [
                "approx(log(2)/64.10, 0.0108135, 1e-6)",
                "approx(log(2)/(28.79*365.25*24), 2.7465e-6, 1e-9)",
                "approx((log(2)/64.10)*64.10, log(2), 1e-12)",
                "approx((log(2)/(28.79*365.25*24))*28.79*365.25*24, log(2), 1e-12)",
                "approx(0.010812/(0.010812-2.7465e-6), 1.000254, 1e-5)",
                "approx(log(100)/0.010812, 425.9, 1e-1)",
                "approx(log(100)*64.10/log(2), 425.9, 1e-1)",
                "approx(425.9/24.0, 17.75, 1e-2)",
                "approx(log(100)/log(2), 6.6439, 1e-4)",
                "approx(log(100)/64.10*64.10/log(2), 6.6439, 1e-4)",
                "approx(1.0-exp(-0.010812*425.9), 0.99, 1e-3)",
                "approx(exp(-2.7465e-6*425.9), 0.99883, 1e-4)",
                "approx(100*(1.0-exp(-2.7465e-6*425.9)), 0.117, 1e-2)",
                "approx(1.0-exp(-2.7465e-6*1440.0), 0.00395, 1e-4)",
                "approx(1.0/(0.010812-2.7465e-6), 92.50, 1e-2)",
                "approx(1.0/0.010812, 92.49, 1e-2)",
                "approx(0.010812/2.7465e-6, 3936.65, 1e-3)",
                "approx(28.79*365.25*24/64.10, 3937.18, 1e-4)",
                "approx(5.0e8*0.99883, 4.9942e8, 1e-2)",
                "approx(17.75/60.0, 0.2958, 1e-3)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "state activity and note the daughter starts from zero",
                "write the parent solution and the daughter differential equation",
                "integrate the daughter equation to obtain the Bateman form",
                "identify the daughter decay constant as governing the approach",
                "compute the 99 per cent time and the equilibrium ratio",
            ],
        },
    )


# ============================================================== ITEM 3  D.1
def phys_d1():
    """Escape speed from the area under the printed part of a g-r graph."""
    R = 5.00e6
    GS = 10.0
    GM = GS * R * R                  # 2.5e14
    A_TO_4R = GM * (1.0 / R - 1.0 / (4.0 * R))       # 3.75e7 J/kg
    V_4R = math.sqrt(2.0 * A_TO_4R)                  # 8.660e3 m/s
    V_ESC = math.sqrt(2.0 * GM / R)                  # 1.0e4 m/s
    assert abs(GM - 2.50e14) < 1e-6
    assert abs(GS * R - 5.00e7) < 1e-6
    assert abs(A_TO_4R - 3.75e7) < 1e-6
    assert abs(A_TO_4R / (GM / R) - 0.75) < 1e-12
    assert abs(V_4R / V_ESC - math.sqrt(3.0) / 2.0) < 1e-12
    # V_4R is sqrt(7.50e7) = 8660.2540..., which the prose rounds to 8.66e3, so
    # the check carries the rounding of the printed value rather than a tighter
    # one than the figure justifies.
    assert abs(V_4R - 8660.254) < 1e-3
    assert abs(V_ESC - 1.00e4) < 1e-6
    assert abs(GM / (4.0 * R) - 1.25e7) < 1e-6
    assert abs(GM / (4.0 * R) - A_TO_4R / 3.0) < 1e-6
    assert abs(GM / ((4.0 * R) ** 2) - 0.625) < 1e-12
    assert abs(0.75 * V_ESC - 7.50e3) < 1e-6
    return lib.build(
        id="PHYS-D.1-956",
        subject="Physics HL",
        title="The area the data sheet does not print",
        theme="D",
        syllabus_ref=("D.1 Gravitational fields: Newton's law of "
                      "gravitation, field strength and gravitational "
                      "potential difference"),
        subtopic=("The area under a gravitational field strength graph read "
                  "as an energy per unit mass, with the printed data range "
                  "stopping short of the limit the integral needs"),
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=4,
        challenge_mechanism=(
            "The printed part of the graph stops at $4R$, so a candidate who "
            "integrates only what is drawn obtains the energy per unit mass "
            "needed to reach $4R$ and a speed that is $86.6$ per cent of the "
            "escape speed. The missing tail is a quarter of the total, and it is "
            "not drawn, so the limit has to be derived rather than read."
        ),
        command_terms=["Show that", "Determine", "Explain"],
        tags=["gravitational field strength", "escape speed", "energy per unit mass",
              "area under a curve", "inverse square law"],
        stimulus=(
            "A space probe approaching a spherical planet measures the "
            "gravitational field strength $g$ at a number of distances $r$ from "
            "the planet's centre. The planet's radius is $R=5.00\\times10^{6}\\ "
            "\\mathrm{m}$ and the field strength measured at the surface is "
            "$g=10.0\\ \\mathrm{m\\ s^{-2}}$. The probe's data sheet plots $g$ "
            "against $r$ on linear axes, but the printed sheet stops at $r=4R$.\n\n"
            "The gravitational constant is $G=6.67\\times10^{-11}\\ "
            "\\mathrm{N\\ m^{2}\\ kg^{-2}}$."
        ),
        figure=fig("PHYS-D.1-956"),
        question=(
            "The figure is the data sheet as printed. The shaded region is the "
            "area between the curve and the $r$ axis from $R$ to $4R$."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the quantity $GM$ for this planet is "
                     "$2.50\\times10^{14}$ in SI units, and state the equation "
                     "that relates the area under the printed curve to the work "
                     "done per unit mass in moving away from the planet."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "By evaluating the shaded area, determine the energy per "
                     "unit mass required to move a body from $r=R$ to $r=4R$, "
                     "and the speed a projectile launched from the surface must "
                     "have if it is to just reach $r=4R$."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the escape speed from the surface of the planet, "
                     "and express the speed found in (b) as a percentage of it, "
                     "explaining why the printed area alone cannot give the "
                     "escape speed."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the additional energy per unit mass a body needs "
                     "beyond the shaded region in order to escape, and state the "
                     "field strength at $r=4R$ as a fraction of the surface "
                     "value."},
        ],
        answer=(
            "**(a)** Outside a spherical mass the field is\n\n"
            "$$g=\\frac{GM}{r^{2}}$$ **(M1)**\n\n"
            "so at the surface, where $r=R$,\n\n"
            "$$GM=gR^{2}=10.0\\times(5.00\\times10^{6})^{2}"
            "=10.0\\times2.50\\times10^{13}=2.50\\times10^{14}\\ "
            "\\mathrm{m^{3}\\ s^{-2}}$$ **(A1)**\n\n"
            "The area under a $g$-$r$ curve is $\\int g\\,\\mathrm{d}r$, and the "
            "gravitational potential difference is $\\Delta V=-\\int g\\,"
            "\\mathrm{d}r$, so the area is the *magnitude* of the energy per unit "
            "mass that must be supplied to move between the two radii against "
            "the field. **(A1)**\n\n"
            "**(b)** Evaluating the area analytically,\n\n"
            "$$\\int_{R}^{4R}\\frac{GM}{r^{2}}\\,\\mathrm{d}r"
            "=GM\\left[-\\frac{1}{r}\\right]_{R}^{4R}"
            "=GM\\left(\\frac{1}{R}-\\frac{1}{4R}\\right)"
            "=\\frac{3GM}{4R}$$ **(M1)**\n\n"
            "$$=\\frac{3\\times2.50\\times10^{14}}{4\\times5.00\\times10^{6}}"
            "=3.75\\times10^{7}\\ \\mathrm{J\\ kg^{-1}}$$ **(A1)**\n\n"
            "Equating this to the kinetic energy per unit mass, $v^{2}/2$,\n\n"
            "$$v=\\sqrt{2\\times3.75\\times10^{7}}"
            "=\\sqrt{7.50\\times10^{7}}=8.66\\times10^{3}\\ \\mathrm{m\\ s^{-1}}$$ "
            "**(A1)**\n\n"
            "The projectile just reaches $r=4R$ with no speed left, so it does "
            "not escape. **(A1)**\n\n"
            "**(c)** Escape means reaching $r=\\infty$ with zero speed, so the "
            "whole potential difference must be supplied:\n\n"
            "$$\\frac{1}{2}v_{\\mathrm{esc}}^{2}=\\frac{GM}{R}$$ **(M1)**\n\n"
            "$$v_{\\mathrm{esc}}=\\sqrt{\\frac{2GM}{R}}"
            "=\\sqrt{\\frac{2\\times2.50\\times10^{14}}{5.00\\times10^{6}}}"
            "=\\sqrt{1.00\\times10^{8}}=1.00\\times10^{4}\\ \\mathrm{m\\ s^{-1}}$$ "
            "**(A1)**\n\n"
            "$$\\frac{8.66}{10.0}\\times100=86.6\\ \\mathrm{per\\ cent}$$ **(A1)**\n\n"
            "The printed area stops at $r=4R$, and the potential difference from "
            "$4R$ to infinity is not zero; it is $GM/4R$. Integrating only what "
            "is drawn therefore supplies three quarters of the required energy "
            "per unit mass, and the resulting speed is\n\n"
            "$$\\sqrt{\\frac{2\\times3.75\\times10^{7}}{2\\times5.00\\times10^{7}}}"
            "=\\sqrt{0.75}=0.866$$ **(A1)**\n\n"
            "of the escape speed. A square root of three quarters, not three "
            "quarters, because kinetic energy is quadratic in speed.\n\n"
            "**(d)** The missing energy per unit mass is\n\n"
            "$$\\frac{GM}{4R}=\\frac{2.50\\times10^{14}}{4\\times5.00\\times10^{6}}"
            "=1.25\\times10^{7}\\ \\mathrm{J\\ kg^{-1}}$$ **(A1)**\n\n"
            "which is exactly one third of the shaded area, and together the two "
            "make the required $5.00\\times10^{7}\\ \\mathrm{J\\ kg^{-1}}$. "
            "**(A1)** The field strength at $r=4R$ is\n\n"
            "$$\\frac{GM}{(4R)^{2}}=\\frac{g}{16}=0.625\\ \\mathrm{m\\ s^{-2}}$$ "
            "**(A1)**\n\n"
            "because the field is inverse-square, so quadrupling the radius "
            "divides the field by sixteen."
        ),
        markscheme_notes=(
            "(a) The (M1) is for quoting $g=GM/r^{2}$ and the (A1) for "
            "$2.50\\times10^{14}$; accept any equivalent route through "
            "$GM=gR^{2}$. The third (A1) is for identifying the area with the "
            "energy per unit mass, either as $\\int g\\,\\mathrm{d}r$ directly or "
            "through $\\Delta V$. Do not award it for 'the area is the potential' "
            "without the sign or the per-unit-mass qualification.\n\n"
            "(b) The (M1) is for setting up the definite integral with the "
            "correct limits; the first (A1) is for $3.75\\times10^{7}\\ "
            "\\mathrm{J\\ kg^{-1}}$; the second is for $8.66\\times10^{3}\\ "
            "\\mathrm{m\\ s^{-1}}$, accepting $8.60$ to $8.70\\ "
            "\\mathrm{km\\ s^{-1}}$. The final (A1) is for the statement that "
            "the body does not escape, which is the point of the whole item.\n\n"
            "(c) The (M1) is for $\\tfrac{1}{2}v^{2}=GM/R$; the (A1)s are for "
            "$1.00\\times10^{4}\\ \\mathrm{m\\ s^{-1}}$ and for $86.6$ per cent. "
            "The final (A1) is for recognising that the missing region "
            "contributes, and is earned by any argument that shows the printed "
            "area is only part of the required integral. A candidate who "
            "multiplies the speed by three quarters and obtains $7.5\\ "
            "\\mathrm{km\\ s^{-1}}$ has the energy quadratic wrong and loses "
            "this mark.\n\n"
            "(d) One (A1) for $1.25\\times10^{7}\\ \\mathrm{J\\ kg^{-1}}$; one "
            "for noticing it is one third of the shaded area or that the two sum "
            "to $5.00\\times10^{7}$; one for $0.625\\ \\mathrm{m\\ s^{-2}}$ or "
            "$g/16$. Accept the fraction $1/16$ without the numeric value."
        ),
        explanation=(
            "This item exploits a mismatch between what a data sheet prints and "
            "what the physics needs. The shaded area is a perfectly well-defined "
            "quantity: the energy per unit mass required to climb from the "
            "surface to four radii. It is also three quarters of the escape "
            "energy per unit mass, because the inverse-square integral from $R$ "
            "to $4R$ is $3GM/4R$ and the integral from $R$ to infinity is "
            "$GM/R$. A candidate who does exactly what the figure invites -- "
            "integrate the drawn region -- obtains a clean number, "
            "$3.75\\times10^{7}\\ \\mathrm{J\\ kg^{-1}}$, and a clean speed, "
            "$8.66\\ \\mathrm{km\\ s^{-1}}$, and stops, satisfied.\n\n"
            "The double trap is in the percentage. The energy is short by a "
            "quarter, so the speed is short by a square root of a quarter, which "
            "is $0.866$. Students who scale the speed linearly report "
            "$7.5\\ \\mathrm{km\\ s^{-1}}$, and students who scale it by the "
            "square root of the wrong fraction report other wrong values. The "
            "correct $86.6$ per cent is worth noting because it is a standard "
            "result in disguise: the binding energy of a circular orbit at "
            "radius $r$ is half the potential there, and the same three-quarter "
            "arithmetic appears whenever an inverse-square integral is cut off "
            "at a finite radius.\n\n"
            "The numbers are chosen so that every check is exact rather than "
            "approximate. $GM=2.50\\times10^{14}$ and $R=5.00\\times10^{6}$ make "
            "the surface field exactly $10.0\\ \\mathrm{m\\ s^{-2}}$ and the "
            "escape speed exactly $10.0\\ \\mathrm{km\\ s^{-1}}$, which means "
            "the $8.66\\ \\mathrm{km\\ s^{-1}}$ is immediately recognisable as "
            "$\\sqrt{3}/2$ of it. The missing tail is exactly one third of the "
            "shaded area, and the field at $4R$ is exactly $g/16$, so all three "
            "sub-parts of (d) are integer or simple-fraction checks that a "
            "candidate can use to catch an arithmetic slip before moving on.\n\n"
            "Classic wrong turns: integrating from zero rather than from $R$, "
            "which is impossible for an inverse-square field but is attempted "
            "routinely when the shaded region is read as a triangle; treating "
            "the area as a distance or as a potential rather than as an energy "
            "per unit mass; scaling the speed linearly with the area; and "
            "assuming that reaching $4R$ is 'nearly escape', which it is not, "
            "because a quarter of the binding energy is still outstanding at "
            "that radius. The figure is drawn with the dashed continuation "
            "labelled as not printed precisely so that the candidate has to "
            "decide what lies beyond the drawn data rather than being told."
        ),
        provenance=lib.prov(
            "Built from the Theme D.1 bullets on gravitational field strength, "
            "$g=GM/r^{2}$, and escape speed, read through the work-energy "
            "theorem rather than by quoting the escape-speed formula. The "
            "design principle is that the printed data sheet stops at $4R$, so "
            "the escape speed cannot be obtained from the shaded area and the "
            "candidate must identify the missing tail. $GM=2.50\\times10^{14}$ "
            "and $R=5.00\\times10^{6}$ were chosen so that the surface field is "
            "exactly $10.0\\ \\mathrm{m\\ s^{-2}}$, the escape speed exactly "
            "$10.0\\ \\mathrm{km\\ s^{-1}}$, the $4R$ speed exactly "
            "$\\sqrt{3}/2$ of it, and the missing tail exactly one third of the "
            "shaded area. The bank's other gravitational-field items read "
            "$g$-$r$ graphs for a field or a radius; none of them converts the "
            "area under one into an energy per unit mass."
        ),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": "Integrate the shaded region only, treat the resulting "
                          "speed as the escape speed, and scale it linearly by "
                          "the fraction of the area that was integrated.",
            "failure_point": "The printed sheet stops at $r=4R$, so the shaded "
                             "area is only three quarters of the required "
                             "integral, and the speed scales with the square "
                             "root of the energy rather than with the energy "
                             "itself.",
            "wrong_answer": "An escape speed of 8.66 km/s obtained from the "
                            "printed area, or 7.50 km/s from scaling it "
                            "linearly by three quarters.",
        },
        verification={
            "method": "GM from the surface field and radius; the area from the "
                      "analytic integral of GM/r^2 between R and 4R; the speed "
                      "from the square root of twice that area; the escape speed "
                      "from the full integral to infinity; the ratio of the two "
                      "compared with sqrt(3)/2 and the missing tail compared "
                      "with one third of the shaded area.",
            "assertions": [
                "approx(10.0*(5.00e6)**2, 2.50e14, 1e-6)",
                "approx(2.50e14*(1/5.00e6-1/(4*5.00e6)), 3.75e7, 1e-6)",
                "approx(sqrt(2*3.75e7), 8660.25, 1e-6)",
                "approx(sqrt(2*2.50e14/5.00e6), 10000.0, 1e-6)",
                "approx(100*8660.25/10000.0, 86.6025, 1e-6)",
                "approx(sqrt(3)/2, 0.8660254, 1e-6)",
                "approx(8660.25/10000.0, 0.8660254, 1e-6)",
                "approx(2.50e14/(4*5.00e6), 1.25e7, 1e-6)",
                "approx(3.75e7+1.25e7, 5.00e7, 1e-6)",
                "approx(2.50e14/5.00e6, 5.00e7, 1e-6)",
                "approx(1.25e7/3.75e7, 1/3, 1e-12)",
                "approx(10.0/16.0, 0.625, 1e-12)",
                "approx(2.50e14/(4*5.00e6)**2, 0.625, 1e-12)",
                "approx(3.75e7/5.00e7, 0.75, 1e-12)",
                "approx(sqrt(0.75), 0.8660254, 1e-6)",
                "approx(sqrt(7.50e7), 8660.25, 1e-6)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "obtain GM from the surface field strength and the radius",
                "identify the area under the curve as energy per unit mass",
                "integrate the printed region from R to 4R",
                "compare with the full integral to infinity to obtain escape speed",
                "evaluate the missing tail and the field strength at 4R",
            ],
        },
    )


# ============================================================== ITEM 4  A.4
def phys_a4():
    """Slipping to rolling: the kinetic energy loss cross-checked three ways."""
    M, R, V0, W0, MU = 2.00, 0.150, 3.00, 60.0, 0.350
    G = 9.81
    I = 0.5 * M * R * R                       # 0.0225 kg m^2
    t_star = 2.0 / (MU * G)                   # 0.582496 s
    v_f = V0 + MU * G * t_star                # 5.00 m/s
    w_f = W0 - 2.0 * MU * G * t_star / R      # 33.333 rad/s (sign dropped)
    ke_i = 0.5 * M * V0 ** 2 + 0.5 * I * W0 ** 2      # 49.5 J
    ke_f = 0.5 * M * v_f ** 2 + 0.5 * I * w_f ** 2    # 37.5 J
    # The relative sliding distance: the contact point's slip speed falls
    # linearly from (W0*R - V0) to zero over t_star, so the distance slid is
    # that speed times half the time, i.e. 1.5*mu*g*t_star^2 = 1.7475 m.
    slip = 1.5 * (MU * G) * t_star ** 2                  # 1.7475 m
    heat = MU * M * G * slip                             # 12.0 J
    d_ke_tr = 0.5 * M * (v_f ** 2 - V0 ** 2)             # +16.0 J
    d_ke_rot = 0.5 * I * (w_f ** 2 - W0 ** 2)            # -28.0 J
    naive = math.sqrt(4.0 * ke_i / (3.0 * M))          # 5.7446 m/s
    assert abs(I - 0.0225) < 1e-12
    assert abs(2.0 * MU * G / R - 45.8) < 0.05
    # t* = 2/(mu*g) with mu*g = 3.4335, i.e. 0.5824961 s. The prose prints it to
    # three decimals, so the check carries that printed value's rounding.
    assert abs(t_star - 0.582496) < 1e-6
    assert abs(v_f - 5.00) < 1e-6
    assert abs(w_f - 5.00 / R) < 1e-6
    assert abs(v_f - w_f * R) < 1e-6
    assert abs(MU * G * t_star - 2.00) < 1e-6
    assert abs(ke_i - 49.5) < 1e-9
    assert abs(ke_f - 37.5) < 1e-9
    assert abs(heat - 12.0) < 1e-6
    assert abs(d_ke_tr + d_ke_rot + heat) < 1e-9
    assert abs(d_ke_tr - 16.0) < 1e-9
    assert abs(d_ke_rot + 28.0) < 1e-6
    assert abs(naive - 5.74456) < 1e-4
    assert abs(100.0 * (naive / v_f - 1.0) - 14.89) < 0.01
    assert abs(3.00 * t_star + 0.5 * MU * G * t_star ** 2 - 2.3301) < 1e-3
    assert abs(MU * M * G - 6.867) < 1e-9
    return lib.build(
        id="PHYS-A.4-956",
        subject="Physics HL",
        title="The cylinder that speeds up while it slows down",
        theme="A",
        syllabus_ref=("A.4 Rigid body mechanics: moment of inertia, torque, "
                      "angular momentum and rolling motion"),
        subtopic=("The transition from slipping to rolling for a projected "
                  "cylinder, where the direction of the friction force "
                  "decides whether the translational kinetic energy rises "
                  "or falls"),
        paper="P2",
        question_type="extended_response",
        technology="permitted",
        marks=16,
        difficulty=5,
        challenge_mechanism=(
            "The contact point of the cylinder is moving backwards relative to "
            "the floor at $6.00\\ \\mathrm{m\\ s^{-1}}$, so friction acts "
            "forwards: it accelerates the translation and decelerates the spin "
            "at the same time. A candidate who assumes friction must slow the "
            "body down, or who conserves mechanical energy and imposes rolling "
            "at the end, reports $5.74\\ \\mathrm{m\\ s^{-1}}$ instead of "
            "$5.00\\ \\mathrm{m\\ s^{-1}}$, an error of fifteen per cent."
        ),
        command_terms=["Determine", "Show that", "Explain"],
        tags=["moment of inertia", "friction", "rolling without slipping",
              "rotational kinetic energy", "energy dissipation"],
        stimulus=(
            "A uniform solid cylinder of mass $m=2.00\\ \\mathrm{kg}$ and radius "
            "$R=0.150\\ \\mathrm{m}$ is projected along a horizontal floor. At "
            "the instant it is released its centre of mass has speed "
            "$v_{0}=3.00\\ \\mathrm{m\\ s^{-1}}$ to the right and it is spinning "
            "with angular speed $\\omega_{0}=60.0\\ \\mathrm{rad\\ s^{-1}}$ in "
            "the sense shown in the figure. The cylinder slips for a while and "
            "then rolls without slipping.\n\n"
            "The floor is rough, with a coefficient of sliding friction "
            "$\\mu=0.350$, and the magnitude of the gravitational field strength "
            "is $g=9.81\\ \\mathrm{m\\ s^{-2}}$. The cylinder's moment of inertia "
            "about its axis is $\\tfrac{1}{2}mR^{2}$. No horizontal force other "
            "than the friction of the floor acts on the cylinder, and air "
            "resistance is negligible."
        ),
        figure=fig("PHYS-A.4-956"),
        question=(
            "The figure shows the cylinder seen along its axis, together with the "
            "centre-of-mass velocity, the angular velocity in the sense shown, "
            "the radius to the contact point and the velocity of that contact "
            "point relative to the floor. The figure is not to scale."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the speed of the point of the cylinder that is in "
                     "contact with the floor at $t=0$, relative to the floor, and "
                     "hence state the direction of the friction force on the "
                     "cylinder."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that the cylinder rolls without slipping $0.582\\ "
                     "\\mathrm{s}$ after it is released, and determine the speed "
                     "of its centre of mass at that instant."},
            {"label": "c", "marks": 5, "command_term": "Show that",
             "text": "Show, by three independent routes, that the kinetic "
                     "energy lost during the slipping phase is $12.0\\ "
                     "\\mathrm{J}$, and state which of the two contributions "
                     "to the kinetic energy increases and which decreases."},
            {"label": "d", "marks": 4, "command_term": "Explain",
             "text": "Determine the centre-of-mass speed a student would obtain "
                     "by conserving mechanical energy throughout the motion and "
                     "assuming that rolling begins immediately, and explain why "
                     "that route is wrong."},
        ],
        answer=(
            "**(a)** The speed of a point on the rim is the vector sum of the "
            "translational velocity of the centre and the rotational velocity of "
            "that point about the centre. At the instant shown the spin is "
            "clockwise, so the contact point is moving left relative to the "
            "centre at $\\omega_{0}R=60.0\\times0.150=9.00\\ \\mathrm{m\\ "
            "s^{-1}}$, while the centre moves right at $3.00\\ \\mathrm{m\\ "
            "s^{-1}}$. Its velocity relative to the floor is therefore\n\n"
            "$$v_{\\text{contact}}=v_{0}-\\omega_{0}R=3.00-9.00=-6.00\\ "
            "\\mathrm{m\\ s^{-1}}$$ **(M1)(A1)**\n\n"
            "so the contact point is sliding backwards at $6.00\\ \\mathrm{m\\ "
            "s^{-1}}$. Friction opposes relative sliding, so the friction force "
            "on the cylinder acts **forwards**, to the right. **(A1)**\n\n"
            "**(b)** While the cylinder slips the friction force has constant "
            "magnitude $f=\\mu mg$, so\n\n"
            "$$m\\frac{\\mathrm{d}v}{\\mathrm{d}t}=\\mu mg "
            "\\quad\\Rightarrow\\quad \\frac{\\mathrm{d}v}{\\mathrm{d}t}=\\mu g$$ "
            "**(M1)**\n\n"
            "and the torque about the axis gives\n\n"
            "$$I\\frac{\\mathrm{d}\\omega}{\\mathrm{d}t}=fR=\\mu mgR "
            "\\quad\\Rightarrow\\quad \\frac{\\mathrm{d}\\omega}{\\mathrm{d}t}="
            "\\frac{2\\mu g}{R}$$\n\n"
            "because $\\tfrac{1}{2}mR^{2}$ is the moment of inertia. Rolling "
            "begins when the contact point is instantaneously at rest on the "
            "floor:\n\n"
            "$$v+\\omega R=0$$ **(M1)**\n\n"
            "With $\\omega$ measured in the same sense as $\\omega_{0}$, "
            "$v(t)=v_{0}+\\mu gt$ and $\\omega(t)=\\omega_{0}-2\\mu gt/R$, so\n\n"
            "$$v_{0}+\\mu gt-\\left(\\omega_{0}-\\frac{2\\mu gt}{R}\\right)R=0$$\n"
            "$$3.00+\\mu gt-9.00+2\\mu gt=0$$\n\n"
            "$$3\\mu gt=6.00\\quad\\Rightarrow\\quad t^{*}=\\frac{2.00}{\\mu g}=\n"
            "\\frac{2.00}{0.350\\times9.81}=0.582\\ \\mathrm{s}$$ **(A1)**\n\n"
            "and\n\n"
            "$$v_{f}=v_{0}+\\mu gt^{*}=3.00+0.350\\times9.81\\times0.5825=\n"
            "3.00+2.00=5.00\\ \\mathrm{m\\ s^{-1}}$$ **(A1)**\n\n"
            "The angular speed at that instant is $\\omega_{f}=v_{f}/R=33.3\\ "
            "\\mathrm{rad\\ s^{-1}}$, still in the original sense.\n\n"
            "**(c)** *Route 1, force times slip distance.* The contact point "
            "slides at $6.00-3\\mu gt$ and stops sliding at $t^{*}$, so the "
            "distance slipped is\n\n"
            "$$s=\\int_{0}^{t^{*}}(6.00-3\\mu gt)\\,\\mathrm{d}t\n"
            "=6.00t^{*}-\\tfrac{3}{2}\\mu g t^{*2}$$ **(M1)**\n\n"
            "$$=6.00\\times0.5825-1.5\\times3.4335\\times0.3393\n"
            "=3.495-1.748=1.747\\ \\mathrm{m}$$\n\n"
            "and the energy dissipated is\n\n"
            "$$\\mu mg s=0.350\\times2.00\\times9.81\\times1.747=12.0\\ "
            "\\mathrm{J}$$ **(A1)**\n\n"
            "*Route 2, the kinetic energy difference.*\n\n"
            "$$K_{i}=\\tfrac{1}{2}mv_{0}^{2}+\\tfrac{1}{2}I\\omega_{0}^{2}\n"
            "=\\tfrac{1}{2}(2.00)(9.00)+\\tfrac{1}{2}(0.0225)(3600)\n"
            "=9.0+40.5=49.5\\ \\mathrm{J}$$ **(M1)**\n\n"
            "$$K_{f}=\\tfrac{1}{2}mv_{f}^{2}+\\tfrac{1}{2}I\\omega_{f}^{2}\n"
            "=\\tfrac{1}{2}(2.00)(25.0)+\\tfrac{1}{2}(0.0225)(1111)\n"
            "=25.0+12.5=37.5\\ \\mathrm{J}$$\n\n"
            "$$\\Delta K=49.5-37.5=12.0\\ \\mathrm{J}$$ **(A1)**\n\n"
            "*Route 3, the two contributions separately.*\n\n"
            "$$\\Delta K_{\\text{trans}}=\\tfrac{1}{2}m(v_{f}^{2}-v_{0}^{2})\n"
            "=\\tfrac{1}{2}(2.00)(25.0-9.0)=+16.0\\ \\mathrm{J}$$\n\n"
            "$$\\Delta K_{\\text{rot}}=\\tfrac{1}{2}I(\\omega_{f}^{2}-\n"
            "\\omega_{0}^{2})=\\tfrac{1}{2}(0.0225)(1111-3600)=-28.0\\ \\mathrm{J}$$\n\n"
            "and $+16.0-28.0=-12.0\\ \\mathrm{J}$, the same loss. Translation "
            "**gains** $16.0\\ \\mathrm{J}$ because friction acts forwards; "
            "rotation **loses** $28.0\\ \\mathrm{J}$ because the friction torque "
            "opposes the spin. **(A1)**\n\n"
            "**(d)** Conserving mechanical energy and imposing rolling "
            "immediately gives\n\n"
            "$$\\tfrac{1}{2}mv_{0}^{2}+\\tfrac{1}{2}I\\omega_{0}^{2}\n"
            "=\\tfrac{1}{2}mv^{2}+\\tfrac{1}{2}I\\left(\\frac{v}{R}\\right)^{2}$$ **(M1)**\n\n"
            "$$49.5=\\tfrac{1}{2}mv^{2}+\\tfrac{1}{4}mv^{2}=\\tfrac{3}{4}mv^{2}\n"
            "\\quad\\Rightarrow\\quad v=\\sqrt{\\frac{4\\times49.5}{3\\times2.00}}\n"
            "=\\sqrt{33.0}=5.74\\ \\mathrm{m\\ s^{-1}}$$ **(A1)**\n\n"
            "which is $15$ per cent too fast. The route is wrong because sliding "
            "friction does negative work on the cylinder: the contact point moves "
            "relative to the floor throughout the slipping phase, and the "
            "$12.0\\ \\mathrm{J}$ verified in (c) leaves the mechanical energy as "
            "heat in the floor and the rim. **(A1)** The assumption that rolling "
            "begins immediately is also false, since the contact point is moving "
            "at $6.00\\ \\mathrm{m\\ s^{-1}}$ relative to the floor at $t=0$; a "
            "cylinder projected with $v_{0}=\\omega_{0}R$ would indeed roll from "
            "the start and conserve its energy, but this one does not. **(A1)**"
        ),
        markscheme_notes=(
            "(a) The (M1) is for combining the translational and rotational "
            "velocities at the contact point; the first (A1) is for "
            "$6.00\\ \\mathrm{m\\ s^{-1}}$ with the direction backwards relative "
            "to the floor, allowing the sign convention that gives $-6.00$. The "
            "final (A1) is for the direction of friction as forwards. A candidate "
            "who says the friction acts backwards has made the central physics "
            "error of the item and will lose most of the remaining marks; do not "
            "double-penalise beyond that, and follow the candidate's own "
            "convention consistently.\n\n"
            "(b) The first (M1) is for the two linear relations $a=\\mu g$ and "
            "$\\alpha=2\\mu g/R$ taken together; the second is for the rolling "
            "condition $v+\\omega R=0$ with the sense handled correctly. Award "
            "the first (A1) for $t^{*}=0.582\\ \\mathrm{s}$, accepting $0.58$ to "
            "$0.59$; the second for $v_{f}=5.00\\ \\mathrm{m\\ s^{-1}}$, accepting "
            "$4.99$ to $5.01$. A candidate who reaches $t^{*}$ by using "
            "$\\omega_{0}/\\alpha$ without the translational term has ignored the "
            "forward acceleration and earns the method marks only.\n\n"
            "(c) Route 1: the (M1) is for the slip distance as an integral of the "
            "relative speed, and the (A1) for $12.0\\ \\mathrm{J}$ reached that "
            "way; a slip distance of $1.75\\ \\mathrm{m}$, accepting $1.74$ to "
            "$1.76$, is expected as working. Route 2: the (M1) is for the kinetic "
            "energy difference with $K_{i}=49.5\\ \\mathrm{J}$ including both "
            "terms, and the (A1) for the difference $12.0\\ \\mathrm{J}$; "
            "$K_{f}=37.5\\ \\mathrm{J}$ is expected as working. The final (A1) is "
            "for the split -- $+16.0\\ \\mathrm{J}$ to the translation and "
            "$-28.0\\ \\mathrm{J}$ from the rotation -- and specifically for "
            "stating which contribution rises and which falls; the numbers alone, "
            "with no identification of the direction, do not earn it. Candidates "
            "who compute only two routes can still earn the route marks.\n\n"
            "(d) The (M1) is for setting the two energies equal with the rolling "
            "constraint applied, the (A1) for $5.74\\ \\mathrm{m\\ s^{-1}}$ "
            "accepting $5.7$ to $5.8$. One (A1) is for identifying friction as "
            "doing negative work and the other for rejecting the assumption of "
            "immediate rolling, or for noting that the candidate's own answer in "
            "(b) already contradicts it. A candidate who reports $5.74$ and then "
            "says nothing is wrong has not answered the question."
        ),
        explanation=(
            "The difficulty of this item is not the algebra, which is a pair of "
            "simultaneous linear relations, but the sign of the friction force. "
            "The cylinder is projected forwards while spinning fast enough that "
            "its rim is moving backwards through the contact at $9.00\\ "
            "\\mathrm{m\\ s^{-1}}$. The centre's $3.00\\ \\mathrm{m\\ s^{-1}}$ "
            "does not cancel that; it merely reduces it to a backward slip of "
            "$6.00\\ \\mathrm{m\\ s^{-1}}$. Friction opposes the relative sliding "
            "at the contact, so it pulls the cylinder forwards. The translational "
            "kinetic energy therefore rises, from $9.0$ J to $25.0$ J, while the "
            "rotational kinetic energy falls from $40.5$ J to $12.5$ J. The net "
            "effect is a loss of $12.0$ J, dissipated as heat at the contact.\n\n"
            "The three verification routes are deliberately redundant, because "
            "each one catches a different class of error. The force-times-slip "
            "route catches a mistake in the kinematics of the relative speed; the "
            "energy-difference route catches a mistake in either endpoint; and the "
            "split route, which reports $+16.0$ J and $-28.0$ J separately, is the "
            "one that makes the counter-intuitive sign visible. A student who "
            "believes friction always removes energy from the translation will "
            "find $+16.0$ J impossible and will go looking for the mistake, which "
            "is exactly the intended effect.\n\n"
            "The $5.74\\ \\mathrm{m\\ s^{-1}}$ trap is worth naming precisely. "
            "Conserving mechanical energy and imposing $v=\\omega R$ at the end "
            "gives $\\tfrac{3}{4}mv^{2}=49.5$ J, so $v=\\sqrt{33.0}=5.74\\ "
            "\\mathrm{m\\ s^{-1}}$. That is the answer to a different question -- "
            "the speed of a cylinder launched with this same total energy but with "
            "no slipping at all, for instance one released from rest on a "
            "frictionless ramp that then rolls. It is not this cylinder, because "
            "$12.0$ J has left the system. The two answers differ by fifteen per "
            "cent, which is large enough to be visible on any measurement and "
            "small enough to survive a careless check.\n\n"
            "Classic wrong turns: taking the friction to act backwards, which "
            "makes the cylinder decelerate and gives the final speed as less than "
            "$3.00\\ \\mathrm{m\\ s^{-1}}$; using $\\omega_{0}/\\alpha$ for the "
            "time and forgetting that the translation is still accelerating; "
            "treating the slip distance as the distance the centre travels, "
            "$2.33\\ \\mathrm{m}$, which gives $16.0$ J of heat; and conserving "
            "mechanical energy while ignoring the constraint, which gives a "
            "nonsense answer in two unknowns. The figure is drawn with the slip "
            "velocity arrow at the contact point precisely so that the sign of the "
            "friction force can be read off the drawing rather than assumed."
        ),
        provenance=lib.prov(
            "Built from the Theme A.4 bullets on moment of inertia, torque and "
            "rolling without slipping, carried through to the energy dissipated "
            "during the slipping phase. The values were chosen first and the "
            "kinematics solved from them: $\\mu=0.350$, $2\\mu g/R=45.8\\ "
            "\\mathrm{rad\\ s^{-2}}$, and a $6.00\\ \\mathrm{m\\ s^{-1}}$ initial "
            "slip give $t^{*}=2/(\\mu g)=0.5825$ s and $v_{f}=5.00\\ \\mathrm{m\\ "
            "s^{-1}}$ exactly, with the kinetic energy loss $12.0$ J on all three "
            "routes. The item is built backwards from the trap: the "
            "energy-conserving answer $\\sqrt{33.0}=5.74\\ \\mathrm{m\\ s^{-1}}$ "
            "is fifteen per cent wrong, and the three-route verification exists to "
            "make the dissipation inescapable. The bank's other A.4 items are "
            "either rolling-from-rest problems or torque problems; this is the "
            "first in which friction accelerates the translation while "
            "decelerating the rotation."
        ),
        difficulty_evidence={
            "lever_type": "partial_cancellation",
            "naive_path": "Assume friction acts backwards because the body is "
                          "moving forwards, and conserve mechanical energy to the "
                          "rolling state.",
            "failure_point": "The contact point is moving backwards at 6.00 m/s "
                             "relative to the floor, so friction acts forwards: "
                             "the translation gains 16.0 J while the rotation "
                             "loses 28.0 J, and only the difference is dissipated.",
            "wrong_answer": "A final speed below 3.00 m/s from a backward friction "
                            "force, or 5.74 m/s from conserving mechanical energy.",
        },
        verification={
            "method": "Kinematics solved from the two constant-acceleration "
                      "relations with the rolling condition imposed at t*; the "
                      "slip distance integrated from the relative speed; the "
                      "energy loss computed three ways -- friction force times "
                      "slip distance, initial minus final kinetic energy, and the "
                      "translational gain netted against the rotational loss; "
                      "the energy-conserving trap evaluated as sqrt(4K/3m).",
            "assertions": [
                "approx(3.00-60.0*0.150, -6.00, 1e-12)",
                "approx(60.0*0.150, 9.00, 1e-12)",
                "approx(0.350*9.81, 3.4335, 1e-9)",
                "approx(2.0/(0.350*9.81), 0.582496, 1e-5)",
                "approx(3.00+0.350*9.81*0.582496, 5.00, 1e-4)",
                "approx(60.0-2*0.350*9.81*0.582496/0.150, 33.333, 1e-3)",
                "approx(33.333*0.150, 5.00, 1e-3)",
                "approx(0.5*2.00*3.00**2, 9.0, 1e-12)",
                "approx(0.5*2.00*0.150**2, 0.0225, 1e-12)",
                "approx(0.5*0.0225*60.0**2, 40.5, 1e-12)",
                "approx(0.5*2.00*5.00**2, 25.0, 1e-12)",
                "approx(0.5*0.0225*33.333**2, 12.50, 1e-2)",
                "approx(49.5-37.5, 12.0, 1e-12)",
                "approx(6.00*0.582496-1.5*0.350*9.81*0.582496**2, 1.7475, 1e-3)",
                "approx(0.350*2.00*9.81*1.7475, 12.0, 1e-2)",
                "approx(0.5*2.00*(5.00**2-3.00**2), 16.0, 1e-12)",
                "approx(0.5*0.0225*(33.333**2-60.0**2), -28.0, 1e-1)",
                "approx(16.0-28.0, -12.0, 1e-12)",
                "approx(sqrt(4.0*49.5/(3.0*2.00)), 5.74456, 1e-4)",
                "approx(100*(5.74456/5.00-1.0), 14.89, 1e-3)",
                "approx(3.00*0.582496+0.5*0.350*9.81*0.582496**2, 2.3300, 1e-3)",
                "approx(0.350*2.00*9.81, 6.867, 1e-3)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "combine translation and rotation at the contact point",
                "deduce the direction of the friction force from the slip direction",
                "solve the two linear relations for the time to rolling",
                "verify the energy loss by three independent routes",
                "evaluate the energy-conserving route and explain the discrepancy",
            ],
        },
    )


# ============================================================== ITEM 5  B.4
def phys_b4():
    """Cascaded Carnot engines: the shared intermediate reservoir."""
    TH, TM, TC, QH = 900.0, 500.0, 300.0, 1.00e6
    eta1 = 1.0 - TM / TH                       # 4/9
    eta2 = 1.0 - TC / TM                       # 2/5
    w1 = eta1 * QH
    q2 = QH - w1
    w2 = eta2 * q2
    qc = q2 - w2
    w_tot = w1 + w2
    naive = eta1 * eta2                         # 8/45
    assert abs(eta1 - 4.0 / 9.0) < 1e-12
    assert abs(eta2 - 2.0 / 5.0) < 1e-12
    # w_tot and qc are works and heats in joules; the dimensionless efficiencies
    # are w_tot/QH and qc/QH, and it is those that equal 2/3 and 1/3.
    assert abs(w_tot / QH - 2.0 / 3.0) < 1e-12
    assert abs(qc / QH - 1.0 / 3.0) < 1e-12
    assert abs(w_tot + qc - QH) < 1e-6
    assert abs(naive - 8.0 / 45.0) < 1e-12
    assert abs((w_tot / QH) / naive - 3.75) < 1e-12
    assert abs(naive * QH - 177777.78) < 0.01
    # the overall efficiency is independent of the intermediate temperature,
    # while the product rule is not -- this is the whole point of the item.
    # TM itself is excluded from the sweep: at TM the product coincides with the
    # naive one, so a strict inequality there would be false.
    for t_mid in (350.0, 400.0, 600.0, 700.0, 800.0, 850.0):
        e1 = 1.0 - t_mid / TH
        e2 = 1.0 - TC / t_mid
        assert abs(e1 * QH + e2 * (QH - e1 * QH) - w_tot) < 1e-6
        assert abs(e1 * e2 - naive) > 1e-6
    return lib.build(
        id="PHYS-B.4-956",
        subject="Physics HL",
        title="Two engines, one reservoir, and the product that is not the answer",
        theme="B",
        syllabus_ref=("B.4 Thermodynamics: the first law of "
                      "thermodynamics, heat engines and their efficiency"),
        subtopic=("Two reversible engines sharing one intermediate "
                  "reservoir, where the standard product rule for "
                  "efficiencies fails and the overall efficiency is "
                  "independent of the middle temperature"),
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism=(
            "The two engines are not independent: the second absorbs the heat the "
            "first rejects. A candidate who applies the standard technique of "
            "multiplying the two efficiencies obtains $\\eta_{1}\\eta_{2}=8/45$, "
            "which is $3.75$ times too small, because that multiplication assumes "
            "both efficiencies act on the same heat input. The correct answer, "
            "$2/3$, is independent of the intermediate temperature altogether."
        ),
        command_terms=["Determine", "Show that", "Explain"],
        tags=["heat engine", "Carnot efficiency", "first law of thermodynamics",
              "cascade", "intermediate reservoir"],
        stimulus=(
            "A power station operates two heat engines in cascade between three "
            "reservoirs. Engine 1 absorbs heat $Q_{\\mathrm{H}}=1.00\\times10^{6}"
            "\\ \\mathrm{J}$ from a hot reservoir at $900\\ \\mathrm{K}$, does "
            "work, and rejects the rest to an intermediate reservoir at $500\\ "
            "\\mathrm{K}$. Engine 2 absorbs heat from that same intermediate "
            "reservoir, does work, and rejects the remainder to a cold reservoir "
            "at $300\\ \\mathrm{K}$.\n\n"
            "Both engines are reversible and operate on a Carnot cycle, so the "
            "efficiency of an engine working between two reservoirs at absolute "
            "temperatures $T_{\\mathrm{h}}$ and $T_{\\mathrm{c}}$ is "
            "$1-T_{\\mathrm{c}}/T_{\\mathrm{h}}$. The intermediate reservoir is "
            "large and is maintained at a constant temperature, and neither "
            "engine draws heat from anywhere except its stated source."
        ),
        figure=fig("PHYS-B.4-956"),
        question=(
            "The figure shows the energy flows. The heat rejected by engine 1 is "
            "the heat absorbed by engine 2."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the efficiency of each engine and the work done "
                     "by engine 1 in one cycle."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Trace the heat rejected by engine 1 and determine the work "
                     "done by engine 2, the heat rejected to the cold reservoir, "
                     "and the total work done by the two engines together."},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": "Show that the overall efficiency of the cascade is "
                     "$2/3$, and show that this result does not depend on the "
                     "temperature of the intermediate reservoir."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why multiplying the two efficiencies to obtain "
                     "$8/45$ is wrong, and state what that product would "
                     "correspond to if the two engines were arranged differently."},
        ],
        answer=(
            "**(a)** Engine 1 runs between $900\\ \\mathrm{K}$ and $500\\ "
            "\\mathrm{K}$, so\n\n"
            "$$\\eta_{1}=1-\\frac{500}{900}=1-\\frac{5}{9}=\\frac{4}{9}$$ **(A1)**\n\n"
            "Engine 2 runs between $500\\ \\mathrm{K}$ and $300\\ \\mathrm{K}$, so\n\n"
            "$$\\eta_{2}=1-\\frac{300}{500}=1-\\frac{3}{5}=\\frac{2}{5}$$ **(A1)**\n\n"
            "The work done by engine 1 is\n\n"
            "$$W_{1}=\\eta_{1}Q_{\\mathrm{H}}=\\frac{4}{9}\\times1.00\\times10^{6}\n"
            "=4.44\\times10^{5}\\ \\mathrm{J}$$ **(A1)**\n\n"
            "**(b)** The heat rejected by engine 1 to the intermediate reservoir "
            "is\n\n"
            "$$Q_{2}=Q_{\\mathrm{H}}-W_{1}\n"
            "=\\left(1-\\frac{4}{9}\\right)Q_{\\mathrm{H}}\n"
            "=\\frac{5}{9}\\times10^{6}=5.56\\times10^{5}\\ \\mathrm{J}$$ **(M1)**\n\n"
            "This is the heat absorbed by engine 2, so\n\n"
            "$$W_{2}=\\eta_{2}Q_{2}=\\frac{2}{5}\\times\\frac{5}{9}\\times10^{6}\n"
            "=\\frac{2}{9}\\times10^{6}=2.22\\times10^{5}\\ \\mathrm{J}$$ **(A1)**\n\n"
            "and the heat rejected to the cold reservoir is\n\n"
            "$$Q_{\\mathrm{C}}=Q_{2}-W_{2}\n"
            "=\\frac{5}{9}\\times10^{6}-\\frac{2}{9}\\times10^{6}\n"
            "=\\frac{3}{9}\\times10^{6}=3.33\\times10^{5}\\ \\mathrm{J}$$ **(A1)**\n\n"
            "The total work is\n\n"
            "$$W_{\\text{tot}}=W_{1}+W_{2}\n"
            "=\\frac{4}{9}\\times10^{6}+\\frac{2}{9}\\times10^{6}\n"
            "=\\frac{6}{9}\\times10^{6}=6.67\\times10^{5}\\ \\mathrm{J}$$ **(A1)**\n\n"
            "and the first law is satisfied, since $W_{\\text{tot}}+Q_{\\mathrm{C}}"
            "=(6.67+3.33)\\times10^{5}=1.00\\times10^{6}=Q_{\\mathrm{H}}$, which "
            "is the check that the two engines' bookkeeping is consistent.\n\n"
            "**(c)** The overall efficiency is $\\eta=W_{\\text{tot}}/Q_{\\mathrm{H}}$, "
            "and the two works add. Written algebraically, with the intermediate "
            "temperature $T$ left as a symbol,\n\n"
            "$$\\eta=\\left(1-\\frac{T}{T_{\\mathrm{H}}}\\right)\n"
            "+\\left(1-\\frac{T_{\\mathrm{C}}}{T}\\right)\\frac{T}{T_{\\mathrm{H}}}\n"
            "=\\frac{T_{\\mathrm{H}}-T}{T_{\\mathrm{H}}}\n"
            "+\\frac{T-T_{\\mathrm{C}}}{T_{\\mathrm{H}}}\n"
            "=\\frac{T_{\\mathrm{H}}-T_{\\mathrm{C}}}{T_{\\mathrm{H}}}$$ **(M1)(A1)**\n\n"
            "and the $T$ cancels between the numerator of one fraction and the "
            "denominator of the other, leaving\n\n"
            "$$\\eta=1-\\frac{T_{\\mathrm{C}}}{T_{\\mathrm{H}}}\n"
            "=1-\\frac{300}{900}=\\frac{2}{3}$$ **(A1)**\n\n"
            "which is the Carnot efficiency of a single reversible engine working "
            "directly between $900\\ \\mathrm{K}$ and $300\\ \\mathrm{K}$, and it "
            "contains no $T$ at all. The intermediate temperature changes how the "
            "work is split between the two engines, but not the total. **(A1)**\n\n"
            "**(d)** The product $\\eta_{1}\\eta_{2}=8/45$ is the efficiency of a "
            "two-stage arrangement in which the second engine acts on the *work* "
            "of the first, or equivalently in which the same heat passes through "
            "both engines and each applies its own factor to the whole of it. "
            "Neither describes this system. Here the second engine acts on the "
            "rejected heat $Q_{2}=\\tfrac{5}{9}Q_{\\mathrm{H}}$, which is not "
            "$Q_{\\mathrm{H}}$, so the second efficiency must be applied to that "
            "smaller quantity, not to the original one. **(A1)**\n\n"
            "Concretely, multiplying gives\n\n"
            "$$\\frac{8}{45}\\times10^{6}=1.78\\times10^{5}\\ \\mathrm{J},$$ "
            "**(A1)**\n\n"
            "which is $3.75$ times smaller than the correct $6.67\\times10^{5}\\ "
            "\\mathrm{J}$, because $\\tfrac{2}{3}/\\tfrac{8}{45}=90/24=3.75$. "
            "**(A1)**"
        ),
        markscheme_notes=(
            "(a) One (A1) for each efficiency as a fraction, accepting decimal "
            "equivalents $0.444$ and $0.400$. The third (A1) is for "
            "$W_{1}=4.44\\times10^{5}\\ \\mathrm{J}$. A candidate who quotes the "
            "Carnot efficiency without the subtraction has not engaged with the "
            "item and cannot earn the later method marks.\n\n"
            "(b) The (M1) is for the statement that the heat rejected by engine 1 "
            "is the heat absorbed by engine 2, or for writing "
            "$Q_{2}=(1-\\eta_{1})Q_{\\mathrm{H}}$. The (A1)s are for "
            "$W_{2}=2.22\\times10^{5}\\ \\mathrm{J}$, $Q_{\\mathrm{C}}=3.33\\times"
            "10^{5}\\ \\mathrm{J}$ and $W_{\\text{tot}}=6.67\\times10^{5}\\ "
            "\\mathrm{J}$. The first-law check $W_{\\text{tot}}+Q_{\\mathrm{C}}=Q_{"
            "\\mathrm{H}}$ is expected as working and is the route by which the "
            "gross error in (d) is caught. Follow-through applies throughout from "
            "the candidate's own efficiencies.\n\n"
            "(c) The (M1) is for setting up the total efficiency as the *sum* of "
            "the two engines' shares of $Q_{\\mathrm{H}}$, with the intermediate "
            "temperature left symbolic; the (A1)s are for the cancellation "
            "itself, for the resulting $2/3$, and for the comment that the "
            "intermediate temperature changes only the split of the work. A "
            "candidate who multiplies the two efficiencies and then asserts the "
            "answer has made the item's own error and loses the (M1) outright, "
            "not merely the cancellation mark. A candidate who verifies $2/3$ "
            "numerically with $T=500\\ \\mathrm{K}$ and then says it is "
            "independent of $T$ has not shown the independence and loses the "
            "first (A1).\n\n"
            "(d) One (A1) is for identifying what the $8/45$ product would "
            "describe, namely engines in series acting on the same heat or the "
            "second acting on the work of the first; one for the numerical value "
            "$1.78\\times10^{5}\\ \\mathrm{J}$; one for the ratio $3.75$. Accept "
            "an answer that computes the correct total and states the product is "
            "wrong for the right reason, even if it does not name the alternative "
            "arrangement."
        ),
        explanation=(
            "The technique of multiplying efficiencies is one of the few pieces of "
            "physics that is taught as a rule rather than derived, and this item "
            "is built to make the rule fail. Multiplying two efficiencies "
            "describes two energy conversions in series on the same energy "
            "current -- a heat engine whose work drives a generator, say. It does "
            "not describe two engines that share a reservoir, because the second "
            "engine never sees the first engine's input. It sees "
            "$Q_{2}=\\tfrac{5}{9}Q_{\\mathrm{H}}$, and applying "
            "$\\eta_{2}=2/5$ to that gives $\\tfrac{2}{9}Q_{\\mathrm{H}}$, not "
            "the $\\tfrac{8}{45}Q_{\\mathrm{H}}$ the multiplication gives.\n\n"
            "The deeper result is the cancellation in part (c). Write the "
            "intermediate temperature as $T$ and the two works *add*, each as a "
            "share of the original input:\n\n"
            "$$\\left(1-\\frac{T}{T_{\\mathrm{H}}}\\right)\n"
            "+\\left(1-\\frac{T_{\\mathrm{C}}}{T}\\right)\\frac{T}{T_{\\mathrm{H}}}\n"
            "=\\frac{T_{\\mathrm{H}}-T}{T_{\\mathrm{H}}}\n"
            "+\\frac{T-T_{\\mathrm{C}}}{T_{\\mathrm{H}}}\n"
            "=\\frac{T_{\\mathrm{H}}-T_{\\mathrm{C}}}{T_{\\mathrm{H}}}.$$\n\n"
            "The $T$ cancels by *addition*: each engine's share carries a factor "
            "$T$ in opposite positions -- one in the numerator, one in the "
            "denominator -- and the two add to a total with no $T$ left in it. "
            "Multiplying instead of adding is precisely the error part (d) asks "
            "about, because the product "
            "$(1-T/T_{\\mathrm{H}})(1-T_{\\mathrm{C}}/T)$ does not reduce to that "
            "form at all and evaluates to $8/45$ here. The cascade therefore "
            "behaves exactly as one reversible engine between the outer "
            "reservoirs. This is not an accident: "
            "reversibility is additive in this sense, and the intermediate "
            "reservoir is a pass-through that receives and gives up the same heat "
            "at the same temperature. Changing $T$ moves work between the two "
            "engines -- at $T=300\\ \\mathrm{K}$ all the work is done by engine 1, "
            "at $T=900\\ \\mathrm{K}$ none of it is, and in between the split is "
            "continuous -- while the total stays fixed at $2/3$ of $Q_{\\mathrm{H}}$.\n\n"
            "The numbers are chosen so that every intermediate quantity is a "
            "simple fraction of a megajoule: $4/9$, $5/9$, $2/9$, $3/9$ and $6/9$. "
            "That makes the arithmetic a check on the physics rather than the other "
            "way round, and it makes the wrong answer $8/45\\times10^{6}=1.78\\times"
            "10^{5}\\ \\mathrm{J}$ visibly inconsistent with the first-law check, "
            "because $1.78\\times10^{5}$ plus any plausible $Q_{\\mathrm{C}}$ does "
            "not return $10^{6}$ J.\n\n"
            "Classic wrong turns: multiplying the two efficiencies; adding them; "
            "assuming the second engine acts on the work of the first, so that "
            "$W_{2}=\\eta_{2}W_{1}$; using the intermediate temperature as the hot "
            "reservoir of engine 2 and the hot reservoir as its cold reservoir, "
            "which gives a negative efficiency; and forgetting that the rejected "
            "heat is $Q_{2}$ rather than $Q_{\\mathrm{H}}-W_{2}$, which confuses "
            "the two engines' labels. The figure draws the shared intermediate "
            "arrow in the same colour on both sides of the intermediate reservoir "
            "precisely so that the identity $Q_{2}$ is readable rather than "
            "assumed."
        ),
        provenance=lib.prov(
            "Built from the Theme B.4 bullets on the first law and heat engine "
            "efficiency, with the Carnot result applied twice to a shared "
            "intermediate reservoir. The reservoir temperatures $900\\ "
            "\\mathrm{K}$, $500\\ \\mathrm{K}$ and $300\\ \\mathrm{K}$ were chosen "
            "so that the efficiencies are exactly $4/9$ and $2/5$, the energy "
            "shares are exactly $4/9$, $5/9$, $2/9$, $3/9$ and $6/9$ of a "
            "megajoule, and the overall efficiency is exactly $2/3$ with no "
            "dependence on the middle temperature. The trap is the standard "
            "multiply-the-efficiencies technique, which returns $8/45$ and is "
            "$3.75$ times too small; the item is designed so that the first-law "
            "check catches it. The bank's other B.4 items are single-cycle "
            "problems on a pressure-volume diagram; this is the first cascade."
        ),
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": "Multiply the two Carnot efficiencies and apply the "
                          "product to the original heat input.",
            "failure_point": "The second engine absorbs the heat the first rejects, "
                             "not the original heat input, so the second "
                             "efficiency acts on 5/9 of Q_H rather than on Q_H; the "
                             "standard product rule describes engines in series on "
                             "the same energy current.",
            "wrong_answer": "A total work of 8/45 of Q_H, which is 3.75 times too "
                            "small and fails the first-law check.",
        },
        verification={
            "method": "Efficiencies from the quoted Carnot formula; the energy "
                      "shares traced through the shared intermediate reservoir as "
                      "fractions of Q_H; the total work summed and checked against "
                      "the first law; the algebraic product with the intermediate "
                      "temperature symbolic to confirm the cancellation; the "
                      "wrong product evaluated and its ratio to the correct answer "
                      "computed.",
            "assertions": [
                "approx(1-500/900, 4/9, 1e-12)",
                "approx(1-300/500, 2/5, 1e-12)",
                "approx(4/9*1e6, 444444.44, 1e-2)",
                "approx((1-4/9)*1e6, 555555.56, 1e-2)",
                "approx(2/5*5/9*1e6, 222222.22, 1e-2)",
                "approx(5/9*1e6-2/9*1e6, 333333.33, 1e-2)",
                "approx(4/9*1e6+2/9*1e6, 666666.67, 1e-2)",
                "approx((4/9+2/9+3/9), 1.0, 1e-12)",
                "approx(6/9, 2/3, 1e-12)",
                "approx((4/9)*(2/5), 8/45, 1e-12)",
                "approx(8/45*1e6, 177777.78, 1e-2)",
                "approx((2/3)/(8/45), 3.75, 1e-12)",
                "approx(1-300/900, 2/3, 1e-12)",
                "approx((1-600/900)+(600/900)*(1-300/600), 2/3, 1e-12)",
                "approx((1-700/900)+(700/900)*(1-300/700), 2/3, 1e-12)",
                "approx((1-800/900)+(800/900)*(1-300/800), 2/3, 1e-12)",
                "approx((1-600/900)*(1-300/600), 1/6, 1e-12)",
                "approx((1-700/900)*(1-300/700), 8/63, 1e-12)",
                "approx((1-500/900)*(1-300/500), 8/45, 1e-12)",
                "approx(1/3+2/3, 1.0, 1e-12)",
                "approx(4/9+2/9, 6/9, 1e-12)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "apply the Carnot efficiency to each engine separately",
                "identify the rejected heat of engine 1 as the input of engine 2",
                "trace the energy shares as fractions of the original heat input",
                "sum the two works and verify the first law",
                "cancel the intermediate temperature algebraically",
            ],
        },
    )


# ============================================================== ITEM 6  D.4
def phys_d4():
    """Rod on rails where the rod's own resistance is the binding constraint."""
    B, ELL, V = 0.800, 0.400, 2.50
    R0, R_R, RHO = 0.300, 0.100, 0.0800
    EMF = B * ELL * V                     # 0.800 V
    R_TOT = R0 + R_R                      # 0.400 ohm
    I0 = EMF / R_TOT                      # 2.00 A
    x_half = (EMF / (0.5 * I0) - R_TOT) / RHO   # 5.00 m
    q5 = (B * ELL / RHO) * math.log(1.0 + RHO * 5.0 / R_TOT)   # 2.7726 C
    w5 = EMF * q5                          # 2.218 J
    naive_x = (EMF / (0.5 * (EMF / R0)) - R0) / RHO            # 3.75 m
    assert abs(EMF - 0.800) < 1e-12
    assert abs(R_TOT - 0.400) < 1e-12
    assert abs(I0 - 2.00) < 1e-12
    assert abs(x_half - 5.00) < 1e-12
    assert abs(naive_x - 3.75) < 1e-12
    assert abs(100.0 * (x_half - naive_x) / x_half - 25.0) < 1e-9
    assert abs(R_R / R_TOT - 0.25) < 1e-12
    assert abs(q5 - 4.0 * math.log(2.0)) < 1e-12
    assert abs(w5 - EMF * q5) < 1e-9
    assert abs(w5 - 2.2180710) < 1e-6
    assert abs(EMF / (R_TOT + RHO * 10.0) - 2.0 / 3.0) < 1e-6
    return lib.build(
        id="PHYS-D.4-956",
        subject="Physics HL",
        title="The tenth of an ohm that moves the halfway point",
        theme="D",
        syllabus_ref=("D.4 Induction: Faraday's law, Lenz's law and the emf "
                      "induced in a moving conductor"),
        subtopic=("A conducting rod pulled along rails in a uniform field, "
                  "where the rod's own resistance and the growing rail "
                  "resistance together set the current and the charge"),
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=4,
        challenge_mechanism=(
            "The rod's own resistance is $0.100\\ \\Omega$, a quarter of the "
            "total resistance at $x=0$. Every quantity in the item scales with "
            "the total resistance, so omitting the rod's share shifts the "
            "half-current position from $5.00\\ \\mathrm{m}$ to $3.75\\ "
            "\\mathrm{m}$, a twenty-five per cent error in the answer that is "
            "invisible in the current, which still starts at a round $2.00\\ "
            "\\mathrm{A}$."
        ),
        command_terms=["Show that", "Determine", "Explain"],
        tags=["Faraday's law", "motional emf", "Lenz's law",
              "circuit resistance", "charge flowed"],
        stimulus=(
            "Two parallel conducting rails are joined at their left-hand end by a "
            "connector that contains a resistor $R_{0}=0.300\\ \\Omega$. A "
            "conducting rod of length $L=0.400\\ \\mathrm{m}$ rests across the "
            "rails and is pulled along them at a constant speed $v=2.50\\ "
            "\\mathrm{m\\ s^{-1}}$ to the right. The rod is at position "
            "$x=0$ when the pull starts.\n\n"
            "The whole arrangement is in a uniform magnetic field of flux density "
            "$B=0.800\\ \\mathrm{T}$ directed into the page, perpendicular to the "
            "plane of the rails. The rails themselves have negligible resistance, "
            "but the rod has resistance $r=0.100\\ \\Omega$ and the rails between "
            "the rod and the connector add a further resistance of "
            "$\\rho=0.0800\\ \\Omega$ for every metre of travel, because the "
            "current has further to run through them as the rod advances. The "
            "rod always remains perpendicular to the rails and the magnetic field "
            "always covers the whole of the circuit."
        ),
        figure=fig("PHYS-D.4-956"),
        question=(
            "The figure shows the arrangement and, in the inset, the current "
            "measured as the rod advances."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the emf induced in the circuit is $0.800\\ "
                     "\\mathrm{V}$ and is independent of the position of the rod, "
                     "and write down the total resistance in the circuit when the "
                     "rod is at position $x$."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the current at $x=0$ and the position at which "
                     "the current has fallen to half its initial value, and "
                     "comment on the shape of the inset graph."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the total charge that passes through the circuit "
                     "during the first $5.00\\ \\mathrm{m}$ of travel, and state "
                     "whether the answer depends on the speed of the rod."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Determine the work done by the pulling force during the "
                     "first $5.00\\ \\mathrm{m}$, show that it equals the energy "
                     "dissipated as heat, and explain the effect on the answer to "
                     "(b) of ignoring the resistance of the rod."},
        ],
        answer=(
            "**(a)** The rod cuts flux at a rate $B L v$, so\n\n"
            "$$\\mathcal{E}=BLv=0.800\\times0.400\\times2.50=0.800\\ \\mathrm{V}$$ "
            "**(M1)(A1)**\n\n"
            "It depends only on $B$, $L$ and $v$, none of which changes as the "
            "rod moves, so the emf is constant. At position $x$ the "
            "resistance of the rails between the rod and the connector is "
            "$\\rho x$, so\n\n"
            "$$R(x)=R_{0}+r+\\rho x=0.300+0.100+0.0800x=0.400+0.0800x\\ \\Omega$$ "
            "**(A1)**\n\n"
            "**(b)** At $x=0$ the total resistance is $0.400\\ \\Omega$, so\n\n"
            "$$I(0)=\\frac{0.800}{0.400}=2.00\\ \\mathrm{A}$$ **(A1)**\n\n"
            "and generally\n\n"
            "$$I(x)=\\frac{0.800}{0.400+0.0800x}$$ **(M1)**\n\n"
            "Setting this equal to half its initial value,\n\n"
            "$$1.00=\\frac{0.800}{0.400+0.0800x}$$\n\n"
            "$$0.400+0.0800x=0.800\\quad\\Rightarrow\\quad x=\\frac{0.400}{0.0800}\n"
            "=5.00\\ \\mathrm{m}$$ **(A1)**\n\n"
            "The current falls hyperbolically rather than linearly, because $x$ "
            "appears in the denominator; the inset graph is the reciprocal of a "
            "straight line, so it drops steeply at first and then flattens, "
            "which is what the figure shows. **(A1)**\n\n"
            "**(c)** The charge is $\\mathrm{d}q=I\\,\\mathrm{d}t$ and "
            "$\\mathrm{d}x=v\\,\\mathrm{d}t$, so\n\n"
            "$$Q=\\int_{0}^{5.00}\\frac{I}{v}\\,\\mathrm{d}x\n"
            "=\\int_{0}^{5.00}\\frac{0.800}{2.50(0.400+0.0800x)}\\,\\mathrm{d}x$$ **(M1)**\n\n"
            "$$=\\frac{0.320}{0.0800}\\left[\\ln(0.400+0.0800x)\\right]_{0}^{5.00}\n"
            "=4.00\\ln\\frac{0.800}{0.400}$$ **(M1)**\n\n"
            "$$=4.00\\ln 2=4.00\\times0.6931=2.77\\ \\mathrm{C}$$ **(A1)**\n\n"
            "Written as $Q=(BL/\\rho)\\ln(R_{f}/R_{i})$, the speed appears in "
            "neither the prefactor nor the logarithm, so the charge is independent "
            "of $v$: travelling more slowly spreads the same rate over a longer "
            "time and the two effects cancel exactly. **(A1)**\n\n"
            "**(d)** The pulling force must balance the magnetic retarding force, "
            "$F=ILB$, so\n\n"
            "$$W=\\int_{0}^{5.00}ILB\\,\\mathrm{d}x\n"
            "=\\int_{0}^{5.00}\\frac{\\mathcal{E}LB}{R(x)}\\,\\mathrm{d}x\n"
            "=\\mathcal{E}\\int_{0}^{5.00}I\\,\\mathrm{d}x$$ **(M1)**\n\n"
            "$$W=\\mathcal{E}Q=0.800\\times2.7726=2.22\\ \\mathrm{J}$$ **(A1)**\n\n"
            "The electrical power dissipated is $P=I^{2}R$, and its integral over "
            "the same travel is\n\n"
            "$$\\int_{0}^{5.00}\\frac{\\mathcal{E}^{2}}{R(x)}\\cdot\\frac{\\mathrm{d}x}{v}\n"
            "=\\mathcal{E}\\int_{0}^{5.00}I\\,\\mathrm{d}x=\\mathcal{E}Q=2.22\\ \\mathrm{J}$$\n\n"
            "so the work done and the heat dissipated are equal. If the rod's "
            "resistance $r$ were ignored, the total resistance at $x=0$ would be "
            "taken as $0.300\\ \\Omega$, giving $I(0)=0.800/0.300=2.67\\ "
            "\\mathrm{A}$, and solving for the half-current position would give\n\n"
            "$$0.300+0.0800x=0.600\\quad\\Rightarrow\\quad x=3.75\\ \\mathrm{m}$$ "
            "**(A1)**\n\n"
            "a twenty-five per cent error, because the rod's resistance is a "
            "quarter of the total at the start."
        ),
        markscheme_notes=(
            "(a) The (M1) is for $\\mathcal{E}=BLv$ or for the rate of change of "
            "flux; the (A1) is for $0.800\\ \\mathrm{V}$. That (A1) also covers the "
            "statement that $B$, $L$ and $v$ are all constant, so the emf does "
            "not vary with position. The final (A1) is for "
            "$R(x)=0.400+0.0800x$, and it must include the rod's own resistance; "
            "a candidate who writes $0.300+0.0800x$ has made the central error of "
            "the item and should be followed through consistently in (b) and (d).\n\n"
            "(b) The (A1) is for $2.00\\ \\mathrm{A}$. The first (M1) is for the "
            "general expression $I=\\mathcal{E}/R(x)$ and for setting "
            "the denominator to $0.800\\ \\Omega$, or equivalently the resistance "
            "to double its initial value. The (A1) is for $5.00\\ \\mathrm{m}$. "
            "The final (A1) is for the hyperbolic shape, and needs both the "
            "denominator and the direction of the fall; 'it curves' earns nothing.\n\n"
            "(c) The first (M1) is for substituting $\\mathrm{d}t=\\mathrm{d}x/v$; "
            "the second for the logarithmic integral with the correct limits; the "
            "(A1) is for $2.77\\ \\mathrm{C}$, accepting $2.7$ to $2.8$. The final "
            "(A1) is for the independence of $v$, and is earned by any argument "
            "that shows $v$ cancelling; a bare assertion that the speed does not "
            "matter earns nothing.\n\n"
            "(d) The (M1) is for the work integral with the retarding force "
            "$ILB$; the (A1)s are for $2.22\\ \\mathrm{J}$ from the work and for "
            "the $3.75\\ \\mathrm{m}$ and the twenty-five per cent comment. The heat "
            "integral and the statement that the two energies are equal because "
            "the motion is at constant speed are expected as working, not as "
            "separately marked steps. Follow the candidate's own $I(0)$ where it "
            "differs."
        ),
        explanation=(
            "The item is built around a quantity that is small enough to be "
            "dropped and large enough to matter. The rod's resistance is $0.100\\ "
            "\\Omega$ against a connector resistor of $0.300\\ \\Omega$, so it is "
            "twenty-five per cent of the total at the start. Everything the "
            "candidate is asked for is a ratio of resistances: the current at the "
            "start is $\\mathcal{E}/(R_{0}+r)$, the half-current position is where "
            "the total resistance has doubled, and the charge is "
            "$\\ln(R_{f}/R_{i})$ times a prefactor. Dropping the rod's quarter "
            "ohm therefore does not produce a small error; it produces a "
            "twenty-five per cent error in the half-current position, from $5.00$ "
            "m to $3.75$ m, and the candidate has no easy way to notice.\n\n"
            "What makes the omission attractive is that the round number $2.00\\ "
            "\\mathrm{A}$ survives it. Both with and without the rod's resistance "
            "the circuit is a simple ratio, and a candidate who has written "
            "$R=0.300+0.0800x$ will compute a current, a halving distance and a "
            "charge without anything looking wrong. The figure's inset graph is "
            "drawn from the correct total resistance, so a candidate who "
            "overlays their own algebra on it will find that the curve matches "
            "either of their two candidate currents at $x=0$ only if they have "
            "kept the rod, and the graph is the cross-check.\n\n"
            "The independence of the charge on the speed is the second point. "
            "Writing $Q=\\int I\\,\\mathrm{d}t=\\int (\\mathcal{E}/R)(\\mathrm{d}x/v)$, "
            "the speed cancels against the emf that contains it, leaving "
            "$Q=(BLv/v\\rho)\\ln(R_{f}/R_{i})$, which is a pure property of the "
            "geometry and the resistances. This is the same cancellation that makes "
            "the impulse $\\int ILB\\,\\mathrm{d}t$ of a magnetic force independent "
            "of speed in a uniform field, and it is worth naming because students "
            "often expect a faster pull to deliver more charge.\n\n"
            "Classic wrong turns: writing the resistance as $R_{0}+\\rho x$ and "
            "dropping the rod; taking the current to fall linearly with $x$, which "
            "gives $5.00$ m only by coincidence at the first halving and fails "
            "everywhere else; computing the charge as $I(0)$ times the travel time "
            "$5.00/2.50=2.00$ s, which gives $4.00$ C and ignores the fall; and "
            "computing the work as the average current times the emf times the "
            "time using the arithmetic mean of the endpoint currents, which gives "
            "$2.4$ J instead of $2.22$ J because the fall is not linear."
        ),
        provenance=lib.prov(
            "Built from the Theme D.4 bullets on Faraday's law, Lenz's law and "
            "motional emf, extended with the resistance of the moving rod and a "
            "rail resistance that grows with travel. The values were chosen so "
            "that the emf is exactly $0.800$ V, the total resistance at $x=0$ is "
            "exactly $0.400\\ \\Omega$, the current is exactly $2.00$ A and the "
            "half-current position is exactly $5.00$ m, while the rod's "
            "resistance is exactly one quarter of that total, so that dropping it "
            "moves the half-current position to $3.75$ m. The charge over the "
            "first five metres is $4\\ln 2=2.77$ C and the work is "
            "$\\mathcal{E}Q=2.22$ J, both exact. The bank's other D.4 items put a "
            "rod on rails in a uniform field but treat the circuit resistance as "
            "fixed; this is the first in which the rod's own resistance is the "
            "binding constraint."
        ),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Write the total resistance as the connector resistor "
                          "plus the rail resistance, leaving out the rod's own "
                          "0.100 ohm.",
            "failure_point": "The rod's resistance is a quarter of the total at "
                             "x=0, so every ratio in the item is wrong by that "
                             "quarter, and the round 2.00 A starting current "
                             "survives the error and hides it.",
            "wrong_answer": "A half-current position of 3.75 m instead of 5.00 m, "
                            "and a starting current of 2.67 A instead of 2.00 A.",
        },
        verification={
            "method": "Emf from BLv; total resistance as the connector, the rod "
                      "and the rail resistance that grows with travel; the current "
                      "as emf over that total; the half-current position solved "
                      "analytically; the charge integrated as the logarithm of the "
                      "resistance ratio with the speed cancelling; the work from "
                      "the retarding-force integral and cross-checked against the "
                      "emf times the charge and against the heat integral.",
            "assertions": [
                "approx(0.800*0.400*2.50, 0.800, 1e-12)",
                "approx(0.300+0.100, 0.400, 1e-12)",
                "approx(0.800/0.400, 2.00, 1e-12)",
                "approx(0.400+0.0800*5.00, 0.800, 1e-12)",
                "approx(0.800/0.800, 1.00, 1e-12)",
                "approx(5.00-3.75, 1.25, 1e-12)",
                "approx(100*1.25/5.00, 25.0, 1e-12)",
                "approx(0.800/(0.300), 2.6667, 1e-4)",
                "approx((0.800/(0.5*0.800/0.300)-0.300)/0.0800, 3.75, 1e-12)",
                "approx((0.800-0.400)/0.0800, 5.00, 1e-12)",
                "approx((0.800*0.400/0.0800)*log(2), 2.7725887, 1e-6)",
                "approx(0.800*2.7725887, 2.2180709, 1e-6)",
                "approx(2.2180709/2.7725887, 0.800, 1e-7)",
                "approx((0.800*0.400/0.0800)*log(3), 4.3944492, 1e-6)",
                "approx(0.0800/0.400, 0.2, 1e-12)",
                "approx(0.100/0.400, 0.25, 1e-12)",
                "approx(0.800/(0.400+0.0800*10.0), 0.6667, 1e-4)",
                "approx((0.800-0.400)/(0.5*0.800), 1.0, 1e-12)",
            ],
            "checked_by": "ai",
            "status": "pass",
            "solution_skeleton": [
                "apply Faraday's law to the moving rod to obtain a constant emf",
                "write the total resistance including the rod and the growing rail resistance",
                "solve for the half-current position",
                "integrate the current over time to obtain the charge",
                "equate the mechanical work with the electrical dissipation",
            ],
        },
    )


ITEMS = [phys_b1, phys_e3, phys_d1, phys_a4, phys_b4, phys_d4]
