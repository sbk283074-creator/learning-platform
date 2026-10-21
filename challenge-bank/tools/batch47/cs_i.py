"""Batch 47, computer science: four items on the thinnest Theme A nodes.

  A2.4  Network security -- a password verifier migration that left the legacy
         function live for 38% of a 4.2-million-account base.  The quoted
         "17,300 years to exhaust" describes only the verifier that 62% of the
         accounts use; the remaining 1,596,000 sit on a function the same rig
         defeats in 64 seconds, and 91% of them fall inside a day.
  A4.3  Machine learning approaches -- a 100 GPU-hour budget split between
         capacity and labelled data.  The unconstrained optimum wants 8,000
         examples; the annotation pool holds 4,000.  The optimum is a corner,
         and the gap between the reported 54.0 and the achievable 87.33 is the
         whole cost of the cap.
  A1.4  Translation -- a linker that resolves one level of forward dependency
         per pass.  Six passes over a 4.6 MiB input cost 0.122 s, of which the
         4,860 relocations account for 1.6 ms.  The relocation count is the
         statistic every candidate reaches for and it governs nothing.
  A3.1  Database fundamentals -- four counts over the same 12,000 orders, where
         a WHERE clause on the nullable side of a left join silently discards
         340 rows that the query text never mentions.

Ids use the -955 series, free in the bank as of 2026-10-22.
"""

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_downgrade_strip():
    """A2.4: the verifier that was never deleted.  Lever: seeded_anomaly --
    the security figure the team quotes is computed on the verifier that 62%
    of the accounts use, and the remaining 38% sit behind a code path that is
    6,250 times cheaper to attack.  The anomaly is one unremoved branch, and
    it is invisible in every aggregate the migration report prints."""
    accounts = 4_200_000
    frac_argon = 0.62
    n_argon = accounts * frac_argon
    n_legacy = accounts - n_argon
    gpus = 8
    pbk_per_gpu = 312_500
    arg_per_gpu = 50
    pbk_rate = gpus * pbk_per_gpu
    arg_rate = gpus * arg_per_gpu
    rate_ratio = pbk_rate / arg_rate
    likely = 1.60e8
    day = 86_400.0
    t_pbk = likely / pbk_rate
    t_arg = likely / arg_rate
    t_arg_days = t_arg / day
    guesses_pbk_day = pbk_rate * day
    guesses_arg_day = arg_rate * day
    cover_pbk = guesses_pbk_day / likely
    cover_arg = guesses_arg_day / likely
    space = 62 ** 8
    yrs_pbk = space / pbk_rate / day / 365.25
    yrs_arg = space / arg_rate / day / 365.25
    frac_hit = 0.91
    recovered = n_legacy * frac_hit
    recovered_pct = recovered / accounts * 100.0

    assert abs(n_argon - 2_604_000) < 1e-6
    assert abs(n_legacy - 1_596_000) < 1e-6
    assert abs(pbk_rate - 2_500_000) < 1e-6
    assert abs(arg_rate - 400) < 1e-9
    assert abs(rate_ratio - 6250) < 1e-9
    assert abs(t_pbk - 64.0) < 1e-9
    assert abs(t_arg - 400_000) < 1e-6
    assert abs(t_arg_days - 4.6296) < 1e-3
    assert abs(guesses_pbk_day - 2.16e11) < 1e-3
    assert abs(guesses_arg_day - 3.456e7) < 1e-3
    assert abs(cover_pbk - 1350.0) < 1e-6
    assert abs(cover_arg - 0.216) < 1e-12
    assert space == 218_340_105_584_896
    assert abs(yrs_pbk - 2.7675) < 1e-3
    assert abs(yrs_arg - 17_296.95) < 0.05
    assert abs(recovered - 1_452_360) < 1e-6
    assert abs(recovered_pct - 34.58) < 1e-9
    assert yrs_arg > 1000 * yrs_pbk
    assert t_pbk < 120.0 < t_arg

    # -- figure: the two rig rates on a log scale, given data only ----------
    W, H = 470, 270
    top, bot = 40.0, 230.0
    lo, hi = 2.0, 7.0                     # decades of guesses per second
    span = (bot - top) / (hi - lo)

    def gy(rate):
        import math
        return bot - (math.log10(rate) - lo) * span

    svg = [L.svg_open(
        W, H,
        "A bar chart on a logarithmic vertical axis with no numeric labels. "
        "Two bars rise from a common baseline. The left bar is short and "
        "labelled Argon2id; the right bar is roughly seven and a half times "
        "taller and labelled legacy PBKDF2. Faint horizontal gridlines cross "
        "the plot at intervals that are not labelled."),
        L.SVG_FONT]
    svg.append(L.text(235, 20, "guesses per second on one eight-GPU rig",
                      size=12, colour="#1e293b"))
    svg.append(L.text(235, 36, "logarithmic scale, so equal steps are equal "
                               "factors", size=10.5, colour="#64748b"))
    for dec in (3, 4, 5, 6):
        y = bot - (dec - lo) * span
        svg.append(L.line(70, y, 440, y, colour="#e2e8f0", w=1.0))
    svg.append(L.line(70, bot, 440, bot, colour="#1e293b", w=1.4))
    svg.append(L.line(70, bot, 70, top, colour="#1e293b", w=1.4))
    svg.append(L.rect(130, gy(arg_rate), 70, bot - gy(arg_rate),
                      fill="#dbeafe", stroke="#1d4ed8", sw=1.2))
    svg.append(L.rect(300, gy(pbk_rate), 70, bot - gy(pbk_rate),
                      fill="#fee2e2", stroke="#b91c1c", sw=1.2))
    svg.append(L.text(165, gy(arg_rate) - 8, "400", size=11,
                      colour="#1d4ed8"))
    svg.append(L.text(335, gy(pbk_rate) - 8, "2.5 million", size=11,
                      colour="#b91c1c"))
    svg.append(L.text(165, 248, "Argon2id", size=11, colour="#334155"))
    svg.append(L.text(335, 248, "legacy PBKDF2", size=11, colour="#334155"))
    svg.append(L.text(235, 262, "the same rig, the same candidate set, two "
                                "verifiers", size=10.5, colour="#64748b"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The two verifiers compared on the same hardware. The vertical axis "
        "is the number of password guesses the rig can test per second, on a "
        "logarithmic scale, so the visual gap is a ratio rather than a "
        "difference. Argon2id is memory-hard: each guess must fill a "
        "sixty-four mebibyte buffer, which is why eight GPUs manage only "
        "four hundred of them per second. The legacy function is a single "
        "pass of PBKDF2-HMAC-SHA1 with one thousand iterations, which is "
        "cheap enough to pipeline, so the same eight GPUs manage two and a "
        "half million. The ratio of the two bars is the ratio of the two "
        "attacker costs.")

    return build(
        id="CS-A2.4-955",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="permitted",
        language=None,
        syllabus_ref=("A2.4 Network security (A2.4.2 the role of hashing and "
                      "salting in storing credentials, and the effect of the "
                      "work factor on the cost of an offline attack)"),
        topic="Theme A: Concepts of computer science",
        subtopic=("Comparing two password verifiers on the same attacking "
                  "hardware, and the population that each one actually "
                  "protects"),
        marks=16,
        difficulty=5,
        command_terms=["Determine", "Calculate", "Calculate", "Determine",
                       "Explain"],
        tags=["password hashing", "Argon2id", "PBKDF2", "work factor",
              "offline attack", "credential storage", "key stretching"],
        figure=fig,
        challenge_mechanism=(
            "The migration report prints one security figure and it is "
            "computed on the verifier that 62% of the accounts use. The other "
            "38% were never rehashed and are still checked by a function "
            "6,250 times cheaper to attack, so the figure that describes the "
            "database describes only the part of it that was migrated. The "
            "anomaly is a single unremoved code path, and no aggregate the "
            "team reports -- average work factor, median verification time, "
            "total accounts -- reveals it, because each of those averages is "
            "dominated by the migrated majority."),
        question=(
            "A payments company holds 4,200,000 customer accounts. Eighteen "
            "months ago it migrated its credential store from a legacy "
            "verifier to Argon2id, and the migration report states that 62% "
            "of accounts have been rehashed. Accounts are rehashed at login, "
            "so the remaining accounts are still checked by the legacy "
            "function, which is PBKDF2-HMAC-SHA1 with 1,000 iterations.\n\n"
            "An attacker obtains a copy of the credential store and a rig of "
            "eight identical GPUs. Measured on that rig, the legacy function "
            "runs at 312,500 guesses per second per GPU and Argon2id with "
            "$t = 3$, $m = 64\\,\\mathrm{MiB}$, $p = 4$ runs at 50 guesses "
            "per second per GPU.\n\n"
            "A study of the company's real password distribution finds that "
            "a candidate set of $1.60 \\times 10^{8}$ strings contains the "
            "passwords of 91% of the accounts still on the legacy verifier. "
            "The password policy requires eight characters drawn from the 62 "
            "symbols of the mixed-case alphanumeric alphabet.\n\n"
            "The security review concludes that the store would take "
            "approximately 17,300 years to exhaust."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the number of accounts still verified by "
                      "the legacy function, and express the rig's two "
                      "guessing rates as a ratio.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the time the rig needs to test the whole "
                      "candidate set of $1.60 \\times 10^{8}$ strings "
                      "against each verifier.")},
            {"label": "c", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate the number of accounts whose passwords are "
                      "recovered within 24 hours, and express that number as "
                      "a percentage of the whole customer base.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("The review's figure of 17,300 years is quoted for the "
                      "store as a whole. Identify the verifier it describes "
                      "and determine the corresponding figure for the other "
                      "verifier.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why forcing a password reset on every account "
                      "does not by itself remove the risk, and state the two "
                      "changes that do.")},
        ],
        answer=(
            "**Part (a).** The migration covered 62% of the base, so the "
            "accounts still on the legacy verifier are\n\n"
            "$$4\\,200\\,000 \\times 0.38 = 1\\,596\\,000 "
            "\\quad\\text{(M1)},$$\n\n"
            "and the accounts on Argon2id are $4\\,200\\,000 \\times 0.62 = "
            "2\\,604\\,000$ **(A1)**. The rig holds eight GPUs, so the two "
            "rates are\n\n"
            "$$8 \\times 312\\,500 = 2\\,500\\,000\\,"
            "\\mathrm{guesses\\,s^{-1}} \\quad\\text{and}\\quad 8 \\times 50 "
            "= 400\\,\\mathrm{guesses\\,s^{-1}} \\quad\\text{(M1)},$$\n\n"
            "and their ratio is\n\n"
            "$$\\frac{2\\,500\\,000}{400} = 6250 \\quad\\text{(A1)}.$$\n\n"
            "The legacy verifier is therefore six thousand two hundred and "
            "fifty times cheaper to attack than the one the migration "
            "produced, and the ratio is a property of the two functions "
            "rather than of the rig, which is the same eight GPUs in both "
            "cases.\n\n"
            "**Part (b).** Dividing the candidate set by each rate **(M1)**,\n\n"
            "$$t_{\\text{legacy}} = \\frac{1.60 \\times 10^{8}}"
            "{2\\,500\\,000} = 64.0\\,\\mathrm{s} \\quad\\text{(A1)},$$\n\n"
            "$$t_{\\text{argon}} = \\frac{1.60 \\times 10^{8}}{400} = "
            "400\\,000\\,\\mathrm{s} = 4.63\\,\\mathrm{days} "
            "\\quad\\text{(A1)}.$$\n\n"
            "The same candidate set, the same rig and the same password "
            "distribution produce answers four and a half days apart, and "
            "the whole of that difference comes from which function checks "
            "the account.\n\n"
            "**Part (c).** In 24 hours the rig tests\n\n"
            "$$2\\,500\\,000 \\times 86\\,400 = 2.16 \\times "
            "10^{11}\\,\\mathrm{strings} \\quad\\text{(M1)},$$\n\n"
            "which is $2.16 \\times 10^{11} / 1.60 \\times 10^{8} = 1350$ "
            "times the whole candidate set **(A1)**, so every legacy account "
            "whose password lies in that set is recovered, and the rig "
            "finishes in sixty-four seconds with the rest of the day spare. "
            "The number recovered is\n\n"
            "$$0.91 \\times 1\\,596\\,000 = 1\\,452\\,360 "
            "\\quad\\text{(M1)},$$\n\n"
            "and as a fraction of the whole base **(A1)**\n\n"
            "$$\\frac{1\\,452\\,360}{4\\,200\\,000} \\times 100 = "
            "34.58\\% \\quad\\text{(A1)}.$$\n\n"
            "So a third of the entire customer base is compromised, while "
            "the 2,604,000 migrated accounts face a rig that would need "
            "four and a half days for the same candidate set and would then "
            "have covered only 21.6% of it.\n\n"
            "**Part (d).** The figure of 17,300 years is obtained by dividing "
            "the full eight-character space by the Argon2id rate **(M1)**:\n\n"
            "$$62^{8} = 2.183 \\times 10^{14},\\quad "
            "\\frac{2.183 \\times 10^{14}}{400 \\times 86\\,400 \\times "
            "365.25} = 1.73 \\times 10^{4}\\,\\mathrm{years} "
            "\\quad\\text{(A1)}.$$\n\n"
            "It therefore describes the Argon2id verifier, and by the same "
            "arithmetic on the legacy rate **(M1)**\n\n"
            "$$\\frac{2.183 \\times 10^{14}}{2\\,500\\,000 \\times 86\\,400 "
            "\\times 365.25} = 2.77\\,\\mathrm{years} \\quad\\text{(A1)}.$$\n\n"
            "The two figures differ by a factor of 6,250, which is the ratio "
            "computed in part (a), and the smaller one is the one that "
            "applies to 1,596,000 real accounts.\n\n"
            "**Part (e).** A forced reset changes the strings but not the "
            "function that stores them. Until the legacy branch is deleted, "
            "the new passwords are hashed by the same PBKDF2 call, the same "
            "rig defeats them in the same sixty-four seconds, and users who "
            "reuse a password from elsewhere reproduce the distribution the "
            "candidate set was built from **(M1)**. The reset also does "
            "nothing about the accounts that never log in, which are exactly "
            "the ones that stay on the legacy path **(A1)**.\n\n"
            "The two changes that do remove the risk are to delete the "
            "legacy verification branch so that no credential can be checked "
            "against it, and to rehash on the next successful login rather "
            "than at a reset, so that the population on the legacy function "
            "shrinks with ordinary traffic instead of with a campaign "
            "**(M1)(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for $4\\,200\\,000 \\times 0.38$; (A1) for "
            "$1\\,596\\,000$; (M1) for multiplying both per-GPU rates by "
            "eight; (A1) for $6250$. Accept $1.60 \\times 10^{6}$ and "
            "$6.25 \\times 10^{3}$.\n\n"
            "**(b)** (M1) for dividing the candidate set by each rate; (A1) "
            "for $64.0$ s; (A1) for $400\\,000$ s or $4.63$ days. Accept "
            "$64$ s and $4.6$ days.\n\n"
            "**(c)** (M1) for $2\\,500\\,000 \\times 86\\,400$; (A1) for "
            "$1350$ coverings; (M1) for $0.91 \\times 1\\,596\\,000$; (A1) "
            "for $1\\,452\\,360$ and $34.58\\%$. Award the percentage mark "
            "for $34.6\\%$ or for $0.346$. A candidate who reports $21.6\\%$ "
            "has computed the Argon2id coverage and earns nothing here.\n\n"
            "**(d)** (M1) for identifying Argon2id; (A1) for $17\\,300$ "
            "years or $1.73 \\times 10^{4}$ years; (M1) for the same "
            "computation on the legacy rate; (A1) for $2.77$ years. Accept "
            "$2.8$ years.\n\n"
            "**(e)** (M1) for the observation that the reset leaves the "
            "hashing function unchanged; (A1) for the accounts that never "
            "return; (M1)(A1) for deleting the legacy branch and rehashing "
            "at next login. Accept rate limiting, breach detection and a "
            "pepper for the final mark, but do not accept a longer minimum "
            "password length on its own, because the candidate set is built "
            "from the observed distribution rather than from the alphabet.\n\n"
            "Throughout, accept answers to two or three significant figures "
            "and carry a candidate's own earlier values forward."),
        explanation=(
            "The item is built around a single property of averages: an "
            "aggregate over a population is dominated by the majority of "
            "that population, so a defect confined to a minority is invisible "
            "in every aggregate the majority reports. The migration covered "
            "62% of the accounts, and every number the team prints -- average "
            "work factor, median verification latency, total accounts "
            "protected -- is a weighted mean in which the migrated majority "
            "contributes most. The 38% that were never rehashed sit behind "
            "one unremoved branch, and that branch does not appear in any of "
            "those figures.\n\n"
            "The arithmetic is deliberately easy so that the structural point "
            "is the only thing left to get wrong. The candidate set is "
            "$1.60 \\times 10^{8}$ strings, the rates are $2.5 \\times "
            "10^{6}$ and $400$ per second, and every division in the item is "
            "exact to the figures quoted. What the item tests is whether the "
            "candidate notices that the two rates belong to two different "
            "populations and that the quoted security figure was computed on "
            "one of them.\n\n"
            "The ratio of 6,250 is worth understanding rather than "
            "memorising. Argon2id is memory-hard by design: each guess must "
            "fill a sixty-four mebibyte buffer, and the parameter $m$ is "
            "chosen so that the attacker's cost is bounded by memory "
            "bandwidth rather than by arithmetic. A GPU is an arithmetic "
            "engine with a great deal of arithmetic and a modest amount of "
            "bandwidth per unit of area, so a memory-hard function is close "
            "to the worst case for it. PBKDF2 with one thousand iterations "
            "of SHA-1 is a chain of a thousand cheap operations with no "
            "large working set, which pipelines almost perfectly, and the "
            "same hardware runs it six thousand times faster per second.\n\n"
            "This is why the work factor, not the hash function, is the "
            "security parameter, and why the migration's value is entirely "
            "in the rehash. Moving from SHA-1 to SHA-256 inside PBKDF2 would "
            "change the constant and not the shape; moving from PBKDF2 to "
            "Argon2id changes the shape, because it makes the attacker pay "
            "in memory as well as in time.\n\n"
            "Part (e) exists because the obvious remediation is the wrong "
            "one. A forced password reset is the standard response to a "
            "credential-store breach, and here it changes the strings while "
            "leaving the function that stores them untouched, so the new "
            "passwords fall to the same attack in the same minute. The "
            "remediation that works is unglamorous: delete the branch, and "
            "rehash at the next successful login so that the legacy "
            "population decays with ordinary traffic rather than with a "
            "campaign. The accounts that never return are the ones that "
            "matter, and they are the ones a reset cannot reach."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The account count, the migration "
            "fraction, the two measured rates and the candidate-set size "
            "were chosen so that every division in the item is exact to the "
            "figures quoted and the ratio of the two rates is a round "
            "number."),
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": (
                "Read the security review's figure of seventeen thousand "
                "years, confirm it by dividing the full eight-character "
                "alphabet by the Argon2id rate, and report the store as safe "
                "without asking which accounts that rate applies to."),
            "failure_point": (
                "The quoted figure is a per-verifier constant, and the "
                "credential store is not one population but two. The 38% "
                "that were never rehashed are checked by a function whose "
                "attacker cost is lower by the same factor of six thousand "
                "two hundred and fifty, so the safety of the store is the "
                "safety of its weakest verifier and not the average of the "
                "two, and no weighted mean over the base reveals the "
                "difference."),
            "wrong_answer": (
                "A recovery count of one million two hundred thousand "
                "accounts from applying the hit rate to the whole base "
                "instead of to the legacy cohort, or an exhaustion time of "
                "seventeen thousand years quoted for both verifiers, or a "
                "claim that the reset makes the legacy branch irrelevant."),
        },
        verification={
            "solution_skeleton": [
                "subtract the migrated fraction from one for the legacy share",
                "multiply each per-GPU rate by the number of GPUs",
                "divide the measured candidate set by each rig rate",
                "multiply the legacy rate by the seconds in a day for the coverage",
                "apply the hit rate to the legacy cohort and rescale to the base",
                "divide the full alphabet by each rate for the exhaustion times",
            ],
            "method": ("every quantity derived from the account count, the "
                       "migration fraction, the two per-GPU rates, the GPU "
                       "count, the candidate-set size and the hit rate; the "
                       "exhaustion times cross-checked against the rate "
                       "ratio computed in part (a)"),
            "assertions": [
                "approx(4200000*0.62, 2604000, 1e-6)",
                "approx(4200000*0.38, 1596000, 1e-6)",
                "approx(8*312500, 2500000, 1e-6)",
                "approx(8*50, 400, 1e-9)",
                "approx(8*312500/(8*50), 6250, 1e-9)",
                "approx(1.60e8/(8*312500), 64.0, 1e-9)",
                "approx(1.60e8/(8*50), 400000, 1e-6)",
                "approx(1.60e8/(8*50)/86400, 4.6296, 1e-3)",
                "approx(8*312500*86400, 2.16e11, 1e-3)",
                "approx(8*312500*86400/1.60e8, 1350, 1e-6)",
                "approx(8*50*86400/1.60e8, 0.216, 1e-12)",
                "approx(0.91*4200000*0.38, 1452360, 1e-6)",
                "approx(0.91*4200000*0.38/4200000*100, 34.58, 1e-9)",
                "approx(62**8, 218340105584896, 1e-6)",
                "approx(62**8/(8*312500)/86400/365.25, 2.7675, 1e-3)",
                "approx(62**8/(8*50)/86400/365.25, 17297, 1.0)",
                "approx(62**8/(8*50)/86400/365.25/(62**8/(8*312500)/86400/365.25), 6250, 1e-6)",
                "approx(0.91*4200000*0.38/4200000, 0.3458, 1e-9)",
                "1.60e8/(8*312500) < 120 and 120 < 1.60e8/(8*50)",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_bias_variance_budget():
    """A4.3: the error budget and the annotation cap.  Lever:
    binding_constraint -- the unconstrained optimum spends half the budget on
    capacity and half on data and reaches an error of 54.0, but it wants
    8,000 examples and the pool holds 4,000, so the achievable optimum is the
    corner where the pool is saturated and the budget is exactly spent, at
    87.33.  Doubling the compute buys 0.83; doubling the pool buys 33.33."""
    A = 40.0            # bias scale:  bias^2 = A / k
    B = 320_000.0       # variance scale:  variance = B / n
    noise = 4.0
    c_k = 5.0           # GPU-hours per capacity unit
    c_n = 0.01          # GPU-hours per labelled example
    budget = 100.0
    pool = 4_000.0
    k_cap = 16.0

    # unconstrained optimum from the marginal rule  (A/k^2)/c_k = (B/n^2)/c_n
    #   ->  n / k = sqrt(B c_k / (A c_n)) = 2000,  and  5k + 0.01n = 100
    ratio = (B * c_k / (A * c_n)) ** 0.5
    k_star = budget / (c_k + c_n * ratio)
    n_star = ratio * k_star
    e_star = A / k_star + B / n_star + noise

    # constrained: the pool binds, so n = pool and the rest of the budget
    # goes to capacity
    k_con = (budget - c_n * pool) / c_k
    n_con = pool
    e_con = A / k_con + B / n_con + noise

    bias_con = A / k_con
    var_con = B / n_con
    pct_bias = bias_con / e_con * 100.0
    pct_var = var_con / e_con * 100.0
    pct_noise = noise / e_con * 100.0

    gap = e_con - e_star
    gap_pct = gap / e_con * 100.0

    # the two candidate doublings
    e_double_budget = A / k_cap + B / pool + noise      # k capped at 16
    e_double_pool = e_star                              # the cap no longer binds

    assert abs(ratio - 2000.0) < 1e-9
    assert abs(k_star - 4.0) < 1e-9
    assert abs(n_star - 8000.0) < 1e-6
    assert abs(e_star - 54.0) < 1e-9
    assert abs(c_k * k_star + c_n * n_star - budget) < 1e-9
    assert abs((A / k_star ** 2) / c_k - (B / n_star ** 2) / c_n) < 1e-12
    assert n_star > pool
    assert abs(k_con - 12.0) < 1e-9
    assert abs(c_k * k_con + c_n * n_con - budget) < 1e-9
    assert k_con <= k_cap
    assert abs(e_con - 87.33333333333333) < 1e-9
    assert abs(bias_con - 40.0 / 12) < 1e-12
    assert abs(var_con - 80.0) < 1e-9
    assert abs(pct_bias - 3.816793893129771) < 1e-9
    assert abs(pct_var - 91.60305343511452) < 1e-9
    assert abs(pct_noise - 4.580152671755725) < 1e-9
    assert abs(gap - 100.0 / 3.0) < 1e-9
    assert abs(gap_pct - 38.167938931297705) < 1e-9
    assert abs(e_double_budget - 86.5) < 1e-9
    assert e_con - e_double_budget < 1.0
    assert e_con - e_double_pool > 30.0
    # the constrained optimum really is the best feasible point
    for k in (13.0, 14.0, 15.0, 16.0):
        n = (budget - c_k * k) / c_n
        assert A / k + B / n + noise > e_con + 1e-9
    for k in (5.0, 8.0, 10.0, 11.0):
        assert A / k + B / pool + noise > e_con + 1e-9

    # -- figure: the error curve along the budget line ----------------------
    W, H = 470, 270
    sx, sy, ax = L.frame(W, H, 40, 4.0, 16.0, 40.0, 180.0)
    ks = [float(k) for k in range(4, 17)]

    def err(k):
        n = (budget - c_k * k) / c_n
        return A / k + B / n + noise

    svg = [L.svg_open(
        W, H,
        "A graph with no numeric axis labels. The horizontal axis is the "
        "capacity bought and the vertical axis is the expected test error. A "
        "pale shaded band covers the left part of the plot and is labelled "
        "as needing more examples than the pool holds. A dashed curve runs "
        "from the left edge of the plot, at its lowest point, up to the "
        "right-hand boundary of the shaded band, where it becomes a solid "
        "curve that continues to rise to the right edge of the plot. A "
        "vertical dashed line marks the boundary of the shaded band."),
        L.SVG_FONT]
    svg.append(L.text(235, 20, "expected test error against the capacity "
                               "bought", size=12, colour="#1e293b"))
    svg.append(L.text(235, 36, "every point on the curve spends the whole "
                               "100 GPU-hour budget", size=10.5,
                      colour="#64748b"))
    svg.append(L.rect(sx(4.0), sy(180.0), sx(12.0) - sx(4.0),
                      sy(40.0) - sy(180.0), fill="#fef2f2", stroke="#fecaca",
                      sw=1.0))
    svg.append(ax)
    svg.append(L.path([(k, err(k)) for k in ks if k < 12.0], sx, sy,
                      colour="#94a3b8", dash="5 4"))
    svg.append(L.path([(k, err(k)) for k in ks if k >= 12.0], sx, sy,
                      colour="#b91c1c"))
    svg.append(L.line(sx(12.0), sy(40.0), sx(12.0), sy(180.0),
                      colour="#b91c1c", w=1.2, dash="4 3"))
    svg.append(L.text((sx(4.0) + sx(12.0)) / 2.0, sy(178.0),
                      "needs more than 4,000 examples", size=10.5,
                      colour="#b91c1c"))
    svg.append(L.text((sx(4.0) + sx(12.0)) / 2.0, sy(172.0),
                      "the pool is exhausted here", size=10.5,
                      colour="#b91c1c"))
    svg.append(L.text(sx(12.0) + 12, sy(60.0), "feasible", size=10.5,
                      colour="#334155", anchor="start"))
    for k in (4, 8, 12, 16):
        svg.append(L.text(sx(float(k)), sy(40.0) + 16, str(k), size=10,
                          colour="#64748b"))
    svg.append(L.text((sx(4.0) + sx(16.0)) / 2.0, sy(40.0) + 32,
                      "capacity units", size=10.5, colour="#475569"))
    svg.append(L.text(sx(4.0) + 6, sy(180.0) - 8, "error", size=10.5,
                      colour="#475569", anchor="start"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The expected test error as a function of the capacity bought, along "
        "the line that spends the whole compute budget. The dashed part of "
        "the curve is infeasible: reaching it requires more labelled "
        "examples than the annotation pool contains, because the budget line "
        "only buys a large training set by buying little capacity. The solid "
        "part is feasible, and it rises throughout, so the best feasible "
        "point is the left-hand end of it, where the pool is exactly "
        "exhausted. The vertical line marks that boundary.")

    return build(
        id="CS-A4.3-955",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="permitted",
        language=None,
        syllabus_ref=("A4.3 Machine learning approaches (HL only) (A4.3.2 the "
                      "bias-variance decomposition of expected error, and the "
                      "effect of training-set size and model capacity on each "
                      "term)"),
        topic="Theme A: Concepts of computer science",
        subtopic=("Splitting a fixed compute budget between model capacity "
                  "and labelled data when the annotation pool is capped"),
        marks=16,
        difficulty=5,
        command_terms=["Determine", "Explain", "Determine", "Calculate",
                       "Explain"],
        tags=["bias-variance", "error budget", "model capacity",
              "training set size", "constrained optimisation",
              "annotation cost"],
        figure=fig,
        challenge_mechanism=(
            "The budget has two ways to spend it and the error has two terms "
            "that respond to them, so the problem looks like a smooth "
            "trade-off with an interior optimum. The interior optimum is "
            "real and it is clean: four capacity units and eight thousand "
            "examples, an error of 54.0. It is also unreachable, because the "
            "annotation pool holds four thousand examples and the budget "
            "line buys eight thousand only by buying almost no capacity. The "
            "achievable optimum is a corner, and the eleven and a third "
            "error units between the reported figure and the achievable one "
            "are the entire cost of the cap, which is invisible in any "
            "solution that never checks the pool."),
        question=(
            "A team trains a classifier on a fixed compute budget of 100 "
            "GPU-hours. Capacity is bought at 5 GPU-hours per capacity unit "
            "and labelled examples at 10 GPU-hours per thousand, so $n$ "
            "examples cost $0.01n$ GPU-hours.\n\n"
            "Measured on validation data, the expected test error of a model "
            "with $k$ capacity units trained on $n$ examples is\n\n"
            "$$E(k, n) = \\frac{40}{k} + \\frac{320\\,000}{n} + 4,$$\n\n"
            "where the first term is the squared bias, the second is the "
            "variance and the third is the irreducible error. Recall that "
            "when a budget $c_k k + c_n n = G$ is fixed, the error is "
            "minimised where the reduction in error per GPU-hour is the same "
            "on both paths, that is where\n\n"
            "$$\\frac{A/k^2}{c_k} = \\frac{B/n^2}{c_n}.$$\n\n"
            "Two limits apply. The hardware accepts at most 16 capacity "
            "units, and the annotation pool that has already been paid for "
            "contains 4,000 examples; further annotation is not funded.\n\n"
            "The team's current model uses 4 capacity units and 4,000 "
            "examples."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the allocation of the 100 GPU-hours that "
                      "minimises the error when neither limit applies, and "
                      "the error it achieves.")},
            {"label": "b", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the allocation found in part (a) cannot "
                      "be executed.")},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": ("Determine the allocation that minimises the error "
                      "subject to both limits, and the error it achieves.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("At the optimum found in part (c), express the squared "
                      "bias, the variance and the irreducible error each as "
                      "a percentage of the total.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("The team can fund exactly one of two changes: double "
                      "the compute budget, or double the annotation pool. "
                      "Explain which reduces the error more and quantify "
                      "both.")},
        ],
        answer=(
            "**Part (a).** Applying the marginal rule with $A = 40$, "
            "$B = 320\\,000$, $c_k = 5$ and $c_n = 0.01$ **(M1)**,\n\n"
            "$$\\frac{n}{k} = \\sqrt{\\frac{B c_k}{A c_n}} = "
            "\\sqrt{\\frac{320\\,000 \\times 5}{40 \\times 0.01}} = "
            "\\sqrt{4.0 \\times 10^{6}} = 2000 \\quad\\text{(M1)}.$$\n\n"
            "Substituting into the budget **(M1)**,\n\n"
            "$$5k + 0.01 \\times 2000k = 25k = 100 "
            "\\quad\\Rightarrow\\quad k = 4, \\quad n = 8000 "
            "\\quad\\text{(A1)}.$$\n\n"
            "The error at this allocation is\n\n"
            "$$E = \\frac{40}{4} + \\frac{320\\,000}{8000} + 4 = 10 + 40 + 4 "
            "= 54.0 \\quad\\text{(A1)}.$$\n\n"
            "The budget splits exactly in half: 20 GPU-hours on capacity and "
            "80 on data.\n\n"
            "**Part (b).** The allocation requires 8,000 labelled examples "
            "**(M1)**, and the annotation pool contains 4,000 **(A1)**. "
            "Further annotation is not funded, so the point lies outside the "
            "feasible region: it is the optimum of a problem the team cannot "
            "actually solve. Nothing else about it is wrong, and its error of "
            "54.0 is a real number that the team cannot reach.\n\n"
            "**Part (c).** Because the pool cannot be enlarged, the best "
            "feasible point uses all of it **(M1)**, so $n = 4000$, which "
            "costs $0.01 \\times 4000 = 40$ GPU-hours and leaves 60 for "
            "capacity **(M1)**:\n\n"
            "$$k = \\frac{100 - 40}{5} = 12 \\quad\\text{(A1)}.$$\n\n"
            "The hardware limit of 16 units is not reached, so it does not "
            "bind **(A1)**. The error is\n\n"
            "$$E = \\frac{40}{12} + \\frac{320\\,000}{4000} + 4 = "
            "3.33 + 80 + 4 = 87.33 \\quad\\text{(A1)}.$$\n\n"
            "Checking the neighbours confirms the corner: at $k = 13$, "
            "$n = 3500$ the error is $98.51$, and at any $k$ below 12 with "
            "the pool fixed the error is larger still, because the bias term "
            "$40/k$ is decreasing in $k$ **(AG)**.\n\n"
            "**Part (d).** The three terms at $k = 12$, $n = 4000$ are "
            "$40/12 = 3.33$, $320\\,000/4000 = 80$ and $4$ **(M1)**, against "
            "a total of $87.33$ **(A1)**:\n\n"
            "$$\\frac{3.33}{87.33} = 3.82\\%, \\quad "
            "\\frac{80}{87.33} = 91.60\\%, \\quad "
            "\\frac{4}{87.33} = 4.58\\% \\quad\\text{(A1)}.$$\n\n"
            "The variance is nineteen twenty-fourths of the total, so the "
            "model is data-starved rather than capacity-starved, and the "
            "irreducible error is under a twentieth of it.\n\n"
            "**Part (e).** Doubling the annotation pool to 8,000 makes the "
            "part (a) allocation feasible **(M1)**, and the error falls to "
            "$54.0$, a reduction of $87.33 - 54.0 = 33.33$ error units, or "
            "$38.2\\%$ **(A1)**.\n\n"
            "Doubling the compute budget to 200 GPU-hours leaves the pool "
            "binding at 4,000, which costs 40 hours and leaves 160 for "
            "capacity, but the hardware accepts only 16 units, which cost 80 "
            "hours **(M1)**:\n\n"
            "$$E = \\frac{40}{16} + \\frac{320\\,000}{4000} + 4 = 2.5 + 80 + "
            "4 = 86.5 \\quad\\text{(A1)},$$\n\n"
            "a reduction of $0.83$ error units, or $0.95\\%$. The pool is the "
            "binding constraint by a factor of forty, and the extra compute "
            "is spent on a bias term that was already the smallest of the "
            "three **(AG)**.\n\n"
            "The comparison is worth stating as a rule. When two limits are "
            "present, the one that binds is the one whose relaxation moves "
            "the feasible region, and the other is decoration. Here the "
            "hardware limit is slack by four units at the corner, so doubling "
            "the compute cannot move the corner at all until the pool has "
            "been relaxed first; the two relaxations are not symmetric, and "
            "the one worth buying is the one that is already binding."),
        markscheme_notes=(
            "**(a)** (M1) for the ratio $n/k = \\sqrt{A c_n/(B c_k)}$; (M1) "
            "for substituting into $5k + 0.01n = 100$; (A1) for $k = 4$ and "
            "$n = 8000$; (A1) for $54.0$. Accept $4$ units and $8.0 \\times "
            "10^{3}$ examples.\n\n"
            "**(b)** (M1) for identifying the requirement of 8,000 examples; "
            "(A1) for stating that the pool holds 4,000. Do not award a mark "
            "for a candidate who says the allocation is sub-optimal; it is "
            "optimal for the wrong problem.\n\n"
            "**(c)** (M1) for saturating the pool; (M1) for $k = (100 - 40)/5$; "
            "(A1) for $k = 12$ and $n = 4000$; (A1) for $87.33$ or $262/3$; "
            "(A1) for noting that the 16-unit hardware limit is slack. Accept "
            "$87.3$.\n\n"
            "**(d)** (M1) for the three terms $3.33$, $80$ and $4$; (A1) for "
            "the total $87.33$; (A1) for the three percentages. Accept "
            "$3.8\\%$, $91.6\\%$ and $4.6\\%$.\n\n"
            "**(e)** (M1) for recognising that doubling the pool restores the "
            "part (a) optimum; (A1) for $33.33$ and $38.2\\%$; (M1) for "
            "capping the capacity at 16 units; (A1) for $86.5$ and $0.95\\%$. "
            "Award the final mark for the statement that the pool binds and "
            "the compute does not.\n\n"
            "Throughout, accept three significant figures and carry a "
            "candidate's own part (c) values into part (e). Award the part "
            "(b) mark for a candidate who states that the annotation pool is "
            "exhausted rather than that the compute budget is, since the two "
            "limits fail for different reasons and only one of them fails "
            "here."),
        explanation=(
            "The bias-variance decomposition is usually taught as a picture: "
            "two curves crossing, with a sweet spot where their sum is "
            "smallest. The picture is a function of one variable, because it "
            "assumes that capacity and data can be bought independently and "
            "without limit. The moment a budget is fixed, the two stop being "
            "independent, because every hour spent on one is an hour not "
            "spent on the other, and the sweet spot moves onto the budget "
            "line. The moment a pool is capped as well, the feasible region "
            "stops being the whole line, and the sweet spot can fall outside "
            "it.\n\n"
            "That is the whole content of the item, and the arithmetic is "
            "arranged so that nothing else can go wrong. The marginal rule "
            "is given in the stem, the constants are chosen so that "
            "$n/k = 2000$ exactly, and the budget then gives $25k = 100$ and "
            "$k = 4$ in one step. A candidate who executes the rule "
            "correctly gets 54.0, which is the right answer to the wrong "
            "problem, and the item turns on whether they then check it "
            "against the pool.\n\n"
            "The constrained optimum is a corner, and corners behave "
            "differently from interiors. At an interior optimum the marginal "
            "condition holds and the two error terms are usually within a "
            "small factor of each other; here the bias term has collapsed to "
            "3.8% of the total and the variance is 91.6%, because the pool "
            "cap forces the team to buy capacity it cannot use. A candidate "
            "who applies the marginal rule again at the corner will find "
            "that it does not hold, and that is not an error: the rule is a "
            "necessary condition only when the constraint is slack.\n\n"
            "Part (e) separates the two limits, which is the part candidates "
            "find hardest. The hardware limit of 16 units is slack at the "
            "constrained optimum, so doubling the compute cannot help: the "
            "extra hours have nowhere to go except into a bias term that is "
            "already under a twentieth of the total. The pool limit binds, "
            "so doubling the pool moves the feasible region out to include "
            "the interior optimum and recovers all 33.33 error units. The "
            "ratio between the two improvements is forty to one, and it comes "
            "entirely from which constraint is active.\n\n"
            "The practical lesson is the one the item is really testing: "
            "when a model underperforms, the diagnostic question is not "
            "'which term is largest' but 'which constraint is active'. The "
            "largest term here is the variance, and the active constraint is "
            "the pool, so the answer is more data and not more compute. A "
            "team that buys compute because the bias term looks reducible "
            "will spend eighty GPU-hours to improve the error by under one "
            "per cent."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The constants were chosen so that "
            "the unconstrained optimum has a whole-number capacity, the "
            "budget splits exactly in half, the constrained optimum is also "
            "a whole number, and the gap between them is exactly one hundred "
            "thirds."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Apply the marginal rule given in the stem, obtain four "
                "capacity units and eight thousand examples with an error of "
                "fifty-four, and report that as the answer without comparing "
                "the required training-set size against the size of the "
                "annotation pool."),
            "failure_point": (
                "The marginal rule is a necessary condition only at an "
                "interior optimum, and the pool cap makes the feasible region "
                "a strict subset of the budget line. The optimum the rule "
                "finds lies outside that subset, so the achievable optimum is "
                "the corner where the pool is saturated, and the thirty-three "
                "and a third error units between the two are the whole cost "
                "of the cap."),
            "wrong_answer": (
                "An allocation of sixteen capacity units and two thousand "
                "examples from spending the whole budget on the path with "
                "the smaller per-unit cost, or an error of eighty-six point "
                "five from doubling the compute, or a claim that the bias "
                "term dominates because the variance term is the one the "
                "model can be made to reduce."),
        },
        verification={
            "solution_skeleton": [
                "form the ratio of the two marginal conditions to eliminate the multiplier",
                "substitute the ratio into the budget equation for capacity and set size",
                "evaluate the three error terms at the unconstrained optimum",
                "compare the required training-set size with the pool capacity",
                "saturate the pool and spend the remaining budget on capacity",
                "check that the hardware limit is slack at the corner",
            ],
            "method": ("every quantity derived from the two error scales, "
                       "the two unit costs, the budget, the pool size and the "
                       "hardware limit; the marginal condition cross-checked "
                       "as an equality of the two per-hour error reductions, "
                       "and the corner cross-checked against its neighbours "
                       "on both sides"),
            "assertions": [
                "approx((320000*5/(40*0.01))**0.5, 2000, 1e-9)",
                "approx(100/(5 + 0.01*2000), 4, 1e-9)",
                "approx(2000*100/(5 + 0.01*2000), 8000, 1e-6)",
                "approx(40/4 + 320000/8000 + 4, 54, 1e-9)",
                "approx(5*4 + 0.01*8000, 100, 1e-9)",
                "approx((40/4**2)/5, (320000/8000**2)/0.01, 1e-12)",
                "8000 > 4000",
                "approx((100 - 0.01*4000)/5, 12, 1e-9)",
                "approx(5*12 + 0.01*4000, 100, 1e-9)",
                "approx(40/12 + 320000/4000 + 4, 262.0/3, 1e-9)",
                "approx(40/12, 3.3333333, 1e-6)",
                "approx(320000/4000, 80, 1e-9)",
                "approx((40/12 + 320000/4000 + 4) - 54, 100.0/3, 1e-9)",
                "approx(40/16 + 320000/4000 + 4, 86.5, 1e-9)",
                "approx((40/12 + 320000/4000 + 4) - (40/16 + 320000/4000 + 4), 0.8333333, 1e-6)",
                "approx(40/13 + 320000/3500 + 4, 98.5055, 1e-3)",
                "40/12 + 320000/4000 + 4 < 40/13 + 320000/3500 + 4",
                "40/12 + 320000/4000 + 4 < 40/11 + 320000/4000 + 4",
                "approx((40/12)/(40/12 + 320000/4000 + 4)*100, 3.8168, 1e-3)",
                "approx((320000/4000)/(40/12 + 320000/4000 + 4)*100, 91.603, 1e-3)",
                "approx(4/(40/12 + 320000/4000 + 4)*100, 4.5802, 1e-3)",
                "approx(((40/12 + 320000/4000 + 4) - 54)/(40/12 + 320000/4000 + 4)*100, 38.168, 1e-3)",
            ],
        },
    )


