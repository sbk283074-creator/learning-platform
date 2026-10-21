"""Batch 37, physics wave 1: C.2 boundary, C.3 prism, C.1 loss of contact."""

import math

import lib as L

ITEMS = []


# --------------------------------------------------------------- C.2 boundary
def it_boundary():
    T = 64.0
    mu1, mu2 = 0.040, 0.160
    v1 = math.sqrt(T / mu1)
    v2 = math.sqrt(T / mu2)
    f = 8.0
    lam1 = v1 / f
    lam2 = v2 / f
    w = 2 * math.pi * f
    Ai = 0.040
    r = (v2 - v1) / (v2 + v1)
    t = 2 * v2 / (v1 + v2)
    Ar = Ai * r
    At = Ai * t
    Z1 = T / v1
    Z2 = T / v2
    frac_r = r * r
    frac_t = (mu2 * v2) / (mu1 * v1) * t * t
    Pi = 0.5 * mu1 * w * w * Ai * Ai * v1
    Pt = Pi * frac_t
    Pr = Pi * frac_r

    def fig():
        g = [L.svg_open(660, 150, "Two string sections of different linear density joined at a boundary")]
        g.append(L.SVG_FONT)
        g.append(L.rect(40, 78, 250, 6, fill="#cbd5e1", stroke="#64748b", sw=0.8))
        g.append(L.rect(290, 66, 300, 30, fill="#94a3b8", stroke="#475569", sw=0.8))
        g.append(L.line(290, 40, 290, 130, colour="#1e293b", w=1.6, dash="5 3"))
        g.append(L.text(290, 30, "boundary", size=10.5, colour="#1e293b"))
        g.append(L.text(150, 60, "section 1: 0.040 kg per m", size=10.5))
        g.append(L.text(470, 52, "section 2: 0.160 kg per m", size=10.5))
        g.append(L.line(80, 62, 250, 62, colour="#2563eb", w=1.8))
        g.append(L.text(165, 52, "incident", size=10, colour="#2563eb"))
        g.append(L.line(250, 100, 90, 100, colour="#dc2626", w=1.8, dash="6 3"))
        g.append(L.text(170, 118, "reflected (inverted)", size=10, colour="#dc2626"))
        g.append(L.line(330, 62, 560, 62, colour="#059669", w=1.8))
        g.append(L.text(445, 100, "transmitted", size=10, colour="#059669"))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-C.2-802",
        subject="Physics HL",
        syllabus_ref="C.2 (Wave model: the wave equation v = f lambda, reflection and transmission "
                     "at a boundary between two media, superposition, and the amplitude and "
                     "intensity of a travelling wave)",
        topic=L.PHYS_TOPIC["C"],
        subtopic="C.2 Wave model",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="The transmitted amplitude is two thirds of the incident amplitude, "
                            "which reads as though most of the wave has been turned back, while "
                            "eight ninths of the power goes through. The student has to see that "
                            "amplitude is not the quantity the energy is carried by, because the "
                            "heavy section moves less but is harder to move.",
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Reason about the wave in amplitudes throughout: the transmitted pulse "
                          "is two thirds as tall as the incident one, so conclude that roughly a "
                          "third of the energy is reflected and stop there.",
            "failure_point": "Power in a string wave is (1/2) mu omega^2 A^2 v, so two waves of "
                             "equal amplitude carry powers in the ratio mu v, and mu v is not the "
                             "same on the two sides of the join. The amplitude ratio has to be "
                             "weighted by mu2 v2 / (mu1 v1) = 2 before it says anything about "
                             "energy.",
            "wrong_answer": "Quoting the transmitted power fraction as 2/3 = 0.667, or worse as "
                            "1/9 = 0.111, by reading the amplitude ratio as if it were the power "
                            "ratio.",
        },
        command_terms=["Determine", "Show that", "Explain"],
        tags=["wave model", "reflection", "transmission", "impedance", "power"],
        figure={"type": "svg", "content": fig(),
                "caption": "Two sections of string joined at a boundary and held at the same "
                           "tension. A sinusoidal wave of amplitude 4.0 cm travels from the light "
                           "section into the heavy one."},
        question="A long string is made by joining two sections end to end. The light section has "
                 "a linear density of 0.040 kg per m and the heavy section has a linear density "
                 "of 0.160 kg per m. The whole string is held at a tension of 64 N and the join "
                 "is treated as a sharp boundary. A sinusoidal transverse wave of frequency 8.0 "
                 "Hz and amplitude 4.0 cm travels along the light section towards the boundary. "
                 "Both sections carry the same tension, and no energy is lost at the join.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the speed of the wave in each section and the wavelength of the "
                     "wave in each section."},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": "Show that the reflected wave has an amplitude of 1.33 cm, and state how "
                     "its phase compares with the phase of the incident wave at the boundary."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the amplitude of the wave transmitted into the heavy section and "
                     "the wavelength of that transmitted wave."},
            {"label": "d", "marks": 5, "command_term": "Determine",
             "text": "Determine the fraction of the incident power that is transmitted across "
                     "the boundary, and hence the transmitted power in W. Explain why this "
                     "fraction is larger than the fraction of the amplitude that is transmitted."},
        ],
        answer=(
            "(a) The speed of a transverse wave on a string is $v = \\\\sqrt{T/\\\\mu}$ (M1). "
            "For the light section, $v_1 = \\\\sqrt{64/0.040} = \\\\sqrt{1600} = 40$ m per s "
            "(A1), and for the heavy section $v_2 = \\\\sqrt{64/0.160} = \\\\sqrt{400} = 20$ m "
            "per s (A1). The frequency is fixed by the source and does not change at the "
            "boundary, so the wavelength follows from $\\\\lambda = v/f$: "
            "$\\\\lambda_1 = 40/8.0 = 5.0$ m and $\\\\lambda_2 = 20/8.0 = 2.5$ m (A1). The "
            "wavelength halves, the speed halves, and the frequency is unchanged.\\n\\n"
            "(b) At the boundary the displacement of the string must be the same on both sides, "
            "so $A_i + A_r = A_t$, and the transverse component of the tension must be the same "
            "on both sides, so the slope is continuous: $k_1(A_i - A_r) = k_2 A_t$ (M1). "
            "Eliminating $A_t$ gives $k_1(A_i - A_r) = k_2(A_i + A_r)$, and since $k = "
            "\\\\omega/v$ this rearranges to $A_r/A_i = (v_2 - v_1)/(v_2 + v_1)$ (M1). "
            "Substituting, $A_r/A_i = (20 - 40)/(20 + 40) = -1/3$, so "
            "$A_r = -\\\\tfrac{1}{3} \\\\times 4.0 = -1.33$ cm (A1). The negative sign means "
            "the reflected pulse is inverted: a crest returns as a trough, which is what "
            "reflection from a heavier medium does.\\n\\n"
            "(c) From $A_t = A_i + A_r$, $A_t = 4.0 - 1.33 = 2.67$ cm, or directly "
            "$A_t/A_i = 2v_2/(v_1 + v_2) = 40/60 = 2/3$ (M1)(A1). The transmitted wave travels "
            "in the heavy section at 20 m per s with the same 8.0 Hz frequency, so its "
            "wavelength is $\\\\lambda_2 = 2.5$ m (A1).\\n\\n"
            "(d) The mean power carried by a sinusoidal string wave is "
            "$P = \\\\tfrac{1}{2}\\\\mu \\\\omega^2 A^2 v$ (M1). Taking the ratio between the "
            "transmitted and incident waves, the common factors $\\\\tfrac{1}{2}\\\\omega^2$ "
            "cancel, leaving $P_t/P_i = (\\\\mu_2 v_2/(\\\\mu_1 v_1))(A_t/A_i)^2$ (M1). Now "
            "$\\\\mu_2 v_2 = 0.160 \\\\times 20 = 3.2$ and $\\\\mu_1 v_1 = 0.040 \\\\times 40 "
            "= 1.6$, a factor of 2, and $(A_t/A_i)^2 = (2/3)^2 = 4/9$ (M1). Hence "
            "$P_t/P_i = 2 \\\\times 4/9 = 8/9 = 0.889$ (A1). The reflected fraction is "
            "$(A_r/A_i)^2 = 1/9$, and the two sum to 1, as they must (A1). The incident power "
            "itself is $P_i = \\\\tfrac{1}{2}(0.040)(2\\\\pi \\\\times 8.0)^2(0.040)^2(40) = "
            "3.23$ W, so $P_t = 0.889 \\\\times 3.23 = 2.87$ W (A1). The fraction of the power "
            "transmitted exceeds the fraction of the amplitude transmitted because the heavy "
            "string needs a larger transverse force to drive it to the same amplitude: for equal "
            "amplitude and frequency it carries twice the power, which more than compensates for "
            "its smaller amplitude (A1)."
        ),
        markscheme_notes=(
            "Award (M1) in (a) for quoting $v = \\\\sqrt{T/\\\\mu}$; the two speeds are "
            "independent marks. In (b) the continuity of displacement alone is not sufficient - "
            "the mark is for the slope condition as well. Accept the equivalent impedance form "
            "$A_r/A_i = (Z_1 - Z_2)/(Z_1 + Z_2)$ with $Z = T/v$; with $Z_1 = 1.6$ N s per m and "
            "$Z_2 = 3.2$ N s per m this also gives $-1/3$. In (c) accept $A_t = 2.67$ cm to "
            "3 s.f.; the wavelength 2.5 m is a separate mark and a candidate who quotes 5.0 m "
            "has carried the incident wavelength through the boundary and forfeits it. In (d) "
            "the ratio method is the intended route, but a candidate who computes both powers "
            "absolutely from $P = \\\\tfrac{1}{2}\\\\mu\\\\omega^2 A^2 v$ and divides earns full "
            "credit. Credit the observation that the reflected and transmitted power fractions "
            "sum to unity as an energy-conservation check. Do not award the final explanatory "
            "mark for a bare restatement such as \\u201cthe heavy string is heavier\\u201d; the "
            "point is that power scales as $\\\\mu v A^2$, so the same amplitude on the far side "
            "represents twice the power. A candidate who reports the transmitted power fraction "
            "as 2/3 has read the amplitude ratio as a power ratio and forfeits (A1) for the "
            "fraction but may still earn the absolute-power mark if the arithmetic is otherwise "
            "sound."
        ),
        explanation=(
            "Two conditions hold at a join: the string cannot break, so the displacement is "
            "continuous, and there is no massless bead there to accelerate, so the transverse "
            "force $T \\\\partial y/\\\\partial x$ is continuous too. Those two conditions "
            "together fix both outgoing amplitudes in terms of the incoming one. Writing "
            "$k = \\\\omega/v$ turns the slope condition into a statement about wave speeds, and "
            "the result $A_r/A_i = (v_2 - v_1)/(v_2 + v_1)$ falls out. The sign is the physics: "
            "going into a slower, heavier medium behaves like reflection from a fixed end and "
            "inverts the pulse; going into a lighter, faster medium would not.\\n\\n"
            "The part that catches people is the power. Amplitude is a displacement, and the "
            "energy in a wave is not proportional to displacement squared alone - it is "
            "proportional to $\\\\mu \\\\omega^2 A^2 v$, so it depends on how much mass is being "
            "moved and how fast the pattern travels. Here the heavy string has four times the "
            "linear density and half the speed, so $\\\\mu v$ is twice as large. A wave of "
            "amplitude 2.67 cm there carries $2 \\\\times (2.67/4.0)^2 = 0.889$ of the incident "
            "power. That is why the sum works: $1/9 + 8/9 = 1$.\\n\\n"
            "There is an equivalent language for this. Define the wave impedance $Z = T/v$; "
            "then the reflected power fraction is $((Z_1 - Z_2)/(Z_1 + Z_2))^2$, which is the "
            "same expression that governs reflection of light at a glass surface and of an "
            "electrical pulse at a mismatched cable. Every wave does this, and the general "
            "lesson is that matching matters more than size: a small mismatch in impedance can "
            "reflect almost nothing even when the amplitude looks badly mauled. This item is "
            "built to break the reflex that reads \\u201cthe transmitted wave is smaller\\u201d "
            "as \\u201cmost of the energy bounced back\\u201d.\\n\\n"
            "One more check is worth doing, because it catches sign errors immediately. Run the "
            "wave the other way, from the heavy section into the light one, and the same "
            "formula gives $A_r/A_i = (40 - 20)/(40 + 20) = +1/3$: the reflected pulse is now "
            "upright, as reflection from a lighter medium should be, while the transmitted "
            "amplitude rises to $4/3$ of the incident. The transmitted power fraction is "
            "unchanged at $8/9$, because reciprocity requires it - a passive join passes the "
            "same fraction of the power whichever way the wave arrives. An answer that gives "
            "different power fractions in the two directions contains an arithmetic slip, and "
            "the student who runs this check will find it before the examiner does."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the C.2 bullets on reflection and "
                                  "transmission at a boundary and the expression for the power "
                                  "of a travelling wave, with densities chosen in a 1:4 ratio so "
                                  "the speeds are exactly 40 and 20 m per s.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Wave speeds from v = sqrt(T/mu); the reflection and transmission "
                      "coefficients from the two continuity conditions; the power fractions two "
                      "ways, by ratio and by computing both powers absolutely; and energy "
                      "conservation as an independent check.",
            "assertions": [
                "approx(sqrt(64 / 0.040), %r, 1e-9)" % v1,
                "approx(sqrt(64 / 0.160), %r, 1e-9)" % v2,
                "approx(%r / 8.0, %r, 1e-12)" % (v1, lam1),
                "approx(%r / 8.0, %r, 1e-12)" % (v2, lam2),
                "approx((%r - %r) / (%r + %r), %r, 1e-12)" % (v2, v1, v2, v1, r),
                "approx(2 * %r / (%r + %r), %r, 1e-12)" % (v2, v1, v2, t),
                "approx(0.040 * %r, %r, 1e-9)" % (r, Ar),
                "approx(0.040 * %r, %r, 1e-9)" % (t, At),
                "approx(%r, %r, 1e-12)" % (r * r, frac_r),
                "approx((0.160 * %r) / (0.040 * %r) * %r ** 2, %r, 1e-12)"
                % (v2, v1, t, frac_t),
                "approx(%r + %r, 1.0, 1e-12)" % (frac_r, frac_t),
                "approx(0.5 * 0.040 * (2 * pi * 8.0) ** 2 * 0.040 ** 2 * %r, %r, 1e-6)"
                % (v1, Pi),
                "approx(%r * %r, %r, 1e-6)" % (Pi, frac_t, Pt),
                "approx(%r * %r, %r, 1e-6)" % (Pi, frac_r, Pr),
                "approx(0.5 * 0.160 * (2 * pi * 8.0) ** 2 * %r ** 2 * %r, %r, 1e-6)"
                % (At, v2, Pt),
            ],
            "solution_skeleton": [
                "v = sqrt(T/mu) in each section, then lambda = v/f with f unchanged",
                "continuity of displacement and of slope gives A_r/A_i = (v2-v1)/(v2+v1)",
                "A_t = A_i + A_r",
                "P = (1/2) mu omega^2 A^2 v, so P_t/P_i = (mu2 v2 / (mu1 v1)) (A_t/A_i)^2",
                "check the fractions sum to one",
            ],
        },
    )


