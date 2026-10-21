"""Batch 46, physics: four Paper 2 items on the thinnest nodes in the bank.

  E.1  Structure of the atom -- the nuclear radius from $R = r_0A^{1/3}$, the
        density of nuclear matter shown to be independent of $A$, and the
        distance of closest approach of a $5.50\\,$MeV alpha particle to a
        gold-197 nucleus.  The turning point sits $34.4\\,$fm above the nuclear
        surface, so the strong force never enters the calculation at all.
  E.5  Fusion and stars -- the solar mass ledger, where the naive estimate
        $M_\\odot / \\dot m$ exceeds the age of the universe by a factor of
        $1.07 \\times 10^3$, and where the characteristic proton energy in the
        core is short of the Coulomb barrier by a factor of $1.11 \\times 10^3$.
  B.1  Thermal energy transfers -- a composite wall whose four resistances
        are in series, where the arithmetic mean of the two conductivities
        overstates the heat loss by a factor of $4.39$.
  C.1  Simple harmonic motion -- a pendulum and a spring-mass system carried
        from the Earth to the Moon and then released into free fall, where the
        two periods do opposite things.

Every number quoted in the prose is computed here first and asserted, so the
text cannot drift from the arithmetic.  Ids use the -951 series, which is free
in the bank as of 2026-10-22.
"""