# --------------------------------------------------------------- item 3
def it_two_pass_linker():
    """A1.4: a linker that resolves one dependency level per pass.  Lever:
    non_governing_variable -- the relocation count, the file count and the
    forward-reference count are the three statistics a candidate reaches for,
    and none of them governs the link time.  Every relocation is patched
    exactly once under either linker, so the patch count is identical; the
    link time is governed by the number of complete reads of the input, which
    is the pass count, and the pass count is set by the depth of the
    forward-dependency chains."""
    files = 18
    volume = 4.6                  # MiB, read in full on every pass
    read_rate = 230.0             # MiB/s
    patch_rate = 3.0e6            # patches/s
    per_pass = [4320, 246, 168, 78, 33, 15]
    total_reloc = sum(per_pass)
    passes = len(per_pass)
    intra = 3888
    backward = 432
    forward = 540
    assert intra + backward + forward == total_reloc
    assert sum(per_pass[1:]) == forward
    assert per_pass[0] == intra + backward

    read_vol = passes * volume
    read_time = read_vol / read_rate
    patch_time = total_reloc / patch_rate
    total_time = read_time + patch_time
    patch_pct = patch_time / total_time * 100.0

    tp_passes = 2
    tp_vol = tp_passes * volume
    tp_time = tp_vol / read_rate + patch_time
    vol_cut = (read_vol - tp_vol) / read_vol * 100.0
    time_cut = (total_time - tp_time) / total_time * 100.0

    assert passes == 6
    assert abs(read_vol - 27.6) < 1e-9
    assert abs(read_time - 0.12) < 1e-9
    assert abs(patch_time - 0.00162) < 1e-12
    assert abs(total_time - 0.12162) < 1e-9
    assert abs(patch_pct - 1.332017760236803) < 1e-9
    assert abs(tp_vol - 9.2) < 1e-9
    assert abs(tp_time - 0.04162) < 1e-9
    assert abs(vol_cut - 200.0 / 3.0) < 1e-9
    assert abs(time_cut - 65.77865482650881) < 1e-9
    assert read_time > 70 * patch_time
    assert per_pass[0] == 8 * sum(per_pass[1:])

    # -- figure: relocations patched per pass, log scale --------------------
    import math
    W, H = 470, 270
    top, bot = 60.0, 230.0
    lo, hi = 1.0, 4.0                     # decades of relocations
    span = (bot - top) / (hi - lo)

    def gy(v):
        return bot - (math.log10(v) - lo) * span

    svg = [L.svg_open(
        W, H,
        "A bar chart on a logarithmic vertical axis with no numeric labels. "
        "Six bars rise from a common baseline. The first is far taller than "
        "the other five, which decrease gently in height from left to right. "
        "The bars are labelled one to six along the horizontal axis. Faint "
        "horizontal gridlines cross the plot at unlabelled intervals."),
        L.SVG_FONT]
    svg.append(L.text(235, 20, "relocations patched in each pass", size=12,
                      colour="#1e293b"))
    svg.append(L.text(235, 36, "logarithmic scale, so equal steps are equal "
                               "factors", size=10.5, colour="#64748b"))
    for dec in (2, 3):
        y = bot - (dec - lo) * span
        svg.append(L.line(70, y, 440, y, colour="#e2e8f0", w=1.0))
    svg.append(L.line(70, bot, 440, bot, colour="#1e293b", w=1.4))
    svg.append(L.line(70, bot, 70, top, colour="#1e293b", w=1.4))
    for i, v in enumerate(per_pass):
        x = 90.0 + i * 58.0
        svg.append(L.rect(x, gy(v), 45.0, bot - gy(v),
                          fill="#dbeafe" if i == 0 else "#eff6ff",
                          stroke="#1d4ed8", sw=1.2))
        svg.append(L.text(x + 22.5, gy(v) - 8, "%d" % v, size=10,
                          colour="#1d4ed8"))
        svg.append(L.text(x + 22.5, 248, str(i + 1), size=10.5,
                          colour="#475569"))
    svg.append(L.text(255, 262, "pass number", size=10.5, colour="#475569"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The number of relocation entries the linker patches in each pass. "
        "The first pass resolves everything that does not depend on a symbol "
        "defined in a later object file, which is the great majority, and "
        "each later pass resolves only those references whose target became "
        "known in the pass before it. The vertical axis is logarithmic, so "
        "the visual gap between the first bar and the rest is a ratio of "
        "eight to one rather than a difference. Every relocation is "
        "patched exactly once, so the total area under the bars is the same "        "for any linker; what changes between linkers is how many times the "
        "input has to be read to produce them.")

    return build(
        id="CS-A1.4-955",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="permitted",
        language=None,
        syllabus_ref=("A1.4 Translation (HL only) (A1.4.2 the role of the "
                      "linker and the loader, symbol resolution, relocation, "
                      "and the reason a single pass over the input is not "
                      "always sufficient)"),
        topic="Theme A: Concepts of computer science",
        subtopic=("The cost of a multi-pass linker, and which of the link "
                  "statistics actually governs that cost"),
        marks=16,
        difficulty=4,
        command_terms=["Determine", "Calculate", "Calculate", "Explain",
                       "Explain"],
        tags=["linker", "relocation", "symbol resolution", "two-pass",
              "forward reference", "translation pipeline", "build time"],
        figure=fig,
        challenge_mechanism=(
            "The item supplies three large counts -- 18 object files, 4,860 "
            "relocations and 540 forward references -- and every one of them "
            "is a number a candidate can divide by something. None of them "
            "governs the link time, because every relocation is patched "
            "exactly once under either linker and the patcher runs three "
            "million patches per second, which makes the entire patch stage "
            "worth 1.6 milliseconds. The link time is governed by the number "
            "of complete reads of the 4.6 MiB input, which is the pass count, "
            "and the pass count is set by the depth of the forward-dependency "
            "chains and by nothing else in the stem."),
        question=(
            "A linker for a 32-bit RISC target links 18 object files in a "
            "fixed order. Instructions are 4 bytes and the 18 files total "
            "$4.6\\,\\mathrm{MiB}$. The linker reads the whole input on every "
            "pass and patches, in each pass after the first, only those "
            "relocations whose target symbol became known in the pass "
            "immediately before it.\n\n"
            "The link statistics are:\n\n"
            "- 4,860 relocation entries in total;\n"
            "- 3,888 resolved inside the object file that contains them;\n"
            "- 972 pointing at a symbol defined in another object file, of "
            "which 432 point backwards and 540 forwards;\n"
            "- the 540 forward references form chains whose deepest runs "
            "through 9 files.\n\n"
            "The number of relocations the linker patches in each pass is "
            "given in the table. The effective read rate is "
            "$230\\,\\mathrm{MiB\\,s^{-1}}$ and the patcher runs at $3.0 "
            "\\times 10^{6}$ patches per second.\n\n"
            "A two-pass linker is available as a replacement. It reads the "
            "input once to place every section and build the complete symbol "
            "table, and reads it a second time to resolve every relocation."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the number of passes the linker runs and "
                      "the total number of relocations it patches.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the total volume of data the linker reads "
                      "and the time it spends reading.")},
            {"label": "c", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate the time the linker spends patching, its "
                      "total link time, and the patching time as a "
                      "percentage of that total.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("Determine the read volume, the patch count and the "
                      "link time of the two-pass replacement, and explain "
                      "which of the three statistics in the stem governs "
                      "neither linker.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("State the condition on the link order that would "
                      "allow a single pass, and explain why the deepest "
                      "chain being 9 files deep does not by itself prevent "
                      "it.")},
        ],
        answer=(
            "**Part (a).** The table has one row per pass, so the linker runs "
            "6 passes **(M1)**. The relocations patched are\n\n"
            "$$4320 + 246 + 168 + 78 + 33 + 15 = 4860 "
            "\\quad\\text{(A1)},$$\n\n"
            "which is every relocation exactly once, as it must be, since a "
            "patched relocation is never patched again **(AG)**.\n\n"
            "**Part (b).** Each pass reads the whole input, so\n\n"
            "$$6 \\times 4.6 = 27.6\\,\\mathrm{MiB} \\quad\\text{(M1)},$$\n\n"
            "and at $230\\,\\mathrm{MiB\\,s^{-1}}$ the read time is\n\n"
            "$$\\frac{27.6}{230} = 0.120\\,\\mathrm{s} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (c).** The patcher handles 4,860 entries at $3.0 \\times "
            "10^{6}$ per second **(M1)**:\n\n"
            "$$\\frac{4860}{3.0 \\times 10^{6}} = 1.62 \\times "
            "10^{-3}\\,\\mathrm{s} \\quad\\text{(A1)}.$$\n\n"
            "The total link time is\n\n"
            "$$0.120 + 0.00162 = 0.12162\\,\\mathrm{s} "
            "\\quad\\text{(A1)},$$\n\n"
            "and the patching share is\n\n"
            "$$\\frac{0.00162}{0.12162} \\times 100 = 1.33\\% "
            "\\quad\\text{(A1)}.$$\n\n"
            "So the stage that all 4,860 relocations belong to accounts for "
            "seventy-four hundredths of the link, and the stage that reads "
            "the same 4.6 MiB six times accounts for the rest.\n\n"
            "**Part (d).** The replacement reads the input twice, so its "
            "volume is\n\n"
            "$$2 \\times 4.6 = 9.2\\,\\mathrm{MiB} \\quad\\text{(M1)},$$\n\n"
            "its read time is $9.2/230 = 0.040\\,\\mathrm{s}$, and it patches "
            "the same 4,860 entries in the same $1.62 \\times "
            "10^{-3}\\,\\mathrm{s}$ **(M1)**, for a total of\n\n"
            "$$0.040 + 0.00162 = 0.04162\\,\\mathrm{s} \\quad\\text{(A1)}.$$\n\n"
            "That is a 66.7% reduction in volume and a 65.8% reduction in "
            "time **(A1)**.\n\n"
            "The statistic that governs neither linker is the relocation "
            "count. It is 4,860 for both, each entry is patched exactly once "
            "by both, and the resulting 1.62 milliseconds is 1.33% of one "
            "link time and 3.89% of the other. What differs is the number of "
            "complete reads, which is the pass count **(AG)**.\n\n"
            "**Part (e).** A single pass is possible exactly when no "
            "relocation points at a symbol defined in a file that comes "
            "later in the link order **(M1)**, that is when the 540 forward "
            "references are reduced to zero. The link order must then be a "
            "topological order of the symbol-dependency graph: every "
            "definition precedes every use.\n\n"
            "The depth of the deepest chain does not by itself prevent this, "
            "because a chain of depth 9 is a statement about how the files "
            "are currently ordered and not about the dependencies themselves "
            "**(M1)**. Reordering the files can shorten every chain at once, "
            "and a graph whose deepest chain is 9 files can equally well be "
            "ordered so that no chain has depth greater than 1, provided the "
            "dependency graph is acyclic. What a single pass cannot survive "
            "is a cycle: if file A uses a symbol from B and B uses one from "
            "A, no ordering removes the forward reference, and two passes "
            "are then the minimum **(A1)**.\n\n"
            "It is worth being explicit about why two passes are always "
            "enough, because that is the claim the item turns on. The first "
            "pass does not resolve anything: it only has to place every "
            "section and record where every defined symbol landed, and both "
            "of those need nothing more than the size of each section, which "
            "is known as soon as the file has been read. Once that pass is "
            "over, every symbol value in the whole program is known, so the "
            "second pass can resolve every relocation in any order, at any "
            "depth and in any direction. The cost is exactly one extra full "
            "read of the input, and the benefit is that the pass count stops "
            "depending on the link order, on the number of files, or on the "
            "shape of the dependency graph."),
        markscheme_notes=(
            "**(a)** (M1) for 6 passes; (A1) for 4,860 relocations. Accept a "
            "candidate who counts the rows of the table.\n\n"
            "**(b)** (M1) for $6 \\times 4.6$; (A1) for $27.6$ MiB and "
            "$0.120$ s. Accept $0.12$ s.\n\n"
            "**(c)** (M1) for $4860/(3.0 \\times 10^{6})$; (A1) for $1.62 "
            "\\times 10^{-3}$ s; (A1) for $0.12162$ s; (A1) for $1.33\\%$. "
            "Accept $0.122$ s and $1.3\\%$.\n\n"
            "**(d)** (M1) for $9.2$ MiB; (M1) for the unchanged patch count "
            "and patch time; (A1) for $0.04162$ s; (A1) for $66.7\\%$ and "
            "$65.8\\%$. Award the final mark for naming the relocation count "
            "as the statistic that governs neither, with a reason. Do not "
            "award it for naming the file count alone.\n\n"
            "**(e)** (M1) for the condition that no relocation points "
            "forward, or for a topological ordering; (M1) for the observation "
            "that chain depth is a property of the order rather than of the "
            "dependencies; (A1) for the cycle as the obstruction. Accept a "
            "candidate who states that a single pass survives any acyclic "
            "dependency graph once the files are suitably ordered.\n\n"
            "Throughout, accept three significant figures and carry a "
            "candidate's own part (c) values into part (d). Do not award the "
            "part (c) percentage mark to a candidate who expresses the patch "
            "time as a fraction of the read time rather than of the total "
            "link time, because the question asks for the share of the total "
            "and the two fractions differ by a factor of seventy-four."),
        explanation=(
            "The item is a lesson in which quantity to measure. Three large "
            "numbers sit in the stem -- 18 object files, 4,860 relocations, "
            "540 forward references -- and each of them invites a division. "
            "A candidate who divides 4,860 by the patch rate gets 1.62 "
            "milliseconds and concludes that the patch stage is the link. A "
            "candidate who divides 4.6 MiB by the read rate gets 0.020 "
            "seconds and concludes that a single read is the link. Both are "
            "computing something real and neither is the link time, because "
            "the link time is the pass count times the read time plus the "
            "patch time, and the pass count is the one number the stem never "
            "states directly.\n\n"
            "The reason the relocation count governs nothing is that it is "
            "conserved. Every relocation is patched exactly once, by this "
            "linker and by its replacement, so the total patch work is "
            "identical in both cases and cannot explain any difference "
            "between them. The read volume is not conserved: it is the pass "
            "count times a constant, and the pass count is exactly what the "
            "two linkers disagree about. This is a general pattern in build "
            "systems -- the work that is proportional to a conserved quantity "
            "cannot distinguish two implementations, and the work that is "
            "proportional to a structural choice can.\n\n"
            "The pass count itself is set by the depth of the "
            "forward-dependency chains, and that is a property of the link "
            "order rather than of the program. The same 18 files linked in a "
            "different order can need a different number of passes, and the "
            "item makes this explicit in part (e): a chain of depth 9 is not "
            "an obstacle to a single pass, because reordering can shorten "
            "every chain at once. What a single pass cannot survive is a "
            "cycle in the dependency graph, and a cycle is a property of the "
            "program. That is the distinction between an accident of "
            "presentation and a property of the artifact, and it is the "
            "reason two passes are the universal answer while six passes are "
            "an accident.\n\n"
            "The two-pass design is worth stating plainly, because it is the "
            "shape of most batch translators. Pass one does not need to "
            "resolve anything: it only needs to place every section and "
            "record where every defined symbol landed, which requires "
            "knowing the size of every section, which requires reading every "
            "file. Once that is done, every symbol value in the program is "
            "known, so pass two can resolve every relocation regardless of "
            "direction, depth or order. The cost is exactly one extra full "
            "read, and the benefit is that the pass count stops depending on "
            "anything the programmer did."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The file count, the volume, the two "
            "rates and the per-pass distribution were chosen so that the read "
            "time is exactly 0.120 s, the patch time is exactly 1.62 "
            "milliseconds, and the two-pass reduction is two thirds by volume."),
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": (
                "Take the relocation count of four thousand eight hundred "
                "and sixty, divide it by the patch rate of three million per "
                "second, obtain one point six two milliseconds, and report "
                "that as the link time or as the dominant part of it."),
            "failure_point": (
                "The relocation count is conserved between the two linkers, "
                "because every relocation is patched exactly once by each of "
                "them, so it cannot distinguish them and it cannot dominate "
                "anything. The link time is governed by the number of "
                "complete reads of the four point six mebibyte input, which "
                "is the pass count, and the pass count is set by the depth of "
                "the forward-dependency chains rather than by the number of "
                "files, relocations or forward references."),
            "wrong_answer": (
                "A link time of one point six two milliseconds from the patch "
                "division alone, a read volume of four point six mebibytes "
                "from counting a single pass, or eighteen passes from "
                "allowing one pass per object file."),
        },
        verification={
            "solution_skeleton": [
                "count the rows of the per-pass table for the pass count",
                "sum the per-pass counts and check the total against the relocation total",
                "multiply the pass count by the input volume and divide by the read rate",
                "divide the relocation total by the patch rate for the patch time",
                "add the read time and the patch time for the link time",
                "repeat with two passes and form the ratio of the two totals",
            ],
            "method": ("every quantity derived from the per-pass table, the "
                       "file count, the input volume, the read rate and the "
                       "patch rate; the per-pass counts cross-checked "
                       "against the intra-file, backward and forward "
                       "splits, and the pass count cross-checked as the "
                       "length of the table"),
            "assertions": [
                "4320 + 246 + 168 + 78 + 33 + 15 == 4860",
                "3888 + 432 + 540 == 4860",
                "246 + 168 + 78 + 33 + 15 == 540",
                "4320 == 3888 + 432",
                "approx(6*4.6, 27.6, 1e-12)",
                "approx(6*4.6/230, 0.12, 1e-12)",
                "approx(4860/3.0e6, 0.00162, 1e-15)",
                "approx(6*4.6/230 + 4860/3.0e6, 0.12162, 1e-12)",
                "approx((4860/3.0e6)/(6*4.6/230 + 4860/3.0e6)*100, 1.332, 1e-3)",
                "approx(2*4.6, 9.2, 1e-12)",
                "approx(2*4.6/230, 0.04, 1e-12)",
                "approx(2*4.6/230 + 4860/3.0e6, 0.04162, 1e-12)",
                "approx((6*4.6 - 2*4.6)/(6*4.6)*100, 66.6667, 1e-3)",
                "approx((6*4.6/230 + 4860/3.0e6 - (2*4.6/230 + 4860/3.0e6))/(6*4.6/230 + 4860/3.0e6)*100, 65.7787, 1e-3)",
                "approx((4860/3.0e6)/(2*4.6/230 + 4860/3.0e6)*100, 3.8908, 1e-3)",
                "6*4.6/230 > 70*4860/3.0e6",
                "4320 == 8*(246 + 168 + 78 + 33 + 15)",
                "approx(27.6/9.2, 3, 1e-12)",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_null_key_join():
    """A3.1: four counts over the same two tables.  Lever:
    implicit_dependence -- the query text never mentions the 340 order rows
    whose customer_id is NULL, yet every one of the four answers depends on
    them, because a predicate on the nullable side of a left join converts it
    into an inner join and discards them without a word of the SQL saying so."""
    orders = 12_000
    nulls = 340
    matched = orders - nulls
    customers = 2_000
    bangkok = 360
    bangkok_orders = 1_730
    other_orders = matched - bangkok_orders
    other_customers = customers - bangkok

    assert matched == 11_660
    assert other_orders == 9_930
    assert nulls + matched == orders
    assert bangkok + other_customers == customers
    assert nulls + other_orders == orders - bangkok_orders
    assert abs(nulls / orders * 100.0 - 2.833333333333333) < 1e-9
    assert abs(matched / orders * 100.0 - 97.16666666666667) < 1e-9
    assert abs(bangkok_orders / orders * 100.0 - 14.416666666666666) < 1e-9
    assert abs(bangkok_orders / matched * 100.0 - 14.837049742710121) < 1e-9
    assert abs(bangkok_orders / bangkok - 4.805555555555555) < 1e-9
    assert abs(other_orders / other_customers - 6.054878048780488) < 1e-9

    # -- figure: the two tables and the join, given data only ----------------
    W, H = 470, 250
    svg = [L.svg_open(
        W, H,
        "Two rounded rectangles side by side. The left one is labelled orders "
        "and twelve thousand rows, the right one is labelled customers and "
        "two thousand rows. A double-headed arrow between them is labelled "
        "with the join condition. Below the two boxes three lines of text "
        "state the three key numbers."),
        L.SVG_FONT]
    svg.append(L.text(235, 20, "the join the report runs", size=12,
                      colour="#1e293b"))
    svg.append(L.rect(40, 56, 160, 62, fill="#eff6ff", stroke="#1d4ed8",
                      sw=1.3))
    svg.append(L.text(120, 80, "orders", size=12, colour="#1d4ed8"))
    svg.append(L.text(120, 100, "12,000 rows", size=11, colour="#334155"))
    svg.append(L.rect(270, 56, 160, 62, fill="#f0fdf4", stroke="#15803d",
                      sw=1.3))
    svg.append(L.text(350, 80, "customers", size=12, colour="#15803d"))
    svg.append(L.text(350, 100, "2,000 rows", size=11, colour="#334155"))
    svg.append(L.line(200, 74, 270, 74, colour="#475569", w=1.4))
    svg.append(L.line(270, 96, 200, 96, colour="#475569", w=1.4))
    svg.append(L.text(235, 68, "o.customer_id", size=10, colour="#475569"))
    svg.append(L.text(235, 112, "c.id", size=10, colour="#475569"))
    svg.append(L.text(235, 146, "340 order rows carry a NULL customer_id",
                      size=11, colour="#334155"))
    svg.append(L.text(235, 168, "360 customers are recorded in Bangkok",
                      size=11, colour="#334155"))
    svg.append(L.text(235, 190, "1,730 matched orders belong to a Bangkok "
                                "customer", size=11, colour="#334155"))
    svg.append(L.text(235, 222, "every query below reads these same two "
                                "tables", size=10.5, colour="#64748b"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The two tables and the join condition. The orders table has twelve "
        "thousand rows and its customer_id column is nullable, so three "
        "hundred and forty of those rows carry no reference to any customer "
        "at all. The customers table has two thousand rows, three hundred "
        "and sixty of them recorded in Bangkok. The join condition matches "
        "an order to a customer when the order's customer_id equals the "
        "customer's primary key, and it matches nothing when the "
        "customer_id is NULL, because a comparison with NULL is never true. "
        "The three numbers annotated below the tables are the only "
        "quantities any of the queries in the item can distinguish.")

    return build(
        id="CS-A3.1-955",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="permitted",
        language=None,
        syllabus_ref=("A3.1 Database fundamentals (A3.1.4 the role of NULL, "
                      "the three-valued logic of comparisons involving it, "
                      "and the semantics of outer joins when the join "
                      "predicate fails)"),
        topic="Theme A: Concepts of computer science",
        subtopic=("Counting rows through a left join whose nullable side is "
                  "filtered, and the four different answers the same two "
                  "tables give"),
        marks=16,
        difficulty=4,
        command_terms=["Determine", "Determine", "Determine", "Determine",
                       "Explain"],
        tags=["NULL", "left join", "inner join", "outer join",
              "three-valued logic", "COUNT", "referential integrity"],
        figure=fig,
        challenge_mechanism=(
            "Four counts are taken over the same two tables and they return "
            "12,000, 11,660, 1,730 and 12,000. The queries differ only in "
            "whether a predicate sits in the WHERE clause or in the ON "
            "clause, and whether COUNT takes a star or a nullable column, "
            "yet the answers span a factor of seven. Nothing in the SQL text "
            "mentions the 340 order rows whose customer_id is NULL, and every "
            "one of the four answers is decided by them, because a predicate "
            "on the nullable side of a left join silently converts it into an "
            "inner join and discards exactly those rows."),
        question=(
            "A retail database holds two tables.\n\n"
            "`orders` has 12,000 rows. Its primary key is `order_id` and its "
            "`customer_id` column is a nullable foreign key referencing "
            "`customers.customer_id`. 340 of the 12,000 rows have a NULL "
            "`customer_id`, because orders placed by guest checkout carry no "
            "customer reference.\n\n"
            "`customers` has 2,000 rows. Its primary key is `customer_id` "
            "and its `city` column is nullable. 360 customers are recorded "
            "in Bangkok.\n\n"
            "Of the orders that do match a customer, 1,730 belong to a "
            "customer recorded in Bangkok.\n\n"
            "Recall that in SQL a comparison with NULL evaluates to UNKNOWN "
            "rather than to TRUE or FALSE, that a WHERE clause keeps only "
            "the rows for which its predicate evaluates to TRUE, and that "
            "`COUNT(*)` counts rows while `COUNT(column)` counts the rows in "
            "which that column is not NULL.\n\n"
            "Four queries are run against these tables:\n\n"
            "```\n"
            "Q1  SELECT COUNT(*) FROM orders o\n"
            "      LEFT JOIN customers c ON o.customer_id = c.customer_id;\n"
            "\n"
            "Q2  SELECT COUNT(c.customer_id) FROM orders o\n"
            "      LEFT JOIN customers c ON o.customer_id = c.customer_id;\n"
            "\n"
            "Q3  SELECT COUNT(*) FROM orders o\n"
            "      LEFT JOIN customers c ON o.customer_id = c.customer_id\n"
            "      WHERE c.city = 'Bangkok';\n"
            "\n"
            "Q4  SELECT COUNT(*) FROM orders o\n"
            "      LEFT JOIN customers c ON o.customer_id = c.customer_id\n"
            "                              AND c.city = 'Bangkok';\n"
            "```"),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the cardinality of the inner join of the "
                      "two tables and of the left join, and state how many "
                      "rows of the left join have every customer column "
                      "NULL.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine the results of Q1 and Q2, and state in one "
                      "sentence why they differ.")},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": ("Determine the result of Q3, and determine how many of "
                      "the 12,000 rows it discards and why each group is "
                      "discarded.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("Determine the result of Q4 and of the same query with "
                      "`COUNT(c.customer_id)`, and explain why Q4 does not "
                      "equal Q3.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the text of Q3 gives no indication that "
                      "340 rows are discarded, and state the general rule "
                      "for preserving unmatched rows through a filter.")},
        ],
        answer=(
            "**Part (a).** The join predicate matches an order to a customer "
            "whenever `customer_id` equals a `customer_id` in the customers "
            "table. A NULL `customer_id` matches nothing, because the "
            "comparison evaluates to UNKNOWN **(M1)**, so the inner join "
            "keeps\n\n"
            "$$12\\,000 - 340 = 11\\,660 \\quad\\text{(A1)}$$\n\n"
            "rows. The left join keeps every order row regardless, so it has "
            "12,000 rows **(A1)**, and in 340 of them every customer column "
            "is NULL, because there is no matching customer row to copy "
            "values from **(AG)**.\n\n"
            "**Part (b).** Q1 counts the rows of the left join, so\n\n"
            "$$\\text{Q1} = 12\\,000 \\quad\\text{(A1)}.$$\n\n"
            "Q2 counts the non-NULL values of `c.customer_id`, so it counts "
            "only the rows that matched **(M1)**:\n\n"
            "$$\\text{Q2} = 11\\,660 \\quad\\text{(A1)}.$$\n\n"
            "They differ because `COUNT(*)` counts rows and "
            "`COUNT(c.customer_id)` counts non-NULL values of that column, "
            "and the 340 unmatched rows have a NULL there.\n\n"
            "**Part (c).** The WHERE clause keeps only rows for which "
            "`c.city = 'Bangkok'` is TRUE **(M1)**. The 340 unmatched rows "
            "have `c.city` NULL, so the predicate is UNKNOWN and they are "
            "discarded. The 11,660 matched rows split into 1,730 whose "
            "customer is in Bangkok and $11\\,660 - 1\\,730 = 9\\,930$ whose "
            "customer is not, and the second group is discarded too. So\n\n"
            "$$\\text{Q3} = 1\\,730 \\quad\\text{(A1)},$$\n\n"
            "and the rows discarded number\n\n"
            "$$340 + 9\\,930 = 10\\,270 \\quad\\text{(A1)},$$\n\n"
            "of which 340 are discarded for having no customer at all and "
            "9,930 for having a customer recorded somewhere other than "
            "Bangkok **(AG)**.\n\n"
            "**Part (d).** In Q4 the predicate sits in the ON clause, so it "
            "is part of the join condition rather than a filter applied "
            "afterwards **(M1)**. An order whose customer is not in Bangkok "
            "finds no matching row under the restricted condition, and the "
            "left join still emits the order row with NULL customer columns, "
            "so\n\n"
            "$$\\text{Q4} = 12\\,000 \\quad\\text{(A1)}.$$\n\n"
            "Counting `c.customer_id` instead counts only the rows that did "
            "match under the restricted condition, so\n\n"
            "$$\\text{COUNT}(c\\text{.customer\\_id}) = 1\\,730 "
            "\\quad\\text{(A1)}.$$\n\n"
            "Q4 does not equal Q3 because the same predicate has two "
            "different jobs: in the ON clause it decides which rows match, "
            "and unmatched rows survive as NULL-extended rows; in the WHERE "
            "clause it discards rows after the join has been formed, and "
            "NULL-extended rows do not survive it.\n\n"
            "**Part (e).** The text of Q3 mentions the customers table only "
            "inside the ON clause, where it looks as though the join is "
            "being described, and then adds a WHERE clause whose subject is "
            "a column of that table. Nothing in the syntax signals that the "
            "second reference changes the join from an outer join to an "
            "inner one **(M1)**: the conversion is a consequence of the "
            "semantics, because a predicate that must evaluate to TRUE "
            "cannot be satisfied by a row whose every column is NULL.\n\n"
            "The general rule is that any predicate on the nullable side of "
            "an outer join belongs in the ON clause if unmatched rows are to "
            "be preserved **(M1)**, and that a predicate on the preserved "
            "side may safely sit in the WHERE clause, because it cannot "
            "eliminate a row that the join has already decided to keep. The "
            "diagnostic is to ask what the query would return if the filter "
            "matched nothing at all: if the answer is an empty result rather "
            "than the preserved rows with NULLs, the predicate is in the "
            "wrong clause **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for the observation that a NULL matches nothing; "
            "(A1) for $11\\,660$; (A1) for $12\\,000$; (AG) for 340 rows "
            "with every customer column NULL.\n\n"
            "**(b)** (A1) for $12\\,000$; (M1) for counting non-NULL values "
            "only; (A1) for $11\\,660$. Award the sentence mark within the "
            "part, not separately.\n\n"
            "**(c)** (M1) for the predicate requiring TRUE; (A1) for "
            "$1\\,730$; (A1) for $10\\,270$; (AG) for the split into 340 and "
            "$9\\,930$ with the reason for each. Accept $10\\,270$ written "
            "as $12\\,000 - 1\\,730$.\n\n"
            "**(d)** (M1) for the predicate being part of the join "
            "condition; (A1) for $12\\,000$; (A1) for $1\\,730$; the "
            "explanation mark is carried by the (M1). Do not award a mark "
            "for a candidate who says Q4 counts the matched rows.\n\n"
            "**(e)** (M1) for the observation that the syntax gives no "
            "signal; (M1) for the rule that a predicate on the nullable side "
            "belongs in the ON clause; (A1) for the diagnostic of asking "
            "what the query returns when the filter matches nothing. Accept "
            "a candidate who states the rule for the preserved side as "
            "well.\n\n"
            "Throughout, accept answers to three significant figures. Do not "
            "award the part (c) mark for the discarded total to a candidate "
            "who reports only the 340 NULL rows, and do not award the part "
            "(d) explanation mark to a candidate who says the two clauses are "
            "equivalent, because the whole point of the part is that they are "
            "not. Accept a candidate who works the item with the counts "
            "written as $12\\,000$, $340$ and $1\\,730$ throughout."),
        explanation=(
            "NULL is not a value and SQL does not pretend it is. Every "
            "comparison involving it evaluates to a third truth value, "
            "UNKNOWN, and a WHERE clause keeps only the rows for which its "
            "predicate is TRUE, so UNKNOWN behaves exactly like FALSE as far "
            "as filtering is concerned. That single design decision is the "
            "source of every answer in this item, and it is invisible in the "
            "query text: nothing in Q3 mentions the 340 guest-checkout "
            "orders, and yet they are the reason Q3 returns a seventh of "
            "what Q1 returns.\n\n"
            "The mechanism is the interaction between three-valued logic and "
            "the position of a predicate. A left join produces a row for "
            "every row of the preserved table, and when no row of the other "
            "table satisfies the ON condition, every column of that table is "
            "set to NULL in the emitted row. If a predicate on one of those "
            "columns is then applied in the WHERE clause, it evaluates to "
            "UNKNOWN for exactly those rows, and they are discarded. The "
            "outer join has been silently converted into an inner join, and "
            "the conversion is not visible anywhere in the syntax.\n\n"
            "The same predicate in the ON clause does the opposite. It "
            "restricts which rows of the other table are considered as "
            "match candidates, so an order whose only customer is recorded "
            "outside Bangkok finds no candidate, and the left join emits the "
            "order row with NULL customer columns exactly as it would for a "
            "guest checkout. Q4 therefore returns all 12,000 rows, and "
            "counting the nullable column instead of the star recovers the "
            "1,730 that matched. The four answers 12,000, 11,660, 1,730 and "
            "12,000 differ by a factor of seven while the SQL differs by a "
            "single clause position.\n\n"
            "The diagnostic in part (e) is the transferable skill. Ask what "
            "the query returns when the filter matches nothing: if the "
            "answer is an empty result, the predicate is discarding the "
            "preserved rows and belongs in the ON clause; if the answer is "
            "the preserved rows with NULLs, it is safe where it is. The "
            "general form of the rule is that a predicate on the preserved "
            "side of an outer join may sit in either clause, because it "
            "cannot eliminate a row the join has already decided to keep, "
            "while a predicate on the nullable side must sit in the ON "
            "clause if unmatched rows are to survive.\n\n"
            "This is why NULLable foreign keys are a modelling decision with "
            "query-level consequences. The column is nullable because guest "
            "checkout is a real business case, and the moment it is nullable, "
            "every report that filters on the referenced table has to decide "
            "whether guest-checkout orders belong in the answer. Q3 decides "
            "they do not, without saying so, and the 10,270 rows it discards "
            "include 340 that were never customers at all."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The row counts, the NULL count, the "
            "city distribution and the matched Bangkok order count were "
            "chosen so that every answer is a whole number and the four "
            "query results span a factor of seven."),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": (
                "Note that the left join preserves all twelve thousand "
                "order rows, apply the Bangkok filter to that figure, and "
                "report either twelve thousand or a number obtained by "
                "scaling it, without asking what the filter does to rows "
                "whose customer columns are NULL."),
            "failure_point": (
                "The 340 guest-checkout rows are absent from the query text "
                "and present in every answer, because a predicate that must "
                "evaluate to TRUE discards a row whose every referenced "
                "column is NULL. Moving the identical predicate from the "
                "WHERE clause to the ON clause changes it from a filter "
                "applied after the join into part of the join condition, and "
                "that single move changes the answer from 1,730 to 12,000."),
            "wrong_answer": (
                "A result of twelve thousand for Q3 from treating the left "
                "join as unfiltered, a result of ten thousand two hundred "
                "and seventy for Q4 from applying the WHERE semantics to the "
                "ON clause, or a claim that the two counts in part (b) are "
                "equal because the join is the same."),
        },
        verification={
            "solution_skeleton": [
                "subtract the NULL count from the order count for the inner join",
                "take the order count itself for the left join cardinality",
                "count rows for COUNT star and non-NULL values for COUNT column",
                "apply the WHERE predicate to the matched rows and to the NULL-extended rows",
                "split the matched rows into Bangkok and non-Bangkok",
                "move the predicate into the ON clause and count the surviving matches",
            ],
            "method": ("every quantity derived from the order count, the "
                       "NULL count, the customer count, the Bangkok customer "
                       "count and the matched Bangkok order count; the four "
                       "query results cross-checked against the partition of "
                       "the 12,000 rows into NULL, Bangkok and non-Bangkok "
                       "groups"),
            "assertions": [
                "12000 - 340 == 11660",
                "340 + 11660 == 12000",
                "360 + 1640 == 2000",
                "11660 - 1730 == 9930",
                "340 + 9930 == 10270",
                "12000 - 1730 == 10270",
                "approx(340/12000*100, 2.8333, 1e-3)",
                "approx(11660/12000*100, 97.1667, 1e-3)",
                "approx(1730/12000*100, 14.4167, 1e-3)",
                "approx(1730/11660*100, 14.837, 1e-3)",
                "approx(1730/360, 4.8056, 1e-3)",
                "approx(9930/1640, 6.0549, 1e-3)",
                "1730 < 11660 and 11660 < 12000",
                "12000/1730 > 6 and 12000/1730 < 8",
                "approx(10270/12000*100, 85.5833, 1e-3)",
            ],
        },
    )