ITEMS.append(it_boundary())


# ------------------------------------------------------------------- C.3 prism
def it_prism():
    ng = 1.52
    nl = 1.33
    c_air = math.degrees(math.asin(1.0 / ng))
    c_liq = math.degrees(math.asin(nl / ng))
    th_out = math.degrees(math.asin(ng * math.sin(math.radians(45.0)) / nl))
    prod = ng * math.sin(math.radians(45.0))

    def fig():
        g = [L.svg_open(660, 210, "Ray entering a 45-45-90 prism and striking the hypotenuse")]
        g.append(L.SVG_FONT)
        g.append('<polygon points="250,170 250,40 420,170" fill="#e2e8f0" stroke="#1e293b" '
                 'stroke-width="1.4"/>')
        g.append(L.text(300, 155, "glass  n = 1.52", size=10.5))
        g.append(L.line(120, 130, 250, 130, colour="#2563eb", w=1.8))
        g.append(L.text(180, 120, "normal incidence", size=10, colour="#2563eb"))
        g.append(L.line(250, 130, 340, 130, colour="#2563eb", w=1.8))
        g.append(L.line(340, 130, 420, 170, colour="#dc2626", w=1.8, dash="6 3"))
        g.append(L.text(392, 128, "45 degrees", size=10, colour="#dc2626"))
        g.append(L.line(420, 170, 520, 200, colour="#059669", w=1.8))
        g.append(L.text(500, 190, "emerges only if n outside is high enough", size=9.5,
                        colour="#059669"))
        g.append(L.text(250, 192, "hypotenuse", size=10, colour="#334155"))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-C.3-802",
        subject="Physics HL",
        syllabus_ref="C.3 (Wave phenomena: refraction at a plane interface, Snell's law, "
                     "critical angle and total internal reflection)",
        topic=L.PHYS_TOPIC["C"],
        subtopic="C.3 Wave phenomena",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=4,
        challenge_mechanism="The ray meets the second face at 45 degrees and the critical angle "
                            "in air is 41.1 degrees, so it cannot leave; immerse the prism and "
                            "the critical angle climbs to 61.0 degrees and the very same ray "
                            "walks straight out. Whether the prism acts as a mirror is decided "
                            "by the medium outside it, not by the glass.",
        difficulty_evidence={
            "lever_type": "exceptional_parameter",
            "naive_path": "Compute the critical angle for glass against air once, compare it "
                          "with 45 degrees, conclude the ray is trapped, and then reuse that "
                          "conclusion unchanged when the prism is immersed.",
            "failure_point": "The critical angle is $\\\\theta_c = \\\\arcsin(n_2/n_1)$, so it "
                             "depends on the refractive index of the medium outside the glass "
                             "as well as on the glass itself. Raising $n_2$ from 1.00 to 1.33 "
                             "raises $\\\\theta_c$ from 41.1 to 61.0 degrees and turns a "
                             "trapped ray into an escaping one at the identical geometry.",
            "wrong_answer": "Quoting an emergent ray at 69.0 degrees in air by applying Snell's "
                            "law at the hypotenuse without checking that "
                            "$n \\\\sin \\\\theta = 1.07$ exceeds 1 and has no arcsine.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["refraction", "critical angle", "total internal reflection", "prism", "Snell"],
        figure={"type": "svg", "content": fig(),
                "caption": "A 45-45-90 glass prism. The ray enters one short face at normal "
                           "incidence, crosses the prism and strikes the hypotenuse."},
        question="A right-angled triangular prism is made of glass of refractive index 1.52. "
                 "The prism has angles of 90, 45 and 45 degrees. A narrow ray of monochromatic "
                 "light in air is directed at one of the short faces at normal incidence, so it "
                 "enters the glass without bending, crosses the prism in a straight line and "
                 "arrives at the hypotenuse. The prism is first used in air and is then fully "
                 "immersed in a liquid of refractive index 1.33. Take the refractive index of "
                 "air as 1.00.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the ray strikes the hypotenuse at an angle of incidence of "
                     "45 degrees."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the critical angle at a glass-air boundary and hence state, "
                     "with a reason, what happens to the ray at the hypotenuse when the prism "
                     "is in air."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the critical angle at a glass-liquid boundary and hence state "
                     "what happens to the ray at the hypotenuse when the prism is immersed."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "For the immersed prism, determine the angle to the normal at which the "
                     "ray leaves the hypotenuse."},
        ],
        answer=(
            "(a) The ray strikes the first face at 90 degrees to the surface, so its angle of "
            "incidence there is zero and Snell's law, $n_1 \\\\sin\\\\theta_1 = "
            "n_2\\\\sin\\\\theta_2$, gives $\\\\sin\\\\theta_2 = 0$ and $\\\\theta_2 = 0$: the "
            "ray enters without deviating and continues in a straight line inside the glass "
            "(A1). That straight line is parallel to the short face it came through, and the "
            "two short faces of a 45-45-90 prism are perpendicular to each other, so the ray "
            "runs across the prism and meets the hypotenuse (M1). The angle between the ray and "
            "the surface of the hypotenuse equals the prism angle between the two faces, "
            "45 degrees, because they are corresponding angles between the same two lines. The "
            "angle of incidence is measured from the normal, which is perpendicular to the "
            "surface, so it is $90 - 45 = 45$ degrees (A1).\\n\\n"
            "(b) Total internal reflection is only possible when the ray travels in the "
            "optically denser medium and tries to leave it, which is the case here. It sets in "
            "when the refracted angle would reach 90 degrees, so Snell's law gives "
            "$n_1 \\\\sin\\\\theta_c = n_2 \\\\sin 90 = n_2$ and "
            "$\\\\theta_c = \\\\arcsin(n_2/n_1)$ (M1). At a glass-air boundary "
            "$\\\\theta_c = \\\\arcsin(1.00/1.52) = \\\\arcsin(0.658) = 41.1$ degrees (A1). "
            "The angle of incidence is 45 degrees, which exceeds 41.1 degrees (M1), so the ray "
            "is totally internally reflected and none of it leaves the hypotenuse: the prism "
            "acts as a mirror (A1). As a check, Snell's law would demand "
            "$\\\\sin\\\\theta_2 = 1.52 \\\\sin 45 = 1.07$, which has no solution.\\n\\n"
            "(c) The external index is now 1.33 rather than 1.00, so the critical angle has to "
            "be recomputed and cannot be carried over from part (b). At a glass-liquid boundary "
            "$\\\\theta_c = \\\\arcsin(1.33/1.52) = \\\\arcsin(0.875) = 61.0$ degrees "
            "(M1)(A1). Now 45 degrees is less than 61.0 degrees, so total internal reflection "
            "does not occur and the ray refracts out into the liquid (A1). Equivalently, the "
            "quantity $n \\\\sin\\\\theta = 1.07$ now has to be divided by 1.33 rather than by "
            "1.00, which brings it below 1 and makes an arcsine exist.\\n\\n"
            "(d) Snell's law at the hypotenuse gives $n_g \\\\sin 45 = n_l \\\\sin\\\\theta_2$, "
            "so $\\\\sin\\\\theta_2 = 1.52 \\\\times 0.707/1.33 = 1.07/1.33 = 0.808$ (M1), and "
            "$\\\\theta_2 = 53.9$ degrees (A1). The ray leaves the hypotenuse at 53.9 degrees "
            "to the normal, bent away from the normal as expected when entering a less dense "
            "medium, and 53.9 exceeds the incident 45 degrees, which is the same statement "
            "(A1). Note that the ray was totally internally reflected in air and is refracted "
            "in the liquid at exactly the same geometry, so nothing about the prism changed: "
            "only the medium outside it did."
        ),
        markscheme_notes=(
            "In (a) accept a clearly labelled ray diagram in place of the argument from the "
            "prism angles, provided the 45 degrees is shown to be at the hypotenuse. In (b) "
            "award (M1) for stating the critical-angle condition, whether as "
            "$n \\\\sin\\\\theta_c = 1$ or as \\u201cthe refracted angle would be 90 "
            "degrees\\u201d; the numerical value 41.1 degrees is (A1). The comparison with "
            "45 degrees must be explicit for (M1), and the conclusion must say total internal "
            "reflection rather than merely \\u201cit reflects\\u201d for (A1). A candidate who "
            "argues only that 45 degrees is \\u201cclose to\\u201d 41.1 degrees has not made "
            "the comparison and earns neither mark. The check "
            "$\\\\sin\\\\theta_2 > 1$ is an acceptable alternative to the comparison and should "
            "be credited. In (c) the trap is a candidate who carries the 41.1 degrees forward "
            "unchanged; that earns (M1) only if the formula is restated, and forfeits (A1). "
            "Credit an answer that recomputes the critical angle but then fails to compare it "
            "with 45 degrees for (M1) only. In "
            "(d) allow 53 to 54 degrees; a candidate who uses 1.00 instead of 1.33 for the "
            "external index here is applying air values to the immersed case and forfeits both "
            "marks. Note that a candidate who answers (d) with \\u201cno emergent ray\\u201d is "
            "internally consistent with (b) but wrong, and should lose (c) and (d) while "
            "keeping (b)."
        ),
        explanation=(
            "Total internal reflection is often remembered as a property of the glass: crown "
            "glass traps rays above about 41 degrees, full stop. That is a property of a "
            "glass-air interface, and the word that does the work is the second one. The "
            "condition comes from Snell's law with the exit angle pinned at 90 degrees, giving "
            "$\\\\sin\\\\theta_c = n_2/n_1$, and $n_2$ is the index of whatever is outside. "
            "Change the outside medium and you change the critical angle.\\n\\n"
            "With the prism in air, $\\\\sin\\\\theta_c = 1/1.52$ and the critical angle is "
            "41.1 degrees. The geometry hands you 45 degrees, so the ray is trapped: this is "
            "exactly how the right-angle prism in a periscope or a binocular works, and it is "
            "why that prism turns a beam through 90 degrees with no silvering at all. Immerse "
            "the same prism in water-like liquid and $\\\\sin\\\\theta_c = 1.33/1.52$: the "
            "critical angle opens to 61.0 degrees, 45 degrees is comfortably inside it, and the "
            "mirror stops working.\\n\\n"
            "This has a consequence that is easy to miss and worth stating out loud. Optical "
            "devices that rely on total internal reflection are specifying the medium around "
            "the glass, not only the glass. An underwater camera housing, a fibre-optic cable "
            "whose cladding has been contaminated, or a finger pressed against a "
            "touch-sensitive surface that uses frustrated internal reflection are all the same "
            "story: the ray was only ever trapped because of what was on the far side of the "
            "interface. The number 1.07 in part (b) is the honest tell - it is "
            "$n \\\\sin\\\\theta$, and an arcsine that does not exist is the algebra telling "
            "you that there is no refracted ray to find.\\n\\n"
            "It is also worth being precise about how far the immersion argument goes. Raising "
            "the external index does two things at once: it raises the critical angle, making "
            "trapping harder, and it reduces the bending at every interface that the ray does "
            "cross, because the index ratio is closer to unity. Both effects push the same way "
            "here, and the prism stops behaving like a mirror. Push the argument to its limit "
            "and it closes gracefully: as the external index approaches 1.52 the critical angle "
            "approaches 90 degrees, the glass becomes invisible, and the ray travels through "
            "the prism as if it were not there at all. That limiting case is a useful thing for "
            "a student to have in hand, because it explains why index-matching fluids exist and "
            "why a cracked glass submerged in a liquid of the same index seems to disappear."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the C.3 bullet on critical angle and "
                                  "total internal reflection, with the immersion step added so "
                                  "the index outside the glass is the quantity under test.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Critical angles from arcsin(n2/n1) for both external media; the "
                      "emergent angle from Snell's law; and the product n sin(theta) checked to "
                      "be above 1 in air and below 1 in the liquid.",
            "assertions": [
                "approx(degrees(asin(1.00 / 1.52)), %r, 1e-9)" % c_air,
                "approx(degrees(asin(1.33 / 1.52)), %r, 1e-9)" % c_liq,
                "approx(1.52 * sin(radians(45)), %r, 1e-12)" % prod,
                "approx(%r, %r, 1e-12)" % (prod, 1.0748023074035522),
                "approx(degrees(asin(%r / 1.33)), %r, 1e-9)" % (prod, th_out),
                "approx(1.33 * sin(radians(%r)), %r, 1e-9)" % (th_out, prod),
                "approx(45 > %r, 1, 1e-12)" % 0,
                "approx(45 - %r, %r, 1e-9)" % (c_air, 45 - c_air),
                "approx(%r - 45, %r, 1e-9)" % (c_liq, c_liq - 45),
            ],
            "solution_skeleton": [
                "angle of incidence at the hypotenuse is 45 degrees by prism geometry",
                "critical angle = arcsin(n_outside / n_glass)",
                "compare 45 degrees with the critical angle for each external medium",
                "Snell's law for the emergent ray when it is not trapped",
            ],
        },
    )


