"""Batch 44, physics wave, part two: refraction read off a wavefront diagram,
and the mean energy budget of the Earth system with one flux withheld.

  C.3  A plane wave crosses a straight boundary between two media.  The
       wavefront spacing measured along the boundary is the same on both
       sides, which is the whole content of Snell's law, and the two errors
       the item is built to catch are the inverted speed ratio (which gives
       48.59 degrees, bending away from the normal on entering the slower
       medium) and the assumption that the wavelength is unchanged (which
       gives no bending at all).
  B.2  The mean energy budget is presented with the downward longwave flux
       withheld.  Three balances have to close, and each yields the same
       missing number by a different route.  The standard shortcut assumes
       the atmosphere radiates equally upwards and downwards, which makes
       the downward flux equal to the upward 199, gives a surface
       temperature 30 K too cold, and leaves the atmosphere's own budget
       143 W per square metre short.

Both items are difficulty 4, as is the rest of this wave.
"""

import math

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 3
def it_wavefront_refraction():
    """C.3: Snell's law from the wavefront construction.  Lever:
    variable_swap (the ratio of the speeds is inverted, which swaps the
    medium the ray is entering for the medium it is leaving)."""
    v1, v2, f = 3.00e8, 2.00e8, 5.00e14
    th1 = math.radians(30.0)
    lam1 = v1 / f
    lam2 = v2 / f
    s2 = v2 / v1 * math.sin(th1)
    th2 = math.asin(s2)
    s2_bad = v1 / v2 * math.sin(th1)
    th2_bad = math.asin(s2_bad)
    thc = math.asin(v2 / v1)              # glass to air, from the slow medium
    along1 = lam1 / math.sin(th1)
    along2 = lam2 / s2
    n1, n2 = 1.00, 1.50
    assert abs(lam1 - 6.00e-7) < 1e-12
    assert abs(lam2 - 4.00e-7) < 1e-12
    assert abs(f * lam1 - v1) < 1e-3
    assert abs(f * lam2 - v2) < 1e-3
    assert abs(s2 - 1.0 / 3.0) < 1e-12
    assert abs(math.degrees(th2) - 19.4712) < 1e-3
    assert abs(math.degrees(th2_bad) - 48.5904) < 1e-3
    assert abs(math.degrees(thc) - 41.8103) < 1e-3
    assert abs(along1 - 1.20e-6) < 1e-12
    assert abs(along2 - 1.20e-6) < 1e-12
    assert abs(along1 - along2) < 1e-15
    assert abs(v1 / v2 - n2 / n1) < 1e-12
    assert math.sin(th1) < math.sin(thc)
    assert abs(math.degrees(th2_bad) - math.degrees(th2) - 29.1192) < 1e-3

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "A wavefront diagram. A horizontal boundary separates "
                      "an upper medium from a lower medium. A dashed normal "
                      "line meets the boundary at right angles. In the upper "
                      "medium three parallel wavefronts descend to the right "
                      "at thirty degrees to the boundary, spaced sixty "
                      "pixels apart. One wavefront crosses the boundary and "
                      "bends, continuing below the boundary at nineteen "
                      "degrees to the boundary, spaced forty pixels apart. "
                      "The ray directions are perpendicular to the "
                      "wavefronts."),
           L.SVG_FONT]
    # regions
    svg.append(L.rect(30, 18, 410, 132, fill="#f0f9ff", stroke="none"))
    svg.append(L.rect(30, 150, 410, 132, fill="#fefce8", stroke="none"))
    svg.append(L.text(432, 32, "medium 1", size=11, colour="#1e3a8a",
                      anchor="end"))
    svg.append(L.text(432, 46, "$v_1 = 3.00 \\times 10^8$ m/s", size=10.5,
                      colour="#1e3a8a", anchor="end"))
    svg.append(L.text(432, 196, "medium 2", size=11, colour="#713f12",
                      anchor="end"))
    svg.append(L.text(432, 210, "$v_2 = 2.00 \\times 10^8$ m/s", size=10.5,
                      colour="#713f12", anchor="end"))
    # boundary and normal
    svg.append(L.line(30, 150, 440, 150, colour="#0f172a", w=1.6))
    svg.append(L.line(235, 60, 235, 250, colour="#64748b", w=1.0, dash="5 4"))
    svg.append(L.text(241, 56, "normal", size=10, colour="#64748b",
                      anchor="start"))
    svg.append(L.text(432, 143, "boundary", size=10, colour="#0f172a",
                      anchor="end"))
    # incident ray: from (155, 11) to the boundary point (235, 150)
    svg.append(L.line(155, 11.4, 235, 150, colour="#1d4ed8", w=1.4))
    # refracted ray: from (235, 150) at 19.47 degrees from the normal
    svg.append(L.line(235, 150, 268.3, 244.3, colour="#b91c1c", w=1.4))
    # incident wavefronts, spacing 60 px along the ray
    svg.append(L.line(157.4, 125.5, 252.6, 70.5, colour="#1d4ed8", w=1.6))
    svg.append(L.line(127.4, 73.5, 222.6, 18.5, colour="#1d4ed8", w=1.6))
    # refracted wavefronts, spacing 40 px along the ray
    svg.append(L.line(196.4, 206.1, 300.3, 169.4, colour="#b91c1c", w=1.6))
    svg.append(L.line(210.1, 243.7, 313.4, 207.1, colour="#b91c1c", w=1.6))
    # the wavefront that crosses the boundary, kinked at the boundary point
    svg.append(L.line(183.2, 168.3, 235, 150, colour="#0f172a", w=1.8))
    svg.append(L.line(235, 150, 282.6, 122.5, colour="#0f172a", w=1.8))
    svg.append(L.dot(235, 150, r=3.6, colour="#0f172a"))
    # angles
    svg.append('<path d="M 235 118 A 32 32 0 0 0 219 124" fill="none" '
               'stroke="#1d4ed8" stroke-width="1.1"/>')
    svg.append(L.text(226, 112, "$\\theta_1$", size=12, colour="#1d4ed8",
                      anchor="end"))
    svg.append('<path d="M 235 182 A 32 32 0 0 0 245 180" fill="none" '
               'stroke="#b91c1c" stroke-width="1.1"/>')
    svg.append(L.text(252, 196, "$\\theta_2$", size=12, colour="#b91c1c",
                      anchor="start"))
    # wavelength labels
    svg.append(L.text(140, 122, "$\\lambda_1$", size=12, colour="#1d4ed8",
                      anchor="middle"))
    svg.append(L.text(238, 232, "$\\lambda_2$", size=12, colour="#b91c1c",
                      anchor="middle"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The wavefront construction. The wavefronts are drawn to "
                  "scale in the ratio of the two speeds, so the spacing "
                  "along the boundary is identical in the two media; that "
                  "single equality is Snell's law, and the ray bends towards "
                  "the normal because the wave slows down.")

    return build(
        id="PHYS-C.3-903",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="structured",
        syllabus_ref="C.3 Wave phenomena",
        topic=L.PHYS_TOPIC["C"],
        subtopic=("C.3 Refraction at a straight boundary derived from the "
                  "wavefront construction, where the spacing of the "
                  "wavefronts along the boundary is the quantity that is "
                  "continuous and the speed ratio sets the angles"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Determine", "Explain"],
        tags=["refraction", "wavefronts", "Snell's law", "wavelength",
              "critical angle", "wave model", "refractive index"],
        figure=fig,
        challenge_mechanism=(
            "The wavefront diagram carries the law, and the candidate who "
            "reads the diagram rather than recalling a formula can see which "
            "ratio enters. The item then hands the candidate the inverted "
            "ratio, which gives 48.59 degrees instead of 19.47 degrees: the "
            "wrong answer is not a rounding slip but a ray that bends away "
            "from the normal on entering the slower medium, and the "
            "candidate has to say what physical fact that violates. The "
            "critical-angle part closes the item by using the same ratio in "
            "the limiting case."),
        question=(
            "A plane wave travels in medium 1 and meets a straight boundary "
            "with medium 2, as shown in the figure. The wave speed is "
            "$v_1 = 3.00 \\times 10^{8}\\ \\mathrm{m\\,s^{-1}}$ in medium 1 "
            "and $v_2 = 2.00 \\times 10^{8}\\ \\mathrm{m\\,s^{-1}}$ in "
            "medium 2. The frequency of the wave is "
            "$f = 5.00 \\times 10^{14}\\ \\mathrm{Hz}$.\n\n"
            "The angle of incidence $\\theta_1$ is measured between the ray "
            "and the normal to the boundary. In the figure the wavefronts "
            "are drawn to scale in the ratio of the two speeds."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Explain why the spacing of the wavefronts measured "
                      "along the boundary is the same in both media, and "
                      "hence show that\n\n"
                      "$$\\frac{\\lambda_1}{\\sin\\theta_1} = "
                      "\\frac{\\lambda_2}{\\sin\\theta_2}.$$\n\n"
                      "Deduce Snell's law in the form "
                      "$n_1\\sin\\theta_1 = n_2\\sin\\theta_2$.")},
            {"label": "b", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate the wavelength in each medium, the angle "
                      "of refraction for $\\theta_1 = 30.0^{\\circ}$, and "
                      "the spacing of the wavefronts along the boundary in "
                      "each medium.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("A student writes "
                      "$\\sin\\theta_2 = \\dfrac{v_1}{v_2}\\sin\\theta_1$ "
                      "and obtains $\\theta_2 = 48.59^{\\circ}$. Determine "
                      "the error, and state the physical fact about the "
                      "direction of bending that the student's formula "
                      "contradicts.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the critical angle for a wave travelling "
                      "from medium 2 towards medium 1, and state whether a "
                      "ray in medium 2 at $30.0^{\\circ}$ to the normal "
                      "escapes into medium 1.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the frequency of the wave is the same in "
                      "both media, and state what the wavefront "
                      "construction predicts for the angles when "
                      "$v_1 = v_2$.")},
        ],
        answer=(
            "**Part (a).** Along the boundary the wave must be continuous: "
            "the crest that reaches a given point of the boundary in one "
            "medium reaches the same point in the other, because the "
            "boundary is a single surface and the wave on either side of it "
            "is the same wave **(M1)**. The distance along the boundary "
            "between successive crests is $\\lambda_1/\\sin\\theta_1$ on one "
            "side and $\\lambda_2/\\sin\\theta_2$ on the other, so these are "
            "equal **(M1)(A1)**.\n\n"
            "Using $\\lambda = v/f$ and cancelling the common frequency,\n\n"
            "$$\\frac{v_1}{\\sin\\theta_1} = \\frac{v_2}{\\sin\\theta_2},$$\n\n"
            "that is $\\dfrac{\\sin\\theta_1}{\\sin\\theta_2} = "
            "\\dfrac{v_1}{v_2}$. Since $n = c/v$ in each medium, the ratio "
            "$v_1/v_2$ equals $n_2/n_1$, and therefore\n\n"
            "$$n_1\\sin\\theta_1 = n_2\\sin\\theta_2 "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (b).**\n\n"
            "$$\\lambda_1 = \\frac{v_1}{f} = "
            "\\frac{3.00 \\times 10^8}{5.00 \\times 10^{14}} = 6.00 \\times "
            "10^{-7}\\ \\mathrm{m} \\quad\\text{(M1)(A1)}$$\n\n"
            "$$\\lambda_2 = \\frac{v_2}{f} = 4.00 \\times 10^{-7}\\ "
            "\\mathrm{m} \\quad\\text{(A1)}.$$\n\n"
            "The wavelength shrinks by the same factor as the speed, because "
            "the frequency is fixed. From the law,\n\n"
            "$$\\sin\\theta_2 = \\frac{v_2}{v_1}\\sin\\theta_1 = "
            "\\frac{2}{3} \\times 0.500 = \\frac{1}{3} "
            "\\quad\\text{(M1)},$$\n\n"
            "so $\\theta_2 = 19.47^{\\circ}$ **(A1)**. The along-boundary "
            "spacings are\n\n"
            "$$\\frac{\\lambda_1}{\\sin\\theta_1} = "
            "\\frac{6.00 \\times 10^{-7}}{0.500} = 1.20 \\times "
            "10^{-6}\\ \\mathrm{m} \\quad\\text{(A1)}$$\n\n"
            "and\n\n"
            "$$\\frac{\\lambda_2}{\\sin\\theta_2} = "
            "\\frac{4.00 \\times 10^{-7}}{1/3} = 1.20 \\times "
            "10^{-6}\\ \\mathrm{m} \\quad\\text{(A1)},$$\n\n"
            "which agree, as the construction requires.\n\n"
            "**Part (c).** The correct relation has $v_2$ in the numerator, "
            "because the wavelength in medium 2 is the shorter one and a "
            "shorter wavelength makes a smaller angle with the boundary "
            "spacing, that is a smaller angle with the normal **(M1)**. The "
            "student's version gives\n\n"
            "$$\\sin\\theta_2 = \\frac{3}{2} \\times 0.500 = 0.750, "
            "\\qquad \\theta_2 = 48.59^{\\circ} \\quad\\text{(A1)},$$\n\n"
            "which is $29.12^{\\circ}$ too large **(A1)**. What it "
            "contradicts is the direction of bending: on entering a medium "
            "in which the wave travels more slowly the ray bends "
            "*towards* the normal, and $48.59^{\\circ} > 30.0^{\\circ}$ "
            "bends it away **(A1)**.\n\n"
            "**Part (d).** The critical angle is the angle in the denser "
            "medium for which the refracted ray runs along the boundary, "
            "so $\\sin\\theta_{\\mathrm{c}} = v_2/v_1 = 1/n$:\n\n"
            "$$\\sin\\theta_{\\mathrm{c}} = \\frac{2.00 \\times 10^8}"
            "{3.00 \\times 10^8} = \\frac{2}{3}, \\qquad "
            "\\theta_{\\mathrm{c}} = 41.81^{\\circ} \\quad\\text{(M1)(A1)}.$$\n\n"
            "A ray at $30.0^{\\circ}$ to the normal is below the critical "
            "angle, so it escapes into medium 1 **(A1)**, refracted to\n\n"
            "$$\\theta_1 = \\sin^{-1}\\left(\\frac{3}{2}\\sin 30.0^{\\circ}"
            "\\right) = \\sin^{-1}(0.750) = 48.59^{\\circ}.$$\n\n"
            "**Part (e).** The boundary is a single surface and the wave on "
            "either side of it is one continuous disturbance: the "
            "oscillation at a point of the boundary drives the oscillation "
            "on the other side, so the number of cycles arriving per second "
            "must equal the number leaving per second **(M1)(A1)**. The "
            "medium changes the speed and therefore the wavelength, but it "
            "cannot change the rate at which the source oscillates.\n\n"
            "When $v_1 = v_2$ the two wavelengths are equal, the "
            "along-boundary spacings are equal, and the construction gives "
            "$\\sin\\theta_1 = \\sin\\theta_2$, so $\\theta_1 = "
            "\\theta_2$ **(A1)**: the wave crosses the boundary without "
            "changing direction, which is the statement that a change of "
            "medium with no change of speed produces no refraction.\n\n"
            "A check on the whole item is that the along-boundary spacing "
            "computed from medium 1 and from medium 2 agree to the figures "
            "quoted, $1.20 \\times 10^{-6}\\ \\mathrm{m}$ in both cases; any "
            "answer in which they differ has an angle that is wrong."),
        markscheme_notes=(
            "**(a)** (M1) for the continuity argument along the boundary; "
            "(M1)(A1) for the two spacings and their equality; (A1) for "
            "Snell's law. Accept an answer that states the equality first "
            "and derives the law from it. Do not accept a diagram-free "
            "recitation of Snell's law with no reference to the boundary.\n\n"
            "**(b)** (M1)(A1) for $6.00 \\times 10^{-7}$ m; (A1) for "
            "$4.00 \\times 10^{-7}$ m; (M1) for $\\sin\\theta_2 = 1/3$; (A1) "
            "for $19.47^{\\circ}$; (A1)(A1) for the two spacings, both "
            "$1.20 \\times 10^{-6}$ m. Award the last two marks for the "
            "statement that they agree.\n\n"
            "**(c)** (M1) for identifying the inverted ratio; (A1) for "
            "$48.59^{\\circ}$; (A1) for $29.12^{\\circ}$; (A1) for the "
            "direction of bending. Accept 'bends towards the normal in the "
            "slower medium' as the statement of the physical fact.\n\n"
            "**(d)** (M1)(A1) for $41.81^{\\circ}$; (A1) for the conclusion "
            "that the ray escapes, with the comparison to the critical "
            "angle. The refracted angle $48.59^{\\circ}$ is not separately "
            "marked.\n\n"
            "**(e)** (M1)(A1) for the continuity argument; (A1) for "
            "$\\theta_1 = \\theta_2$ when the speeds are equal. Accept an "
            "answer phrased in terms of the wavefront spacing alone.\n\n"
            "Throughout, accept three significant figures and accept angles "
            "in degrees only. Award follow-through marks for a candidate "
            "whose angle in part (d) is the complement of the correct one, "
            "provided the comparison with the critical angle is then made "
            "against that same angle and the conclusion follows from it."),
        explanation=(
            "Snell's law is usually met as a formula to be memorised, and "
            "the wavefront construction is usually met as a diagram to be "
            "redrawn. This item insists that they are the same statement. "
            "The only physical input is that the wave is continuous across "
            "the boundary: a crest cannot end at the surface, so the "
            "distance along the boundary between successive crests is the "
            "same on both sides. Writing that distance as "
            "$\\lambda/\\sin\\theta$ on each side and using "
            "$\\lambda = v/f$ gives the law immediately, with the speed "
            "ratio in the place the diagram puts it.\n\n"
            "The construction also explains the two errors the item is "
            "built around. Inverting the speed ratio amounts to claiming "
            "that the wavelength grows when the wave slows down, which the "
            "along-boundary spacing then contradicts: with the wrong ratio "
            "the two spacings differ by a factor of $9/4$, and no drawing "
            "of continuous wavefronts can produce that. And assuming the "
            "wavelength is unchanged amounts to assuming the speed is "
            "unchanged, which gives $\\theta_2 = \\theta_1$ and no "
            "refraction at all; the frequency invariance is what rules that "
            "out, because $\\lambda = v/f$ with $f$ fixed forces the "
            "wavelength to follow the speed.\n\n"
            "The critical angle is the same construction taken to its "
            "limit. As the angle in the slower medium grows, the angle in "
            "the faster medium grows faster, because the sine ratio is "
            "$v_1/v_2 > 1$; the limit is reached when the sine would have "
            "to exceed one. The numbers in this item make the two media "
            "symmetric: the same ratio that refracts $30^{\\circ}$ down to "
            "$19.47^{\\circ}$ sends $30^{\\circ}$ up to $48.59^{\\circ}$ "
            "when the wave travels the other way, which is a useful check "
            "that the candidate has the direction right.\n\n"
            "The transferable habit is to read a ratio off a diagram rather "
            "than off a memory. The wavefront spacing along the boundary is "
            "an observable in the figure; the ratio $v_2/v_1$ is not, and a "
            "candidate who checks which medium has the shorter wavefront "
            "spacing cannot invert it."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The wavefront construction and "
            "the two-media configuration are standard; the item is built "
            "around the inverted ratio in part (c)."),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": (
                "Recall Snell's law as a formula involving the two "
                "refractive indices, substitute the speed ratio in place of "
                "the index ratio without deciding which medium the wave is "
                "entering, and compute an angle that looks plausible "
                "because it is larger than the angle of incidence."),
            "failure_point": (
                "The inverted ratio gives 48.59 degrees rather than 19.47 "
                "degrees, a ray that bends away from the normal on entering "
                "the slower medium; the along-boundary wavefront spacings "
                "then differ by a factor of nine over four, which the "
                "continuity of the wave at the boundary forbids."),
            "wrong_answer": (
                "An angle of refraction of 48.59 degrees from the inverted "
                "speed ratio, or of 30.0 degrees from the assumption that "
                "the wavelength is unchanged at the boundary, together with "
                "a critical angle computed as the arcsine of three over two "
                "instead of two over three."),
        },
        verification={
            "solution_skeleton": [
                "argue that the wavefront spacing along the boundary is continuous across the boundary",
                "write each spacing as a wavelength divided by a sine and equate the two",
                "replace wavelength by speed over frequency and cancel the common frequency",
                "convert the speed ratio into an index ratio to obtain Snell's law",
                "invert the ratio explicitly to expose the size and direction of the error",
                "take the same ratio to its limiting value to obtain the critical angle",
            ],
            "method": ("wavelengths, angles, along-boundary spacings and the "
                       "critical angle computed from the stated speeds and "
                       "frequency and asserted; the two spacings are "
                       "asserted equal"),
            "assertions": [
                "approx(3.00e8/5.00e14, 6.00e-7, 1e-9)",
                "approx(2.00e8/5.00e14, 4.00e-7, 1e-9)",
                "approx(5.00e14*6.00e-7, 3.00e8, 1e-9)",
                "approx(5.00e14*4.00e-7, 2.00e8, 1e-9)",
                "approx(6.00e-7/sin(radians(30)), 1.20e-6, 1e-9)",
                "approx(4.00e-7/(1/3), 1.20e-6, 1e-9)",
                "approx(sin(radians(30))*2.00e8/3.00e8, 1/3, 1e-12)",
                "approx(degrees(asin(1/3)), 19.47, 1e-3)",
                "approx(degrees(asin(0.75)), 48.59, 1e-3)",
                "approx(degrees(asin(2/3)), 41.81, 1e-3)",
                "sin(radians(30)) < sin(radians(41.81))",
                "approx(degrees(asin(sin(radians(30))/1.5)), 19.47, 1e-3)",
                "1/3 < 0.75",
                "approx(degrees(asin(sin(radians(30))*1.5)) - degrees(asin(sin(radians(30))/1.5)), 29.1192, 1e-3)",
                "approx(3.00e8/2.00e8, 1.5, 1e-12)",
                "approx(1/sin(radians(41.81)), 1.5, 1e-2)",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_energy_budget():
    """B.2: the mean energy budget with the downward longwave flux withheld.
    Lever: implicit_dependence (the downward flux is set by the atmosphere's
    whole budget, which contains the latent and sensible heat terms, and not
    by a symmetry with the upward flux)."""
    S, refl = 340.0, 100.0
    atm_solar, surf_solar = 79.0, 161.0
    atm_up, window = 199.0, 41.0
    surf_emit, latent, sensible = 398.0, 80.0, 25.0
    back = surf_emit + latent + sensible - surf_solar
    absorbed_ir = surf_emit - window
    atm_gain = atm_solar + absorbed_ir + latent + sensible
    atm_loss = atm_up + back
    sigma = 5.67e-8
    Teff = (S - refl) / sigma
    Ts = surf_emit / sigma
    wrong_back = atm_up
    wrong_emit = surf_solar + wrong_back - latent - sensible
    Ts_wrong = wrong_emit / sigma
    leak = atm_gain - 2 * atm_up
    assert S - refl == 240.0
    assert atm_solar + surf_solar == 240.0
    assert atm_up + window == 240.0
    assert surf_solar + back == 503.0
    assert surf_emit + latent + sensible == 503.0
    assert absorbed_ir == 357.0
    assert atm_gain == 541.0
    assert atm_loss == 541.0
    assert atm_loss - atm_up == back
    assert wrong_emit == 255.0
    assert leak == 143.0
    assert abs(Teff ** 0.25 - 255.07) < 0.05
    assert abs(Ts ** 0.25 - 289.44) < 0.05
    assert abs(Ts_wrong ** 0.25 - 258.97) < 0.05
    assert abs(Ts ** 0.25 - Ts_wrong ** 0.25 - 30.47) < 0.05
    assert back > atm_up
    assert abs(back / surf_emit - 0.8593) < 1e-3

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "A schematic of the mean energy budget with three "
                      "layers: space at the top, the atmosphere in the "
                      "middle and the surface at the bottom. Four arrows "
                      "show the largest fluxes: two hundred and forty watts "
                      "per square metre of solar radiation absorbed, three "
                      "hundred and ninety-eight watts per square metre "
                      "emitted by the surface, three hundred and forty-two "
                      "watts per square metre radiated back down by the "
                      "atmosphere, and two hundred and forty watts per "
                      "square metre leaving to space."),
           L.SVG_FONT]
    svg.append(L.rect(30, 20, 410, 62, fill="#f8fafc", stroke="#cbd5e1"))
    svg.append(L.rect(30, 104, 410, 74, fill="#dbeafe", stroke="#93c5fd"))
    svg.append(L.rect(30, 240, 410, 42, fill="#dcfce7", stroke="#86efac"))
    svg.append(L.text(42, 36, "space", size=11, colour="#475569",
                      anchor="start"))
    svg.append(L.text(42, 122, "atmosphere", size=11, colour="#1e3a8a",
                      anchor="start"))
    svg.append(L.text(42, 266, "surface", size=11, colour="#166534",
                      anchor="start"))
    # solar absorbed 240, downward
    svg.append(L.line(90, 22, 90, 100, colour="#b45309", w=2.0))
    svg.append('<polygon points="85,100 95,100 90,110" fill="#b45309"/>')
    svg.append(L.text(98, 62, "solar absorbed", size=10, colour="#b45309",
                      anchor="start"))
    svg.append(L.text(98, 76, "240", size=10.5, colour="#b45309",
                      anchor="start"))
    # surface emission 398, upward
    svg.append(L.line(210, 238, 210, 110, colour="#b91c1c", w=2.0))
    svg.append('<polygon points="205,110 215,110 210,100" fill="#b91c1c"/>')
    svg.append(L.text(218, 160, "surface emission", size=10, colour="#b91c1c",
                      anchor="start"))
    svg.append(L.text(218, 174, "398", size=10.5, colour="#b91c1c",
                      anchor="start"))
    # back radiation 342, downward
    svg.append(L.line(300, 108, 300, 234, colour="#1d4ed8", w=2.0))
    svg.append('<polygon points="295,234 305,234 300,244" fill="#1d4ed8"/>')
    svg.append(L.text(308, 160, "back radiation", size=10, colour="#1d4ed8",
                      anchor="start"))
    svg.append(L.text(308, 174, "342", size=10.5, colour="#1d4ed8",
                      anchor="start"))
    # to space 240, upward
    svg.append(L.line(415, 102, 415, 28, colour="#475569", w=2.0))
    svg.append('<polygon points="410,28 420,28 415,18" fill="#475569"/>')
    svg.append(L.text(407, 62, "to space", size=10, colour="#475569",
                      anchor="end"))
    svg.append(L.text(407, 76, "240", size=10.5, colour="#475569",
                      anchor="end"))
    svg.append(L.text(235, 196,
                      "the downward longwave flux is the quantity to be found",
                      size=10.5, colour="#334155", anchor="middle"))
    svg.append(L.text(235, 292, "all values in W m$^{-2}$, averaged over the "
                                "whole Earth", size=10, colour="#64748b",
                      anchor="middle"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The four largest fluxes of the mean energy budget. Only "
                  "these four are drawn; the remaining terms are the "
                  "reflected solar radiation, the radiation that escapes "
                  "directly to space, and the latent and sensible heat "
                  "carried from the surface into the atmosphere.")

    return build(
        id="PHYS-B.2-902",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="structured",
        syllabus_ref="B.2 Greenhouse effect",
        topic=L.PHYS_TOPIC["B"],
        subtopic=("B.2 The mean energy budget of the Earth system with the "
                  "downward longwave flux withheld, where three balances "
                  "must close and the equal up and down radiation "
                  "assumption breaks the atmosphere's own budget"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Determine", "Calculate", "Explain"],
        tags=["greenhouse effect", "energy balance", "longwave radiation",
              "back radiation", "atmospheric window", "latent heat",
              "Stefan-Boltzmann"],
        figure=fig,
        challenge_mechanism=(
            "The budget is complete except for one flux, and that flux can "
            "be recovered from any one of three balances. The shortcut the "
            "item is built to catch is the assumption that the atmosphere "
            "radiates as much downwards as upwards: that sets the "
            "downward flux to 199 instead of 342, cools the inferred "
            "surface temperature by 30 K, and leaves the atmosphere's own "
            "budget 143 W per square metre short of closing, which is the "
            "check that exposes it. The missing 143 is the latent and "
            "sensible heat the atmosphere absorbs, so the shortcut fails "
            "because it ignores a flux that never appears as radiation."),
        question=(
            "The table below gives the mean energy budget of the Earth "
            "system, in $\\mathrm{W\\,m^{-2}}$ and averaged over the whole "
            "planet and over a year. One flux has been withheld.\n\n"
            "At the top of the atmosphere: incoming solar radiation $340$; "
            "reflected solar radiation $100$; solar radiation absorbed by "
            "the atmosphere $79$; solar radiation absorbed by the surface "
            "$161$; longwave radiation emitted by the atmosphere and clouds "
            "to space $199$; longwave radiation from the surface that "
            "passes directly to space $41$.\n\n"
            "At the surface: longwave radiation emitted by the surface "
            "$398$; latent heat carried upwards by evapotranspiration "
            "$80$; sensible heat carried upwards $25$; longwave radiation "
            "emitted by the atmosphere back towards the surface: "
            "$\\mathbf{?}$.\n\n"
            "The Stefan-Boltzmann constant is "
            "$\\sigma = 5.67 \\times 10^{-8}\\ \\mathrm{W\\,m^{-2}\\,K^{-4}}$ "
            "and a black body radiating a flux $F$ has temperature "
            "$T = (F/\\sigma)^{1/4}$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the top-of-atmosphere balance closes, and "
                      "hence determine the temperature at which the planet "
                      "as a whole radiates to space.")},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": ("Use the surface balance to determine the withheld "
                      "flux, and hence the temperature of the surface "
                      "modelled as a black body in the infrared.")},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": ("Use the atmosphere's own balance to determine the "
                      "same flux independently, and explain why the two "
                      "routes must agree.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("A student assumes that the atmosphere radiates "
                      "equally upwards and downwards, so that the "
                      "downward flux equals the upward flux of $199$. "
                      "Calculate the surface temperature this gives, and "
                      "state the size of the error.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("Check the student's assumption against the "
                      "atmosphere's own budget, and explain in one sentence "
                      "why the assumption fails.")},
        ],
        answer=(
            "**Part (a).** Absorbed solar radiation is $340 - 100 = 240$ "
            "**(M1)**, which is also $79 + 161 = 240$ **(A1)**. The "
            "longwave leaving is $199 + 41 = 240$ **(A1)**, so the "
            "top-of-atmosphere balance closes: what is absorbed is "
            "radiated.\n\n"
            "The planet as a whole therefore radiates $240\\ "
            "\\mathrm{W\\,m^{-2}}$, and\n\n"
            "$$T = \\left(\\frac{240}{5.67 \\times 10^{-8}}\\right)^{1/4} = "
            "255\\ \\mathrm{K} \\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** The surface gains $161$ of solar radiation and "
            "the withheld flux $B$ of longwave radiation from the "
            "atmosphere, and it loses $398$ by emission, $80$ by latent "
            "heat and $25$ by sensible heat **(M1)**. In a steady state\n\n"
            "$$161 + B = 398 + 80 + 25 = 503,$$\n\n"
            "so\n\n"
            "$$B = 503 - 161 = 342\\ \\mathrm{W\\,m^{-2}} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The surface radiates $398\\ \\mathrm{W\\,m^{-2}}$, so\n\n"
            "$$T_{\\mathrm{s}} = \\left(\\frac{398}{5.67 \\times "
            "10^{-8}}\\right)^{1/4} = 289\\ \\mathrm{K} "
            "\\quad\\text{(A1)},$$\n\n"
            "which is $34$ K warmer than the temperature at which the "
            "planet radiates to space.\n\n"
            "**Part (c).** The atmosphere absorbs $398 - 41 = 357$ of the "
            "surface's longwave radiation, the rest escaping directly to "
            "space through the window **(M1)**. It also absorbs $79$ of "
            "solar radiation and receives $80$ of latent heat and $25$ of "
            "sensible heat from the surface, so its total gain is\n\n"
            "$$79 + 357 + 80 + 25 = 541\\ \\mathrm{W\\,m^{-2}} "
            "\\quad\\text{(M1)}.$$\n\n"
            "It loses $199$ upwards to space and $B$ downwards to the "
            "surface, so\n\n"
            "$$B = 541 - 199 = 342\\ \\mathrm{W\\,m^{-2}} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The two routes agree because the system as a whole is in a "
            "steady state: if the surface balance and the "
            "top-of-atmosphere balance both close, the atmosphere's "
            "balance closes automatically, since any surplus at one level "
            "would have to come from another **(A1)**.\n\n"
            "**Part (d).** With $B = 199$ the surface gains $161 + 199 = "
            "360$ **(M1)**, and losing $105$ by latent and sensible heat it "
            "must radiate\n\n"
            "$$398' = 360 - 105 = 255\\ \\mathrm{W\\,m^{-2}},$$\n\n"
            "which corresponds to\n\n"
            "$$T_{\\mathrm{s}} = \\left(\\frac{255}{5.67 \\times "
            "10^{-8}}\\right)^{1/4} = 259\\ \\mathrm{K} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The error is $289 - 259 = 30$ K **(A1)**, which is larger than "
            "the entire difference between the surface temperature and the "
            "temperature at which the planet radiates to space.\n\n"
            "**Part (e).** The atmosphere's gain is $541$ and its loss "
            "under the assumption is $199 + 199 = 398$, so the budget fails "
            "to close by $143\\ \\mathrm{W\\,m^{-2}}$ **(A1)**. The "
            "assumption fails because the atmosphere is not a closed "
            "radiative layer: it also absorbs $80$ of latent heat and $25$ "
            "of sensible heat from the surface, which it must radiate away, "
            "and the $38$ by which the solar radiation it absorbs exceeds "
            "the surface radiation that escapes directly to space adds the "
            "rest, since $80 + 25 + 38 = 143$ **(A1)**.\n\n"
            "A check on the whole item is that the three balances use the "
            "same withheld number: $503 - 161 = 342$ from the surface, "
            "$541 - 199 = 342$ from the atmosphere, and $541 = 79 + 357 + "
            "80 + 25$ for the atmosphere's gain, where $357 = 398 - 41$ is "
            "the surface radiation it absorbs."),
        markscheme_notes=(
            "**(a)** (M1) for $340 - 100$; (A1) for $79 + 161 = 240$; (A1) "
            "for $199 + 41 = 240$; (M1)(A1) for $255$ K. Accept $254$ K or "
            "$256$ K.\n\n"
            "**(b)** (M1) for the surface balance; (M1)(A1) for $342$; (A1) "
            "for $289$ K. Accept $288$ K. The statement that the surface is "
            "$34$ K warmer than the radiating temperature is not separately "
            "marked.\n\n"
            "**(c)** (M1) for $398 - 41 = 357$; (M1) for the total gain "
            "$541$; (M1)(A1) for $B = 342$; (A1) for the steady-state "
            "argument. Accept an answer that adds the three balances "
            "algebraically.\n\n"
            "**(d)** (M1) for $161 + 199 = 360$; (M1)(A1) for $255$ and "
            "$259$ K; (A1) for the $30$ K error. Accept $30.5$ K.\n\n"
            "**(e)** (A1) for $143$ W m$^{-2}$; (A1) for the latent and "
            "sensible heat as the reason. Do not award the second mark to a "
            "candidate who says only that the assumption is wrong.\n\n"
            "Throughout, accept values to three significant figures and "
            "award follow-through marks for later parts computed from a "
            "candidate's own earlier numbers. In part (e), award the first "
            "mark for the magnitude alone and the second only when the "
            "candidate names both the latent and the sensible heat flux and "
            "notes that their sum with the absorbed solar surplus is exactly "
            "the missing energy, which is the check that the budget closes."),
        explanation=(
            "The greenhouse effect is a statement about where the planet "
            "radiates to space, and the energy budget is the arithmetic "
            "that makes it precise. The planet absorbs $240$ watts per "
            "square metre on average, because the intercepted sunlight is "
            "spread over a sphere four times the area of the disc that "
            "catches it and thirty per cent is reflected. It must therefore "
            "radiate $240$ back, and a black body radiating $240$ has a "
            "temperature of $255$ K. The surface is at $289$ K, so "
            "something is radiating from a colder place than the surface, "
            "and that place is the atmosphere.\n\n"
            "The withheld flux is the mechanism. The atmosphere absorbs "
            "longwave radiation from the surface, latent heat released when "
            "water vapour condenses, and sensible heat conducted and "
            "convected from the ground, and it radiates the total both "
            "upwards and downwards. The downward part, $342$ watts per "
            "square metre, returns to the surface most of the energy the "
            "surface radiated, which is why the surface can sit $34$ K above "
            "the temperature at which the planet radiates to space while "
            "still balancing its own budget.\n\n"
            "The shortcut this item is built to catch is the symmetric "
            "layer. An atmosphere that absorbed radiation and re-radiated "
            "it equally in both directions would send $199$ downwards "
            "instead of $342$, and the surface would then have to radiate "
            "only $255$ to balance, which is a temperature $30$ K too cold. "
            "The assumption is not merely inaccurate; it is internally "
            "inconsistent, because the same assumption leaves the "
            "atmosphere's own budget $143$ watts per square metre short of "
            "closing. That $143$ is not a rounding residue: it is the "
            "latent and sensible heat the atmosphere takes from the surface "
            "and must radiate away, plus the effect of the direct escape of "
            "surface radiation to space.\n\n"
            "The transferable habit is to close every budget before using "
            "any of its numbers. A candidate who checks the atmosphere's "
            "own balance cannot accept the symmetric layer, because the "
            "check fails by more than any plausible uncertainty in the "
            "figures, and a candidate who has closed all three balances has "
            "the withheld flux three times over."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The budget figures follow the "
            "published mean energy budget of the Earth system; the item is "
            "built around the equal up and down radiation assumption in "
            "parts (d) and (e)."),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": (
                "Assume the atmosphere is a thin layer that absorbs "
                "longwave radiation and re-radiates it symmetrically, so "
                "that the downward flux equals the upward flux of 199, and "
                "read the surface temperature straight off the surface "
                "balance without checking the atmosphere."),
            "failure_point": (
                "The downward flux is set by the atmosphere's whole budget, "
                "which contains the 105 of latent and sensible heat and the "
                "38 by which the direct escape of surface radiation reduces "
                "the absorbed longwave; the symmetric assumption gives 259 "
                "K instead of 289 K and leaves the atmosphere 143 watts per "
                "square metre short of closing."),
            "wrong_answer": (
                "A downward flux of 199 reported as the withheld value, a "
                "surface temperature of 259 K, or a claim that the budget "
                "figures are inconsistent because the three balances give "
                "different totals when the symmetric assumption is used."),
        },
        verification={
            "solution_skeleton": [
                "close the top-of-atmosphere balance by equating absorbed and emitted radiation",
                "form the radiating temperature from the net absorbed flux and the Stefan-Boltzmann law",
                "close the surface balance to recover the withheld downward flux",
                "close the atmosphere balance independently and confirm the same value",
                "apply the symmetric-layer assumption to obtain the wrong flux and the wrong temperature",
                "test the assumption against the atmosphere's own budget and attribute the shortfall",
            ],
            "method": ("every flux in the budget is an integer and each "
                       "balance is asserted as an integer identity; the "
                       "three temperatures are computed from the stated "
                       "constant and asserted"),
            "assertions": [
                "340 - 100 == 240",
                "77 + 23 == 100",
                "79 + 161 == 240",
                "199 + 41 == 240",
                "161 + 342 == 503",
                "398 + 80 + 25 == 503",
                "398 - 41 == 357",
                "79 + 357 + 80 + 25 == 541",
                "199 + 342 == 541",
                "503 - 161 == 342",
                "541 - 199 == 342",
                "398 + 80 + 25 - 161 - 199 == 143",
                "161 + 199 - 80 - 25 == 255",
                "approx((240/5.67e-8)**0.25, 255, 1e-2)",
                "approx((398/5.67e-8)**0.25, 289.4, 1e-3)",
                "approx((255/5.67e-8)**0.25, 259.0, 1e-3)",
                "approx(289.44 - 258.97, 30.5, 1e-2)",
                "342 > 199",
                "143 > 100",
                "approx(342/398, 0.859, 1e-3)",
            ],
        },
    )