import math

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_nuclear_density():
    """E.1: radius, density and the Coulomb turning point.  Lever:
    derived_limit -- the distance of closest approach is a consequence of the
    given kinetic energy rather than a constant to be recalled, and it lands
    far outside the nucleus, which is the whole reason Rutherford scattering
    probes the charge distribution rather than the strong force."""
    r0, A, Z = 1.2, 197, 79
    u = 1.661e-27
    ke2 = 1.44                      # MeV fm
    K = 5.50                        # MeV
    R = r0 * A ** (1.0 / 3.0)       # fm
    rho = 3.0 * u / (4.0 * math.pi * (r0 * 1e-15) ** 3)
    m_bulk = rho * 5.00e-6          # kg in 5.00 cm^3
    v_contact = 2.0 * Z * ke2 / R   # MeV at the nuclear surface
    r_min = 2.0 * Z * ke2 / K       # fm, head-on from infinity
    gap = r_min - R                 # fm above the surface
    m_alpha = 4.00 * u
    v = (2.0 * K * 1e6 * 1.602e-19 / m_alpha) ** 0.5
    v_rel = v / 2.998e8
    assert abs(R - 6.982) < 5e-3
    assert abs(rho - 2.29476e17) < 1e11
    assert abs(m_bulk - 1.14738e12) < 1e7
    assert abs(v_contact - 32.5849) < 5e-4
    assert abs(r_min - 41.367) < 5e-3
    assert abs(gap - 34.3849) < 5e-4
    assert abs(v_contact / K - 5.92453) < 5e-5
    assert abs(v - 1.6286e7) < 1e3
    assert abs(v_rel - 0.05432) < 5e-5
    assert v_rel < 0.1
    assert r_min > R
    # the density really is A-independent: recompute it from A and Z alone
    m_au = A * u
    vol = 4.0 / 3.0 * math.pi * (R * 1e-15) ** 3
    assert abs(m_au / vol - rho) < 1e10
    assert abs(3.0 * u / (4.0 * math.pi * (1.2e-15) ** 3) - m_au / vol) < 1e10
    assert abs(1.2 * 12 ** (1.0 / 3.0) - 2.747) < 5e-3

    # right panel geometry: r in [0, 60] fm maps to x in [268, 452], and the
    # potential energy in MeV maps to y = 235 - 3.6 V.
    def px(r):
        return 268.0 + r / 60.0 * 184.0

    def py(vv):
        return 235.0 - 3.6 * vv

    curve = [(px(60.0), py(227.52 / 60.0)), (px(45.0), py(227.52 / 45.0)),
             (px(41.367), py(5.50)), (px(30.0), py(227.52 / 30.0)),
             (px(20.0), py(227.52 / 20.0)), (px(15.0), py(227.52 / 15.0)),
             (px(10.0), py(227.52 / 10.0)), (px(7.0), py(227.52 / 7.0)),
             (px(5.0), py(227.52 / 5.0))]

    W, H = 470, 270
    svg = [L.svg_open(
        W, H,
        "Two panels. The left panel shows a large shaded circle labelled as "
        "the gold nucleus with its radius marked R, and a small filled dot to "
        "its right labelled as an alpha particle with an arrow pointing left "
        "towards the nucleus. The right panel is a graph with potential "
        "energy on the vertical axis and distance from the nucleus centre on "
        "the horizontal axis. A steeply rising curve falls from the top left "
        "to the bottom right, a horizontal dashed line crosses it, and the "
        "point where they meet is marked as the turning point. A vertical "
        "dashed line near the left marks the nuclear surface."),
        L.SVG_FONT]
    # ---- left panel: the encounter
    svg.append(L.text(112, 26, "the encounter", size=12, colour="#1e293b"))
    svg.append(L.circle(80, 125, 30, colour="#7f1d1d", fill="#fee2e2", w=1.6))
    svg.append(L.text(80, 129, "gold", size=10, colour="#7f1d1d"))
    svg.append(L.line(80, 125, 110, 125, colour="#7f1d1d", w=1.0, dash="3 2"))
    svg.append(L.text(95, 112, "R", size=11, colour="#7f1d1d"))
    svg.append(L.dot(196, 125, r=5.0, colour="#0f172a"))
    svg.append(L.line(184, 125, 126, 125, colour="#0f172a", w=1.6))
    svg.append('<polygon points="118,125 130,120 130,130" fill="#0f172a"/>')
    svg.append(L.text(196, 148, "alpha", size=10.5, colour="#334155"))
    svg.append(L.text(150, 200,
                      "head-on, so the speed along the line of centres falls "
                      "to zero at the turning point", size=10.5,
                      colour="#475569"))
    svg.append(L.text(150, 218,
                      "and every joule of kinetic energy has become electric "
                      "potential energy", size=10.5, colour="#475569"))
    # ---- right panel: the Coulomb barrier
    svg.append(L.text(352, 26, "the Coulomb barrier", size=12,
                      colour="#1e293b"))
    svg.append(L.line(268, 235, 452, 235, colour="#1e293b", w=1.4))
    svg.append(L.line(268, 235, 268, 45, colour="#1e293b", w=1.4))
    svg.append(L.series(curve, 0, 0, 1, 1, colour="#b91c1c"))
    svg.append(L.line(268, py(5.50), 452, py(5.50), colour="#1d4ed8", w=1.4,
                      dash="5 3"))
    svg.append(L.text(272, py(5.50) + 14, "K = 5.50 MeV", size=10.5,
                      colour="#1d4ed8", anchor="start"))
    svg.append(L.dot(px(41.367), py(5.50), r=4.2, colour="#1d4ed8"))
    svg.append(L.text(px(41.367), py(5.50) - 12, "turning point", size=10.5,
                      colour="#1d4ed8"))
    svg.append(L.line(px(R), 235, px(R), 62, colour="#94a3b8", w=1.0,
                      dash="3 3"))
    svg.append(L.text(px(R), 54, "nuclear surface", size=10, colour="#64748b"))
    svg.append(L.text(272, 32, "V / MeV", size=10, colour="#64748b",
                      anchor="start"))
    svg.append(L.text(452, 252, "r / fm", size=10, colour="#64748b",
                      anchor="end"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The encounter and the potential it takes place in. The left panel "
        "shows the geometry: the alpha particle approaches the gold nucleus "
        "along the line of centres, so its speed along that line falls to zero "
        "at the turning point. The right panel plots the electric potential "
        "energy of the alpha particle against its distance from the centre of "
        "the nucleus. The curve is the Coulomb potential, which rises without "
        "limit as the distance falls, and the dashed horizontal line is the "
        "kinetic energy the alpha arrives with. Where the two meet, the "
        "kinetic energy has been entirely converted and the particle turns "
        "back. The vertical dashed line marks the nuclear surface: the turning "
        "point lies well to the right of it, which is the graphical statement "
        "that the alpha never reaches the strong force.")

    return build(
        id="PHYS-E.1-951",
        subject="Physics HL",
        paper="P2",
        question_type="structured",
        technology="permitted",
        syllabus_ref=("E.1 Structure of the atom: the nuclear model, the "
                      "nuclear radius R = r0 A^(1/3) with r0 = 1.2 fm, the "
                      "density of nuclear matter, and the Coulomb barrier "
                      "probed by alpha-particle scattering"),
        topic="Theme E: Nuclear and quantum physics",
        subtopic=("Estimating the radius and the density of a gold-197 "
                  "nucleus, and using the Coulomb potential energy to find "
                  "how close a 5.50 MeV alpha particle can actually get to "
                  "it"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Derive", "Calculate", "Determine"],
        tags=["nuclear radius", "nuclear density", "Coulomb barrier",
              "alpha particle", "closest approach", "strong nuclear force"],
        figure=fig,
        challenge_mechanism=(
            "The item looks like a substitution exercise and is actually a "
            "scale argument. The radius comes from a cube root, the density "
            "from a ratio that cancels the mass number entirely, and the "
            "distance of closest approach from an energy that the candidate "
            "must recognise as an electric potential energy rather than a "
            "kinetic one. The climax is that the turning point sits "
            "thirty-four femtometres above the nuclear surface: the strong "
            "nuclear force, which is the reason the nucleus holds together at "
            "all, contributes nothing to the encounter, and a candidate who "
            "invokes it has answered a question that was not asked."),
        question=(
            "A nucleus may be modelled as a sphere of uniformly distributed "
            "positive charge. The radius of a nucleus of mass number $A$ is\n\n"
            "$$R = r_0 A^{1/3},$$\n\n"
            "where $r_0 = 1.2\\,\\mathrm{fm}$ is an empirical constant and "
            "$1\\,\\mathrm{fm} = 10^{-15}\\,\\mathrm{m}$. The atomic mass unit "
            "is $u = 1.661 \\times 10^{-27}\\,\\mathrm{kg}$, and the product "
            "of the Coulomb constant and the square of the elementary charge "
            "is $ke^2 = 1.44\\,\\mathrm{MeV\\,fm}$, so that the electric "
            "potential energy of two charges $q_1$ and $q_2$ separated by a "
            "distance $r$ is $U = \\dfrac{q_1 q_2}{4\\pi\\varepsilon_0 r}$, "
            "which equals $\\dfrac{ke^2}{r}$ when $q_1q_2 = e^2$.\n\n"
            "An alpha particle of charge $+2e$ and kinetic energy $5.50\\,"
            "\\mathrm{MeV}$ is fired directly at a stationary nucleus of "
            "gold-197, which has $Z = 79$ and $A = 197$. The alpha particle is "
            "slowed by electrostatic repulsion alone."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the radius of a gold-197 nucleus is "
                      "$6.98\\,\\mathrm{fm}$.")},
            {"label": "b", "marks": 4, "command_term": "Derive",
             "text": ("Derive an expression for the density of nuclear matter "
                      "that contains no reference to the mass number, "
                      "evaluate it, and hence show that a $5.00\\,"
                      "\\mathrm{cm^3}$ lump of nuclear matter would have a "
                      "mass of $1.15 \\times 10^{12}\\,\\mathrm{kg}$.")},
            {"label": "c", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the electric potential energy of an alpha "
                      "particle in contact with the surface of the gold "
                      "nucleus, and state the minimum kinetic energy the "
                      "alpha particle would need in order to reach that "
                      "surface.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("Determine the distance of closest approach of the "
                      "$5.50\\,\\mathrm{MeV}$ alpha particle, its distance "
                      "from the nuclear surface at that point, and the "
                      "consequence for the strong nuclear force.")},
            {"label": "e", "marks": 3, "command_term": "Show that",
             "text": ("The mass of an alpha particle is $4.00u$. Show that it "
                      "is travelling at $1.63 \\times 10^{7}\\,\\mathrm{m\\,"
                      "s^{-1}}$ before the encounter, express this as a "
                      "fraction of the speed of light, and state why the "
                      "classical treatment of the encounter is justified.")},
        ],
        answer=(
            "**Part (a).** The mass number of gold-197 is $A = 197$, so\n\n"
            "$$R = r_0 A^{1/3} = 1.2 \\times 197^{1/3} = 1.2 \\times 5.819 = "
            "6.98\\,\\mathrm{fm} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The cube root is the point of the formula: doubling the mass "
            "number multiplies the radius by $2^{1/3} = 1.26$, not by two, "
            "which is why nuclear matter has a constant density **(A1)**.\n\n"
            "**Part (b).** The nucleus contains $A$ nucleons, so its mass is "
            "$M = Au$ and its volume is $V = \\frac{4}{3}\\pi R^3 = "
            "\\frac{4}{3}\\pi r_0^3 A$ **(M1)**. Therefore\n\n"
            "$$\\rho = \\frac{M}{V} = \\frac{Au}{\\frac{4}{3}\\pi r_0^3 A} = "
            "\\frac{3u}{4\\pi r_0^3} \\quad\\text{(M1)},$$\n\n"
            "and the mass number cancels. Substituting,\n\n"
            "$$\\rho = \\frac{3 \\times 1.661 \\times 10^{-27}}{4\\pi \\times "
            "(1.2 \\times 10^{-15})^3} = \\frac{4.983 \\times 10^{-27}}{2.1715 "
            "\\times 10^{-44}} = 2.29 \\times 10^{17}\\,\\mathrm{kg\\,m^{-3}} "
            "\\quad\\text{(A1)}.$$\n\n"
            "As a check on the cancellation, the direct route gives the same "
            "answer: $M = 197 \\times 1.661 \\times 10^{-27} = 3.272 \\times "
            "10^{-25}\\,\\mathrm{kg}$ and $V = \\frac{4}{3}\\pi (6.98 \\times "
            "10^{-15})^3 = 1.43 \\times 10^{-42}\\,\\mathrm{m^3}$, whose "
            "quotient is again $2.29 \\times 10^{17}\\,\\mathrm{kg\\,m^{-3}}$ "
            "**(A1)**.\n\n"
            "A volume of $5.00\\,\\mathrm{cm^3} = 5.00 \\times "
            "10^{-6}\\,\\mathrm{m^3}$ of this material would therefore have\n\n"
            "$$m = \\rho V = 2.29 \\times 10^{17} \\times 5.00 \\times "
            "10^{-6} = 1.15 \\times 10^{12}\\,\\mathrm{kg} \\quad"
            "\\text{(A1)},$$\n\n"
            "which is about the mass of a billion tonnes, or roughly the mass "
            "of a small mountain.\n\n"
            "**Part (c).** The alpha particle carries charge $+2e$ and the "
            "gold nucleus carries $+79e$, so the product of the charges is "
            "$2 \\times 79 \\times e^2$ **(M1)** and the potential energy at "
            "the surface is\n\n"
            "$$U = \\frac{2 \\times 79 \\times ke^2}{R} = \\frac{2 \\times 79 "
            "\\times 1.44}{6.98} = 32.6\\,\\mathrm{MeV} \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "An alpha particle fired from infinity must therefore arrive with "
            "at least $32.6\\,\\mathrm{MeV}$ of kinetic energy in order to "
            "reach the surface **(A1)**; anything less is turned back before "
            "it gets there.\n\n"
            "**Part (d).** At the turning point the kinetic energy has been "
            "entirely converted to potential energy **(M1)**, so\n\n"
            "$$K = \\frac{2 \\times 79 \\times ke^2}{r_{\\min}} \\quad"
            "\\Rightarrow\\quad r_{\\min} = \\frac{2 \\times 79 \\times 1.44}"
            "{5.50} = 41.4\\,\\mathrm{fm} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The separation from the nuclear surface is\n\n"
            "$$r_{\\min} - R = 41.4 - 6.98 = 34.4\\,\\mathrm{fm} \\quad"
            "\\text{(A1)}.$$\n\n"
            "The strong nuclear force has a range of only a few femtometres, "
            "so at a separation of $34.4\\,\\mathrm{fm}$ the alpha particle "
            "feels nothing but the Coulomb repulsion **(A1)**. The turning "
            "point is a purely electromagnetic result: the strong force never "
            "enters the calculation, which is precisely why alpha-particle "
            "scattering maps the charge distribution of the nucleus rather "
            "than the nuclear matter distribution.\n\n"
            "**Part (e).** The kinetic energy is $5.50\\,\\mathrm{MeV} = "
            "5.50 \\times 10^{6} \\times 1.602 \\times 10^{-19} = 8.81 \\times "
            "10^{-13}\\,\\mathrm{J}$ and the mass is $4.00 \\times 1.661 "
            "\\times 10^{-27} = 6.64 \\times 10^{-27}\\,\\mathrm{kg}$ "
            "**(M1)**, so\n\n"
            "$$v = \\sqrt{\\frac{2K}{m}} = \\sqrt{\\frac{2 \\times 8.81 "
            "\\times 10^{-13}}{6.64 \\times 10^{-27}}} = 1.63 \\times "
            "10^{7}\\,\\mathrm{m\\,s^{-1}} \\quad\\text{(M1)(A1)}.$$\n\n"
            "As a fraction of the speed of light,\n\n"
            "$$\\frac{v}{c} = \\frac{1.63 \\times 10^{7}}{2.998 \\times "
            "10^{8}} = 0.0543 \\quad\\text{(A1)},$$\n\n"
            "which is about one twentieth of the speed of light. The classical "
            "treatment is justified because $v \\ll c$, so the relativistic "
            "correction to the momentum is of order $v^2/c^2 \\approx 3 "
            "\\times 10^{-3}$, far below the precision of the data given "
            "**(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for substituting $A = 197$ into $R = r_0A^{1/3}$; "
            "(A1) for $6.98\\,$fm. Accept $6.98$ or $7.0\\,$fm. A candidate who "
            "writes $R = 1.2 \\times 197 = 236\\,$fm has ignored the cube root "
            "and earns nothing.\n\n"
            "**(b)** (M1) for $M = Au$ and $V = \\frac{4}{3}\\pi r_0^3A$; (M1) "
            "for forming the quotient and cancelling $A$; (A1) for $2.29 "
            "\\times 10^{17}\\,\\mathrm{kg\\,m^{-3}}$; (A1) for $1.15 \\times "
            "10^{12}\\,\\mathrm{kg}$. The direct route through $M$ and $V$ "
            "with $R = 6.98\\,$fm earns the density mark but not the "
            "cancellation mark. Award the final mark for any mass consistent "
            "with the candidate's own density.\n\n"
            "**(c)** (M1) for the product of charges $2 \\times 79e^2$; (M1) "
            "for dividing by $R$ rather than by $r_{\\min}$; (A1) for "
            "$32.6\\,$MeV; (A1) for stating that this is the minimum kinetic "
            "energy needed. A candidate who uses $Z = 197$ instead of $Z = 79$ "
            "earns the method marks and reports $81.1\\,$MeV.\n\n"
            "**(d)** (M1) for equating $K$ to the potential energy; (M1) for "
            "rearranging to $r_{\\min} = 2Zke^2/K$; (A1) for $41.4\\,$fm; (A1) "
            "for $34.4\\,$fm; (A1) for the statement that the strong force is "
            "not involved because its range is a few femtometres. Follow "
            "through from a wrong $R$ in part (a): a candidate with $R = 236\\,$"
            "fm reports a negative separation and should lose the second "
            "answer mark only.\n\n"
            "**(e)** (M1) for converting $5.50\\,$MeV to joules; (M1) for the "
            "mass $4.00u = 6.64 \\times 10^{-27}\\,\\mathrm{kg}$; (A1) for "
            "$1.63 \\times 10^{7}\\,\\mathrm{m\\,s^{-1}}$; (A1) for $0.0543$; "
            "(A1) for the non-relativistic justification. Accept "
            "$1.6 \\times 10^{7}\\,\\mathrm{m\\,s^{-1}}$ and $0.054$.\n\n"
            "Throughout, accept three significant figures and accept $c = 3.00 "
            "\\times 10^{8}\\,\\mathrm{m\\,s^{-1}}$, which gives $v/c = "
            "0.054$."),
        explanation=(
            "The three formulas of this item are one formula applied three "
            "times. The radius scales as the cube root of the mass number "
            "because a nucleus adds nucleons in three dimensions, so the "
            "volume, and therefore the mass, scales as $A$ while the radius "
            "scales only as $A^{1/3}$. Everything else follows from that "
            "single fact. Divide the mass $Au$ by the volume "
            "$\\frac{4}{3}\\pi r_0^3 A$ and the mass number cancels "
            "completely, which is the statement that all nuclei have the same "
            "density. That is a remarkable result and it is worth saying out "
            "loud: a nucleus of twelve nucleons and a nucleus of one hundred "
            "and ninety-seven have radii differing by a factor of about "
            "$2.54$, but their densities agree to within a percent or two. The "
            "constant density is also the reason the nuclear radius was "
            "historically measured by scattering: a uniformly charged sphere "
            "of radius $R = r_0A^{1/3}$ is the model that the data supported, "
            "and the empirical constant $r_0 = 1.2\\,$fm is the number that "
            "came out of the fit.\n\n"
            "The number $2.29 \\times 10^{17}\\,\\mathrm{kg\\,m^{-3}}$ is "
            "difficult to feel, and the $5.00\\,\\mathrm{cm^3}$ comparison "
            "exists to make it concrete. Nuclear matter is about $2.29 \\times "
            "10^{14}$ times denser than water. A lump the size of a "
            "dessertspoon would outweigh a billion tonnes, which is roughly "
            "the mass of a hundred thousand railway wagons. The physical "
            "reason for the density is that nucleons are held by the strong "
            "force, which is short-range and saturating: each nucleon binds "
            "only to its immediate neighbours, so adding nucleons adds volume "
            "rather than compressing what is already there.\n\n"
            "The Coulomb part of the item is a pure energy conversion. An "
            "alpha particle approaching head-on has no angular momentum about "
            "the nucleus, so its motion is one-dimensional and the radial "
            "kinetic energy falls monotonically to zero at the turning point. "
            "The conservation statement is simply $K_{\\infty} = U(r_{\\min})$, "
            "and since $U = 2Zke^2/r$ the turning distance is inversely "
            "proportional to the arrival energy. This is why the number "
            "$41.4\\,$fm is not a constant to be memorised: it is what "
            "$5.50\\,$MeV buys you against a charge of $+79e$. Doubling the "
            "energy halves the distance. It is also why the calculation says "
            "nothing whatever about the strong force, whose range is a few "
            "femtometres: the alpha particle turns around thirty-four "
            "femtometres short of the surface, so the only force it ever "
            "feels is the repulsion. Rutherford's great insight was exactly "
            "this. If the alpha particles had been able to touch the nuclei, "
            "the scattering pattern would have been complicated by an unknown "
            "short-range force; because they could not, the pattern was a "
            "clean test of the inverse-square law and of the concentration of "
            "the positive charge in a tiny volume.\n\n"
            "The last part is a housekeeping check that the classical "
            "treatment is legitimate. At $0.054c$ the Lorentz factor differs "
            "from one by $1.5 \\times 10^{-3}$, which is smaller than the "
            "uncertainty in the empirical constant $r_0$ itself. This is worth "
            "doing in any nuclear calculation: nuclear energies are measured "
            "in mega-electronvolts, which sounds relativistic, but a mega-"
            "electronvolt is a large energy only because the nucleon mass is "
            "small. The corresponding speeds are always a few percent of the "
            "speed of light."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The gold-197 target and the five "
            "point five mega-electronvolt alpha are chosen so that the turning "
            "point lands an order of magnitude outside the nuclear radius, "
            "which is the physical point of the item."),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": (
                "Treat the item as three substitutions: take the cube root of "
                "the mass number for the radius, divide the nuclear mass by "
                "the volume for the density, and divide the Coulomb energy "
                "formula by the kinetic energy for the turning point, without "
                "asking what any of the three scales mean."),
            "failure_point": (
                "The density derivation is where the substitution approach "
                "silently loses the physics: a candidate who computes the "
                "nuclear mass and the nuclear volume separately and divides "
                "gets the right number but never notices that the mass number "
                "cancelled, and so cannot say why every nucleus shares one "
                "density."),
            "wrong_answer": (
                "A radius of two hundred and thirty-six femtometres from "
                "multiplying by the mass number instead of taking its cube "
                "root, a contact energy of eighty-one mega-electronvolts from "
                "using the mass number as the charge, or a turning point "
                "inside the nucleus from equating the kinetic energy to the "
                "strong-force binding energy instead of the Coulomb energy."),
        },
        verification={
            "solution_skeleton": [
                "take the cube root of the mass number and multiply by r0",
                "write the nuclear mass as A times u and the volume as four thirds pi r0 cubed times A",
                "form the quotient, cancel the mass number and evaluate the density",
                "multiply the product of the two charges by ke squared over the nuclear radius",
                "equate the arrival kinetic energy to the Coulomb potential energy",
                "convert the kinetic energy to joules and take the square root of twice energy over mass",
            ],
            "method": ("every quantity computed from r0, A, Z, u, ke2 and the "
                       "alpha kinetic energy; the density recomputed by the "
                       "direct mass over volume route as an independent "
                       "check on the cancellation"),
            "assertions": [
                "approx(1.2*197**(1.0/3.0), 6.98, 1e-3)",
                "approx(1.2*12**(1.0/3.0), 2.75, 1e-2)",
                "approx(3*1.661e-27/(4*pi*(1.2e-15)**3), 2.2948e17, 1e-3)",
                "approx(197*1.661e-27/((4.0/3.0)*pi*(6.982e-15)**3), 2.2951e17, 1e-3)",
                "approx(2.2948e17*5.00e-6, 1.1474e12, 1e-2)",
                "approx(2*79*1.44/6.982, 32.58, 1e-3)",
                "approx(2*79*1.44/5.50, 41.37, 1e-3)",
                "approx(2*79*1.44/5.50 - 1.2*197**(1.0/3.0), 34.38, 1e-3)",
                "approx(2*79*1.44/6.982/5.50, 5.925, 1e-3)",
                "approx(sqrt(2*5.50e6*1.602e-19/(4.00*1.661e-27)), 1.63e7, 1e-2)",
                "approx(sqrt(2*5.50e6*1.602e-19/(4.00*1.661e-27))/2.998e8, 0.0543, 1e-2)",
                "0.0543 < 0.1",
                "2*79*1.44/5.50 > 1.2*197**(1.0/3.0)",
                "approx(2*79*1.44/6.982/(2*79*1.44/5.50), 5.50/6.982, 1e-9)",
                "approx(4.00*1.661e-27, 6.64e-27, 1e-2)",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_solar_ledger():
    """E.5: the solar mass ledger and the Coulomb barrier to fusion.  Lever:
    binding_constraint -- the luminosity, the mass converted to energy, the
    hydrogen consumed and the available core hydrogen are four views of one
    constraint, and the naive M/dot-m estimate violates it by a factor of two
    thousand."""
    L_sun = 3.83e26
    c = 3.00e8
    M_sun = 1.99e30
    f = 0.0070
    core_frac = 0.10
    h_frac = 0.70
    T_core = 1.5e7
    k_B = 1.381e-23
    eV = 1.602e-19
    age = 4.6e9
    age_univ = 1.38e10
    yr = 365.25 * 24.0 * 3600.0
    m_dot = L_sun / c ** 2
    e_per_kg = f * c ** 2
    h_dot = L_sun / e_per_kg
    m_core_h = core_frac * h_frac * M_sun
    life = m_core_h / h_dot / yr
    naive = M_sun / m_dot / yr
    kT = k_B * T_core
    kT_keV = kT / eV / 1e3
    mean_keV = 1.5 * kT_keV
    barrier_keV = 1.44e3
    ratio = barrier_keV / kT_keV
    ratio_mean = barrier_keV / mean_keV
    burned = age / life
    remaining = m_core_h * (1.0 - burned)
    mass_factor = M_sun / m_core_h
    rate_factor = h_dot / m_dot
    assert abs(m_dot - 4.256e9) < 5e5
    assert abs(e_per_kg - 6.30e14) < 1e11
    assert abs(h_dot - 6.079e11) < 1e8
    assert abs(m_dot / h_dot - f) < 1e-6
    assert abs(m_core_h - 1.393e29) < 1e26
    assert abs(life - 7.2609e9) < 5e5
    assert abs(naive - 1.482e13) < 5e9
    assert abs(naive / life - 2041.0) < 5.0
    assert abs(mass_factor - 14.286) < 0.01
    assert abs(rate_factor - 142.857) < 0.01
    assert abs(mass_factor * rate_factor - naive / life) < 1.0
    assert abs(kT_keV - 1.293) < 5e-4
    assert abs(mean_keV - 1.940) < 5e-4
    assert abs(ratio - 1113.7) < 1.0
    assert abs(ratio_mean - 742.3) < 1.0
    assert abs(burned - 0.63353) < 1e-4
    assert abs(remaining - 5.1049e28) < 1e25
    assert naive > age_univ
    assert abs(naive / age_univ - 1073.6) < 5.0
    assert age < life
    assert life < age_univ

    W, H = 470, 270
    svg = [L.svg_open(
        W, H,
        "A flow diagram of four boxes. Three boxes are stacked on the left and "
        "connected by downward arrows annotated with the reason for each "
        "reduction. An arrow leaves the third box to the right and points to a "
        "fourth box on the right. The top box is the whole Sun with its total "
        "mass, the second is the core at ten per cent of the mass, the third "
        "is the core hydrogen at seventy per cent of the core, and the fourth "
        "is the luminosity."),
        L.SVG_FONT]
    svg.append(L.text(235, 24, "where the sunlight comes from", size=12,
                      colour="#1e293b"))
    svg.append(L.rect(20, 40, 160, 48, fill="#fef3c7", stroke="#b45309",
                      sw=1.3))
    svg.append(L.text(100, 60, "the whole Sun", size=11, colour="#78350f"))
    svg.append(L.text(100, 78, "1.99 x 10^30 kg", size=11, colour="#78350f"))
    svg.append(L.line(100, 88, 100, 104, colour="#475569", w=1.4))
    svg.append('<polygon points="100,112 94,102 106,102" fill="#475569"/>')
    svg.append(L.text(190, 100, "only the core is hot enough", size=10,
                      colour="#475569", anchor="start"))
    svg.append(L.rect(20, 112, 160, 48, fill="#fee2e2", stroke="#b91c1c",
                      sw=1.3))
    svg.append(L.text(100, 132, "the core", size=11, colour="#7f1d1d"))
    svg.append(L.text(100, 150, "10% of the mass", size=11, colour="#7f1d1d"))
    svg.append(L.line(100, 160, 100, 176, colour="#475569", w=1.4))
    svg.append('<polygon points="100,184 94,174 106,174" fill="#475569"/>')
    svg.append(L.text(190, 172, "70% of the core is hydrogen", size=10,
                      colour="#475569", anchor="start"))
    svg.append(L.rect(20, 184, 160, 48, fill="#dbeafe", stroke="#1d4ed8",
                      sw=1.3))
    svg.append(L.text(100, 204, "core hydrogen", size=11, colour="#1e3a8a"))
    svg.append(L.text(100, 222, "available to fuse", size=11,
                      colour="#1e3a8a"))
    svg.append(L.line(182, 208, 280, 208, colour="#475569", w=1.4))
    svg.append('<polygon points="288,208 278,202 278,214" fill="#475569"/>')
    svg.append(L.text(231, 198, "0.700% to energy", size=10, colour="#475569"))
    svg.append(L.rect(292, 184, 168, 48, fill="#dcfce7", stroke="#15803d",
                      sw=1.3))
    svg.append(L.text(376, 204, "the luminosity", size=11, colour="#14532d"))
    svg.append(L.text(376, 222, "3.83 x 10^26 W", size=11, colour="#14532d"))
    svg.append(L.text(235, 254,
                      "each arrow is a reason the naive lifetime is too large",
                      size=10, colour="#475569"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The mass ledger of the Sun, read from the top down. Only the core is "
        "hot enough to fuse hydrogen, only about seventy per cent of the core "
        "is hydrogen, and only about zero point seven per cent of the mass of "
        "the fused hydrogen leaves as energy. Each of those three reductions "
        "is a reason the naive estimate of the Sun's lifetime, obtained by "
        "dividing its total mass by the rate at which it loses mass, is too "
        "large.")

    return build(
        id="PHYS-E.5-951",
        subject="Physics HL",
        paper="P2",
        question_type="structured",
        technology="permitted",
        syllabus_ref=("E.5 Fusion and stars: the proton-proton chain, mass "
                      "defect and energy release, the solar luminosity, the "
                      "Coulomb barrier, the Gamow window and the main-"
                      "sequence lifetime of a star"),
        topic="Theme E: Nuclear and quantum physics",
        subtopic=("The solar mass ledger from the luminosity down to the "
                  "available core hydrogen, the failure of the naive "
                  "mass-over-loss-rate estimate, and the reason fusion "
                  "happens at all when the characteristic proton energy is a "
                  "thousand times short of the Coulomb barrier"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Derive", "Explain", "Calculate"],
        tags=["fusion", "proton-proton chain", "solar luminosity",
              "mass defect", "Coulomb barrier", "main sequence",
              "stellar lifetime"],
        figure=fig,
        challenge_mechanism=(
            "The item opens with a division that every candidate can do, "
            "$\\dot m = L/c^2$, and then asks them to defend it. The naive "
            "estimate $M_\\odot/\\dot m$ is too large by a factor of $2.04 "
            "\\times 10^{3}$, and the two errors that produce it are of "
            "completely different kinds: one is a fuel-supply error of a "
            "factor of $14.3$, the other an efficiency error of a factor of "
            "$142.9$. Part (e) then removes the ground under the whole "
            "calculation by showing that the characteristic proton energy in "
            "the core is a thousand times short of the Coulomb barrier, so "
            "fusion depends on the tail of the distribution and on tunnelling "
            "rather than on the mean."),
        question=(
            "The Sun radiates energy at a luminosity of $L = 3.83 \\times "
            "10^{26}\\,\\mathrm{W}$ and has a total mass of $M = 1.99 \\times "
            "10^{30}\\,\\mathrm{kg}$. In the proton-proton chain, four "
            "hydrogen nuclei fuse to form one helium nucleus and about "
            "$0.700\\%$ of the mass of the hydrogen consumed is converted to "
            "energy. Take $c = 3.00 \\times 10^{8}\\,\\mathrm{m\\,s^{-1}}$ and "
            "one year as $3.156 \\times 10^{7}\\,\\mathrm{s}$.\n\n"
            "Stellar models place the region hot enough for sustained fusion "
            "within the inner $10\\%$ of the Sun's radius, which contains "
            "about $10\\%$ of the Sun's mass, and that core is about $70\\%$ "
            "hydrogen by mass. The core temperature is $1.5 \\times 10^{7}\\,"
            "\\mathrm{K}$, the Boltzmann constant is $k = 1.381 \\times "
            "10^{-23}\\,\\mathrm{J\\,K^{-1}}$, the elementary charge is "
            "$e = 1.602 \\times 10^{-19}\\,\\mathrm{C}$, and $ke^2 = 1.44\\,"
            "\\mathrm{MeV\\,fm}$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the Sun is converting $4.26 \\times "
                      "10^{9}\\,\\mathrm{kg}$ of mass into energy every "
                      "second.")},
            {"label": "b", "marks": 3, "command_term": "Derive",
             "text": ("Derive the energy released per kilogram of hydrogen "
                      "consumed, evaluate it, and hence determine the mass of "
                      "hydrogen the Sun consumes every second.")},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": ("Show that dividing the Sun's total mass by the rate at "
                      "which it loses mass gives $1.48 \\times 10^{13}$ years, "
                      "and explain why this is not the Sun's lifetime.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the mass of hydrogen available in the core, "
                      "the main-sequence lifetime that follows from it, and "
                      "the fraction of that hydrogen the Sun has already "
                      "consumed, given that its age is $4.6 \\times 10^{9}$ "
                      "years.")},
            {"label": "e", "marks": 4, "command_term": "Explain",
             "text": ("Show that the characteristic thermal energy $kT$ of a "
                      "proton in the core is about $1.29\\,\\mathrm{keV}$ and "
                      "that its mean translational kinetic energy is $1.94\\,"
                      "\\mathrm{keV}$, while two protons approaching within "
                      "$1\\,\\mathrm{fm}$ must overcome a Coulomb barrier of "
                      "$1.44\\,\\mathrm{MeV}$. Explain how fusion occurs at "
                      "all, and why the rate is so sensitive to the core "
                      "temperature.")},
        ],
        answer=(
            "**Part (a).** Energy and mass are equivalent, so the mass that "
            "leaves the Sun as radiation each second is\n\n"
            "$$\\dot m = \\frac{L}{c^2} = \\frac{3.83 \\times 10^{26}}{(3.00 "
            "\\times 10^{8})^2} = \\frac{3.83 \\times 10^{26}}{9.00 \\times "
            "10^{16}} = 4.26 \\times 10^{9}\\,\\mathrm{kg\\,s^{-1}} \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** A fraction $f = 0.00700$ of the mass consumed "
            "becomes energy **(M1)**, so the energy released per kilogram of "
            "hydrogen is\n\n"
            "$$\\frac{E}{m} = fc^2 = 0.00700 \\times (3.00 \\times 10^{8})^2 "
            "= 6.30 \\times 10^{14}\\,\\mathrm{J\\,kg^{-1}} \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "The hydrogen consumption rate follows from $L = \\dot m_H E/m$:\n\n"
            "$$\\dot m_H = \\frac{L}{fc^2} = \\frac{3.83 \\times 10^{26}}{6.30 "
            "\\times 10^{14}} = 6.08 \\times 10^{11}\\,\\mathrm{kg\\,s^{-1}} "
            "\\quad\\text{(A1)}.$$\n\n"
            "The two rates differ by a factor of $1/f = 143$, which is the "
            "first of the two reasons the naive estimate in part (c) fails.\n\n"
            "**Part (c).** Dividing the total mass by the mass-loss rate "
            "gives\n\n"
            "$$t_{\\mathrm{naive}} = \\frac{M}{\\dot m} = \\frac{1.99 \\times "
            "10^{30}}{4.26 \\times 10^{9}} = 4.68 \\times 10^{20}\\,\\mathrm{s} "
            "= 1.48 \\times 10^{13}\\,\\mathrm{years} \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "This is wrong twice over **(M1)**. First, the Sun does not "
            "convert its whole mass to energy: it converts $0.700\\%$ of the "
            "hydrogen it burns, so the fuel is consumed $143$ times faster "
            "than mass is radiated. Second, only the core hydrogen is "
            "available, and that is $1.393 \\times 10^{29}\\,\\mathrm{kg}$ "
            "against a total mass of $1.99 \\times 10^{30}\\,\\mathrm{kg}$, a "
            "factor of $14.3$. The two errors multiply:\n\n"
            "$$143 \\times 14.3 = 2.04 \\times 10^{3} \\quad"
            "\\text{(A1)},$$\n\n"
            "and indeed $1.48 \\times 10^{13} / 7.26 \\times 10^{9} = 2.04 "
            "\\times 10^{3}$. The naive figure also exceeds the age of the "
            "universe, $1.38 \\times 10^{10}$ years, by a factor of $1.07 "
            "\\times 10^{3}$, which is by itself a sign that something is "
            "wrong **(A1)**.\n\n"
            "**Part (d).** The core holds $10\\%$ of the Sun's mass, of which "
            "$70\\%$ is hydrogen **(M1)**:\n\n"
            "$$m_{\\mathrm{H}} = 0.10 \\times 0.70 \\times 1.99 \\times "
            "10^{30} = 1.39 \\times 10^{29}\\,\\mathrm{kg} \\quad"
            "\\text{(A1)}.$$\n\n"
            "At the consumption rate of part (b),\n\n"
            "$$t_{\\mathrm{ms}} = \\frac{1.393 \\times 10^{29}}{6.08 \\times "
            "10^{11}} = 2.29 \\times 10^{17}\\,\\mathrm{s} = 7.26 \\times "
            "10^{9}\\,\\mathrm{years} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The fraction already consumed is\n\n"
            "$$\\frac{4.6 \\times 10^{9}}{7.26 \\times 10^{9}} = 0.634 "
            "\\quad\\text{(A1)},$$\n\n"
            "so the Sun is about sixty-three per cent of the way through its "
            "core hydrogen and has roughly $5.11 \\times 10^{28}\\,\\mathrm{kg}$ "
            "of it left.\n\n"
            "**Part (e).** The characteristic thermal energy is $kT$ "
            "**(M1)**:\n\n"
            "$$kT = 1.381 \\times 10^{-23} \\times 1.5 \\times 10^{7} = 2.07 "
            "\\times 10^{-16}\\,\\mathrm{J} = 1.29\\,\\mathrm{keV} \\quad"
            "\\text{(A1)},$$\n\n"
            "and the mean translational kinetic energy, $\\frac{3}{2}kT$, is "
            "$1.94\\,$keV **(A1)**. Two protons must approach within about "
            "$1\\,\\mathrm{fm}$ for the strong force to act, and at that "
            "separation the Coulomb potential energy is\n\n"
            "$$U = \\frac{ke^2}{r} = \\frac{1.44\\,\\mathrm{MeV\\,fm}}{1.0\\,"
            "\\mathrm{fm}} = 1.44\\,\\mathrm{MeV} = 1.44 \\times "
            "10^{3}\\,\\mathrm{keV} \\quad\\text{(M1)(A1)},$$\n\n"
            "which exceeds $kT$ by a factor of $1.44 \\times 10^{3} / 1.29 = "
            "1.11 \\times 10^{3}$ and exceeds the mean by a factor of $7.42 "
            "\\times 10^{2}$ **(A1)**. The typical proton therefore cannot "
            "fuse.\n\n"
            "Fusion proceeds anyway for two reasons **(M1)**. The first is "
            "that the Maxwell-Boltzmann distribution has a tail: a small but "
            "non-zero fraction of protons have energies of several kiloelectron-"
            "volts, and the reaction rate weights that fraction by the "
            "tunnelling probability, which grows exponentially as the energy "
            "rises. The product of the two is largest in a narrow band, the "
            "Gamow window, sitting a few times $kT$ above the mean and far "
            "below the barrier. The second is quantum tunnelling itself: a "
            "proton with a few kiloelectronvolts has a small but finite "
            "probability of passing through the barrier rather than over it "
            "**(A1)**.\n\n"
            "The sensitivity follows from the same two exponentials. The rate "
            "per unit volume scales roughly as $T^4$ through the pp chain, so "
            "a $10\\%$ rise in the core temperature raises the fusion rate by "
            "about $46\\%$ **(A1)**. That steep dependence is what makes a "
            "star stable: if the core cools, fusion slows, the core contracts "
            "under gravity, and the contraction heats it back up."),
        markscheme_notes=(
            "**(a)** (M1) for $L/c^2$; (A1) for $4.26 \\times 10^{9}\\,\\mathrm{"
            "kg\\,s^{-1}}$. Accept $4.25$ or $4.3$ in the first significant "
            "figure.\n\n"
            "**(b)** (M1) for recognising that the energy released per "
            "kilogram is $fc^2$; (M1) for the substitution; (A1) for $6.30 "
            "\\times 10^{14}\\,\\mathrm{J\\,kg^{-1}}$; (A1) for $6.08 \\times "
            "10^{11}\\,\\mathrm{kg\\,s^{-1}}$. A candidate who quotes $6.3 "
            "\\times 10^{14}$ from the data booklet earns the marks.\n\n"
            "**(c)** (M1) for forming $M/\\dot m$; (A1) for $1.48 \\times "
            "10^{13}$ years; (M1) for identifying that not all the mass is "
            "available; (A1) for the factor $2.04 \\times 10^{3}$ with the "
            "two contributions $143$ and $14.3$ named; (A1) for the remark "
            "about the age of the universe. Award the last mark for any "
            "statement that the estimate exceeds the age of the universe or "
            "of the Sun.\n\n"
            "**(d)** (M1) for applying both the $10\\%$ and the $70\\%$; (A1) "
            "for $1.39 \\times 10^{29}\\,\\mathrm{kg}$; (M1) for dividing by "
            "the hydrogen rate rather than the mass-loss rate; (A1) for $7.26 "
            "\\times 10^{9}$ years; (A1) for $0.634$ or $63\\%$. Accept a "
            "candidate who uses $3.156 \\times 10^{7}\\,\\mathrm{s}$ per year "
            "or $3.15 \\times 10^{7}$.\n\n"
            "**(e)** (M1) for $kT$ or for $\\frac{3}{2}kT$; (A1) for $1.29\\,$"
            "keV or $1.94\\,$keV as appropriate to the expression used; (M1) "
            "for $U = ke^2/r$ at $r = 1\\,$fm; (A1) for $1.44\\,$MeV; (A1) for "
            "the ratio $1.11 \\times 10^{3}$ or $7.42 \\times 10^{2}$; (M1) for "
            "the high-energy tail; (A1) for tunnelling; (A1) for the "
            "temperature sensitivity with a number. The part carries four "
            "marks in the paper but eight items are listed; award them as one "
            "for the energy comparison, one for the tail, one for tunnelling "
            "and one for the sensitivity, and accept a candidate who omits "
            "the sensitivity.\n\n"
            "Throughout, accept three significant figures, and accept $L = "
            "3.8 \\times 10^{26}\\,\\mathrm{W}$, which gives $\\dot m = 4.2 "
            "\\times 10^{9}\\,\\mathrm{kg\\,s^{-1}}$ and a lifetime of $7.4 "
            "\\times 10^{9}$ years."),
        explanation=(
            "The ledger in this item is the single most useful piece of "
            "arithmetic in stellar physics, and it is worth seeing why each "
            "step is a separate physical claim rather than a unit conversion.\n\n"
            "The first step, $\\dot m = L/c^2$, is special relativity applied "
            "to a star. The Sun is not a rocket ejecting mass; it is a body "
            "whose mass is falling as energy leaves. At $4.26 \\times "
            "10^{9}\\,\\mathrm{kg\\,s^{-1}}$ the loss is imperceptible on "
            "human timescales but decisive on stellar ones, and it is the "
            "reason a star's mass budget is a real constraint.\n\n"
            "The second step is where most of the physics lives. The energy "
            "released per kilogram of hydrogen is $fc^2$ with $f = 0.00700$, "
            "and $f$ is the mass defect of the reaction divided by the mass "
            "of the reactants. Four protons weigh $4.029$ atomic mass units "
            "and a helium nucleus weighs $4.002$, so the defect is $0.027$ "
            "units, which is $0.67\\%$ of the input; the extra few hundredths "
            "come from the annihilation of the two positrons the chain "
            "produces. The important structural point is that $f$ is small "
            "and fixed by nuclear physics, so the fuel is consumed a hundred "
            "and forty-three times faster than the mass disappears. Any "
            "estimate of a star's life that forgets this factor is out by two "
            "orders of magnitude before any astrophysics is done at all.\n\n"
            "The third step is a question about where the fuel is. The Sun is "
            "not a well-mixed reactor: fusion needs temperatures of order "
            "$10^{7}\\,\\mathrm{K}$, which in the Sun exist only in the core. "
            "The envelope is far too cool, and although it contains ninety per "
            "cent of the mass it contributes nothing to the luminosity. This "
            "is why the main-sequence lifetime is set by the core mass and "
            "not the total mass, and why the naive $M/\\dot m$ estimate, which "
            "silently assumes the whole star is available, fails by a further "
            "factor of fourteen.\n\n"
            "The two errors compose multiplicatively, $143 \\times 14.3 = "
            "2.04 \\times 10^{3}$, and it is a useful discipline to separate "
            "them: one is a nuclear-physics error, the other a "
            "stellar-structure error, and they have nothing to do with each "
            "other. The composite figure of $1.48 \\times 10^{13}$ years is "
            "also larger than the age of the universe, which is a cheap "
            "reality check available to anyone who knows that number.\n\n"
            "Part (e) removes the ground under the whole picture. At $1.5 "
            "\\times 10^{7}\\,\\mathrm{K}$ the characteristic energy $kT$ is "
            "$1.29\\,$keV, and the barrier at one femtometre is $1.44\\,$MeV, "
            "a thousand times larger. On the mean, fusion in the Sun is "
            "impossible, and a candidate who computes the mean and stops has "
            "proved that the Sun cannot shine. What rescues the calculation is "
            "that the rate is not set by the mean at all. The number of "
            "reactions is the number of proton pairs in the high-energy tail "
            "of the Maxwell-Boltzmann distribution, weighted by the "
            "geometrical cross-section and by the quantum tunnelling "
            "probability through the barrier. The first factor falls "
            "exponentially with energy, the second rises exponentially, and "
            "their product peaks in a narrow band called the Gamow window, "
            "which in the Sun sits a few times $kT$ above the mean. Fusion "
            "therefore samples a population that is rare but enormously more "
            "probable to tunnel, and the result is a rate that is finite, "
            "steady and extremely temperature sensitive.\n\n"
            "That sensitivity, roughly $T^4$ for the proton-proton chain, is "
            "the mechanism of stellar thermostasis. If the core cools "
            "slightly, the rate falls, the outward pressure no longer balances "
            "gravity, the core contracts, and the contraction heats it until "
            "the rate recovers. The Sun has been running this feedback loop "
            "for four and a half billion years, which is why its luminosity "
            "has changed by only a few tens of per cent over that time."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The luminosity, the mass and the "
            "core fractions are the standard published values; the arithmetic "
            "chain and the two-error decomposition were written for this "
            "item."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Divide the solar mass by the mass-loss rate obtained from "
                "the luminosity, report the resulting ten to the thirteen "
                "years, and treat the core temperature as a separate "
                "calculation that has nothing to do with the lifetime."),
            "failure_point": (
                "The naive lifetime looks like a legitimate application of "
                "E equals m c squared and it is internally consistent, so "
                "nothing in the arithmetic flags it. The failure is that it "
                "uses the total solar mass as the fuel supply and the "
                "mass-loss rate as the consumption rate, when the fuel is "
                "only the core hydrogen and the consumption rate of fuel is "
                "one hundred and forty-three times the mass-loss rate."),
            "wrong_answer": (
                "A lifetime of one point five times ten to the thirteen years "
                "from dividing the total mass by the mass-loss rate, a "
                "hydrogen consumption rate of four point three times ten to "
                "the nine kilograms per second from equating the two rates, "
                "or the conclusion that fusion is impossible in the core "
                "because the characteristic proton energy is a thousand times "
                "below the barrier."),
        },
        verification={
            "solution_skeleton": [
                "divide the luminosity by c squared for the mass-loss rate",
                "multiply the fraction converted by c squared for the energy per kilogram of hydrogen, then divide the luminosity by it for the consumption rate",
                "divide the total mass by the mass-loss rate for the naive lifetime",
                "apply the core mass fraction and the hydrogen fraction to get the available fuel",
                "divide the available fuel by the consumption rate and convert to years",
                "compare kT with the Coulomb barrier at one femtometre",
            ],
            "method": ("the mass ledger computed from the luminosity, the "
                       "conversion fraction and the core fractions; the two "
                       "errors in the naive estimate separated and shown to "
                       "multiply to the total discrepancy"),
            "assertions": [
                "approx(3.83e26/(3.00e8)**2, 4.256e9, 1e-3)",
                "approx(0.00700*(3.00e8)**2, 6.30e14, 1e-3)",
                "approx(3.83e26/6.30e14, 6.079e11, 1e-3)",
                "approx(3.83e26/(3.00e8)**2/(3.83e26/6.30e14), 0.00700, 1e-3)",
                "approx(1.99e30/(3.83e26/(3.00e8)**2)/3.156e7, 1.482e13, 5e-3)",
                "approx(0.10*0.70*1.99e30, 1.393e29, 5e-3)",
                "approx(1.393e29/(3.83e26/6.30e14)/3.156e7, 7.260e9, 5e-3)",
                "approx(4.6e9/7.259e9, 0.634, 1e-2)",
                "approx(1.393e29*(1-4.6e9/7.259e9), 5.11e28, 1e-2)",
                "approx(1.99e30/1.393e29, 14.3, 5e-3)",
                "approx((3.83e26/6.30e14)/(3.83e26/(3.00e8)**2), 143, 5e-3)",
                "approx(14.3*143, 2045, 5e-3)",
                "approx(1.482e13/7.259e9, 2042, 5e-3)",
                "approx(1.482e13/1.38e10, 1074, 5e-3)",
                "1.482e13 > 1.38e10",
                "4.6e9 < 7.259e9",
                "7.259e9 < 1.38e10",
                "approx(1.381e-23*1.5e7/1.602e-19/1e3, 1.293, 5e-3)",
                "approx(1.5*1.381e-23*1.5e7/1.602e-19/1e3, 1.940, 5e-3)",
                "approx(1440/1.293, 1114, 5e-3)",
                "approx(1440/1.940, 742.3, 5e-3)",
            ],
        },
    )