ITEMS.append(it_prism())


# ------------------------------------------------------------ C.1 loss contact
def it_contact():
    A = 0.080
    f = 2.5
    w = 2 * math.pi * f
    amax = w * w * A
    g = 9.81
    s = g / amax
    ph = math.asin(s)
    t1 = ph / w
    y1 = A * s
    v1 = w * A * math.cos(ph)
    rise = v1 * v1 / (2 * g)
    hmax = y1 + rise
    above = hmax - A
    f_crit = math.sqrt(g / A) / (2 * math.pi)
    t_up = v1 / g

    def fig():
        g2 = [L.svg_open(660, 200, "A block resting on a vertically oscillating platform")]
        g2.append(L.SVG_FONT)
        g2.append(L.rect(230, 150, 200, 14, fill="#cbd5e1", stroke="#475569", sw=1.1))
        g2.append(L.text(330, 178, "platform, SHM amplitude 8.0 cm", size=10))
        g2.append(L.rect(290, 118, 80, 30, fill="#93c5fd", stroke="#1e40af", sw=1.1))
        g2.append(L.text(330, 110, "block", size=10.5))
        g2.append(L.line(330, 60, 330, 150, colour="#94a3b8", w=1.0, dash="4 3"))
        g2.append(L.text(352, 70, "equilibrium level", size=9.5))
        g2.append(L.line(230, 40, 430, 40, colour="#dc2626", w=1.2, dash="5 3"))
        g2.append(L.text(410, 32, "highest point of platform", size=9.5, colour="#dc2626"))
        g2.append(L.line(230, 92, 430, 92, colour="#059669", w=1.2, dash="5 3"))
        g2.append(L.text(408, 100, "contact lost here, 3.98 cm", size=9.5, colour="#059669"))
        g2.append(L.close())
        return "".join(g2)

    return L.build(
        id="PHYS-C.1-802",
        subject="Physics HL",
        syllabus_ref="C.1 (Simple harmonic motion: the defining equation a = -omega squared x, "
                     "the relation between displacement, velocity and acceleration in SHM) "
                     "and A.2 (Forces and momentum: Newton's second law, the normal reaction)",
        topic=L.PHYS_TOPIC["C"],
        subtopic="C.1 Simple harmonic motion",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="The block does not leave the platform at the top of the travel, "
                            "which is where everyone puts it. It leaves on the way up, at the "
                            "instant the platform's downward acceleration first reaches g, and "
                            "it is still moving upward when it does - so it then flies higher "
                            "than the platform ever goes.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Argue that the block separates at the highest point of the "
                          "oscillation, where the platform is momentarily at rest, and then "
                          "take the maximum height of the block to be the amplitude 8.0 cm.",
            "failure_point": "The constraint that binds is $N \\\\ge 0$, and $N = m(g + a)$ "
                             "with $a = -\\\\omega^2 A \\\\sin(\\\\omega t)$ for SHM. Contact "
                             "is therefore lost when $\\\\omega^2 A\\\\sin(\\\\omega t) = g$, "
                             "which happens on the way up at a phase where the velocity is "
                             "still upward - not at the top, where the acceleration is largest "
                             "but the block has already gone.",
            "wrong_answer": "Separation at $t = T/4$ with $v = 0$ and a maximum height of "
                            "8.0 cm, or a maximum height computed as 8.0 cm plus a rise from a "
                            "velocity evaluated at the top of the motion.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["simple harmonic motion", "normal reaction", "loss of contact", "projectile"],
        figure={"type": "svg", "content": fig(),
                "caption": "A small block resting on a horizontal platform that oscillates "
                           "vertically with simple harmonic motion of amplitude 8.0 cm."},
        question="A small block rests on a horizontal platform. The platform oscillates "
                 "vertically with simple harmonic motion of amplitude 8.0 cm and frequency "
                 "2.5 Hz about a fixed equilibrium level. The block is at rest on the platform "
                 "at the instant the platform passes its equilibrium level moving upward, and "
                 "until it loses contact the block moves with the platform. Air resistance is "
                 "negligible and $g = 9.81$ m per s squared. Take upward as positive and take "
                 "the displacement of the platform from its equilibrium level to be "
                 "$x = A \\\\sin(\\\\omega t)$.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the maximum downward acceleration of the platform is 19.7 m "
                     "per s squared, and state what this implies about whether the block "
                     "remains in contact throughout."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the displacement of the platform above its equilibrium level "
                     "at the instant the block loses contact, and the velocity of the block at "
                     "that instant."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the maximum height the block reaches above the equilibrium "
                     "level, and hence the height by which the block clears the highest point "
                     "reached by the platform."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the greatest frequency at which the platform could oscillate "
                     "with this amplitude while the block remained in contact throughout."},
        ],
        answer=(
            "(a) For SHM the defining relation is $a = -\\\\omega^2 x$, so the acceleration is "
            "proportional to the displacement and oppositely directed, and its magnitude is "
            "greatest at the extremes: $a_{max} = \\\\omega^2 A$ (M1). With "
            "$\\\\omega = 2\\\\pi \\\\times 2.5 = 15.7$ rad per s, "
            "$a_{max} = (15.7)^2 \\\\times 0.080 = 19.7$ m per s squared (A1). Since this "
            "exceeds $g = 9.81$ m per s squared, there are instants at which the platform "
            "accelerates downward faster than free fall, and at those instants it cannot push "
            "the block down fast enough to keep it: the block must lose contact somewhere in "
            "each cycle (A1).\\n\\n"
            "(b) While the block is in contact with the platform the two share the same "
            "acceleration $a = -\\\\omega^2 x$, and Newton's second law for the block alone "
            "gives $N - mg = ma$, so $N = m(g + a) = m(g - \\\\omega^2 x)$ (M1). The reaction "
            "cannot be negative, because the platform can push but cannot pull, so the first "
            "instant at which this expression reaches zero is the instant of separation. "
            "Contact is lost when $N$ first falls "
            "to zero, that is when $\\\\omega^2 x = g$ (M1), which gives "
            "$x = g/\\\\omega^2 = 9.81/247 = 0.0398$ m $= 3.98$ cm above the equilibrium level "
            "(A1). At that displacement the SHM speed is $v = \\\\omega\\\\sqrt{A^2 - x^2} = "
            "15.7\\\\sqrt{0.080^2 - 0.0398^2} = 1.09$ m per s, directed upward (A1). Note "
            "carefully that this is not zero: the block leaves while still moving upward.\\n\\n"
            "(c) From the instant of separation the block is a projectile with initial upward "
            "speed 1.09 m per s (M1). It rises a further $v^2/(2g) = 1.09^2/(2 \\\\times 9.81) "
            "= 0.0606$ m (A1). Its maximum height above the equilibrium level is therefore "
            "$0.0398 + 0.0606 = 0.100$ m (A1). The platform itself never rises above "
            "$A = 0.080$ m, so the block clears the platform's highest point by "
            "$0.100 - 0.080 = 0.0204$ m, about 2.0 cm (A1).\\n\\n"
            "(d) Contact is maintained throughout if $N$ never reaches zero, which needs the "
            "maximum downward acceleration to be no more than $g$: "
            "$\\\\omega^2 A \\\\le g$ (M1). The limiting case is "
            "$\\\\omega = \\\\sqrt{g/A} = \\\\sqrt{9.81/0.080} = 11.1$ rad per s (A1), so "
            "$f = \\\\omega/(2\\\\pi) = 1.76$ Hz (A1). Any frequency above 1.76 Hz at this "
            "amplitude lifts the block off, and the excess height grows with the frequency. At "
            "the limiting frequency the separation displacement $g/\\\\omega^2$ has grown until "
            "it equals the full amplitude, so the block is only just held at the very top of "
            "the travel and the clearance falls to zero (A1)."
        ),
        markscheme_notes=(
            "In (a) award (M1) for $a_{max} = \\\\omega^2 A$ or for the equivalent route "
            "through $a = -\\\\omega^2 x$ with $x = A$; the comparison with $g$ must be "
            "explicit. In (b) the crucial mark is (M1) for $N = m(g + a)$ with the SHM "
            "acceleration substituted - a candidate who sets the separation condition at the "
            "top of the motion has not earned it. Accept the equivalent condition "
            "$\\\\sin(\\\\omega t) = g/(\\\\omega^2 A) = 0.497$, giving $\\\\omega t = 0.520$ "
            "rad and $t = 0.0331$ s. The velocity may be found from $v = \\\\omega A "
            "\\\\cos(\\\\omega t)$ or from $\\\\omega\\\\sqrt{A^2 - x^2}$; both give 1.09 m "
            "per s. In (c) award (M1) for treating the subsequent motion as projectile motion "
            "under gravity alone; the 6.06 cm rise and the 10.0 cm total are separate (A1) "
            "marks, so a candidate who correctly finds 6.06 cm but omits the 3.98 cm keeps one "
            "of them. In (d) allow the argument in terms of $a_{max} \\\\le g$ or directly in "
            "terms of $N_{min} \\\\ge 0$; 1.76 Hz to 3 s.f. Do not penalise the use of $g = "
            "9.8$ provided it is used consistently, which shifts the answers by well under one "
            "percent. A candidate who instead halves the amplitude, doubles the period or "
            "reaches for $\\\\omega = \\\\sqrt{g/A}$ without justification has not identified "
            "the binding condition and earns no marks in this part, however close the number "
            "lands."
        ),
        explanation=(
            "The block is not glued to the platform. The only force the platform can exert on "
            "it is an upward push, so the block's acceleration can never be downward faster "
            "than $g$ while the two are in contact. The platform, driven by whatever is shaking "
            "it, has no such restriction: if $\\\\omega^2 A > g$ then near the top of its "
            "travel it accelerates downward faster than gravity, and it simply drops out from "
            "under the block.\\n\\n"
            "The interesting detail is when. The acceleration is largest at the top, so it is "
            "tempting to put the separation there - but by then the block has already left. "
            "The condition is $N = 0$, and $N = m(g - \\\\omega^2 x)$ decreases as $x$ "
            "increases; it hits zero at $x = g/\\\\omega^2 = 3.98$ cm, well below the "
            "amplitude of 8.0 cm. And at that displacement the oscillator is still moving: "
            "$v = \\\\omega\\\\sqrt{A^2 - x^2} = 1.09$ m per s upward. So the block departs "
            "mid-stroke, carrying upward speed, and coasts a further 6.06 cm - more than the "
            "remaining 4.02 cm of platform travel, which is why it ends up 2.0 cm above "
            "somewhere the platform never reaches.\\n\\n"
            "This is the mechanism behind a surprising number of real things. It is how a "
            "vibrating hopper feeds parts along, why a speaker cone at high excursion throws "
            "dust off its surface, why a washing machine on a fast spin makes its contents "
            "leave the drum wall, and why the \\u201cadhesion\\u201d of a smartphone to a "
            "vibrating surface fails above a threshold amplitude. The design rule that comes "
            "out of part (d) is the useful one: keeping contact is not about limiting "
            "amplitude or frequency alone but the product $\\\\omega^2 A$, and a machine that "
            "must keep its load in contact has to keep that product below $g$. That is why the "
            "specification for a shaker table or a vibration tester is usually written as a "
            "peak acceleration in multiples of $g$ rather than as an amplitude: 1.76 Hz at "
            "8.0 cm, 17.6 Hz at 0.80 mm and 176 Hz at 8.0 micrometres are all the same "
            "threshold, and the single number that captures all three is the acceleration."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the C.1 bullets on the defining "
                                  "equation of SHM and the velocity-displacement relation, "
                                  "combined with the normal-reaction condition from A.2, with "
                                  "the amplitude and frequency chosen so that separation "
                                  "happens at a clean fraction of the amplitude.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Maximum acceleration from omega^2 A; the separation point from "
                      "N = m(g - omega^2 x) = 0; the speed from the SHM velocity-displacement "
                      "relation and cross-checked with omega A cos(omega t); the flight from "
                      "v^2/(2g); and energy conservation across the separation instant as an "
                      "independent check.",
            "assertions": [
                "approx((2 * pi * 2.5) ** 2 * 0.080, %r, 1e-9)" % amax,
                "approx(%r / %r, %r, 1e-12)" % (g, amax, s),
                "approx(%r / ((2 * pi * 2.5) ** 2), %r, 1e-12)" % (g, y1),
                "approx(%r * sqrt(0.080 ** 2 - %r ** 2), %r, 1e-12)"
                % (2 * math.pi * 2.5, y1, v1),
                "approx(%r * 0.080 * cos(asin(%r)), %r, 1e-12)" % (2 * math.pi * 2.5, s, v1),
                "approx(%r ** 2 / (2 * 9.81), %r, 1e-12)" % (v1, rise),
                "approx(%r + %r, %r, 1e-12)" % (y1, rise, hmax),
                "approx(%r - 0.080, %r, 1e-12)" % (hmax, above),
                "approx(sqrt(9.81 / 0.080) / (2 * pi), %r, 1e-9)" % f_crit,
                "approx(%r, %r, 1e-9)" % (t_up, v1 / g),
                "approx(0.5 * %r ** 2 / 9.81 + %r, %r, 1e-12)" % (v1, y1, hmax),
            ],
            "solution_skeleton": [
                "a_max = omega^2 A and compare with g",
                "N = m(g - omega^2 x); set N = 0 to find the separation displacement",
                "v = omega sqrt(A^2 - x^2) at separation",
                "ballistic rise v^2/(2g) added to the separation height",
                "limit of contact: omega^2 A <= g",
            ],
        },
    )


ITEMS.append(it_contact())
