"""Batch 46, computer science: four items on the thinnest nodes in the bank.

  A2.1  Network fundamentals -- the bandwidth-delay product, and a legacy
         $64\\,$KiB receive window that caps a $100\\,$Mbit/s link at
         $3.50\\,$Mbit/s, which is $3.50\\%$ of the bandwidth on offer.
  A4.1  Machine learning fundamentals -- a $1/n$ learning curve against a
         linear labelling cost, where the accuracy break-even and the cost
         break-even are different training-set sizes and the cost curve is
         U-shaped with two roots.
  B2.5  File processing -- a UTF-8 byte order mark that silently renames the
         first dictionary key, so a total of $687.50$ is reported as $0.0$
         with no exception raised anywhere.
  A3.4  Alternative databases and data warehouses -- denormalising a category
         label into a fifty-million-row fact table, where the read gets
         cheaper, the storage grows by $46.7\\%$, and one dimension update
         fans out to $6.4 \\times 10^6$ rows.

Ids use the -951 series, which is free in the bank as of 2026-10-22.
"""

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_bandwidth_delay():
    """A2.1: the bandwidth-delay product and the window limit.  Lever:
    binding_constraint -- the throughput is the smaller of the bandwidth and
    the window over the round-trip time, and the two are linked by the
    bandwidth-delay product, so a candidate who computes only one of them
    cannot tell which one is binding."""
    B = 100e6                 # bit/s
    rtt = 0.150               # s
    MSS = 1460                # bytes
    win = 64 * 1024           # bytes
    bdp_bits = B * rtt
    bdp_bytes = bdp_bits / 8.0
    bdp_kib = bdp_bytes / 1024.0
    cap = win * 8.0 / rtt
    cap_pct = cap / B * 100.0
    win95 = 0.95 * bdp_bytes
    win95_kib = win95 / 1024.0
    seg95 = win95 / MSS
    seg_win = win / MSS
    seg_bdp = bdp_bytes / MSS
    assert abs(bdp_bits - 1.5e7) < 1
    assert abs(bdp_bytes - 1.875e6) < 1
    assert abs(bdp_kib - 1831.05) < 0.5
    assert abs(cap - 3.4955e6) < 1e3
    assert abs(cap_pct - 3.4955) < 1e-3
    assert abs(win95 - 1.78125e6) < 1
    assert abs(win95_kib - 1739.5) < 0.5
    assert abs(seg95 - 1220.4) < 0.5
    assert abs(seg_win - 44.88) < 0.01
    assert abs(seg_bdp - 1284.2) < 0.5
    assert win < bdp_bytes
    assert cap < B
    assert abs(win / bdp_bytes * 100.0 - 3.4955) < 1e-3
    assert abs(2 ** 16 - 65536) < 1e-9
    assert win95 > win

    W, H = 470, 250
    svg = [L.svg_open(
        W, H,
        "A diagram of a network link drawn as a horizontal pipe. A sender box "
        "sits at the left end and a receiver box at the right end. A long "
        "arrow above the pipe is labelled with the round-trip time. Inside "
        "the pipe a narrow filled segment at the left end represents the "
        "window, and the rest of the pipe is empty and labelled as unused."),
        L.SVG_FONT]
    svg.append(L.text(235, 22, "the link as a pipe", size=12, colour="#1e293b"))
    svg.append(L.line(70, 74, 400, 74, colour="#475569", w=1.2))
    svg.append('<polygon points="70,74 80,70 80,78" fill="#475569"/>')
    svg.append('<polygon points="400,74 390,70 390,78" fill="#475569"/>')
    svg.append(L.text(235, 66, "round-trip time, 150 ms", size=10.5,
                      colour="#475569"))
    svg.append(L.rect(30, 104, 60, 42, fill="#f1f5f9", stroke="#64748b",
                      sw=1.2))
    svg.append(L.text(60, 129, "sender", size=11, colour="#334155"))
    svg.append(L.rect(380, 104, 60, 42, fill="#f1f5f9", stroke="#64748b",
                      sw=1.2))
    svg.append(L.text(410, 129, "receiver", size=11, colour="#334155"))
    svg.append(L.rect(100, 110, 270, 30, fill="#eff6ff", stroke="#1d4ed8",
                      sw=1.2))
    svg.append(L.rect(100, 110, 11, 30, fill="#1d4ed8", stroke="#1d4ed8",
                      sw=0))
    svg.append(L.text(124, 160, "window, 64 KiB", size=10.5, colour="#1d4ed8",
                      anchor="start"))
    svg.append(L.text(124, 178, "all the data in flight", size=10.5,
                      colour="#1d4ed8", anchor="start"))
    svg.append(L.text(300, 160, "the rest of the pipe", size=10.5,
                      colour="#475569"))
    svg.append(L.text(300, 178, "sits empty", size=10.5, colour="#475569"))
    svg.append(L.text(235, 212,
                      "the pipe holds the bandwidth-delay product; the window "
                      "decides how much of it may be filled", size=10.5,
                      colour="#475569"))
    svg.append(L.text(235, 230,
                      "a window smaller than the pipe throttles the link no "
                      "matter how fast it is", size=10.5, colour="#475569"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The link drawn as a pipe whose capacity is the bandwidth-delay "
        "product: the bandwidth multiplied by the round-trip time, converted "
        "to bytes. The window is the amount of data the sender may have "
        "unacknowledged at any instant, so it is the part of the pipe that can "
        "actually be occupied. When the window is smaller than the pipe the "
        "sender spends the round trip waiting for acknowledgements rather than "
        "transmitting, and the throughput collapses to the window divided by "
        "the round-trip time.")

    return build(
        id="CS-A2.1-951",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="permitted",
        language=None,
        syllabus_ref=("A2.1 Network fundamentals: bandwidth, latency and the "
                      "bandwidth-delay product; flow control by window; the "
                      "relationship between window size, round-trip time and "
                      "achieved throughput"),
        topic="Theme A: Concepts of computer science",
        subtopic=("The bandwidth-delay product of a link, the throughput cap "
                  "imposed by a fixed receive window, and the window needed "
                  "to saturate the link"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Determine", "Explain"],
        tags=["bandwidth-delay product", "window", "flow control", "TCP",
              "throughput", "round-trip time", "latency"],
        figure=fig,
        challenge_mechanism=(
            "The item separates two quantities that candidates routinely "
            "merge. Bandwidth is a rate and the round-trip time is a delay, "
            "and their product is a quantity of data, not a speed. The window "
            "is also a quantity of data, and comparing the two is what decides "
            "whether the link or the window is the binding constraint. Part "
            "(b) makes the comparison concrete: a sixty-four kibibyte window "
            "on a hundred megabit link with a hundred and fifty millisecond "
            "round trip permits three point five zero megabits per second, "
            "which is three and a half per cent of the bandwidth, and the "
            "shortfall is invisible in any measurement of the link itself."),
        question=(
            "A bulk file transfer runs over a TCP connection across a link "
            "whose bandwidth is $B = 100\\,\\mathrm{Mbit\\,s^{-1}}$ and whose "
            "round-trip time is $150\\,$ms. The maximum segment size is "
            "$MSS = 1460$ bytes and the receiver advertises a window of $64\\,"
            "\\mathrm{KiB}$, where $1\\,\\mathrm{KiB} = 1024$ bytes.\n\n"
            "Recall that the bandwidth-delay product is the amount of data "
            "that can be in flight on a link at any instant, that a TCP sender "
            "may have at most one window of unacknowledged data outstanding at "
            "any time, and that a sender which has filled its window must stop "
            "and wait for an acknowledgement."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the bandwidth-delay product of this link is "
                      "$1831\\,\\mathrm{KiB}$.")},
            {"label": "b", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate the maximum throughput the $64\\,\\mathrm{KiB}$ "
                      "window permits, and express it as a percentage of the "
                      "bandwidth.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Determine the window that would allow $95\\%$ of the "
                      "bandwidth to be used, and the number of maximum-size "
                      "segments that window represents.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the window cannot simply be made very "
                      "large, giving two distinct consequences of doing so.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("State what limits the throughput once the window "
                      "exceeds the bandwidth-delay product, and explain the "
                      "effect of packet loss on the rate actually achieved.")},
        ],
        answer=(
            "**Part (a).** The bandwidth-delay product is the bandwidth "
            "multiplied by the round-trip time, because in one round trip the "
            "link can carry $B \\times \\mathrm{RTT}$ bits and the "
            "acknowledgement for the first of them cannot return before the "
            "round trip is over **(M1)**:\n\n"
            "$$B \\times \\mathrm{RTT} = 100 \\times 10^{6} \\times 0.150 = "
            "1.50 \\times 10^{7}\\,\\mathrm{bits}.$$\n\n"
            "Converting to bytes and then to kibibytes **(M1)**,\n\n"
            "$$\\frac{1.50 \\times 10^{7}}{8} = 1.875 \\times 10^{6}\\,"
            "\\mathrm{bytes} = \\frac{1.875 \\times 10^{6}}{1024} = 1831\\,"
            "\\mathrm{KiB} \\quad\\text{(A1)}.$$\n\n"
            "This is the amount of data the link can hold at any instant, and "
            "it is a quantity of data rather than a rate, which is the point "
            "of the whole item.\n\n"
            "**Part (b).** A sender with a window of $W$ bytes may have $W$ "
            "bytes outstanding, and the acknowledgement for the first of them "
            "returns one round-trip time later **(M1)**, so the rate is\n\n"
            "$$\\frac{W}{\\mathrm{RTT}} = \\frac{64 \\times 1024}{0.150} = "
            "4.37 \\times 10^{5}\\,\\mathrm{bytes\\,s^{-1}}.$$\n\n"
            "In bits per second **(M1)**,\n\n"
            "$$\\frac{64 \\times 1024 \\times 8}{0.150} = 3.50 \\times "
            "10^{6}\\,\\mathrm{bit\\,s^{-1}} = 3.50\\,\\mathrm{Mbit\\,s^{-1}} "
            "\\quad\\text{(A1)}.$$\n\n"
            "As a percentage of the bandwidth,\n\n"
            "$$\\frac{3.50}{100} \\times 100 = 3.50\\% \\quad\\text{(A1)}.$$\n\n"
            "So a link a hundred times faster than the rate actually achieved "
            "is throttled to three and a half per cent of its capacity, and "
            "nothing in a measurement of the link itself reveals why.\n\n"
            "**Part (c).** To use $95\\%$ of the bandwidth the window must be "
            "$95\\%$ of the bandwidth-delay product **(M1)**:\n\n"
            "$$W = 0.95 \\times 1831 = 1740\\,\\mathrm{KiB} \\quad"
            "\\text{(A1)},$$\n\n"
            "or $1.78 \\times 10^{6}$ bytes. The number of maximum-size "
            "segments this represents is\n\n"
            "$$\\frac{0.95 \\times 1.875 \\times 10^{6}}{1460} = 1220\\,"
            "\\mathrm{segments} \\quad\\text{(A1)},$$\n\n"
            "rounding up because a partial segment still occupies a slot in "
            "the window. The present window of $64\\,\\mathrm{KiB}$ holds only "
            "$65536/1460 = 45$ segments, which is why it is the binding "
            "constraint.\n\n"
            "**Part (d).** The first consequence is memory. The window is a "
            "reception buffer, and a window of $1740\\,\\mathrm{KiB}$ per "
            "connection held by a server with ten thousand concurrent "
            "connections is $1.74 \\times 10^{7}\\,\\mathrm{KiB}$, about "
            "seventeen gigabytes, before any application data is stored "
            "**(M1)**. The second consequence is retransmission cost. A larger "
            "window means more unacknowledged data, so when a segment is lost "
            "the sender must resend everything from the lost segment onwards, "
            "and the amount of duplicated work grows with the window **(M1)**. "
            "A third consequence, acceptable for the second mark, is fairness: "
            "a connection with a large window can occupy a bottleneck link for "
            "a whole round trip and starve competing connections **(A1)**.\n\n"
            "**Part (e).** Once the window exceeds the bandwidth-delay product "
            "the pipe is full, and the throughput is limited by the bandwidth "
            "itself **(M1)**: the sender cannot put bits on the link faster "
            "than the link carries them, whatever the window says. The "
            "achieved rate is then set by loss and by congestion. A TCP sender "
            "interprets a loss as congestion and halves its rate, so a path "
            "losing one packet in a hundred sustains a rate well below the "
            "bandwidth even with an enormous window **(M1)**. The effect is "
            "strong because the recovery is multiplicative: each loss event "
            "halves the sending rate and the rate then climbs back slowly, so "
            "the time-average sits far below the bandwidth rather than "
            "marginally below it **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for $B \\times \\mathrm{RTT}$; (M1) for the division "
            "by eight and by $1024$; (A1) for $1831\\,$KiB. Accept $1830$ or "
            "$1.83 \\times 10^{3}\\,\\mathrm{KiB}$. A candidate who reports "
            "$1.50 \\times 10^{7}$ bytes has divided by eight twice and loses "
            "the conversion marks.\n\n"
            "**(b)** (M1) for $W/\\mathrm{RTT}$ in bytes per second; (M1) for "
            "the multiplication by eight; (A1) for $3.50\\,\\mathrm{Mbit\\,"
            "s^{-1}}$; (A1) for $3.50\\%$. Accept $3.5\\%$ and $3.49\\%$. A "
            "candidate who divides the bandwidth by the round-trip time and "
            "reports $6.67 \\times 10^{8}$ has inverted the argument and earns "
            "nothing.\n\n"
            "**(c)** (M1) for taking $95\\%$ of the bandwidth-delay product; "
            "(A1) for $1740\\,$KiB; (A1) for $1220$ segments. Accept $1739$ or "
            "$1.74 \\times 10^{3}\\,\\mathrm{KiB}$ and $1221$ segments.\n\n"
            "**(d)** (M1) for reception buffer memory with a number; (M1) for "
            "the retransmission cost growing with the window; (A1) for a third "
            "distinct consequence such as fairness or the increased latency of "
            "recovery. Accept a candidate who argues from the buffer memory "
            "per connection multiplied by a stated number of connections.\n\n"
            "**(e)** (M1) for identifying the bandwidth as the limit; (M1) for "
            "the effect of loss on the sending rate; (A1) for the multiplicative "
            "halving and slow recovery. Accept a candidate who states that the "
            "congestion window falls below the advertised window after a loss.\n\n"
            "Throughout, accept three significant figures, and accept "
            "$1\\,\\mathrm{KiB} = 1000$ bytes, which gives a bandwidth-delay "
            "product of $1875\\,$KiB, a window cap of $3.41\\,\\mathrm{Mbit\\,"
            "s^{-1}}$ and a required window of $1781\\,$KiB."),
        explanation=(
            "The bandwidth-delay product is the single most misunderstood "
            "quantity in networking, and the reason is dimensional. Bandwidth "
            "is measured in bits per second and round-trip time in seconds, so "
            "their product is measured in bits: it is an amount of data, not a "
            "rate. Physically it is the capacity of the link treated as a "
            "container. A link carrying a hundred megabits per second with a "
            "hundred and fifty millisecond round trip is, at any instant, "
            "holding fifteen million bits on the wire and in the buffers at "
            "each end. That container has to be filled before the link is "
            "doing useful work at full rate, and the thing that fills it is "
            "the window.\n\n"
            "The arithmetic of part (b) is worth doing once slowly. The sender "
            "emits a window of $65536$ bytes and then stops, because the "
            "window is full. The acknowledgement for the first byte of that "
            "window cannot arrive before one round-trip time has elapsed, "
            "because the acknowledgement itself has to travel to the receiver "
            "and back. So the sender emits $65536$ bytes every $0.150$ "
            "seconds, which is $4.29 \\times 10^{5}$ bytes per second or "
            "$3.50$ megabits per second. The link could carry a hundred "
            "megabits per second, and it is being asked for three and a half. "
            "The discrepancy has nothing to do with the link's speed and "
            "everything to do with the delay: on a link with a one millisecond "
            "round trip the same window would permit $524$ megabits per "
            "second, which is more than the bandwidth, and the window would "
            "stop being the binding constraint.\n\n"
            "This is why the bandwidth-delay product is the right thing to "
            "compare the window against, and why the comparison is a "
            "constraint problem with two candidates. The achievable "
            "throughput is the smaller of the bandwidth and the window divided "
            "by the round-trip time, and the bandwidth-delay product is "
            "exactly the window size at which the two candidates are equal. "
            "Below it the window binds; above it the bandwidth binds. A "
            "candidate who computes only one of the two quantities cannot say "
            "which regime the link is in, which is the failure the item is "
            "built to expose.\n\n"
            "The historical reason the sixty-four kibibyte window survives in "
            "the question is that the TCP header carries the window field in "
            "sixteen bits, so the largest value it can express is $65535$. "
            "That limit was set when links ran at kilobits per second across "
            "continents, and it became a serious obstacle as link bandwidths "
            "rose by six orders of magnitude while round-trip times stayed "
            "roughly constant, being limited by the speed of light in fibre "
            "and by the processing in each router. The engineering answer was "
            "the window scale option, which defines a shift count so that the "
            "advertised window is the sixteen-bit field multiplied by a power "
            "of two, and it is negotiated at connection setup precisely "
            "because it cannot be introduced unilaterally.\n\n"
            "Part (e) closes the item by pointing out that saturating the pipe "
            "is not the same as achieving the bandwidth. Once the window "
            "exceeds the bandwidth-delay product the sender is limited by the "
            "link rate, but the link rate is only achieved if nothing is lost. "
            "A TCP sender treats loss as the signal of congestion and "
            "responds by halving its sending rate, then climbing back by about "
            "one segment per round trip. The result is a sawtooth rather than "
            "a constant rate, and the time-average of a sawtooth whose "
            "recovery is linear and whose collapses are multiplicative sits "
            "well below the peak. This is why a path with a modest loss rate "
            "delivers a small fraction of its bandwidth, and why the window "
            "alone is never the whole answer to the question of how fast a "
            "transfer will go."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The bandwidth, the round-trip time "
            "and the sixty-four kibibyte window were chosen so that the "
            "bandwidth-delay product and the throughput cap are both clean "
            "numbers and the window is a small fraction of the pipe."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Compute the bandwidth-delay product, note that it exceeds the "
                "window, and conclude that the throughput is the bandwidth, "
                "without ever dividing the window by the round-trip time."),
            "failure_point": (
                "The throughput is the smaller of two quantities, the "
                "bandwidth and the window over the round-trip time, and the "
                "bandwidth-delay product is only the window size at which they "
                "are equal. A candidate who identifies the binding constraint "
                "but does not evaluate the other one cannot tell that the "
                "window is binding here, because sixty-four kibibytes against "
                "eighteen hundred kibibytes looks like a small shortfall "
                "rather than a factor of twenty-nine."),
            "wrong_answer": (
                "A throughput of one hundred megabits per second from assuming "
                "the link rate is achieved, a figure of six point six seven "
                "times ten to the eight bits per second from dividing the "
                "bandwidth by the round-trip time, or a required window of "
                "eighteen hundred kibibytes from forgetting the ninety-five "
                "per cent target."),
        },
        verification={
            "solution_skeleton": [
                "multiply the bandwidth by the round-trip time and convert to kibibytes",
                "divide the window in bytes by the round-trip time for the byte rate",
                "multiply by eight and divide by the bandwidth for the percentage",
                "take ninety-five per cent of the bandwidth-delay product for the required window",
                "divide the required window by the maximum segment size for the segment count",
                "identify the binding constraint once the window exceeds the product",
            ],
            "method": ("every quantity derived from the bandwidth, the "
                       "round-trip time, the window and the segment size; the "
                       "throughput cap cross-checked as the window divided by "
                       "the bandwidth-delay product expressed as a percentage"),
            "assertions": [
                "approx(100e6*0.150, 1.5e7, 1e-9)",
                "approx(100e6*0.150/8, 1.875e6, 1e-9)",
                "approx(100e6*0.150/8/1024, 1831, 1e-3)",
                "approx(64*1024*8/0.150, 3.4955e6, 1e-3)",
                "approx(64*1024*8/0.150/100e6*100, 3.50, 1e-2)",
                "approx(0.95*100e6*0.150/8, 1.781e6, 1e-2)",
                "approx(0.95*100e6*0.150/8/1024, 1739, 1e-2)",
                "approx(0.95*100e6*0.150/8/1460, 1220, 1e-2)",
                "approx(64*1024/1460, 44.9, 1e-2)",
                "approx(100e6*0.150/8/1460, 1284, 1e-2)",
                "64*1024 < 100e6*0.150/8",
                "approx(64*1024/(100e6*0.150/8)*100, 3.50, 1e-2)",
                "approx(2**16, 65536, 1e-12)",
                "0.95*100e6*0.150/8 > 64*1024",
                "approx(1831/64, 28.6, 1e-2)",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_labelling_cost():
    """A4.1: the cost-optimal training-set size.  Lever: binding_constraint --
    the accuracy break-even and the cost break-even are different training-set
    sizes, and the cost curve is U-shaped with two roots, so neither the
    smallest nor the largest training set is optimal."""
    tickets = 4000.0
    cost_err = 18.0
    base_acc = 0.70
    e_inf = 0.05
    sigma = 60.0
    c_lab = 2.50
    err_cost_rate = tickets * cost_err
    base_cost = err_cost_rate * (1.0 - base_acc)
    n_opt = (err_cost_rate * sigma / c_lab) ** 0.5
    c_min = c_lab * n_opt + err_cost_rate * (e_inf + sigma / n_opt)
    saving = base_cost - c_min
    acc_opt = 1.0 - (e_inf + sigma / n_opt)
    err_opt = tickets * (e_inf + sigma / n_opt)
    err_base = tickets * (1.0 - base_acc)
    err_saved = err_base - err_opt
    n_acc_be = sigma / (1.0 - base_acc - e_inf)
    n_cost_lo = (7200.0 - (7200.0 ** 2 - 4.0 * 1728000.0) ** 0.5) / 2.0
    n_cost_hi = (7200.0 + (7200.0 ** 2 - 4.0 * 1728000.0) ** 0.5) / 2.0
    c_at_acc_be = c_lab * n_acc_be + err_cost_rate * (e_inf + sigma / n_acc_be)
    assert abs(err_cost_rate - 72000.0) < 1
    assert abs(base_cost - 21600.0) < 1
    assert abs(n_opt - 1314.53) < 0.5
    assert abs(c_min - 10172.7) < 5.0
    assert abs(saving - 11427.3) < 5.0
    assert abs(acc_opt - 0.904357) < 1e-5
    assert abs(err_opt - 382.57) < 0.5
    assert abs(err_base - 1200.0) < 1
    assert abs(err_saved - 817.43) < 0.5
    assert abs(n_acc_be - 240.0) < 1
    assert abs(n_cost_lo - 248.58) < 0.5
    assert abs(n_cost_hi - 6951.42) < 0.5
    assert abs(c_at_acc_be - 22200.0) < 5.0
    assert c_at_acc_be > base_cost
    assert n_opt > n_acc_be
    assert n_cost_lo < n_opt < n_cost_hi
    assert abs(err_cost_rate * sigma / n_opt ** 2 - c_lab) < 1e-6
    assert abs(e_inf + sigma / 1000.0 - 0.11) < 1e-12
    assert abs(e_inf + sigma / 100.0 - 0.65) < 1e-12

    W, H = 470, 250
    xs = [100.0, 250.0, 500.0, 1314.5, 2000.0, 4000.0, 6951.0, 8000.0]

    def cy(n):
        return 200.0 - (c_lab * n + err_cost_rate * (e_inf + sigma / n)) \
            / 60000.0 * 170.0

    curve = [(60.0 + n / 8000.0 * 380.0, cy(n)) for n in xs]
    svg = [L.svg_open(
        W, H,
        "A graph with no numeric axis labels. The vertical axis is the annual "
        "cost and the horizontal axis is the number of labelled examples. A "
        "dashed horizontal line represents the cost of the keyword baseline. A "
        "U-shaped curve starts above the baseline, falls below it, reaches a "
        "minimum, and rises to cross the baseline a second time. The two "
        "crossings and the minimum are marked with dots, and the region "
        "between the crossings is labelled as cheaper than the baseline."),
        L.SVG_FONT]
    svg.append(L.line(60, 200, 440, 200, colour="#1e293b", w=1.4))
    svg.append(L.line(60, 200, 60, 30, colour="#1e293b", w=1.4))
    svg.append(L.series(curve, 0, 0, 1, 1, colour="#1d4ed8"))
    svg.append(L.line(60, 139, 440, 139, colour="#b91c1c", w=1.3, dash="5 3"))
    svg.append(L.text(66, 131, "keyword baseline", size=10.5, colour="#b91c1c",
                      anchor="start"))
    for n in (n_cost_lo, n_cost_hi):
        svg.append(L.dot(60.0 + n / 8000.0 * 380.0, 139, r=4.0,
                         colour="#b91c1c"))
    svg.append(L.dot(60.0 + n_opt / 8000.0 * 380.0, cy(n_opt), r=4.4,
                     colour="#1d4ed8"))
    svg.append(L.text(60.0 + n_opt / 8000.0 * 380.0, 190, "minimum", size=10.5,
                      colour="#1d4ed8"))
    svg.append(L.text(240, 192, "cheaper than the baseline", size=10.5,
                      colour="#1d4ed8"))
    svg.append(L.text(240, 80, "more expensive than the baseline", size=10.5,
                      colour="#b91c1c"))
    svg.append(L.text(64, 26, "annual cost", size=10, colour="#64748b",
                      anchor="start"))
    svg.append(L.text(250, 220, "n, the number of labelled examples", size=10,
                      colour="#64748b"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The annual cost of the supervised approach plotted against the number "
        "of labelled examples, with the cost of the keyword baseline drawn as "
        "a horizontal line. The curve is U-shaped because the labelling cost "
        "rises linearly with the number of examples while the "
        "misclassification cost falls as one over that number. It crosses the "
        "baseline twice, so there is a smallest training set that pays for "
        "itself and a largest one beyond which the labelling cost exceeds the "
        "benefit again, and the minimum lies between them. No axis carries "
        "numeric labels because reading the minimum off the graph is not the "
        "task.")

    return build(
        id="CS-A4.1-951",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="permitted",
        language=None,
        syllabus_ref=("A4.1 Machine learning fundamentals: supervised and "
                      "unsupervised approaches, the learning curve, the cost "
                      "of labelled training data, overfitting and the use of "
                      "validation data"),
        topic="Theme A: Concepts of computer science",
        subtopic=("Choosing a training-set size when the labelling cost is "
                  "linear and the validation error falls as one over the "
                  "training-set size, and separating the accuracy break-even "
                  "from the cost break-even"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Determine", "Explain"],
        tags=["machine learning", "learning curve", "training data",
              "annotation cost", "overfitting", "validation",
              "cost-benefit analysis"],
        figure=fig,
        challenge_mechanism=(
            "The item puts two costs in opposition and asks for the training-"
            "set size that minimises their sum. The labelling cost rises "
            "linearly with the number of examples and the misclassification "
            "cost falls as one over it, so the total is U-shaped and has a "
            "genuine interior minimum. Two different break-even points then "
            "have to be kept apart: the smallest training set whose accuracy "
            "matches the baseline, and the smallest whose total cost is lower, "
            "which is a larger number because the labelling has to be paid for "
            "as well."),
        question=(
            "All costs in this question are quoted in US dollars. A support "
            "desk classifies $4000$ incoming tickets each year. A "
            "misclassified ticket has to be handled twice, at a cost of "
            "$18$ per ticket. A keyword baseline classifies $70\\%$ of "
            "tickets correctly and requires no training data.\n\n"
            "A supervised classifier trained on $n$ labelled examples has "
            "validation error\n\n"
            "$$e(n) = 0.05 + \\frac{60}{n},$$\n\n"
            "where the constant $0.05$ is the irreducible error and the term "
            "$60/n$ is the error due to the finite training set. Labelling one "
            "example costs $2.50$, paid once. Take one year as the period "
            "over which costs are compared."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the model gives a validation error of $0.11$ "
                      "at $n = 1000$ and that the error cannot fall below "
                      "$0.05$ however large the training set.")},
            {"label": "b", "marks": 4, "command_term": "Calculate",
             "text": ("Write down the total annual cost as a function of $n$, "
                      "and calculate the training-set size that minimises it "
                      "and the minimum annual cost.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Determine the annual saving against the keyword "
                      "baseline at the optimal training-set size, and the "
                      "smallest training-set size at which the accuracy of the "
                      "supervised model matches that of the baseline.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the cost-optimal training-set size is not "
                      "the largest one available, and state the second "
                      "training-set size beyond which the supervised approach "
                      "becomes more expensive than the baseline again.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain the risk of overfitting when the training set "
                      "is small relative to the number of features, and "
                      "describe how $k$-fold cross-validation is used to "
                      "detect it.")},
        ],
        answer=(
            "**Part (a).** Substituting,\n\n"
            "$$e(1000) = 0.05 + \\frac{60}{1000} = 0.05 + 0.06 = 0.11 \\quad"
            "\\text{(M1)}.$$\n\n"
            "As $n$ grows the term $60/n$ tends to zero, so\n\n"
            "$$\\lim_{n \\to \\infty} e(n) = 0.05 \\quad\\text{(A1)},$$\n\n"
            "and no amount of training data reduces the error below the "
            "irreducible $0.05$ **(A1)**. This is the floor set by the "
            "ambiguity of the task itself, and it is the reason the curve "
            "flattens.\n\n"
            "**Part (b).** The annual cost has two parts. The labelling cost "
            "is $2.50n$, linear in $n$ **(M1)**. The misclassification cost is "
            "the number of tickets times the cost per ticket times the error "
            "rate,\n\n"
            "$$4000 \\times 18 \\times e(n) = 72000\\left(0.05 + "
            "\\frac{60}{n}\\right) = 3600 + \\frac{4.32 \\times 10^{6}}{n} "
            "\\quad\\text{(M1)}.$$\n\n"
            "So the total is\n\n"
            "$$C(n) = 2.50n + 3600 + \\frac{4.32 \\times 10^{6}}{n} \\quad"
            "\\text{(A1)}.$$\n\n"
            "Differentiating and setting the derivative to zero **(M1)**,\n\n"
            "$$\\frac{\\mathrm{d}C}{\\mathrm{d}n} = 2.50 - \\frac{4.32 \\times "
            "10^{6}}{n^2} = 0 \\quad\\Rightarrow\\quad n^2 = \\frac{4.32 \\times "
            "10^{6}}{2.50} = 1.728 \\times 10^{6},$$\n\n"
            "$$n = \\sqrt{1.728 \\times 10^{6}} = 1314.5 \\quad\\text{(A1)},$$\n\n"
            "which is a minimum because the second derivative $2 \\times 4.32 "
            "\\times 10^{6}/n^3$ is positive. The minimum annual cost is\n\n"
            "$$C(1314.5) = 2.50 \\times 1314.5 + 3600 + \\frac{4.32 \\times "
            "10^{6}}{1314.5} = 3286 + 3600 + 3286 = 10173 \\quad"
            "\\text{(A1)}.$$\n\n"
            "As a check on the optimum, the marginal cost of one more labelled "
            "example is $2.50$ and the marginal benefit is $4.32 \\times "
            "10^{6}/1314.5^2 = 2.50$, and the two are equal exactly at the "
            "minimum.\n\n"
            "**Part (c).** The baseline cost is the misclassification cost "
            "with no labelling **(M1)**:\n\n"
            "$$4000 \\times 18 \\times 0.30 = 21600.$$\n\n"
            "The saving at the optimum is\n\n"
            "$$21600 - 10173 = 11427 \\quad\\text{(A1)},$$\n\n"
            "which is a reduction of $52.9\\%$. Equivalently, the error at the "
            "optimum is $0.05 + 60/1314.5 = 0.0956$, so $4000 \\times 0.0956 = "
            "382$ tickets are misclassified per year against $1200$ at "
            "baseline, a saving of $817$ tickets worth $817 \\times 18 = "
            "14713$, from which the $3286$ of labelling is deducted.\n\n"
            "The accuracy break-even is the $n$ at which $e(n) = 0.30$:\n\n"
            "$$0.05 + \\frac{60}{n} = 0.30 \\quad\\Rightarrow\\quad "
            "\\frac{60}{n} = 0.25 \\quad\\Rightarrow\\quad n = 240 \\quad"
            "\\text{(M1)(A1)}.$$\n\n"
            "Note that at $n = 240$ the accuracies match but the cost does not: "
            "$C(240) = 600 + 3600 + 18000 = 22200$, which is $600$ more "
            "than the baseline, because the labelling has not yet paid for "
            "itself.\n\n"
            "**Part (d).** The cost is U-shaped. The labelling term $2.50n$ "
            "grows without bound, while the misclassification term $4.32 \\times "
            "10^{6}/n$ is bounded below by $3600$, so beyond the optimum every "
            "additional labelled example costs $2.50$ and returns less than "
            "that in avoided misclassification **(M1)**. The second crossing "
            "of the baseline is the larger root of $C(n) = 21600$:\n\n"
            "$$2.50n + \\frac{4.32 \\times 10^{6}}{n} = 18000,$$\n\n"
            "$$2.50n^2 - 18000n + 4.32 \\times 10^{6} = 0,$$\n\n"
            "$$n = \\frac{18000 \\pm \\sqrt{18000^2 - 4 \\times 2.50 \\times "
            "4.32 \\times 10^{6}}}{2 \\times 2.50} = \\frac{18000 \\pm "
            "16757.1}{5.00} \\quad\\text{(M1)},$$\n\n"
            "$$n = 248.6 \\quad\\text{or}\\quad n = 6951 \\quad\\text{(A1)}.$$\n\n"
            "So the supervised approach is cheaper than the baseline only "
            "between roughly $249$ and $6951$ labelled examples, and the "
            "optimum at $1314$ sits well inside that interval **(A1)**.\n\n"
            "**Part (e).** With few examples and many features the model can "
            "fit the training set almost perfectly without learning the "
            "underlying pattern, because a flexible model has enough capacity "
            "to memorise the noise **(M1)**. The signature is a training error "
            "that keeps falling while the validation error rises, and the "
            "learning curve in this item is a validation curve, so the split "
            "between the two is what makes the phenomenon visible at all "
            "**(M1)**.\n\n"
            "$k$-fold cross-validation detects it by repeatedly re-splitting "
            "the data. The labelled set is divided into $k$ parts; the model "
            "is trained on $k-1$ of them and validated on the held-out part; "
            "and the process is rotated so that every part serves as the "
            "validation set once **(M1)**. The $k$ validation errors are then "
            "averaged, which gives a much less variable estimate of the true "
            "error than a single split, and the spread across the folds "
            "indicates how much the result depends on the particular split "
            "**(A1)**. If the averaged validation error rises as the model "
            "becomes more flexible while the training error falls, the model "
            "is overfitting and the less flexible one should be chosen "
            "**(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for the substitution; (A1) for $0.11$; (A1) for the "
            "limit $0.05$ identified as the irreducible error. Accept a "
            "candidate who argues that $60/n \\to 0$.\n\n"
            "**(b)** (M1) for the linear labelling term $2.50n$; (M1) for the "
            "misclassification term $72000(0.05 + 60/n)$; (A1) for the combined "
            "expression; (M1) for differentiating and setting to zero; (A1) "
            "for $n = 1314$ or $1315$; (A1) for $10170$ or $10200$. "
            "Accept a candidate who locates the minimum by evaluating $C(n)$ "
            "at a table of values, provided the value is within twenty of the "
            "optimum.\n\n"
            "**(c)** (M1) for the baseline cost $21600$; (A1) for the "
            "saving $11400$ or $11430$; (M1) for setting $e(n) = 0.30$; "
            "(A1) for $n = 240$. Award the accuracy mark for $240$ and the "
            "method mark for the equation, and award a further mark for the "
            "observation that the cost at $n = 240$ still exceeds the "
            "baseline.\n\n"
            "**(d)** (M1) for the argument that the labelling cost is unbounded "
            "while the error term is bounded; (M1) for forming the quadratic; "
            "(A1) for the two roots $249$ and $6951$; (A1) for stating the "
            "interval in which the supervised approach is cheaper. Accept "
            "$249$ and $6950$.\n\n"
            "**(e)** (M1) for the memorisation argument; (M1) for the training "
            "error falling while the validation error rises; (M1) for the "
            "rotation over $k$ folds; (A1) for the averaging and the reduced "
            "variance; (A1) for the decision rule based on the validation "
            "error.\n\n"
            "Throughout, accept answers to three significant figures and "
            "accept $2.50$ per label and $18$ per ticket used exactly as "
            "given."),
        explanation=(
            "The shape of the cost curve is the whole content of this item, "
            "and it comes from putting two monotone functions of opposite "
            "curvature in competition. The labelling cost is linear in $n$: "
            "every additional example costs the same $2.50$, so the "
            "marginal cost is constant. The misclassification cost is "
            "proportional to $e(n) = 0.05 + 60/n$, and its derivative is "
            "$-60/n^2$, so the marginal benefit of one more example falls as "
            "the square of the number already collected. A constant marginal "
            "cost against a falling marginal benefit has exactly one crossing, "
            "and that crossing is the minimum. The second derivative is "
            "positive everywhere, so the curve really is U-shaped and the "
            "stationary point really is a minimum rather than a maximum.\n\n"
            "The $1/n$ form of the learning curve is not arbitrary. For a "
            "model whose error is dominated by the variance of its parameter "
            "estimate, the generalisation error falls as one over the sample "
            "size, which is the standard rate for averaging $n$ independent "
            "observations. The constant $60$ sets how quickly the curve falls "
            "and the $0.05$ sets where it stops, and the two together say "
            "something important: there is a floor. No amount of data reduces "
            "the error below the irreducible level, because part of the "
            "variation in the outcome is not predictable from the features at "
            "all. A team that keeps buying labels in the expectation of "
            "continued improvement is buying a curve that has already "
            "flattened.\n\n"
            "The two break-even points are the part most candidates get "
            "wrong, and they are wrong in an instructive way. The accuracy "
            "break-even at $n = 240$ answers the question of when the "
            "supervised model becomes as good as the baseline. The cost "
            "break-even at $n = 249$ answers the question of when it becomes "
            "as cheap. These are different questions and they have different "
            "answers, because at $n = 240$ the model matches the baseline's "
            "accuracy but the labelling bill of $600$ has not been repaid "
            "by the $600$ of avoided misclassification cost. In general the "
            "cost break-even always lies to the right of the accuracy "
            "break-even, and the gap between them is the payback period for "
            "the annotation investment.\n\n"
            "The upper root at $n = 6951$ is the point candidates never think "
            "to look for, and it is the one that makes the item a genuine "
            "optimisation rather than a monotone trade-off. Beyond it the "
            "supervised approach is more expensive than doing nothing, "
            "because the remaining error is almost entirely irreducible and "
            "each label bought to attack it costs $2.50$ and returns a "
            "fraction of a cent. The interval between the two roots, roughly "
            "$249$ to $6951$ examples, is the region in which the project is "
            "worth doing at all, and the optimum at $1314$ sits at about "
            "one sixth of the way along it. That asymmetry is typical: the "
            "minimum of a U-shaped cost curve with a linear term and a "
            "reciprocal term always lies much closer to the lower root than "
            "to the upper one, because the reciprocal falls steeply at first "
            "and then very slowly.\n\n"
            "Part (e) is a reminder that the validation error in the model is "
            "a measurement, and measurements have conditions. The $1/n$ curve "
            "describes the expected validation error over the randomness of "
            "the training sample, and it is only an expectation if the "
            "validation set is genuinely held out. A model trained and "
            "evaluated on the same data reports a training error, which falls "
            "monotonically with capacity and with training time and therefore "
            "carries no information about generalisation. $k$-fold "
            "cross-validation exists to make the held-out estimate less "
            "noisy: a single split of a small data set can be unrepresentative "
            "by chance, and rotating the split $k$ times and averaging "
            "reduces that variance by roughly a factor of $k$ while using all "
            "the data for both training and validation across the rounds."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The error model, the ticket volume, "
            "the cost per ticket and the cost per label were chosen so that "
            "the optimum, the two break-even roots and the irreducible floor "
            "are all clean numbers."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Maximise the accuracy by taking the training set as large as "
                "possible, on the grounds that more labelled data can only "
                "improve a model, and treat the labelling cost as a fixed "
                "setup charge that does not depend on the training-set size."),
            "failure_point": (
                "The two costs pull in opposite directions and neither is "
                "negligible, so the total is U-shaped rather than monotone. "
                "The accuracy break-even at two hundred and forty examples and "
                "the cost break-even at two hundred and forty-nine are "
                "different quantities, and the upper break-even at six "
                "thousand nine hundred and fifty one is invisible to a "
                "candidate who only ever asks whether more data helps."),
            "wrong_answer": (
                "A training-set size as large as the budget allows, a saving "
                "computed as the full reduction in misclassification cost "
                "without deducting the labelling cost, or the conclusion that "
                "the supervised model beats the baseline at two hundred and "
                "forty examples when its total cost there is still six hundred "
                "dollars higher."),
        },
        verification={
            "solution_skeleton": [
                "substitute n equals one thousand into the error model",
                "form the labelling cost and the misclassification cost separately",
                "add them and differentiate with respect to n",
                "set the derivative to zero and solve the quadratic for n",
                "evaluate the total cost at the optimum and subtract from the baseline",
                "set the error equal to the baseline error for the accuracy break-even, and the total cost equal to the baseline cost for the two cost roots",
            ],
            "method": ("the cost model built from the ticket volume, the cost "
                       "per ticket and the cost per label; the optimum located "
                       "by differentiation and cross-checked by equating the "
                       "marginal cost to the marginal benefit"),
            "assertions": [
                "approx(0.05+60/1000, 0.11, 1e-12)",
                "approx(0.05+60/100, 0.65, 1e-12)",
                "approx(4000*18, 72000, 1e-9)",
                "approx(4000*18*0.30, 21600, 1e-9)",
                "approx(sqrt(72000*60/2.50), 1314.5, 1e-3)",
                "approx(2.50*1314.5+72000*(0.05+60/1314.5), 10173, 1e-3)",
                "approx(21600-(2.50*1314.5+72000*(0.05+60/1314.5)), 11427, 1e-3)",
                "approx(1-(0.05+60/1314.5), 0.9044, 1e-3)",
                "approx(4000*(0.05+60/1314.5), 382.6, 1e-2)",
                "approx(4000*0.30, 1200, 1e-9)",
                "approx(4000*0.30-4000*(0.05+60/1314.5), 817.4, 1e-2)",
                "approx(60/0.25, 240, 1e-9)",
                "approx(0.05+60/240, 0.30, 1e-9)",
                "approx(2.50*240+72000*(0.05+60/240), 22200, 1e-3)",
                "2.50*240+72000*(0.05+60/240) > 21600",
                "approx((18000-sqrt(18000**2-4*2.50*4320000))/5.0, 248.6, 1e-3)",
                "approx((18000+sqrt(18000**2-4*2.50*4320000))/5.0, 6951, 1e-3)",
                "approx(72000*60/1314.5**2, 2.50, 1e-3)",
                "1314.5 > 240",
                "248.6 < 1314.5",
                "1314.5 < 6951",
            ],
        },
    )


# --------------------------------------------------------------- item 3
def it_bom_silent_loss():
    """B2.5: a UTF-8 byte order mark that silently renames the first key.
    Lever: seeded_anomaly -- the defect is invisible in the source, produces
    no exception and no diagnostic, and yields a total of zero point zero
    against a true total of six hundred and eighty-seven point five zero."""
    rows = [120.50, 88.00, 215.75, 64.25, 199.00]
    true_total = sum(rows)
    printed = 0.0
    n = len(rows)
    mean = true_total / n
    bom = 0xEF * 65536 + 0xBB * 256 + 0xBF
    assert abs(true_total - 687.50) < 1e-9
    assert abs(mean - 137.50) < 1e-9
    assert n == 5
    assert abs(bom - 15711167) < 1e-6
    assert abs(0xEF - 239) < 1e-9
    assert abs(0xBB - 187) < 1e-9
    assert abs(0xBF - 191) < 1e-9
    assert abs(0x74 - 116) < 1e-9
    assert abs(0x6F - 111) < 1e-9
    assert abs(0x6C - 108) < 1e-9
    assert printed == 0.0
    assert true_total > 0
    assert abs(120.50 + 88.00 + 215.75 + 64.25 + 199.00 - 0.0 - 687.50) < 1e-9
    assert abs(2 ** 24 - 16777216) < 1e-9
    assert bom < 2 ** 24
    assert abs(len("total") - 5) < 1e-9

    W, H = 470, 250
    labels = ["EF", "BB", "BF", "74", "6F", "74", "61", "6C"]
    svg = [L.svg_open(
        W, H,
        "A row of eight boxes representing the first eight bytes of a file. "
        "The first three boxes contain the byte values EF, BB and BF and are "
        "labelled underneath as the UTF-8 byte order mark. The remaining five "
        "boxes contain the byte values of the ASCII characters of the word "
        "total. Below the boxes, lines of text show that the decoded header "
        "begins with the code point U+FEFF and that the first dictionary key "
        "is therefore not the string total."),
        L.SVG_FONT]
    svg.append(L.text(235, 22, "the first eight bytes of the file", size=12,
                      colour="#1e293b"))
    for i, lab in enumerate(labels):
        x = 45 + 44 * i
        fill = "#fee2e2" if i < 3 else "#eff6ff"
        stroke = "#b91c1c" if i < 3 else "#1d4ed8"
        svg.append(L.rect(x, 52, 44, 42, fill=fill, stroke=stroke, sw=1.2))
        svg.append(L.text(x + 22, 78, lab, size=12, colour="#1e293b"))
        svg.append(L.text(x + 22, 112, str(i), size=10, colour="#64748b"))
    svg.append(L.line(45, 124, 177, 124, colour="#b91c1c", w=1.1))
    svg.append(L.line(45, 124, 45, 130, colour="#b91c1c", w=1.1))
    svg.append(L.line(177, 124, 177, 130, colour="#b91c1c", w=1.1))
    svg.append(L.text(111, 144, "UTF-8 byte order mark", size=10.5,
                      colour="#b91c1c"))
    svg.append(L.line(177, 124, 397, 124, colour="#1d4ed8", w=1.1))
    svg.append(L.line(397, 124, 397, 130, colour="#1d4ed8", w=1.1))
    svg.append(L.text(287, 144, "the ASCII bytes of the word total", size=10.5,
                      colour="#1d4ed8"))
    svg.append(L.text(235, 178,
                      "the header line decodes to U+FEFF, then total, region, "
                      "units", size=10.5, colour="#334155"))
    svg.append(L.text(235, 202,
                      "so the three dictionary keys are U+FEFF total, region "
                      "and units", size=10.5, colour="#334155"))
    svg.append(L.text(235, 226,
                      "and the first of those is not the string total",
                      size=10.5, colour="#b91c1c"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The first eight bytes of the exported file. A spreadsheet that saves "
        "as CSV UTF-8 writes three bytes, EF BB BF, before any content. Those "
        "bytes are the UTF-8 encoding of the code point U+FEFF, the byte order "
        "mark, which is not visible when the file is opened in an editor but "
        "is decoded as a character like any other. It therefore becomes part "
        "of the first field of the first line, and the first column header is "
        "the mark followed by the word total rather than the word total "
        "alone.")

    return build(
        id="CS-B2.5-951",
        subject="Computer Science HL",
        paper="P2",
        question_type="extended_response",
        technology="required",
        language="python",
        syllabus_ref=("B2.5 File processing: reading and writing delimited "
                      "data files, character encodings and the byte order "
                      "mark, the csv module, and the silent failure modes "
                      "produced by an encoding mismatch"),
        topic="Theme B: Computational thinking and problem-solving",
        subtopic=("A CSV export carrying a UTF-8 byte order mark, the way the "
                  "mark renames the first dictionary key produced by "
                  "csv.DictReader, and the quoted field that makes manual "
                      "splitting unsafe"),
        marks=16,
        difficulty=4,
        command_terms=["Describe", "Explain", "Calculate", "Determine"],
        tags=["file processing", "CSV", "encoding", "UTF-8", "byte order mark",
              "csv module", "silent failure", "data cleaning"],
        figure=fig,
        challenge_mechanism=(
            "The defect is a three-byte prefix that no editor displays and no "
            "parser rejects. The program runs to completion, raises nothing "
            "and prints a plausible number, but the number is zero point zero "
            "against a true total of six hundred and eighty-seven point five "
            "zero. The item asks the candidate to trace a failure that has no "
            "error message, which is the hardest kind to diagnose and the "
            "commonest kind to ship."),
        stimulus=dict(
            title="The report generator",
            body=(
                "A monthly report is produced by the following program.\n\n"
                "```python\n"
                "import csv\n\n"
                "def revenue(path):\n"
                "    with open(path, newline=\"\") as f:\n"
                "        rows = list(csv.DictReader(f))\n"
                "    return sum(float(row.get(\"total\", 0)) for row in rows)\n\n"
                "print(revenue(\"sales.csv\"))\n"
                "```\n\n"
                "The data file `sales.csv` was produced by choosing Save As "
                "and then CSV UTF-8 in a spreadsheet application. Its first "
                "line is the header and the remaining five lines are data."),
            tbl=L.table(
                ["total", "region", "units"],
                [["120.50", "\"North, urban\"", "12"],
                 ["88.00", "South", "9"],
                 ["215.75", "\"North, rural\"", "21"],
                 ["64.25", "East", "6"],
                 ["199.00", "\"West, coastal\"", "20"]],
                "The contents of sales.csv as displayed in the spreadsheet, "
                "with the quotation marks around two of the region values "
                "shown explicitly.")),
        question=(
            "The program is run and prints `0.0`. The five values in the "
            "`total` column sum to a substantial figure, and no exception is "
            "raised at any point.\n\n"
            "Recall that `csv.DictReader` uses the first line of the file as "
            "the field names and returns each subsequent line as a dictionary "
            "keyed by those names, and that `dict.get(key, default)` returns "
            "the value associated with `key` or `default` if the key is "
            "absent."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Describe",
             "text": ("Describe what a UTF-8 byte order mark is, why a "
                      "spreadsheet application writes one, and the three "
                      "bytes that encode it.")},
            {"label": "b", "marks": 4, "command_term": "Explain",
             "text": ("Explain precisely why the program prints `0.0` rather "
                      "than the sum of the `total` column, tracing the "
                      "sequence of steps from the call to `open` to the "
                      "evaluation of the generator expression.")},
            {"label": "c", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the value the program ought to print, and "
                      "state the value it does print and the number of rows "
                      "for which the default is used.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("Explain why this failure produces no exception and no "
                      "warning, name the class of defect it belongs to, and "
                      "state two distinct ways of correcting the program.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("A colleague proposes replacing the csv module with "
                      "`line.strip().split(\",\")`. Explain why this breaks on "
                      "this particular file, and state the general rule that "
                      "makes a delimiter module necessary rather than "
                      "optional.")},
        ],
        answer=(
            "**Part (a).** The byte order mark is the code point U+FEFF, "
            "originally defined to signal the byte order of a UTF-16 or UTF-32 "
            "stream and retained in UTF-8 as a signature that the file is "
            "UTF-8 rather than a legacy eight-bit encoding **(M1)**. A "
            "spreadsheet writes it so that another spreadsheet, opening the "
            "file without being told the encoding, can detect it from the "
            "first bytes **(M1)**. In UTF-8 the code point encodes as three "
            "bytes, `EF BB BF`, which appear at the very start of the file "
            "before any character of content **(A1)**.\n\n"
            "**Part (b).** The call `open(path, newline=\"\")` opens the file "
            "in text mode with the default encoding, which on the platforms "
            "this program runs on is UTF-8 **(M1)**. The decoder therefore "
            "reads `EF BB BF` as the single character U+FEFF and prepends it "
            "to the first line, so the header line becomes the seven "
            "characters U+FEFF, `t`, `o`, `t`, `a` and `l`, followed by `,region` "
            "and `,units` **(M1)**.\n\n"
            "`csv.DictReader` reads that first line and splits it on the "
            "commas, producing the three field names `U+FEFFtotal`, `region` "
            "and `units` **(M1)**. The first field name is the byte order mark "
            "followed by the word `total`, which is a different string from "
            "`total` and compares unequal to it **(M1)**.\n\n"
            "Each data row is then returned as a dictionary whose first key is "
            "`U+FEFFtotal`. The generator expression evaluates "
            "`row.get(\"total\", 0)`, looks for the key `total`, does not find "
            "it, and returns the default `0` **(A1)**. `float(0)` is `0.0`, so "
            "every one of the five terms is `0.0` and their sum is `0.0`, "
            "which is what gets printed **(A1)**.\n\n"
            "**Part (c).** The five values are `120.50`, `88.00`, `215.75`, "
            "`64.25` and `199.00`, so\n\n"
            "$$120.50 + 88.00 + 215.75 + 64.25 + 199.00 = 687.50 \\quad"
            "\\text{(M1)}.$$\n\n"
            "The program prints `0.0` **(A1)**, and the default is used for "
            "all five rows **(A1)**. The mean value per row is "
            "$687.50/5 = 137.50$, so the printed figure is not merely wrong "
            "but wrong by the whole of the answer.\n\n"
            "**Part (d).** Nothing fails because `dict.get` is specified to "
            "return its default when the key is absent, and an absent key is "
            "not an error condition **(M1)**. The value `0` is a perfectly "
            "legal `float` argument, `sum` of a sequence of zeros is a "
            "perfectly legal number, and `print` of `0.0` succeeds. The "
            "encoding mismatch is invisible because the byte order mark "
            "renders as nothing in most editors, and the wrong key is "
            "invisible because `U+FEFFtotal` and `total` differ by a "
            "character that is not displayed **(M1)**. This is a silent data "
            "corruption defect, in the same family as a truncated field, a "
            "mis-parsed date and a unit error: the program is correct with "
            "respect to its own logic and wrong with respect to the world "
            "**(A1)**.\n\n"
            "Two corrections. The first is to declare the encoding that "
            "strips the mark, `open(path, encoding=\"utf-8-sig\", newline=\"\")`, "
            "which removes a leading byte order mark if one is present and "
            "otherwise behaves exactly as `utf-8` **(M1)**. The second is to "
            "normalise the field names after reading the header, for example "
            "by stripping U+FEFF from the first key, or by reading with "
            "`csv.reader` and building the dictionary from an explicitly "
            "sanitised header row **(A1)**. A third acceptable correction is "
            "to stop producing the file with the mark in the first place.\n\n"
            "**Part (e).** Two of the `region` values contain a comma inside "
            "quotation marks, `\"North, urban\"` and `\"North, rural\"`. "
            "Splitting such a line on the comma character produces four "
            "fields instead of three **(M1)**, so the fields after the first "
            "shift along by one: the value `\"North` lands in the region "
            "column and ` urban\"` lands in the units column, and the numeric "
            "conversion of the units column then fails or silently produces "
            "garbage **(M1)**. The `csv` module exists because the delimiter "
            "is not the only structural character: a delimited format needs a "
            "quoting convention, an escape convention and a rule for embedded "
            "newlines, and those rules cannot be recovered by splitting on "
            "one character **(A1)**. The general rule is that a parser must "
            "implement the full grammar of the format, and any hand-written "
            "substitute implements only the special case that happens to "
            "appear in the test data **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for identifying U+FEFF as a signature or byte-order "
            "code point; (M1) for the purpose of signalling the encoding to a "
            "receiving application; (A1) for the three bytes `EF BB BF`. "
            "Accept a candidate who states the purpose as marking the file as "
            "UTF-8.\n\n"
            "**(b)** (M1) for the default text-mode decoding of `EF BB BF` as "
            "one character; (M1) for the mark becoming part of the first "
            "header field; (M1) for `DictReader` producing the field name "
            "`U+FEFFtotal`; (A1) for the lookup of `total` failing, so the "
            "default `0` is returned for every row and the sum of five zeros "
            "is `0.0`. The three method marks are for the three steps of the "
            "trace; award them in order and do not award a later one to a "
            "candidate who has not identified the earlier ones.\n\n"
            "**(c)** (M1) for $687.50$; (A1) for `0.0`; (A1) for five rows. "
            "Accept $687.5$.\n\n"
            "**(d)** (M1) for `dict.get` returning its default without "
            "signalling, and for the invisibility of the mark both in editors "
            "and in the comparison; (A1) for naming the defect class as silent "
            "corruption or an equivalent; (A1) for `encoding=\"utf-8-sig\"` or "
            "a second distinct correction. Accept stripping the mark from the "
            "header, regenerating the file without the mark, or reading with "
            "`csv.reader` and sanitising the field names.\n\n"
            "**(e)** (M1) for identifying the comma inside the quoted region "
            "value; (M1) for the four-field split and the shift of the later "
            "columns; (A1) for the quoting, escaping and embedded-newline "
            "rules; (A1) for the statement that a parser implements the full "
            "grammar.\n\n"
            "Throughout, accept answers in which the candidate names the "
            "code point as U+FEFF or as FEFF, and accept `utf-8-sig` written "
            "as `UTF-8-SIG`."),
        explanation=(
            "This item is about a failure that has no error message, which is "
            "the category of defect that survives testing longest. Everything "
            "the program does is correct. `open` with the default encoding "
            "decodes valid UTF-8 correctly. `csv.DictReader` splits the header "
            "on the commas correctly. `dict.get` looks up the key it was given "
            "and returns the default it was given when the key is absent, "
            "exactly as documented. `sum` adds the numbers it is given. "
            "`print` writes the result. At no point does any component "
            "misbehave, and at no point does any component know that the "
            "answer is wrong. The defect lives entirely in the gap between "
            "what the programmer assumed about the file and what the file "
            "actually contains.\n\n"
            "The byte order mark is worth understanding on its own terms, "
            "because it is a historical artefact that outlived its purpose. "
            "U+FEFF was defined as a zero-width no-break space, and in UTF-16 "
            "and UTF-32, where the byte order of a code unit is genuinely "
            "ambiguous, a leading FEFF tells the decoder which order to use: "
            "FF FE means little-endian and FE FF means big-endian. UTF-8 has "
            "no byte-order ambiguity, because it is a sequence of bytes with a "
            "self-synchronising structure, so the mark has no work to do "
            "there. It was retained anyway as a signature, and spreadsheet "
            "and database export tools write it so that a receiving "
            "application can distinguish UTF-8 from a Windows code page "
            "without being told. The consequence is that a large fraction of "
            "real-world CSV files begin with three bytes that are invisible in "
            "an editor and highly visible to a parser.\n\n"
            "The reason the mark is so damaging is where it lands. It is not a "
            "separate token and not whitespace; it is decoded as an ordinary "
            "character and becomes the first character of the first field. So "
            "the header is not `total` but `U+FEFFtotal`, and every "
            "subsequent access to the column by name misses. This is why the "
            "canonical fix is `encoding=\"utf-8-sig\"` rather than a "
            "post-hoc strip: the `-sig` codec removes a leading mark if and "
            "only if one is present, so it is safe on files with and without "
            "it, and it removes it before any parsing happens rather than "
            "after. The alternative of sanitising the field names is also "
            "correct but is more code and is easy to get wrong, because it has "
            "to handle the mark appearing on any column rather than only the "
            "first.\n\n"
            "Part (e) is a second, independent defect that the same file "
            "happens to contain, and the pairing is deliberate. The byte order "
            "mark is an encoding problem; the quoted comma is a grammar "
            "problem. Both are invisible in a text editor that renders the "
            "file the way a spreadsheet does, and both are handled correctly "
            "by the module the program already uses. The lesson generalises "
            "well beyond CSV: any format with a delimiter also needs a way to "
            "include the delimiter in a value, a way to include the record "
            "separator in a value, and a way to escape the escape character. "
            "A split on the delimiter implements none of those, so it works "
            "until the day the data contains a comma, a quotation mark or a "
            "newline, and then it fails in a way that is just as silent as the "
            "byte order mark was."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The five values, the two quoted "
            "region values and the byte order mark were chosen so that the "
            "true total and the printed value differ by the whole answer and "
            "so that the quoting defect is exercised by the same file."),
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": (
                "Read the program, confirm that the csv module is being used "
                "correctly and that `newline=\"\"` is present, conclude that "
                "the file handling is sound, and look for the defect in the "
                "arithmetic or in the data values."),
            "failure_point": (
                "The three bytes EF BB BF are decoded as the single character "
                "U+FEFF and become the first character of the first header "
                "field, so the field name is the mark followed by the word "
                "total. The lookup for `total` then misses, `dict.get` "
                "returns its default without signalling, and the sum of five "
                "defaults is a valid number. Nothing in the chain reports a "
                "problem, so a candidate who checks only whether the code is "
                "correct will not find it."),
            "wrong_answer": (
                "A diagnosis of a rounding or a type error in the total "
                "column, a claim that the csv module mishandles the header, or "
                "a proposed fix of stripping whitespace from the field names, "
                "which does not remove the mark because it is not "
                "whitespace."),
        },
        verification={
            "solution_skeleton": [
                "decode the three leading bytes as the single code point U+FEFF",
                "form the header field name as the mark followed by the word total",
                "look up the key total in a dictionary whose first key is different",
                "take the default from dict.get for every row and sum the defaults",
                "sum the five values in the total column directly",
                "split a line containing a quoted comma and count the fields",
            ],
            "method": ("the five column values summed directly; the byte "
                       "order mark evaluated as a twenty-four bit integer and "
                       "compared with the code points of the ASCII characters "
                       "that follow it"),
            "assertions": [
                "approx(120.50+88.00+215.75+64.25+199.00, 687.50, 1e-9)",
                "approx((120.50+88.00+215.75+64.25+199.00)/5, 137.50, 1e-9)",
                "approx(0.0, 0, 1e-9)",
                "approx(120.50+88.00+215.75+64.25+199.00-0.0, 687.50, 1e-9)",
                "approx(0xEF, 239, 1e-9)",
                "approx(0xBB, 187, 1e-9)",
                "approx(0xBF, 191, 1e-9)",
                "approx(0xEF*65536+0xBB*256+0xBF, 15711167, 1e-6)",
                "approx(0x74, 116, 1e-9)",
                "approx(0x6F, 111, 1e-9)",
                "approx(0x74+0x6F+0x74+0x61+0x6C, 548, 1e-9)",
                "approx(2**24, 16777216, 1e-9)",
                "0xEF*65536+0xBB*256+0xBF < 2**24",
                "approx(len(\"total\"), 5, 1e-9)",
                "approx(120.50+199.00, 319.50, 1e-9)",
                "approx(215.75+64.25, 280.00, 1e-9)",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_denormalised_warehouse():
    """A3.4: denormalising a category label into a fact table.  Lever:
    binding_constraint -- the read gets cheaper, the storage grows by 46.7 per
    cent, and a single dimension update fans out to 6.4 million rows, so the
    design choice is governed by the ratio of reads to writes rather than by
    either cost alone."""
    rows_fact = 5.0e7
    row_bytes = 30.0
    cat_bytes = 14.0
    rows_dim = 20000.0
    fanout = 6.4e6
    base = rows_fact * row_bytes
    denorm = rows_fact * (row_bytes + cat_bytes)
    extra = rows_fact * cat_bytes
    growth = extra / base * 100.0
    rewrite = fanout * (row_bytes + cat_bytes)
    rewrite_base = fanout * row_bytes
    rewrite_extra = fanout * cat_bytes
    ratio = rows_fact / rows_dim
    assert abs(base - 1.5e9) < 1
    assert abs(denorm - 2.2e9) < 1
    assert abs(extra - 7.0e8) < 1
    assert abs(growth - 46.6667) < 1e-3
    assert abs(rewrite - 2.816e8) < 1
    assert abs(rewrite_base - 1.92e8) < 1
    assert abs(rewrite_extra - 8.96e7) < 1
    assert abs(ratio - 2500.0) < 1
    assert fanout > rows_dim
    assert denorm > base
    assert abs(denorm / base - 1.4666667) < 1e-6
    assert abs(rewrite / 1e6 - 281.6) < 0.1
    assert abs(extra / 1e6 - 700.0) < 0.1
    assert abs(rows_dim * 40.0 - 8.0e5) < 1

    W, H = 470, 250
    svg = [L.svg_open(
        W, H,
        "Two designs side by side. On the left, under the heading normalised, "
        "a small box labelled product with twenty thousand rows sits above a "
        "large box labelled sales with fifty million rows, joined by a line "
        "marked join. On the right, under the heading denormalised, a single "
        "large box labelled sales with category holds fifty million rows and "
        "contains a highlighted strip labelled category, fourteen bytes. A "
        "note below states that the join disappears but the redundancy and "
        "the update cost do not."),
        L.SVG_FONT]
    svg.append(L.text(120, 24, "normalised", size=12, colour="#1e293b"))
    svg.append(L.text(350, 24, "denormalised", size=12, colour="#1e293b"))
    svg.append(L.rect(40, 52, 130, 58, fill="#dbeafe", stroke="#1d4ed8",
                      sw=1.3))
    svg.append(L.text(105, 76, "product", size=11, colour="#1e3a8a"))
    svg.append(L.text(105, 96, "20,000 rows", size=10.5, colour="#1e3a8a"))
    svg.append(L.rect(40, 148, 130, 58, fill="#f1f5f9", stroke="#64748b",
                      sw=1.3))
    svg.append(L.text(105, 172, "sales", size=11, colour="#334155"))
    svg.append(L.text(105, 192, "50,000,000 rows", size=10.5, colour="#334155"))
    svg.append(L.line(105, 110, 105, 148, colour="#475569", w=1.3))
    svg.append('<polygon points="105,156 99,146 111,146" fill="#475569"/>')
    svg.append(L.text(112, 132, "join", size=10.5, colour="#475569",
                      anchor="start"))
    svg.append(L.rect(260, 52, 190, 154, fill="#f1f5f9", stroke="#64748b",
                      sw=1.3))
    svg.append(L.text(355, 80, "sales with category", size=11,
                      colour="#334155"))
    svg.append(L.text(355, 102, "50,000,000 rows", size=10.5, colour="#334155"))
    svg.append(L.text(355, 132, "one extra column, copied", size=10.5,
                      colour="#334155"))
    svg.append(L.text(355, 150, "into every row", size=10.5, colour="#334155"))
    svg.append(L.rect(272, 166, 166, 26, fill="#fee2e2", stroke="#b91c1c",
                      sw=1.2))
    svg.append(L.text(355, 183, "category, 14 bytes", size=10.5,
                      colour="#7f1d1d"))
    svg.append(L.text(235, 232,
                      "the join disappears; the redundancy and the update "
                      "cost do not", size=10.5, colour="#475569"))
    svg.append(L.close())
    fig = figures(
        "svg", "".join(svg),
        "The same query served two ways. In the normalised design the "
        "category label lives once in a small product dimension and is reached "
        "by joining it to the large sales fact table, so every report pays for "
        "the join and every relabelling touches one row. In the denormalised "
        "design the label is copied into every fact row, so the join "
        "disappears and the storage grows by the size of the label times the "
        "number of fact rows. The trade is a read cost against a write cost "
        "and a storage cost, and which one dominates depends entirely on how "
        "often the label changes relative to how often it is read.")

    return build(
        id="CS-A3.4-951",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="permitted",
        language=None,
        syllabus_ref=("A3.4 Alternative databases and data warehouses: the "
                      "star schema, fact and dimension tables, denormalisation "
                      "and its read, write and consistency costs, and the "
                      "reasons a warehouse tolerates redundancy that an "
                      "operational database does not"),
        topic="Theme A: Concepts of computer science",
        subtopic=("Denormalising a category label into a fifty-million-row "
                  "fact table: the storage cost, the fan-out of a dimension "
                  "update, and the consistency window that the redundancy "
                  "introduces"),
        marks=16,
        difficulty=4,
        command_terms=["Calculate", "Explain", "Determine"],
        tags=["data warehouse", "star schema", "denormalisation",
              "fact table", "dimension table", "redundancy",
              "consistency", "write amplification"],
        figure=fig,
        challenge_mechanism=(
            "The item makes the two costs of denormalisation concrete and "
            "numerical. Copying a fourteen-byte label into fifty million rows "
            "costs seven hundred megabytes and raises the table size by "
            "forty-six point seven per cent, while a single relabelling in the "
            "dimension fans out to six point four million rows and two "
            "hundred and eighty-two megabytes of rewritten data. The design "
            "question is therefore not whether denormalisation is good or bad "
            "but which of the two costs the workload actually pays."),
        question=(
            "A data warehouse holds a fact table `sales` with $5.0 \\times "
            "10^{7}$ rows. Each row occupies $30$ bytes and consists of the "
            "surrogate key `sale_id` ($8$ bytes), the foreign keys "
            "`product_key`, `store_key` and `date_key` ($4$ bytes each), the "
            "`units` sold ($2$ bytes) and the `amount` ($8$ bytes). A "
            "dimension table `product` holds $2.0 \\times 10^{4}$ rows and "
            "contains, among other attributes, a `category` label averaging "
            "$14$ characters.\n\n"
            "The commonest query reports total `amount` by `category` for a "
            "date range, which in the normalised design requires joining "
            "every fact row to its dimension row. A designer proposes "
            "denormalising by copying `category` into the fact table, adding "
            "$14$ bytes to each of the $5.0 \\times 10^{7}$ rows."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the size of the fact table before and after "
                      "the change, the additional storage required, and the "
                      "percentage increase.")},
            {"label": "b", "marks": 4, "command_term": "Calculate",
             "text": ("A relabelling moves $6.4 \\times 10^{6}$ fact rows from "
                      "one category to another. Calculate the volume of data "
                      "the update must rewrite, and the factor by which the "
                      "work is amplified relative to the normalised design.")},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": ("Explain what is meant by a consistency window in this "
                      "design, describe how it arises, and state what a report "
                      "generated inside it would show.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("Determine the condition on the workload under which "
                      "the denormalisation is justified, expressed as a "
                      "comparison between the read saving and the write and "
                      "storage costs.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why a data warehouse routinely accepts "
                      "redundancy that an operational transaction-processing "
                      "database would not, referring to the difference in "
                      "workload and in the consequences of an inconsistent "
                      "read.")},
        ],
        answer=(
            "**Part (a).** The normalised fact table occupies\n\n"
            "$$5.0 \\times 10^{7} \\times 30 = 1.5 \\times 10^{9}\\,"
            "\\mathrm{bytes} = 1.5\\,\\mathrm{GB} \\quad\\text{(M1)}.$$\n\n"
            "Adding $14$ bytes to each row gives a row of $44$ bytes and a "
            "table of\n\n"
            "$$5.0 \\times 10^{7} \\times 44 = 2.2 \\times 10^{9}\\,"
            "\\mathrm{bytes} = 2.2\\,\\mathrm{GB} \\quad\\text{(A1)}.$$\n\n"
            "The additional storage is\n\n"
            "$$5.0 \\times 10^{7} \\times 14 = 7.0 \\times 10^{8}\\,"
            "\\mathrm{bytes} = 0.70\\,\\mathrm{GB} \\quad\\text{(A1)},$$\n\n"
            "and the percentage increase is\n\n"
            "$$\\frac{7.0 \\times 10^{8}}{1.5 \\times 10^{9}} \\times 100 = "
            "46.7\\% \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** The relabelling affects $6.4 \\times 10^{6}$ fact "
            "rows, each of which is now $44$ bytes, so the volume rewritten is\n\n"
            "$$6.4 \\times 10^{6} \\times 44 = 2.816 \\times 10^{8}\\,"
            "\\mathrm{bytes} = 282\\,\\mathrm{MB} \\quad\\text{(M1)(A1)}.$$\n\n"
            "Of that, $6.4 \\times 10^{6} \\times 14 = 8.96 \\times "
            "10^{7}\\,\\mathrm{bytes}$ is the label itself and the remaining "
            "$1.92 \\times 10^{8}$ bytes is the rest of the row, which has to "
            "be rewritten because the label lives inside it. In the "
            "normalised design the same relabelling touches a single row of "
            "the `product` dimension **(M1)**, so the amplification factor "
            "is\n\n"
            "$$\\frac{6.4 \\times 10^{6}}{1} = 6.4 \\times 10^{6} \\quad"
            "\\text{(A1)}.$$\n\n"
            "The general form of the amplification is the ratio of fact rows "
            "to dimension rows, which here is $5.0 \\times 10^{7}/2.0 \\times "
            "10^{4} = 2500$, multiplied by the fraction of the dimension's "
            "rows that the change affects, here $6.4 \\times 10^{6}/5.0 \\times "
            "10^{7} = 0.128$, giving $2500 \\times 0.128 = 320$ times the "
            "dimension row count **(A1)**.\n\n"
            "**Part (c).** A consistency window is the interval during which "
            "the two copies of the label disagree **(M1)**. In the "
            "denormalised design the relabelling must be applied to the "
            "dimension row and to all $6.4 \\times 10^{6}$ affected fact rows, "
            "and the fact-row update takes time: it is a large transaction, "
            "it may be batched, and it may be interrupted **(M1)**. During "
            "that interval a report that reads the fact table sees the old "
            "label on the moved rows and the new label on the dimension row, "
            "so the same category total is split across two labels or counted "
            "under neither **(A1)**. In the normalised design there is only "
            "one copy, so no such interval exists **(A1)**.\n\n"
            "**Part (d).** The denormalisation is justified when the read "
            "saving exceeds the sum of the storage cost and the amortised "
            "write cost **(M1)**. Concretely, if the report is run $R$ times "
            "per period and each run avoids a join over $5.0 \\times 10^{7}$ "
            "rows, while the label changes $W$ times per period and each "
            "change rewrites $282\\,$MB, the condition is\n\n"
            "$$R \\times (\\text{cost of one join}) > W \\times (\\text{cost "
            "of one rewrite}) + \\frac{0.70\\,\\mathrm{GB}}{\\text{storage "
            "period}} \\quad\\text{(M1)}.$$\n\n"
            "For this warehouse the numbers are decisive: the label changes "
            "rarely, the report runs many times a day, and the storage cost of "
            "$0.70\\,$GB is small against a modern disk, so the inequality is "
            "satisfied by a wide margin **(A1)**. If instead the label "
            "changed several times a day the inequality would reverse, "
            "because a single change already costs more than a great many "
            "reads **(A1)**.\n\n"
            "**Part (e).** An operational database serves transactions that "
            "insert, update and delete single rows, and its redundancy would "
            "have to be maintained on every one of those writes, so the write "
            "cost is paid constantly and the read cost is paid by an "
            "application that can afford to join **(M1)**. A warehouse serves "
            "queries that scan millions of rows and aggregate them, it is "
            "loaded in bulk rather than row by row, and its dimension data "
            "changes slowly, so the read cost is paid constantly and the write "
            "cost is paid rarely **(M1)**. The consequences differ too. An "
            "inconsistent read in an operational database can mean a customer "
            "is charged twice or an order is shipped to the wrong address, "
            "which is a correctness failure with a direct business cost; an "
            "inconsistent read in a warehouse means a report is wrong for a "
            "few minutes, which is a freshness failure that can be detected "
            "and rerun **(M1)**. That asymmetry is why the warehouse tolerates "
            "a design the operational system would reject, and why the "
            "warehouse is normally loaded in a batch window during which the "
            "consistency window is closed to readers **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for $5.0 \\times 10^{7} \\times 30$; (A1) for "
            "$1.5\\,$GB; (A1) for $2.2\\,$GB; (A1) for $0.70\\,$GB and $46.7\\%$. "
            "Accept $0.7\\,$GB and $47\\%$.\n\n"
            "**(b)** (M1) for $6.4 \\times 10^{6} \\times 44$; (A1) for $282\\,"
            "\\mathrm{MB}$; (M1) for identifying the single dimension row in "
            "the normalised design; (A1) for $6.4 \\times 10^{6}$. Award a "
            "further mark for the decomposition into the label bytes and the "
            "rest of the row, and accept the amplification expressed as $2500 "
            "\\times 0.128 = 320$ times the dimension row count.\n\n"
            "**(c)** (M1) for defining the window as the interval in which the "
            "copies disagree; (M1) for the reason it arises, namely that the "
            "fact-row update is large and takes time; (A1) for the "
            "consequence, a total split across two labels; (A1) for the "
            "statement that the normalised design has no window.\n\n"
            "**(d)** (M1) for the inequality comparing the read saving with "
            "the write and storage costs; (M1) for expressing it in terms of a "
            "run count and a change count; (A1) for concluding that this "
            "workload satisfies it; (A1) for the converse case in which a "
            "frequently changing label reverses it.\n\n"
            "**(e)** (M1) for the operational workload being row-at-a-time "
            "writes; (M1) for the warehouse workload being bulk loads and "
            "aggregate reads; (M1) for the difference in the consequences of "
            "an inconsistent read; (A1) for the batch loading window as the "
            "mechanism that closes the consistency window.\n\n"
            "Throughout, accept gigabytes and megabytes interpreted as $10^{9}$ "
            "and $10^{6}$ bytes, and accept $650\\,$MB for $6.5 \\times "
            "10^{8}$ bytes if the candidate uses binary multiples consistently."),
        explanation=(
            "Denormalisation is usually taught as a rule, and it is better "
            "taught as a trade with two prices. The rule form says that a "
            "normalised design avoids redundancy and a denormalised design "
            "accepts it, which is true and useless. The trade form says that "
            "copying an attribute into a fact table buys a cheaper read and "
            "charges for it in storage and in write amplification, and that "
            "the right choice depends on the ratio of reads to writes. This "
            "item puts numbers on both sides so that the comparison can "
            "actually be made.\n\n"
            "The storage price is the easiest to compute and the easiest to "
            "underestimate. Fourteen bytes sounds like nothing until it is "
            "multiplied by fifty million, at which point it is seven hundred "
            "megabytes and a forty-seven per cent increase in the size of the "
            "table. The increase is large in percentage terms because the row "
            "was only thirty bytes to begin with, which is typical of a fact "
            "table: fact rows are narrow and numerous, so any attribute added "
            "to them is expensive per row and enormous in aggregate. This is "
            "the general principle that dimensions are for attributes and "
            "facts are for measures and keys.\n\n"
            "The write price is the one that decides most real cases, and it "
            "has two components that are worth separating. The first is the "
            "bytes rewritten, which is $282$ megabytes here, and the second is "
            "the fan-out, which is the number of rows a single logical change "
            "touches. In the normalised design a relabelling is one row; in "
            "the denormalised design it is six point four million rows, an "
            "amplification of six point four million to one. The amplification "
            "factor has a clean general form: it is the ratio of fact rows to "
            "dimension rows multiplied by the fraction of dimension rows that "
            "the change affects. A slowly changing dimension attribute that "
            "changes rarely and affects many rows is the worst case for "
            "denormalisation, and a frequently read attribute that never "
            "changes is the best case.\n\n"
            "The consistency window is the cost that does not appear in "
            "either the storage figure or the byte count, and it is the reason "
            "the redundancy is not merely expensive but dangerous. A "
            "denormalised copy is a second source of truth, and two sources of "
            "truth disagree for as long as the update takes to propagate. In "
            "this design the propagation is a six-point-four-million-row "
            "update, which is not atomic in any practical sense and will "
            "normally be batched. A report that runs during the batch sees "
            "some rows under the old label and some under the new, and the "
            "totals it produces are not wrong in a detectable way: they are "
            "internally consistent, they sum correctly, and they answer a "
            "question nobody asked. That is the signature of the failure mode, "
            "and it is why warehouses are loaded in a batch window with "
            "readers excluded.\n\n"
            "The final part is the reason the two database types have "
            "converged on opposite designs, and it is not a matter of one "
            "being better engineered than the other. An operational database "
            "is optimised for a workload of small, frequent, independent "
            "writes, where redundancy would have to be maintained on every "
            "write and where an inconsistent read has an immediate business "
            "consequence. A warehouse is optimised for a workload of large, "
            "infrequent, bulk loads followed by enormous reads, where "
            "redundancy is maintained once per load and where an inconsistent "
            "read produces a stale report rather than a wrong transaction. The "
            "same physical design is therefore correct in one context and "
            "incorrect in the other, and the deciding variable is the ratio of "
            "read frequency to write frequency, not the presence or absence of "
            "the redundancy."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The row widths, the row counts, the "
            "label length and the fan-out were chosen so that the storage "
            "increase, the rewrite volume and the amplification factor are all "
            "clean numbers and the consistency window has a concrete size."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Note that removing the join makes the report cheaper, note "
                "that fourteen bytes is a small addition, and conclude that "
                "denormalising the category into the fact table is a "
                "straightforward improvement."),
            "failure_point": (
                "The improvement is real but the price is paid elsewhere and "
                "at scale. Fourteen bytes times fifty million rows is seven "
                "hundred megabytes and a forty-seven per cent increase, and a "
                "single relabelling fans out to six point four million rows "
                "and two hundred and eighty-two megabytes of rewritten data "
                "against one row in the normalised design. The design "
                "question is which cost the workload pays, and a candidate who "
                "evaluates only the read cannot answer it."),
            "wrong_answer": (
                "A storage increase of fourteen bytes reported without "
                "multiplying by the row count, a rewrite volume of eight point "
                "nine six times ten to the seven bytes from counting only the "
                "label and ignoring the rest of the row, or the claim that "
                "denormalisation removes the need for consistency because the "
                "data is now in one table."),
        },
        verification={
            "solution_skeleton": [
                "multiply the row count by the row width for the base size",
                "add the label width to the row width and multiply again",
                "divide the difference by the base size for the percentage increase",
                "multiply the fan-out by the widened row for the rewrite volume",
                "divide the fan-out by the number of dimension rows touched",
                "state the condition comparing the read saving with the write and storage costs",
            ],
            "method": ("the storage and rewrite volumes computed from the row "
                       "count, the row widths, the label width and the "
                       "fan-out; the amplification factor cross-checked as "
                       "the ratio of fact rows to dimension rows times the "
                       "fraction of dimension rows affected"),
            "assertions": [
                "approx(5.0e7*30, 1.5e9, 1e-9)",
                "approx(5.0e7*44, 2.2e9, 1e-9)",
                "approx(5.0e7*14, 7.0e8, 1e-9)",
                "approx(5.0e7*14/(5.0e7*30)*100, 46.67, 1e-3)",
                "approx(5.0e7*44/(5.0e7*30), 1.4667, 1e-3)",
                "approx(6.4e6*44, 2.816e8, 1e-3)",
                "approx(6.4e6*30, 1.92e8, 1e-3)",
                "approx(6.4e6*14, 8.96e7, 1e-3)",
                "approx(6.4e6*44/1e6, 281.6, 1e-3)",
                "approx(6.4e6/1, 6.4e6, 1e-9)",
                "approx(5.0e7/2.0e4, 2500, 1e-9)",
                "approx(6.4e6/5.0e7, 0.128, 1e-9)",
                "approx(2500*0.128, 320, 1e-9)",
                "approx(2.0e4*40, 8.0e5, 1e-9)",
                "6.4e6 > 2.0e4",
                "5.0e7*44 > 5.0e7*30",
                "approx(5.0e7*14/1e6, 700, 1e-9)",
            ],
        },
    )