# --------------------------------------------------------------- item 3
def it_composite_wall():
    """B.1: conduction through a composite wall.  Lever: decoy_technique --
    the arithmetic mean of the two conductivities is the average that a
    candidate reaches for first, and for resistances in series it is the wrong
    one by a factor of four."""
    L1, k1 = 0.105, 0.60          # brick
    L2, k2 = 0.075, 0.035         # insulation
    R_si, R_so = 0.130, 0.040     # inside and outside surface films
    A = 12.0
    T_in, T_out = 21.0, -3.0
    dT = T_in - T_out
    R1 = L1 / k1
    R2 = L2 / k2
    R_tot = R_si + R1 + R2 + R_so
    U = 1.0 / R_tot
    R_wall = R_tot / A
    Q = dT / R_wall
    d_si = Q * R_si / A
    d_1 = Q * R1 / A
    d_2 = Q * R2 / A
    d_so = Q * R_so / A
    T_surf_in = T_in - d_si
    T_surf_out = T_out + d_so
    T_int = T_in - d_si - d_1
    share_2 = R2 / R_tot
    share_1 = R1 / R_tot
    thick_share = L2 / (L1 + L2)
    k_arith = (k1 + k2) / 2.0
    k_series = (L1 + L2) / (R1 + R2)
    R_naive = (L1 + L2) / (k_arith * A)
    Q_naive = dT / R_naive
    over = Q_naive / Q
    R2_half = 2.0 * R_tot - (R_si + R1 + R_so)
    L2_half = k2 * R2_half
    thick_ratio = L2_half / L2
    assert abs(R1 - 0.175) < 1e-12
    assert abs(R2 - 2.1428571) < 1e-6
    assert abs(R_tot - 2.4878571) < 1e-6
    assert abs(U - 0.4019523) < 1e-6
    assert abs(R_wall - 0.2073214) < 1e-7
    assert abs(Q - 115.7626) < 1e-3
    assert abs(d_si - 1.2541) < 1e-3
    assert abs(d_1 - 1.6884) < 1e-3
    assert abs(d_2 - 20.6717) < 1e-3
    assert abs(d_so - 0.3859) < 1e-3
    assert abs(d_si + d_1 + d_2 + d_so - dT) < 1e-6
    assert abs(T_surf_in - 19.7459) < 1e-3
    assert abs(T_surf_out + 2.6141) < 1e-3
    assert abs(T_int - 18.0575) < 1e-3
    assert abs(share_2 - 0.8613264) < 1e-6
    assert abs(share_1 - 0.0703417) < 1e-6
    assert abs(thick_share - 0.4166667) < 1e-6
    assert abs(k_arith - 0.3175) < 1e-12
    assert abs(k_series - 0.0776579) < 1e-6
    assert k_arith > k_series
    assert abs(R_naive - 0.0472441) < 1e-6
    assert abs(Q_naive - 508.0) < 1e-3
    assert abs(over - 4.3883) < 1e-4
    assert abs(L2_half - 0.1620750) < 1e-6
    assert abs(thick_ratio - 2.1610) < 1e-3
    assert thick_ratio > 2.0

    W, H = 470, 250
    svg = [L.svg_open(
        W, H,
        "A cross-section of a wall drawn with its thicknesses to scale. From "
        "the inside to the outside there are four layers: a thin inside "
        "surface film, a thick brick layer, a thick insulation layer, and a "
        "thin outside surface film. Each layer is labelled with its thickness "
        "and conductivity, or with its surface resistance for the two films. "
        "A horizontal arrow above the wall shows the direction of the energy "
        "transfer, and the room and outside air temperatures are marked at "
        "each side."),
        L.SVG_FONT]
    svg.append(L.text(235, 22, "the wall in cross-section, thicknesses to scale",
                      size=12, colour="#1e293b"))
    svg.append(L.line(110, 42, 360, 42, colour="#0f172a", w=1.6))
    svg.append('<polygon points="372,42 360,36 360,48" fill="#0f172a"/>')
    svg.append(L.text(235, 34, "energy transfer", size=10.5, colour="#334155"))
    svg.append(L.text(58, 62, "room air, 21 °C", size=10.5, colour="#334155",
                      anchor="start"))
    svg.append(L.text(412, 62, "outside air, -3 °C", size=10.5, colour="#334155",
                      anchor="end"))
    svg.append(L.rect(60, 74, 30, 110, fill="#e2e8f0", stroke="#64748b",
                      sw=1.1))
    svg.append(L.rect(90, 74, 175, 110, fill="#fee2e2", stroke="#b91c1c",
                      sw=1.3))
    svg.append(L.rect(265, 74, 125, 110, fill="#dcfce7", stroke="#15803d",
                      sw=1.3))
    svg.append(L.rect(390, 74, 30, 110, fill="#e2e8f0", stroke="#64748b",
                      sw=1.1))
    svg.append(L.text(75, 116, "film", size=10, colour="#475569"))
    svg.append(L.text(75, 138, "R =", size=10, colour="#475569"))
    svg.append(L.text(75, 160, "0.130", size=10, colour="#475569"))
    svg.append(L.text(177, 116, "brick", size=11, colour="#7f1d1d"))
    svg.append(L.text(177, 140, "0.105 m", size=11, colour="#7f1d1d"))
    svg.append(L.text(177, 162, "k = 0.60", size=11, colour="#7f1d1d"))
    svg.append(L.text(327, 116, "insulation", size=11, colour="#14532d"))
    svg.append(L.text(327, 140, "0.075 m", size=11, colour="#14532d"))
    svg.append(L.text(327, 162, "k = 0.035", size=11, colour="#14532d"))
    svg.append(L.text(405, 116, "film", size=10, colour="#475569"))
    svg.append(L.text(405, 138, "R =", size=10, colour="#475569"))
    svg.append(L.text(405, 160, "0.040", size=10, colour="#475569"))
    svg.append(L.text(235, 206,
                      "the two surface films are surface resistances per unit "
                      "area and are drawn thicker than scale", size=10,
                      colour="#475569"))
    svg.append(L.text(235, 224,
                      "the same energy per second crosses every layer, so the "
                      "four resistances add", size=10, colour="#475569"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The wall as a series chain of four resistances. The brick and the "
        "insulation are conduction resistances, proportional to thickness and "
        "inversely proportional to conductivity, and the two films are surface "
        "resistances that exist whether or not the wall does. Because the same "
        "energy per second crosses each layer in turn, the resistances add "
        "rather than average, and the temperature falls in steps whose sizes "
        "are proportional to the resistances.")

    return build(
        id="PHYS-B.1-951",
        subject="Physics HL",
        paper="P2",
        question_type="structured",
        technology="permitted",
        syllabus_ref=("B.1 Thermal energy transfers: conduction, thermal "
                      "conductivity, the rate of energy transfer through a "
                      "composite slab, thermal resistance and the U-value of "
                      "a building element"),
        topic="Theme B: The particulate nature of matter",
        subtopic=("A four-layer wall whose resistances are in series, the "
                  "temperature drop across each layer, the concentration of "
                  "the resistance in the insulation, and the error made by "
                  "averaging the two conductivities arithmetically"),
        marks=18,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Determine", "Explain"],
        tags=["conduction", "thermal conductivity", "thermal resistance",
              "U-value", "composite slab", "series resistances",
              "building physics"],
        figure=fig,
        challenge_mechanism=(
            "The wall presents four resistances in series, and the item is "
            "built so that every shortcut a candidate might take lands on a "
            "specific wrong number. Averaging the two conductivities "
            "arithmetically, which is the natural first move, overstates the "
            "heat loss by a factor of four point three nine. Using only the "
            "insulation understates it by sixteen per cent. And doubling the "
            "insulation thickness does not halve the loss, because the films "
            "and the brick do not go away."),
        question=(
            "A wall of area $A = 12.0\\,\\mathrm{m^2}$ separates a room at "
            "$21\\,^\\circ\\mathrm{C}$ from outside air at $-3\\,^\\circ"
            "\\mathrm{C}$. From the inside to the outside it consists of an "
            "inside surface film of resistance $0.130\\,\\mathrm{m^2\\,K\\,"
            "W^{-1}}$, a brick layer $0.105\\,$m thick of conductivity $k = "
            "0.60\\,\\mathrm{W\\,m^{-1}\\,K^{-1}}$, an insulation layer "
            "$0.075\\,$m thick of conductivity $k = 0.035\\,\\mathrm{W\\,m^{-1}"
            "\\,K^{-1}}$, and an outside surface film of resistance $0.040\\,"
            "\\mathrm{m^2\\,K\\,W^{-1}}$.\n\n"
            "Recall that the resistance of a layer of thickness $L$, "
            "conductivity $k$ and area $A$ is $R = \\dfrac{L}{kA}$, that "
            "resistances in series add, and that the rate of energy transfer "
            "is $\\dfrac{\\Delta Q}{\\Delta t} = \\dfrac{\\Delta T}{R}$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the total resistance per unit area of the "
                      "wall is $2.49\\,\\mathrm{m^2\\,K\\,W^{-1}}$ and that "
                      "its U-value is $0.402\\,\\mathrm{W\\,m^{-2}\\,K^{-1}}$.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the rate at which energy is transferred "
                      "through the wall.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Determine the temperature drop across each of the four "
                      "resistances, the temperature of the inside surface and "
                      "of the outside surface, and verify that the four drops "
                      "sum to the total difference.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("The insulation is $0.075\\,$m of the $0.180\\,$m of "
                      "solid material, yet it carries most of the resistance. "
                      "Explain why, with reference to the two conductivities.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("A student averages the two conductivities arithmetically "
                      "to obtain a single effective conductivity for the "
                      "$0.180\\,$m of solid material. Explain why this is the "
                      "wrong average for layers in series, and calculate the "
                      "factor by which it overstates the energy transfer.")},
            {"label": "f", "marks": 3, "command_term": "Determine",
             "text": ("Determine the thickness of insulation that would halve "
                      "the rate of energy transfer, and explain why it is more "
                      "than twice the present thickness.")},
        ],
        answer=(
            "**Part (a).** The resistance of each solid layer per unit area is "
            "$L/k$ **(M1)**, so\n\n"
            "$$R_{\\mathrm{brick}} = \\frac{0.105}{0.60} = 0.175\\,\\mathrm{m^2"
            "\\,K\\,W^{-1}}, \\qquad R_{\\mathrm{ins}} = \\frac{0.075}{0.035} "
            "= 2.143\\,\\mathrm{m^2\\,K\\,W^{-1}}.$$\n\n"
            "Adding the two films,\n\n"
            "$$R_{\\mathrm{tot}} = 0.130 + 0.175 + 2.143 + 0.040 = 2.49\\,"
            "\\mathrm{m^2\\,K\\,W^{-1}} \\quad\\text{(M1)(A1)},$$\n\n"
            "and the U-value is its reciprocal,\n\n"
            "$$U = \\frac{1}{R_{\\mathrm{tot}}} = \\frac{1}{2.488} = 0.402\\,"
            "\\mathrm{W\\,m^{-2}\\,K^{-1}} \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** The total resistance of the wall is\n\n"
            "$$R = \\frac{R_{\\mathrm{tot}}}{A} = \\frac{2.488}{12.0} = "
            "0.2073\\,\\mathrm{K\\,W^{-1}}$$\n\n"
            "and the temperature difference across it is $21 - (-3) = 24\\,"
            "\\mathrm{K}$, so\n\n"
            "$$\\frac{\\Delta Q}{\\Delta t} = \\frac{24}{0.2073} = 116\\,"
            "\\mathrm{W} \\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (c).** The same rate crosses every resistance, so each drop "
            "is $\\Delta T_i = (\\Delta Q/\\Delta t)\\,R_i/A$ **(M1)**:\n\n"
            "$$\\Delta T_{\\mathrm{si}} = 116 \\times \\frac{0.130}{12.0} = "
            "1.25\\,\\mathrm{K},$$\n\n"
            "$$\\Delta T_{\\mathrm{brick}} = 116 \\times \\frac{0.175}{12.0} = "
            "1.69\\,\\mathrm{K},$$\n\n"
            "$$\\Delta T_{\\mathrm{ins}} = 116 \\times \\frac{2.143}{12.0} = "
            "20.7\\,\\mathrm{K},$$\n\n"
            "$$\\Delta T_{\\mathrm{so}} = 116 \\times \\frac{0.040}{12.0} = "
            "0.386\\,\\mathrm{K} \\quad\\text{(A1)}.$$\n\n"
            "The surface temperatures are therefore\n\n"
            "$$T_{\\mathrm{in}} = 21 - 1.25 = 19.7\\,^\\circ\\mathrm{C}, "
            "\\qquad T_{\\mathrm{out}} = -3 + 0.386 = -2.61\\,^\\circ"
            "\\mathrm{C} \\quad\\text{(A1)},$$\n\n"
            "and the brick-to-insulation interface sits at $21 - 1.25 - 1.69 = "
            "18.1\\,^\\circ\\mathrm{C}$. The four drops sum to\n\n"
            "$$1.25 + 1.69 + 20.7 + 0.386 = 24.0\\,\\mathrm{K} \\quad"
            "\\text{(A1)},$$\n\n"
            "which is the total difference, as it must be.\n\n"
            "**Part (d).** The resistance of a conduction layer is $L/k$, so "
            "what matters is not the thickness but the thickness divided by "
            "the conductivity **(M1)**. The brick contributes $0.105/0.60 = "
            "0.175$ and the insulation $0.075/0.035 = 2.14$, a ratio of twelve "
            "to one. The insulation is thin because its conductivity is "
            "seventeen times smaller than that of brick **(A1)**: $0.60/0.035 "
            "= 17$. In shares of the total resistance the insulation takes "
            "$2.143/2.488 = 86.1\\%$ and the brick only $7.03\\%$, even though "
            "the insulation is $41.7\\%$ of the thickness **(A1)**. This is "
            "the whole point of insulation: it is not thick, it is a poor "
            "conductor.\n\n"
            "**Part (e).** For layers in series the resistances add, so the "
            "effective conductivity of the combined $0.180\\,$m is\n\n"
            "$$k_{\\mathrm{series}} = \\frac{L_1 + L_2}{L_1/k_1 + L_2/k_2} = "
            "\\frac{0.180}{2.318} = 0.0776\\,\\mathrm{W\\,m^{-1}\\,K^{-1}} "
            "\\quad\\text{(M1)},$$\n\n"
            "which is the thickness-weighted harmonic mean, not the "
            "arithmetic one **(M1)**. The arithmetic mean is\n\n"
            "$$k_{\\mathrm{arith}} = \\frac{0.60 + 0.035}{2} = 0.3175\\,"
            "\\mathrm{W\\,m^{-1}\\,K^{-1}},$$\n\n"
            "four point one times larger, because the arithmetic mean is "
            "dominated by the good conductor while the heat flow is throttled "
            "by the bad one. It gives\n\n"
            "$$R_{\\mathrm{naive}} = \\frac{0.180}{0.3175 \\times 12.0} = "
            "0.04724\\,\\mathrm{K\\,W^{-1}}, \\qquad \\frac{\\Delta Q}{\\Delta "
            "t} = \\frac{24}{0.04724} = 508\\,\\mathrm{W} \\quad"
            "\\text{(A1)},$$\n\n"
            "against the correct $116\\,$W, an overstatement by a factor of\n\n"
            "$$\\frac{508}{116} = 4.39 \\quad\\text{(A1)}.$$\n\n"
            "**Part (f).** Halving the transfer requires doubling the total "
            "resistance per unit area, from $2.488$ to $4.976\\,\\mathrm{m^2\\,"
            "K\\,W^{-1}}$ **(M1)**. The three resistances that are not "
            "insulation total $0.130 + 0.175 + 0.040 = 0.345$, so the "
            "insulation must supply\n\n"
            "$$R_{\\mathrm{ins}} = 4.976 - 0.345 = 4.631\\,\\mathrm{m^2\\,K\\,"
            "W^{-1}},$$\n\n"
            "and therefore\n\n"
            "$$L = kR = 0.035 \\times 4.631 = 0.162\\,\\mathrm{m} \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "That is $2.16$ times the present thickness, not twice, because "
            "the films and the brick still resist **(A1)**: doubling only the "
            "insulation would take the total from $2.488$ to $0.345 + 2 \\times "
            "2.143 = 4.631$, which is a transfer of $24 \\times 12.0/4.631 = "
            "62.2\\,$W rather than $58.0\\,$W."),
        markscheme_notes=(
            "**(a)** (M1) for $L/k$ for both solid layers; (M1) for adding all "
            "four resistances; (A1) for $2.49\\,\\mathrm{m^2\\,K\\,W^{-1}}$; "
            "(A1) for $0.402\\,\\mathrm{W\\,m^{-2}\\,K^{-1}}$. Accept $2.48$ "
            "and $0.403$.\n\n"
            "**(b)** (M1) for dividing the total resistance by the area, or "
            "for using $U A \\Delta T$ directly; (A1) for $116\\,$W. Accept "
            "$115$ or $116\\,$W. A candidate who forgets the area and reports "
            "$1.39\\,$kW has used the resistance per unit area as the "
            "resistance and loses the method mark.\n\n"
            "**(c)** (M1) for $\\Delta T_i = \\dot Q R_i/A$ or the equivalent "
            "share argument; (A1) for the four drops; (A1) for the two surface "
            "temperatures; (A1) for the sum equal to $24\\,$K. Award the "
            "surface-temperature mark for $19.7\\,^\\circ\\mathrm{C}$ and "
            "$-2.6\\,^\\circ\\mathrm{C}$. Follow through from a wrong "
            "$\\dot Q$ in part (b) throughout this part.\n\n"
            "**(d)** (M1) for identifying $L/k$ as the quantity that matters; "
            "(A1) for the ratio of the two contributions, about twelve to one; "
            "(A1) for the two percentage shares, $86.1\\%$ and $7.03\\%$, or "
            "for the ratio of the conductivities, seventeen. Accept a "
            "candidate who argues only from the conductivities.\n\n"
            "**(e)** (M1) for the harmonic form $k = (L_1+L_2)/(L_1/k_1 + "
            "L_2/k_2)$; (M1) for the statement that series resistances add so "
            "the conductivities do not; (A1) for $0.3175$ identified as "
            "arithmetic; (A1) for $508\\,$W; (A1) for the factor $4.39$. "
            "Accept $4.4$.\n\n"
            "**(f)** (M1) for doubling the total resistance per unit area; "
            "(M1) for subtracting the other three resistances; (A1) for "
            "$0.162\\,$m; (A1) for the explanation that the other three "
            "resistances are unchanged. Accept $0.16\\,$m. A candidate who "
            "answers $0.150\\,$m has doubled only the insulation and should "
            "lose the final mark only.\n\n"
            "Throughout, accept three significant figures and accept answers "
            "in which the surface films are omitted, with the corresponding "
            "values $2.318\\,\\mathrm{m^2\\,K\\,W^{-1}}$, $U = 0.431\\,"
            "\\mathrm{W\\,m^{-2}\\,K^{-1}}$ and $124\\,$W."),
        explanation=(
            "Conduction through a composite wall is the clearest example in "
            "the syllabus of a quantity that adds when it looks as though it "
            "should average. The reason is worth stating once and keeping. The "
            "rate of energy transfer is the same through every layer, because "
            "in the steady state energy cannot pile up at an interface: "
            "whatever enters the brick must leave it and enter the insulation. "
            "A common rate with individual temperature differences means the "
            "resistances add, exactly as they do for resistors in series. It "
            "is only in the parallel arrangement, where the same temperature "
            "difference drives several independent paths, that the "
            "conductances add and the conductivities average arithmetically.\n\n"
            "That distinction is what part (e) is testing. The thickness-"
            "weighted harmonic mean $k = (L_1+L_2)/(L_1/k_1+L_2/k_2)$ is the "
            "correct composite for a series stack, and it is always smaller "
            "than the arithmetic mean, dramatically so when the two "
            "conductivities differ by a factor of seventeen. Here the "
            "arithmetic mean is $0.3175$ and the correct value is $0.0776$, "
            "and since the heat rate is proportional to the effective "
            "conductivity, the naive answer is too large by the ratio of the "
            "two, which is $4.09$ for the conductivity and $4.39$ once the "
            "surface films are included in the correct total but not in the "
            "naive one. The direction of the error is the useful part: "
            "averaging conductivities always overestimates the heat loss "
            "through a series wall, so a designer who makes this mistake "
            "specifies too little insulation.\n\n"
            "Part (d) is the same fact seen from the other side. Resistance "
            "is $L/k$, and the two layers have almost the same thickness but "
            "conductivities differing by a factor of seventeen, so the "
            "resistance ratio is seventeen to one rather than one to one. This "
            "is why insulation materials are chosen for a small $k$ rather "
            "than for a large thickness: a centimetre of a good insulator is "
            "worth many centimetres of brick. It is also why the temperature "
            "profile through the wall is a staircase with one enormous step. "
            "The inside surface sits at $19.7\\,^\\circ\\mathrm{C}$, only "
            "$1.25\\,$K below the room air, because the inside film is a thin "
            "boundary layer of still air with a small resistance; the outside "
            "surface sits at $-2.61\\,^\\circ\\mathrm{C}$, only $0.39\\,$K "
            "above the outside air; and the remaining $20.7\\,$K falls across "
            "the insulation. The interface between brick and insulation is at "
            "$18.1\\,^\\circ\\mathrm{C}$, which is well above the dew point of "
            "typical room air, and that is a second reason for putting the "
            "insulation where this wall puts it: it keeps the structure warm "
            "and dry.\n\n"
            "Part (f) is a diminishing-returns calculation that is worth doing "
            "explicitly because it defeats the intuition that doubling the "
            "insulation halves the loss. Doubling the total resistance means "
            "the insulation has to supply $4.631\\,\\mathrm{m^2\\,K\\,W^{-1}}$ "
            "rather than $2.143$, which is $2.16$ times as much, because the "
            "films and the brick contribute their $0.345$ either way. As more "
            "insulation is added that fixed part comes to dominate, and the "
            "transfer rate falls towards zero far more slowly than the "
            "thickness rises. Removing the insulation altogether would give "
            "$24 \\times 12.0/0.345 = 835\\,$W, seven times the present value, "
            "which is the other end of the same curve: the first few "
            "centimetres of insulation buy a great deal and each further "
            "centimetre buys less."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The thicknesses, conductivities and "
            "surface resistances are typical published values for a brick "
            "cavity wall with insulation; the arithmetic-mean trap and the "
            "halving calculation were written for this item."),
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": (
                "Average the two conductivities arithmetically, treat the wall "
                "as a single slab of the combined thickness, and divide the "
                "temperature difference by the resulting resistance to get "
                "the energy transfer."),
            "failure_point": (
                "The arithmetic mean is dominated by the brick, which is the "
                "good conductor, while the heat flow is throttled by the "
                "insulation, which is the bad one. Series resistances add, so "
                "the conductivities combine as a thickness-weighted harmonic "
                "mean, and using the arithmetic one inflates the effective "
                "conductivity by a factor of four."),
            "wrong_answer": (
                "An energy transfer of five hundred and eight watts from the "
                "arithmetic mean conductivity, one hundred and thirty-four "
                "watts from using the insulation alone and ignoring the brick "
                "and the films, or an insulation thickness of zero point one "
                "five metres from doubling only the insulation rather than "
                "the total resistance."),
        },
        verification={
            "solution_skeleton": [
                "divide each thickness by its conductivity to get the two conduction resistances",
                "add the two film resistances and take the reciprocal for the U-value",
                "divide the total resistance by the area and the temperature difference by that",
                "apportion the temperature difference in proportion to the resistances",
                "form the thickness-weighted harmonic mean of the two conductivities",
                "double the total resistance, subtract the three unchanged resistances and convert back to a thickness",
            ],
            "method": ("the four resistances computed from the given "
                       "thicknesses, conductivities and film values; the "
                       "temperature drops apportioned in proportion to them "
                       "and checked against the total; the naive arithmetic "
                       "mean evaluated alongside the correct harmonic mean"),
            "assertions": [
                "approx(0.105/0.60, 0.175, 1e-9)",
                "approx(0.075/0.035, 2.142857, 1e-6)",
                "approx(0.130+0.105/0.60+0.075/0.035+0.040, 2.487857, 1e-6)",
                "approx(1/(0.130+0.105/0.60+0.075/0.035+0.040), 0.4019, 1e-3)",
                "approx((0.130+0.105/0.60+0.075/0.035+0.040)/12.0, 0.207321, 1e-4)",
                "approx(24/((0.130+0.105/0.60+0.075/0.035+0.040)/12.0), 115.8, 1e-3)",
                "approx(115.76*0.130/12.0, 1.254, 1e-2)",
                "approx(115.76*0.175/12.0, 1.688, 1e-2)",
                "approx(115.76*2.142857/12.0, 20.67, 1e-2)",
                "approx(115.76*0.040/12.0, 0.386, 1e-2)",
                "approx(1.254+1.688+20.67+0.386, 24.0, 5e-3)",
                "approx(21-1.254, 19.75, 1e-2)",
                "approx(-3+0.386, -2.61, 1e-2)",
                "approx(21-1.254-1.688, 18.06, 1e-2)",
                "approx(2.142857/2.487857, 0.8613, 1e-3)",
                "approx(0.175/2.487857, 0.07034, 1e-3)",
                "approx(0.075/0.180, 0.4167, 1e-3)",
                "approx(0.60/0.035, 17.14, 1e-3)",
                "approx((0.60+0.035)/2, 0.3175, 1e-9)",
                "approx(0.180/(0.105/0.60+0.075/0.035), 0.07764, 1e-3)",
                "0.3175 > 0.07764",
                "approx(0.180/(0.3175*12.0), 0.04724, 1e-3)",
                "approx(24/(0.180/(0.3175*12.0)), 508, 1e-2)",
                "approx(508.08/115.76, 4.39, 1e-3)",
                "approx(0.035*(2*2.487857-0.345), 0.1621, 1e-3)",
                "approx(0.1621/0.075, 2.16, 1e-2)",
                "0.1621 > 0.15",
                "approx(24*12.0/0.345, 835, 1e-2)",
                "approx(24*12.0/0.345/115.76, 7.21, 1e-2)",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_pendulum_spring():
    """C.1: two oscillators carried from the Earth to the Moon and then
    released into free fall.  Lever: variable_swap -- the role of g swaps
    between the two systems, and free fall swaps it again, so the two periods
    move in opposite directions at each step."""
    ell, g_e, g_m = 1.20, 9.81, 1.62
    m, k = 0.400, 12.0
    T_pe = 2 * math.pi * (ell / g_e) ** 0.5
    T_pm = 2 * math.pi * (ell / g_m) ** 0.5
    T_s = 2 * math.pi * (m / k) ** 0.5
    ratio = T_pm / T_pe
    theta0 = 30.0 * math.pi / 180.0
    corr = theta0 ** 2 / 16.0
    T_pe_30 = T_pe * (1.0 + corr)
    limit = 0.16 ** 0.5
    limit_deg = math.degrees(limit)
    v_exact = (2 * g_e * ell * (1 - math.cos(theta0))) ** 0.5
    v_shm = theta0 * (g_e * ell) ** 0.5
    assert abs(T_pe - 2.1976) < 1e-4
    assert abs(T_pm - 5.4078) < 1e-4
    assert abs(T_s - 1.1471) < 1e-4
    assert abs(ratio - (g_e / g_m) ** 0.5) < 1e-12
    assert abs(ratio - 2.4608) < 1e-4
    assert abs(T_pe * ratio - T_pm) < 1e-9
    assert abs(theta0 - 0.5235988) < 1e-6
    assert abs(corr - 0.0171347) < 1e-6
    assert abs(T_pe_30 - 2.2352) < 1e-3
    assert abs(limit - 0.4) < 1e-12
    assert abs(limit_deg - 22.918) < 1e-3
    assert abs(v_exact - 1.7760) < 1e-3
    assert abs(v_shm - 1.7965) < 1e-3
    assert v_shm > v_exact
    assert abs(g_e / g_m - 6.0556) < 1e-4
    assert T_pm > T_pe
    assert abs(T_s * ratio - 2.8228) < 1e-3

    W, H = 470, 250
    arc = []
    for i in range(7):
        th = theta0 * i / 6.0
        arc.append((125.0 + 92.0 * math.sin(th), 55.0 + 92.0 * math.cos(th)))
    spring = []
    for i in range(9):
        y = 55.0 + 85.0 * i / 8.0
        x = 350.0 + (0 if i in (0, 8) else (13.0 if i % 2 else -13.0))
        spring.append((x, y))
    svg = [L.svg_open(
        W, H,
        "Two panels. On the left a pendulum of length one point two zero "
        "metres is shown displaced from the vertical, with the vertical "
        "position drawn as a dashed line and the angle between them marked. On "
        "the right a mass of zero point four zero zero kilograms hangs from a "
        "spring of stiffness twelve newtons per metre, with the natural length "
        "drawn as a dashed vertical line and the extension marked."),
        L.SVG_FONT]
    svg.append(L.text(125, 24, "pendulum", size=12, colour="#1e293b"))
    svg.append(L.line(85, 52, 165, 52, colour="#1e293b", w=1.6))
    svg.append(L.dot(125, 55, r=3.0, colour="#1e293b"))
    svg.append(L.line(125, 55, 171, 135, colour="#0f172a", w=1.4))
    svg.append(L.circle(171, 135, 9, colour="#0f172a", fill="#1d4ed8", w=1.2))
    svg.append(L.line(125, 55, 125, 152, colour="#94a3b8", w=1.0, dash="4 3"))
    svg.append('<circle cx="125" cy="150" r="9" fill="none" stroke="#94a3b8" '
               'stroke-width="1" stroke-dasharray="3 2"/>')
    svg.append(L.series(arc, 0, 0, 1, 1, colour="#94a3b8", dash="3 2"))
    svg.append(L.text(158, 152, "θ", size=12, colour="#475569"))
    svg.append(L.text(125, 192, "length 1.20 m", size=10.5, colour="#334155"))
    svg.append(L.text(125, 210, "small angle", size=10.5, colour="#334155"))
    svg.append(L.text(350, 24, "spring and mass", size=12, colour="#1e293b"))
    svg.append(L.line(310, 52, 390, 52, colour="#1e293b", w=1.6))
    svg.append(L.series(spring, 0, 0, 1, 1, colour="#0f172a"))
    svg.append(L.rect(325, 140, 50, 40, fill="#1d4ed8", stroke="#1e3a8a",
                      sw=1.2))
    svg.append(L.text(350, 165, "0.400 kg", size=11, colour="#ffffff"))
    svg.append(L.line(350, 55, 350, 192, colour="#94a3b8", w=1.0, dash="4 3"))
    svg.append(L.text(322, 120, "extension", size=10, colour="#475569",
                      anchor="end"))
    svg.append(L.text(350, 208, "natural length", size=10.5, colour="#334155"))
    svg.append(L.text(350, 226, "k = 12.0 N/m", size=10.5, colour="#334155"))
    svg.append(L.text(235, 244,
                      "the pendulum is drawn displaced; the spring is drawn "
                      "hanging at rest", size=10, colour="#475569"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The two oscillators. The pendulum's period depends on its length and "
        "on the gravitational field strength, and not on the mass of the bob. "
        "The spring's period depends on the mass and on the stiffness, and not "
        "on the gravitational field strength at all: gravity only sets where "
        "the equilibrium position lies, which the dashed line marking the "
        "natural length makes visible. That asymmetry is the whole item.")

    return build(
        id="PHYS-C.1-951",
        subject="Physics HL",
        paper="P2",
        question_type="structured",
        technology="permitted",
        syllabus_ref=("C.1 Simple harmonic motion: the defining equation, the "
                      "period of a simple pendulum and of a mass on a spring, "
                      "the small-angle approximation, energy in simple "
                      "harmonic motion and the condition for free oscillation"),
        topic="Theme C: Wave behaviour",
        subtopic=("A pendulum and a spring-mass system carried from the Earth "
                  "to the Moon and then released into free fall, where the two "
                  "periods respond in opposite ways, and the size of the "
                  "correction to the pendulum period at an amplitude of "
                  "thirty degrees"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Derive", "Explain", "Determine"],
        tags=["simple harmonic motion", "pendulum", "spring", "period",
              "small angle", "free fall", "gravitational field strength"],
        figure=fig,
        challenge_mechanism=(
            "The two systems look interchangeable and are not. The pendulum "
            "period carries the field strength under a square root and the "
            "spring period does not carry it at all, so the same journey from "
            "the Earth to the Moon stretches one period by a factor of two "
            "point four six and leaves the other untouched. Releasing the "
            "support then does the opposite of what a candidate expects: the "
            "pendulum loses its restoring torque and stops oscillating, while "
            "the spring keeps its period and merely moves its equilibrium to "
            "the natural length."),
        question=(
            "A simple pendulum consists of a small bob of mass $m$ on a light "
            "inextensible string of length $L = 1.20\\,$m. A spring of "
            "stiffness $k = 12.0\\,\\mathrm{N\\,m^{-1}}$ carries a mass "
            "$m = 0.400\\,$kg and hangs vertically. The gravitational field "
            "strength is $9.81\\,\\mathrm{m\\,s^{-2}}$ on the Earth and $1.62\\,"
            "\\mathrm{m\\,s^{-2}}$ on the Moon.\n\n"
            "Recall that for an angle $\\theta$ measured from the vertical the "
            "equation of motion of the pendulum is $\\ddot{\\theta} = -"
            "\\dfrac{g}{L}\\sin\\theta$, that this reduces to $\\ddot{\\theta} "
            "= -\\dfrac{g}{L}\\theta$ when $\\theta$ is small, and that the "
            "period of a system obeying $\\ddot{x} = -\\omega^2 x$ is $T = "
            "2\\pi/\\omega$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that on the Earth the pendulum has a period of "
                      "$2.20\\,$s and the spring-mass system a period of "
                      "$1.15\\,$s.")},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": ("Show that on the Moon the pendulum has a period of "
                      "$5.41\\,$s while the spring-mass system still has a "
                      "period of $1.15\\,$s.")},
            {"label": "c", "marks": 4, "command_term": "Derive",
             "text": ("Derive the small-angle equation of motion of the "
                      "pendulum from $\\ddot{\\theta} = -\\dfrac{g}{L}\\sin"
                      "\\theta$, showing that the mass of the bob cancels, "
                      "and derive the equation of motion of the spring-mass "
                      "system, showing that the gravitational field strength "
                      "sets the equilibrium extension but not the period.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("The support of each system is released so that both are "
                      "in free fall. Explain what happens to the motion of "
                      "each, and state the period of each in that state.")},
            {"label": "e", "marks": 3, "command_term": "Determine",
             "text": ("The pendulum is released on the Earth from an amplitude "
                      "of $30^\\circ$. Determine the correction to its period "
                      "given by the first-order result $T \\approx T_0(1 + "
                      "\\theta_0^2/16)$, and the amplitude below which the "
                      "simple formula is accurate to better than one per "
                      "cent.")},
        ],
        answer=(
            "**Part (a).** For the pendulum,\n\n"
            "$$T = 2\\pi\\sqrt{\\frac{L}{g}} = 2\\pi\\sqrt{\\frac{1.20}{9.81}} "
            "= 2\\pi \\times 0.3497 = 2.20\\,\\mathrm{s} \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "For the spring,\n\n"
            "$$T = 2\\pi\\sqrt{\\frac{m}{k}} = 2\\pi\\sqrt{\\frac{0.400}{12.0}} "
            "= 2\\pi \\times 0.1826 = 1.15\\,\\mathrm{s} \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** On the Moon the pendulum gives\n\n"
            "$$T = 2\\pi\\sqrt{\\frac{1.20}{1.62}} = 2\\pi \\times 0.8607 = "
            "5.41\\,\\mathrm{s} \\quad\\text{(M1)(A1)},$$\n\n"
            "which is longer by the factor $\\sqrt{9.81/1.62} = \\sqrt{6.056} "
            "= 2.46$. The spring-mass period contains neither $g$ nor the "
            "location, so it is still\n\n"
            "$$T = 2\\pi\\sqrt{\\frac{0.400}{12.0}} = 1.15\\,\\mathrm{s} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (c).** For the pendulum, the string tension acts through "
            "the pivot and so exerts no torque about it. The weight $mg$ acts "
            "at the bob, at a distance $L$ from the pivot, and its component "
            "perpendicular to the string is $mg\\sin\\theta$, so the restoring "
            "torque is $-mgL\\sin\\theta$ **(M1)**. The moment of inertia of a "
            "point mass $m$ at a distance $L$ is $mL^2$ **(M1)**, and "
            "$\\tau = I\\ddot{\\theta}$ gives\n\n"
            "$$mL^2\\ddot{\\theta} = -mgL\\sin\\theta \\quad\\Rightarrow\\quad "
            "\\ddot{\\theta} = -\\frac{g}{L}\\sin\\theta \\quad"
            "\\text{(A1)},$$\n\n"
            "in which $m$ cancels: the period of a pendulum does not depend on "
            "the mass of the bob **(A1)**. For $\\theta$ small, $\\sin\\theta "
            "\\approx \\theta$, giving $\\ddot{\\theta} = -(g/L)\\theta$, so "
            "$\\omega^2 = g/L$ and $T = 2\\pi\\sqrt{L/g}$.\n\n"
            "For the spring, take $x$ as the extension from the natural length "
            "measured positive downwards. The forces on the mass are its "
            "weight downwards and the spring force upwards, so\n\n"
            "$$m\\ddot{x} = mg - kx \\quad\\text{(M1)}.$$\n\n"
            "Equilibrium is where these balance, at $x_0 = mg/k$, and writing "
            "$x = x_0 + y$ gives\n\n"
            "$$m\\ddot{y} = mg - k(x_0 + y) = -ky \\quad\\Rightarrow\\quad "
            "\\ddot{y} = -\\frac{k}{m}y \\quad\\text{(A1)},$$\n\n"
            "so $\\omega^2 = k/m$ and $T = 2\\pi\\sqrt{m/k}$. The field "
            "strength appears only in $x_0$, which is the position of the "
            "equilibrium, and has cancelled out of the equation for the motion "
            "about that equilibrium **(A1)**.\n\n"
            "**Part (d).** In free fall the effective field strength is zero, "
            "because the support and the bob accelerate together.\n\n"
            "For the pendulum the tension falls to zero, since nothing is "
            "needed to hold the bob up against gravity, and with no tension "
            "there is no restoring torque **(M1)**. The equation becomes "
            "$\\ddot{\\theta} = 0$, so $\\theta$ is constant if the bob was "
            "released from rest and grows linearly if it was moving **(A1)**. "
            "There is no oscillation, and the period is infinite: $T \\to "
            "\\infty$ as $g \\to 0$ in $T = 2\\pi\\sqrt{L/g}$ **(A1)**.\n\n"
            "For the spring the mass still obeys $m\\ddot{y} = -ky$, because "
            "the derivation above never used the value of $g$ **(M1)**. The "
            "equilibrium simply moves to the natural length, $x_0 = 0$, and "
            "the oscillation about it is unchanged **(A1)**: the period is "
            "still $1.15\\,$s, with the same amplitude about the new "
            "equilibrium **(A1)**. A mass on a spring therefore keeps perfect "
            "time in free fall, and a pendulum keeps none.\n\n"
            "**Part (e).** The amplitude is $\\theta_0 = 30^\\circ = 0.5236\\,"
            "\\mathrm{rad}$, so\n\n"
            "$$\\frac{\\theta_0^2}{16} = \\frac{0.5236^2}{16} = 0.01713 "
            "\\quad\\text{(M1)}$$\n\n"
            "and the corrected period is\n\n"
            "$$T = 2.20 \\times (1 + 0.01713) = 2.24\\,\\mathrm{s} \\quad"
            "\\text{(A1)}.$$\n\n"
            "The simple formula is therefore already one point seven per cent "
            "too short at thirty degrees. For accuracy to better than one per "
            "cent we need\n\n"
            "$$\\frac{\\theta_0^2}{16} < 0.01 \\quad\\Rightarrow\\quad "
            "\\theta_0 < 0.400\\,\\mathrm{rad} = 22.9^\\circ \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "As a check on the size of the effect, the exact maximum speed "
            "from energy conservation is $\\sqrt{2gL(1-\\cos\\theta_0)} = "
            "1.78\\,\\mathrm{m\\,s^{-1}}$ while the simple-harmonic value "
            "$\\theta_0\\sqrt{gL}$ is $1.80\\,\\mathrm{m\\,s^{-1}}$, an "
            "overestimate of one point two per cent, consistent with the "
            "period overestimate."),
        markscheme_notes=(
            "**(a)** (M1) for $2\\pi\\sqrt{L/g}$ with the Earth values; (A1) "
            "for $2.20\\,$s; (M1) for $2\\pi\\sqrt{m/k}$; (A1) for $1.15\\,$s. "
            "Accept $2.2$ and $1.1$ to two significant figures.\n\n"
            "**(b)** (M1) for substituting the lunar field strength; (A1) for "
            "$5.41\\,$s; (A1) for stating that the spring period is unchanged, "
            "with the value $1.15\\,$s. A candidate who reports a lunar spring "
            "period of $2.82\\,$s has applied the gravity ratio to the wrong "
            "formula and earns nothing in this part.\n\n"
            "**(c)** (M1) for the restoring torque $-mgL\\sin\\theta$; (M1) for "
            "$I = mL^2$; (A1) for the cancellation of $m$; (A1) for the "
            "statement that the period is independent of the mass; (M1) for "
            "$m\\ddot{x} = mg - kx$; (A1) for the shift $y = x - mg/k$ and the "
            "result $\\ddot{y} = -(k/m)y$; (A1) for the statement that $g$ "
            "sets only the equilibrium extension.\n\n"
            "**(d)** (M1) for recognising that the tension vanishes in free "
            "fall; (A1) for $\\ddot{\\theta} = 0$ and no oscillation; (A1) for "
            "the infinite period or the limit of $2\\pi\\sqrt{L/g}$ as $g "
            "\\to 0$; (M1) for the spring equation being unchanged; (A1) for "
            "the equilibrium moving to the natural length; (A1) for the period "
            "remaining $1.15\\,$s.\n\n"
            "**(e)** (M1) for converting $30^\\circ$ to radians; (A1) for "
            "$0.0171$ or $1.7\\%$; (A1) for $2.24\\,$s; (M1) for the "
            "inequality $\\theta_0 < \\sqrt{0.16}$; (A1) for $0.40\\,$rad or "
            "$22.9^\\circ$. Accept $23^\\circ$.\n\n"
            "Throughout, accept three significant figures, and accept "
            "$g = 9.8\\,\\mathrm{m\\,s^{-2}}$ on the Earth, which gives "
            "$T = 2.20\\,$s unchanged, and $g = 1.6\\,\\mathrm{m\\,s^{-2}}$ on "
            "the Moon, which gives $T = 5.44\\,$s."),
        explanation=(
            "The two periods in this item differ by one symbol, and that "
            "symbol is the whole content. The pendulum period $2\\pi\\sqrt{L/"
            "g}$ contains the field strength because the restoring torque is "
            "supplied by the weight, and the weight is $mg$. The spring period "
            "$2\\pi\\sqrt{m/k}$ does not contain it because the restoring "
            "force is supplied by the deformation of the spring, and a spring "
            "does not know which way is down. It is worth seeing the "
            "cancellation explicitly, because it is easy to remember the "
            "result without understanding it. In the pendulum derivation the "
            "mass appears twice, once in the torque $mgL\\sin\\theta$ and once "
            "in the moment of inertia $mL^2$, and the two cancel exactly. In "
            "the spring derivation the mass appears twice as well, once in the "
            "weight $mg$ and once in the inertia $m$, and again they cancel "
            "once the motion is measured from the equilibrium position. In "
            "both cases the mass cancels, but in the pendulum case what "
            "survives is $g/L$ and in the spring case what survives is $k/m$.\n\n"
            "The free-fall part is where the asymmetry becomes physical rather "
            "than algebraic. In free fall there is no weight, in the sense "
            "that a free-falling observer measures no gravitational field at "
            "all. For the pendulum this is fatal: the restoring torque was the "
            "weight's component along the arc, and with no weight there is no "
            "torque. The string goes slack, the bob travels in a straight line "
            "at constant velocity, and the angle either stays fixed or drifts "
            "at a constant rate. The period, which is $2\\pi\\sqrt{L/g}$, "
            "diverges as $g$ goes to zero, and the divergence is not a "
            "formality: it is the statement that the motion has ceased to be "
            "oscillatory. For the spring nothing of the kind happens, because "
            "the restoring force was never gravitational. The equilibrium "
            "position moves from the stretched length $mg/k$ to the natural "
            "length, and the oscillation about that new equilibrium has "
            "exactly the same period, amplitude and energy as before. An "
            " astronaut with a pendulum clock and a spring watch who drops "
            "both will find that the watch keeps perfect time and the clock "
            "stops.\n\n"
            "The last part is a reminder that the pendulum formula is a "
            "small-angle formula. The exact equation $\\ddot{\\theta} = "
            "-(g/L)\\sin\\theta$ is not linear, and replacing $\\sin\\theta$ "
            "by $\\theta$ removes the terms that make the real period depend "
            "on the amplitude. The first correction is $T \\approx T_0(1 + "
            "\\theta_0^2/16)$, and its size is worth memorising as a rule of "
            "thumb: at ten degrees the correction is $0.19\\%$, at twenty "
            "degrees $0.76\\%$, and at thirty degrees $1.7\\%$. So a pendulum "
            "swinging through thirty degrees on each side is already two per "
            "cent slow relative to the small-angle prediction, which for a "
            "clock that keeps time to a minute a month is an error of about "
            "half an hour a year. The same non-linearity shows up in the "
            "energy: the exact maximum speed at thirty degrees is "
            "$\\sqrt{2gL(1-\\cos\\theta_0)} = 1.78\\,\\mathrm{m\\,s^{-1}}$, "
            "while the simple-harmonic estimate $\\theta_0\\sqrt{gL}$ gives "
            "$1.80\\,\\mathrm{m\\,s^{-1}}$, because the real motion spends "
            "more time near the ends of the swing than a sine wave does."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The two systems, the two field "
            "strengths and the thirty-degree amplitude were chosen so that "
            "every quantity in the item is a clean decimal and the free-fall "
            "contrast is unambiguous."),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": (
                "Substitute the local field strength into both period "
                "formulas, on the grounds that both systems are governed by "
                "gravity, and assume that releasing the support puts both "
                "into the same state because both are then in free fall."),
            "failure_point": (
                "The spring period contains no field strength at all, so "
                "substituting the lunar value into it is a category error, "
                "and in free fall the pendulum loses its restoring torque "
                "entirely while the spring merely moves its equilibrium to "
                "the natural length. The two periods therefore diverge rather "
                "than both stopping."),
            "wrong_answer": (
                "A lunar pendulum period of zero point three six seconds from "
                "multiplying by the gravity ratio instead of its square root, "
                "a lunar spring period of two point eight two seconds from "
                "inserting the lunar field strength into the spring formula, "
                "or the claim that both systems stop oscillating in free "
                "fall."),
        },
        verification={
            "solution_skeleton": [
                "substitute the length and the terrestrial field strength into the pendulum period, and the mass and the stiffness into the spring period",
                "substitute the lunar field strength into the pendulum period only",
                "equate the restoring torque to the moment of inertia times the angular acceleration",
                "shift the spring coordinate to the equilibrium extension and read off omega squared",
                "set the effective field strength to zero and compare the two equations of motion",
                "square the amplitude in radians, divide by sixteen and apply the first-order correction",
            ],
            "method": ("both periods computed from the given lengths, masses, "
                       "stiffnesses and field strengths; the gravity ratio "
                       "checked against the square root of the ratio of the "
                       "field strengths; the amplitude correction checked "
                       "against the exact energy result for the maximum speed"),
            "assertions": [
                "approx(2*pi*sqrt(1.20/9.81), 2.20, 1e-2)",
                "approx(2*pi*sqrt(1.20/1.62), 5.41, 1e-2)",
                "approx(2*pi*sqrt(0.400/12.0), 1.15, 1e-2)",
                "approx(sqrt(9.81/1.62), 2.461, 1e-3)",
                "approx(2*pi*sqrt(1.20/9.81)*sqrt(9.81/1.62), 5.41, 1e-2)",
                "approx(9.81/1.62, 6.056, 1e-3)",
                "approx(2*pi*sqrt(0.400/12.0)*sqrt(9.81/1.62), 2.82, 1e-2)",
                "approx(radians(30), 0.5236, 1e-3)",
                "approx(radians(30)**2/16, 0.01713, 1e-3)",
                "approx(2*pi*sqrt(1.20/9.81)*(1+radians(30)**2/16), 2.24, 1e-2)",
                "approx(sqrt(0.16), 0.4, 1e-12)",
                "approx(degrees(0.4), 22.9, 1e-3)",
                "approx(sqrt(2*9.81*1.20*(1-cos(radians(30)))), 1.78, 1e-2)",
                "approx(radians(30)*sqrt(9.81*1.20), 1.80, 1e-2)",
                "radians(30)*sqrt(9.81*1.20) > sqrt(2*9.81*1.20*(1-cos(radians(30))))",
                "2*pi*sqrt(1.20/1.62) > 2*pi*sqrt(1.20/9.81)",
                "approx(2*pi*sqrt(1.20/1.62)/(2*pi*sqrt(1.20/9.81)), sqrt(9.81/1.62), 1e-9)",
                "approx(1.20/9.81, 0.1223, 1e-3)",
            ],
        },
    )
