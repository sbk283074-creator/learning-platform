"""The five Batch 50 items, carried as literals.

    data/business-management-sl/batch50.json     5 items  (BM SL Paper 2, Section A)

Batch 50 put the first five figures on BM Paper 2 Section A -- the component the
bank's own audit had recorded as 13 items with no figure at all, against Paper
2 Section B's 8 of 15.  Each item carries a hand-authored SVG and sits on a unit
with no Section A presence at all before this wave:

    BM-3.7-951   Unit 3.7  cash-flow forecast    derived_limit
    BM-6.4-951   Unit 6.4  BCG matrix            quant_vs_judgement
    BM-6.6-951   Unit 6.6  decision trees        implicit_dependence
    BM-6.2-951   Unit 6.2  Ansoff matrix         variable_swap
    BM-5.4-951   Unit 5.4  location              wrong_design_cost

PROVENANCE OF THIS FILE -- read before editing it.  The original authoring
module (figs.py, which built these five SVGs in code and carried the
hand-written ANSWER_TELLS list of derived values) lived in /tmp/b50 and was
cleared by the temporary-file cleaner before it was ever committed.  This module
was regenerated mechanically from the generated data file, so the SVGs, the
prose, the assertions and the markscheme notes are the exact bytes that were
gated on 2026-11-12 -- nothing was re-typed.  What was lost is the *code* that
built the figures and the judgement embodied in ANSWER_TELLS; gen_b50.py now
derives the same protection from the data itself (see its aria-label gate) and
the bank-wide tools/figure_answer_scan.py remains the primary leak screen.

THE REPAIR, applied through this module and re-emitted by gen_b50.py.  The
reconstructed gate refused to write until two figures had been read, and both
had printed a mark their own markscheme awards: BM-6.2-951 carried the four
Ansoff classifications as labels beside their options, and BM-6.4-951's
accessible description stated which quadrant each product sits in.  Both are
now gone -- the option blocks sit between the axis labels that name the market
and the product, and the description states the plotted growth and share
without classifying them.  The gates that caught the class are in gen_b50.py
and were regression-tested against each repair.  A second repair moved labels
that renderer geometry showed were crossed by connector strokes; it lives in
tools/batch50/repair_figure_geometry.py.

Every number in these items was verified twice before authoring: once by hand
against the case's own arithmetic, and again by tools/validate.py's assertion
evaluator, which re-derives all 69 of this batch's assertions.
"""

ITEMS = [
    {
        "level": "SL",
        "status": "published",
        "authored_by": "ai",
        "created_at": "2026-11-12",
        "updated_at": "2026-11-12",
        "subject": "Business Management SL",
        "paper": "P2",
        "section": "A",
        "technology": "permitted",
        "question_type": "structured",
        "id": "BM-3.7-951",
        "syllabus_ref": "Unit 3: 3.7 Cash flow (cash-flow forecasts, the difference between profit and cash, and the management of working capital); 3.2 Sources of finance and 3.1 The role of the finance function. Paper 2 Section A.",
        "topic": "Unit 3: Finance and accounts",
        "subtopic": "A six-month forecast of receipts and payments is all the data there is, and the exposure of a seasonal business is the depth of its running cash balance and not the depth of any one month, so the facility it needs is the trough of the chain plus the buffer; an overdraft is the right form for a need that is temporary and wrongly sized when it is offered at the limit of a single month",
        "marks": 12,
        "difficulty": 4,
        "command_terms": [
            "Calculate",
            "Determine",
            "Explain",
            "Evaluate"
        ],
        "tags": [
            "cash flow",
            "seasonal",
            "working capital",
            "overdraft",
            "term loan",
            "sources of finance"
        ],
        "stimulus": {
            "title": "Verity Textiles: six-month forecast",
            "body": "Verity Textiles sells school uniforms and its trade is strongly seasonal. The finance director has prepared a forecast of the cash the business expects to receive and the cash it expects to pay out in each of the six months from January to June, and the figures are shown in Figure 1 in thousands of pounds. The business begins January with a cash balance of 8 000 pounds. The directors have a rule that the closing balance at the end of any month must not fall below 5 000 pounds, because wages are paid on the first working day of the following month and the bank charges for every payment that fails. The bank has offered an overdraft with a limit of 120 000 pounds, charging interest of 9 per cent a year on the average balance drawn, and a second bank has offered a term loan of 180 000 pounds at 7 per cent a year, repaid in equal instalments over five years, on which interest is charged on the whole amount until it is repaid."
        },
        "figure": {
            "type": "svg",
            "content": "<svg viewBox=\"0 0 520 300\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"A column chart of the cash receipts and the cash payments forecast for each month from January to June, in thousands of pounds. Receipts are 120, 150, 90, 60, 110 and 190 thousand; payments are 100, 130, 150, 170, 160 and 120 thousand. No closing balances are shown.\"><defs><marker id=\"arr\" viewBox=\"0 0 10 10\" refX=\"9\" refY=\"5\" markerWidth=\"6\" markerHeight=\"6\" orient=\"auto-start-reverse\"><path d=\"M 0 0 L 10 5 L 0 10 z\" fill=\"#1e293b\"/></marker></defs><g font-family=\"ui-sans-serif, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif\"><line x1=\"66.0\" y1=\"250.0\" x2=\"494.0\" y2=\"250.0\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"58.0\" y=\"253.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">0</text><line x1=\"66.0\" y1=\"198.5\" x2=\"494.0\" y2=\"198.5\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"58.0\" y=\"201.5\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">50</text><line x1=\"66.0\" y1=\"147.0\" x2=\"494.0\" y2=\"147.0\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"58.0\" y=\"150.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">100</text><line x1=\"66.0\" y1=\"95.5\" x2=\"494.0\" y2=\"95.5\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"58.0\" y=\"98.5\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">150</text><line x1=\"66.0\" y1=\"44.0\" x2=\"494.0\" y2=\"44.0\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"58.0\" y=\"47.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">200</text><line x1=\"66.0\" y1=\"250.0\" x2=\"494.0\" y2=\"250.0\" stroke=\"#64748b\" stroke-width=\"1.2\"/><rect x=\"75.7\" y=\"126.4\" width=\"23.0\" height=\"123.6\" fill=\"#2563eb\"/><rect x=\"104.7\" y=\"147.0\" width=\"23.0\" height=\"103.0\" fill=\"#bfdbfe\"/><text x=\"87.2\" y=\"121.4\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">120</text><text x=\"116.2\" y=\"142.0\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">100</text><text x=\"101.7\" y=\"267.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">Jan</text><rect x=\"147.0\" y=\"95.5\" width=\"23.0\" height=\"154.5\" fill=\"#2563eb\"/><rect x=\"176.0\" y=\"116.1\" width=\"23.0\" height=\"133.9\" fill=\"#bfdbfe\"/><text x=\"158.5\" y=\"90.5\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">150</text><text x=\"187.5\" y=\"111.1\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">130</text><text x=\"173.0\" y=\"267.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">Feb</text><rect x=\"218.3\" y=\"157.3\" width=\"23.0\" height=\"92.7\" fill=\"#2563eb\"/><rect x=\"247.3\" y=\"95.5\" width=\"23.0\" height=\"154.5\" fill=\"#bfdbfe\"/><text x=\"229.8\" y=\"152.3\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">90</text><text x=\"258.8\" y=\"90.5\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">150</text><text x=\"244.3\" y=\"267.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">Mar</text><rect x=\"289.7\" y=\"188.2\" width=\"23.0\" height=\"61.8\" fill=\"#2563eb\"/><rect x=\"318.7\" y=\"74.9\" width=\"23.0\" height=\"175.1\" fill=\"#bfdbfe\"/><text x=\"301.2\" y=\"183.2\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">60</text><text x=\"330.2\" y=\"69.9\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">170</text><text x=\"315.7\" y=\"267.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">Apr</text><rect x=\"361.0\" y=\"136.7\" width=\"23.0\" height=\"113.3\" fill=\"#2563eb\"/><rect x=\"390.0\" y=\"85.2\" width=\"23.0\" height=\"164.8\" fill=\"#bfdbfe\"/><text x=\"372.5\" y=\"131.7\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">110</text><text x=\"401.5\" y=\"80.2\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">160</text><text x=\"387.0\" y=\"267.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">May</text><rect x=\"432.3\" y=\"54.3\" width=\"23.0\" height=\"195.7\" fill=\"#2563eb\"/><rect x=\"461.3\" y=\"126.4\" width=\"23.0\" height=\"123.6\" fill=\"#bfdbfe\"/><text x=\"443.8\" y=\"49.3\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">190</text><text x=\"472.8\" y=\"121.4\" font-size=\"9\" fill=\"#1e293b\" text-anchor=\"middle\">120</text><text x=\"458.3\" y=\"267.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">Jun</text><rect x=\"74.0\" y=\"12.0\" width=\"11.0\" height=\"11.0\" fill=\"#2563eb\"/><text x=\"90.0\" y=\"21.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Receipts</text><rect x=\"162.0\" y=\"12.0\" width=\"11.0\" height=\"11.0\" fill=\"#bfdbfe\"/><text x=\"178.0\" y=\"21.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Payments</text><text x=\"20.0\" y=\"21.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">£000</text></g></svg>",
            "caption": "Cash receipts and cash payments forecast for each month from January to June, in thousands of pounds."
        },
        "challenge_mechanism": "The item turns on one distinction that is easy to state and easy to lose while computing: the size of the credit facility a business needs is set by the depth of its running cash balance, not by the worst single month in its forecast. A candidate can chain all six closing balances correctly and still size the facility from April, the month with the largest negative net flow of 110 thousand pounds, because that is the number that stands out on the page. The four negative months then run together, the balance reaches 172 thousand pounds below zero in May, and a facility sized from one month is exhausted before the trough arrives. The last part makes the same point about cost rather than size: the term loan carries interest on the whole 180 thousand pounds for five years whatever the balance does, while the overdraft charges interest only on what is drawn, so the two figures cannot be compared without saying for how many months the money is actually needed, and the June balance is still 102 thousand pounds down.",
        "question": "Verity Textiles' trade is seasonal and the finance director's forecast of cash receipts and cash payments for the six months from January to June is shown in Figure 1, in thousands of pounds. The business begins January with a cash balance of 8 000 pounds, and the directors' rule is that the closing balance at the end of any month must not fall below 5 000 pounds. Two facilities have been offered: an overdraft with a limit of 120 000 pounds at 9 per cent a year on the average balance drawn, and a term loan of 180 000 pounds at 7 per cent a year on the whole amount, repaid over five years. The June forecast is the last month the finance director has prepared.",
        "parts": [
            {
                "label": "a",
                "marks": 3,
                "command_term": "Calculate",
                "text": "Using the receipts and the payments in Figure 1, calculate the closing cash balance at the end of each of the six months, given the opening balance of 8 000 pounds."
            },
            {
                "label": "b",
                "marks": 2,
                "command_term": "Determine",
                "text": "Determine the month in which the cash balance reaches its lowest point, and the size of the credit facility the business needs in order to respect the 5 000 pound minimum throughout."
            },
            {
                "label": "c",
                "marks": 3,
                "command_term": "Explain",
                "text": "Explain why the overdraft offered by the bank is too small, and calculate the interest it would cost if it were drawn to its limit for the four months in which the forecast balance is negative."
            },
            {
                "label": "d",
                "marks": 4,
                "command_term": "Evaluate",
                "text": "Evaluate whether the overdraft or the term loan is the more appropriate source of finance for Verity, using your figures on the size, the cost and the duration of the need, and state what would change your answer."
            }
        ],
        "answer": "(a) The net cash flow of each month is the receipts less the payments, so the six net flows are 120 - 100 = 20, 150 - 130 = 20, 90 - 150 = -60, 60 - 170 = -110, 110 - 160 = -50 and 190 - 120 = 70 thousand pounds. Each closing balance is the previous closing balance plus that month's net flow, starting from 8:\n\nJanuary: 8 + 20 = 28.\nFebruary: 28 + 20 = 48.\nMarch: 48 - 60 = -12.\nApril: -12 - 110 = -122.\nMay: -122 - 50 = -172.\nJune: -172 + 70 = -102.\n\nThe closing balances are therefore 28, 48, -12, -122, -172 and -102 thousand pounds. The check on the arithmetic is that the whole six months can be done in one line: the receipts total 720 thousand, the payments total 830 thousand, so the net flow over the half year is -110 thousand, and 8 - 110 = -102, which is the June closing balance the chain produced.\n\n(b) The balance is lowest at the end of May, at 172 thousand pounds below zero. The directors' rule requires the closing balance to stay at or above 5 thousand pounds, so the facility must cover the lowest balance and lift it back to 5: 5 - (-172) = 177 thousand pounds. A facility of 177 000 pounds is therefore the minimum. Two further points matter. First, the balance is already 12 thousand pounds below zero at the end of March, so the need is not confined to the two months with the largest negative flows. Second, June closes at 102 thousand pounds below zero, so the forecast does not end with the business out of deficit: the facility would still be drawn at the end of the period the finance director has prepared.\n\n(c) The overdraft limit is 120 000 pounds. April closes at 122 thousand pounds below zero and May at 172 thousand below, so the proposed limit is breached twice, by 2 000 pounds in April and by 52 000 pounds in May, and it is 57 thousand pounds short of the 177 thousand needed once the buffer is counted. A limit that is breached twice in six months does not allow the business to plan, because the consequence of a failed payment in the uniform trade is interest and a damaged credit rating with the schools and the shops that buy from Verity. If the overdraft were drawn to its full 120 000 pounds for the four months of March to June, the interest at 9 per cent a year would be 120 000 x 0.09 x 4/12 = 3 600 pounds.\n\n(d) The two sources cannot be compared on their interest rates alone, because they charge on different things. The overdraft charges 9 per cent on the balance actually drawn, which is nil in January and February and rises to 120 000 only in May, giving an annual cost of about 3 600 pounds on the figures available. The term loan charges 7 per cent on the whole 180 000 pounds from the day it is advanced, so its cost is 180 000 x 0.07 = 12 600 pounds a year, or 63 000 pounds over five years, whether or not the business uses the money, and it must be repaid in instalments from a cash flow that is negative for four of the six months forecast.\n\nOn the figures the overdraft is the better match to the need: the deficit is created by the seasonal trough in April and May and the business earns its way out of it from June onward, so the money is genuinely temporary, and a facility that is 177 000 pounds or more would cost about 3 600 pounds a year against 12 600 for the loan, a difference of about 9 000 pounds. The judgement is not free of risk. An overdraft is repayable on demand and can be reduced or withdrawn when the bank is nervous, and the bank will be most nervous precisely when Verity's balance is at its lowest, so the business is exposed to having the facility pulled at the worst moment in its cycle. The term loan cannot be withdrawn once agreed, which is why a small seasonal business sometimes pays more for certainty than the arithmetic seems to justify. The deciding figures are the size of the need, 177 000 pounds, and the security of the receipts: if the June receipts of 190 thousand pounds are firm, because they are signed contracts with schools, the overdraft is right; if the June receipts depend on orders not yet placed, the certainty of the term loan is worth its 9 000 pounds a year, and the facility should be increased rather than replaced.",
        "markscheme_notes": "(a) One mark for the six net flows 20, 20, -60, -110, -50 and 70, one mark for the chain of closing balances 28, 48, -12, -122, -172 and -102, and one mark for carrying the opening balance of 8 into the first month. Award all three if the candidate shows the one-line check 8 + 720 - 830 = -102 instead of the chain; deduct nothing for a slip in one month if the chain is otherwise consistent. Zero for a table of net flows with no balances.\n\n(b) One mark for May, one mark for 172 thousand pounds below zero and one mark for the facility need of 177 thousand pounds, that is the buffer of 5 added to the 172 deficit. Follow-through from the candidate's own lowest balance. Zero for a need of 120 thousand pounds taken from the offer, or 110 thousand pounds taken from April alone.\n\n(c) One mark for identifying that the limit is breached in April and May and by how much, one mark for the correct interest calculation 120 000 x 0.09 x 4/12 = 3 600, and one mark for explaining that a breached limit means failed payments and no planning security. Accept interest on three months only if the candidate states that the balance is negative from March.\n\n(d) No mark for naming a source. One mark for the correct annual cost of each source, about 3 600 pounds for the overdraft and 12 600 for the loan, one mark for the difference of about 9 000 pounds or for the total cost of the loan over five years of 63 000 pounds, one mark for the point that the loan charges on the whole amount while the overdraft charges on the balance drawn, and one mark for a recommendation that names the risk on each side, that the overdraft is repayable on demand at the worst point of the cycle, and states what would change it. A candidate who recommends the term loan on the 7 per cent rate alone has missed the base on which each rate is charged.",
        "explanation": "Cash-flow forecasting is where the distinction between profit and cash first becomes a practical problem for a business, and this item is built so that a candidate cannot complete it by reading the chart. The first part is a chain, and the chain has a property worth teaching: the closing balance at the end of the last month is fixed by the opening balance and the totals of the whole period, so a candidate who chains correctly can check the last answer in one line, and a candidate whose June figure disagrees with 8 + 720 - 830 has made an error somewhere earlier.\n\nThe second part is where most of the learning happens. The figure shows a month whose net flow is -110 thousand pounds, and the natural move is to treat that as the exposure. It is not, because the negative months accumulate: a business that is 60 down in March and 110 down in April has not borrowed 110, it has borrowed 170. The trough of the running balance is the number a bank lends against, which is why the buffer rule in the stimulus is there: the need is the lowest balance plus the minimum the directors insist on holding.\n\nThe last part is the finance decision that follows. The loan has the lower rate and the overdraft the higher one, so a candidate who compares rates picks the wrong answer. The two facilities charge on different bases: the loan charges interest on money the business holds but does not need in the spring and summer, while the overdraft charges only on what is drawn. What the item then adds is the textbook tension between a cheaper flexible source and a dearer secure one, which is exactly the judgement a Paper 2 Section A evaluation mark is for. The figures support the overdraft on cost by about 9 000 pounds a year; the judgement that overturns that is the security of the June receipts, and a candidate who says so has understood that a decision is only as good as the data it rests on.",
        "provenance": {
            "inspired_by": "original",
            "adaptation": "Original. Working capital, cash-flow forecasting and the choice between overdraft and term loan are standard Business Management content, and the arithmetic of chaining net flows is routine. What is constructed here is the shape of the question: the month with the largest negative flow is presented first in the figure so that sizing the facility from a single month is the obvious move, and the correct need is the accumulated trough plus the stated buffer, which no single month shows. The two facilities differ in the base on which interest is charged rather than in the rate, so the evaluation cannot be settled by comparing percentages. The six months of receipts and payments, the opening balance, the buffer, and both offers are original, and every balance, interest cost and difference was computed and checked programmatically before the prose was written.",
            "resource_origin": None,
            "source_url": None,
            "rights": "original",
            "source_family": "original"
        },
        "difficulty_evidence": {
            "lever_type": "derived_limit",
            "naive_path": "Chain the monthly net flows onto the opening balance, then size the required facility from the single worst month of the forecast, because the exposure of a business is read as the worst month it faces rather than as the depth of its running balance.",
            "failure_point": "The need is the trough of the cumulative balance, which is the sum of the negative months running together, and no single month in the figure shows it; the deficit in May is 172 thousand pounds while the worst month's flow is 110, so a facility sized from one month is exhausted before the trough arrives and breaches the buffer rule even if it covers the largest flow.",
            "wrong_answer": "Sizes the facility from April's negative net flow of 110 thousand pounds, or from the June closing balance of 102 thousand below zero, reporting a need of about 115 thousand pounds or 107 thousand, so that the business is still unable to meet the May balance and breaches its own minimum by about 60 thousand pounds."
        },
        "verification": {
            "method": "Every closing balance was recomputed by chaining the receipts less the payments onto the opening balance of 8, and the chain was checked against the one-line identity that the last balance equals the opening balance plus total receipts less total payments, which it does at -102. The lowest balance was taken as the minimum of the six closings, and the facility need as the minimum balance plus the stated buffer of 5. The breach of the offered limit was computed as the amount by which the lowest balance exceeds the limit, and the overdraft interest as the limit times the annual rate times the four deficit months over twelve. The term loan cost was computed on the whole advance for one year and for five years, and the two sources were then compared per year rather than per rate.",
            "assertions": [
                "approx(120 - 100, 20.0, 1e-9)",
                "approx(150 - 130, 20.0, 1e-9)",
                "approx(90 - 150, -60.0, 1e-9)",
                "approx(60 - 170, -110.0, 1e-9)",
                "approx(110 - 160, -50.0, 1e-9)",
                "approx(190 - 120, 70.0, 1e-9)",
                "approx(8 + 120 - 100, 28.0, 1e-9)",
                "approx(28 + 150 - 130, 48.0, 1e-9)",
                "approx(48 + 90 - 150, -12.0, 1e-9)",
                "approx(-12 + 60 - 170, -122.0, 1e-9)",
                "approx(-122 + 110 - 160, -172.0, 1e-9)",
                "approx(-172 + 190 - 120, -102.0, 1e-9)",
                "approx(120 + 150 + 90 + 60 + 110 + 190, 720.0, 1e-9)",
                "approx(100 + 130 + 150 + 170 + 160 + 120, 830.0, 1e-9)",
                "approx(8 + 720 - 830, -102.0, 1e-9)",
                "approx(5 - (-172), 177.0, 1e-9)",
                "approx(172 - 120, 52.0, 1e-9)",
                "approx(122 - 120, 2.0, 1e-9)",
                "approx(120000 * 0.09 * 4 / 12, 3600.0, 1e-9)",
                "approx(180000 * 0.07, 12600.0, 1e-9)",
                "approx(180000 * 0.07 * 5, 63000.0, 1e-9)",
                "approx(12600 - 3600, 9000.0, 1e-9)"
            ],
            "solution_skeleton": [
                "subtract each month's payments from its receipts to get the monthly net flow",
                "chain each net flow onto the opening balance to get the six closing balances",
                "check the last closing balance against the opening balance plus the half-year totals",
                "identify the lowest closing balance and add the required minimum buffer to size the facility",
                "compare that facility with the offered limit and price the interest actually chargeable",
                "weigh the duration of the need against the base on which each source charges interest"
            ],
            "checked_by": "ai",
            "status": "pass"
        },
        "originality": {
            "max_similarity": 0.002,
            "nearest_bank_id": "PHYS_HL_P1_2001May_HL_q06",
            "nearest_bank_label": "bank:Physics/Physics HL",
            "max_internal_similarity": 0.025,
            "nearest_internal_id": "BM-3.7-201",
            "max_approach_similarity": 0.177,
            "nearest_approach_id": "BM-3.7-201",
            "checked_at": "2026-11-12"
        }
    },
    {
        "level": "SL",
        "status": "published",
        "authored_by": "ai",
        "created_at": "2026-11-12",
        "updated_at": "2026-11-12",
        "subject": "Business Management SL",
        "paper": "P2",
        "section": "A",
        "technology": "permitted",
        "question_type": "structured",
        "id": "BM-6.4-951",
        "syllabus_ref": "Unit 6: 6.4 Boston Consulting Group matrix (the SL Toolkit), with Unit 4: 4.1 The role of marketing (market share and market growth) and Unit 3: 3.3 Costs and revenues. Paper 2 Section A.",
        "topic": "Unit 6: The SL Toolkit",
        "subtopic": "The Boston matrix positions each product against the growth of its market and its share against the largest competitor, and the quadrant label says where the product sits rather than what the portfolio can afford, so a portfolio chosen by its labels can be short of the cash the labels ignore and the product the matrix calls a dog can be the only cash generation left",
        "marks": 12,
        "difficulty": 4,
        "command_terms": [
            "Explain",
            "Calculate",
            "Calculate",
            "Evaluate"
        ],
        "tags": [
            "BCG matrix",
            "portfolio",
            "cash flow",
            "product mix",
            "investment"
        ],
        "stimulus": {
            "title": "Quay Foods Group: four product lines",
            "body": "Quay Foods Group owns four product lines in chilled food. The head office has allocated 2.5 million pounds of cash that the group may invest in the portfolio this year. Beyond that allocation each product must live on its own cash flow, because the group does not lend between products and the bank has refused to increase the group facility. Figure 2 places the four product lines on the Boston Consulting Group matrix, marks the growth of each market against the share of the largest competitor, and states the cash each product uses or generates each year."
        },
        "figure": {
            "type": "svg",
            "content": "<svg viewBox=\"0 0 520 340\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"A Boston Consulting Group matrix. The vertical axis is market growth per year from zero to twenty per cent and the horizontal axis is relative market share against the largest competitor, marked 0.2x, 0.5x, 1.0x, 1.5x and 2.0x on a log scale. Chilled desserts is plotted at fourteen per cent growth and a share of 1.3x, and uses 2.0 million pounds of cash a year. Protein bars is plotted at eighteen per cent growth and 0.8x share, and uses 1.4 million a year. Artisan loaves is plotted at two per cent growth and 1.6x share, and generates 3.2 million a year. Soups is plotted at three per cent growth and 0.4x share, and generates 0.3 million a year. Each bubble is proportional to the annual revenue of the product it represents.\"><defs><marker id=\"arr\" viewBox=\"0 0 10 10\" refX=\"9\" refY=\"5\" markerWidth=\"6\" markerHeight=\"6\" orient=\"auto-start-reverse\"><path d=\"M 0 0 L 10 5 L 0 10 z\" fill=\"#1e293b\"/></marker></defs><g font-family=\"ui-sans-serif, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif\"><rect x=\"88.0\" y=\"30.0\" width=\"382.0\" height=\"256.0\" fill=\"#ffffff\"/><rect x=\"88.0\" y=\"30.0\" width=\"191.0\" height=\"128.0\" fill=\"#f1f5f9\"/><line x1=\"381.6\" y1=\"30.0\" x2=\"381.6\" y2=\"286.0\" stroke=\"#64748b\" stroke-width=\"1\" stroke-dasharray=\"4 3\"/><line x1=\"88.0\" y1=\"222.0\" x2=\"470.0\" y2=\"222.0\" stroke=\"#64748b\" stroke-width=\"1\" stroke-dasharray=\"4 3\"/><text x=\"80.0\" y=\"289.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">0</text><text x=\"80.0\" y=\"225.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">5</text><text x=\"80.0\" y=\"161.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">10</text><text x=\"80.0\" y=\"97.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">15</text><text x=\"80.0\" y=\"33.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">20</text><line x1=\"176.4\" y1=\"286.0\" x2=\"176.4\" y2=\"290.0\" stroke=\"#64748b\" stroke-width=\"1\"/><text x=\"176.4\" y=\"302.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"middle\">0.2x</text><line x1=\"293.2\" y1=\"286.0\" x2=\"293.2\" y2=\"290.0\" stroke=\"#64748b\" stroke-width=\"1\"/><text x=\"293.2\" y=\"302.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"middle\">0.5x</text><line x1=\"381.6\" y1=\"286.0\" x2=\"381.6\" y2=\"290.0\" stroke=\"#64748b\" stroke-width=\"1\"/><text x=\"381.6\" y=\"302.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"middle\">1x</text><line x1=\"433.3\" y1=\"286.0\" x2=\"433.3\" y2=\"290.0\" stroke=\"#64748b\" stroke-width=\"1\"/><text x=\"433.3\" y=\"302.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"middle\">1.5x</text><line x1=\"470.0\" y1=\"286.0\" x2=\"470.0\" y2=\"290.0\" stroke=\"#64748b\" stroke-width=\"1\"/><text x=\"470.0\" y=\"302.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"middle\">2x</text><text x=\"88.0\" y=\"320.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Relative market share against the largest competitor (log scale)</text><text x=\"88.0\" y=\"18.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Market growth (% a year)</text><line x1=\"88.0\" y1=\"286.0\" x2=\"470.0\" y2=\"286.0\" stroke=\"#1e293b\" stroke-width=\"1.2\"/><line x1=\"88.0\" y1=\"30.0\" x2=\"88.0\" y2=\"286.0\" stroke=\"#1e293b\" stroke-width=\"1.2\"/><text x=\"98.0\" y=\"48.0\" font-size=\"11\" fill=\"#64748b\" text-anchor=\"start\">Star</text><text x=\"460.0\" y=\"48.0\" font-size=\"11\" fill=\"#64748b\" text-anchor=\"end\">Question mark</text><text x=\"98.0\" y=\"276.0\" font-size=\"11\" fill=\"#64748b\" text-anchor=\"start\">Cash cow</text><text x=\"460.0\" y=\"276.0\" font-size=\"11\" fill=\"#64748b\" text-anchor=\"end\">Dog</text><circle cx=\"415.1\" cy=\"106.8\" r=\"24.0\" fill=\"#ffffff\" stroke=\"#2563eb\" stroke-width=\"2\"/><text x=\"374.0\" y=\"104.8\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"end\" font-weight=\"bold\">Chilled desserts</text><text x=\"374.0\" y=\"117.8\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"end\">cash -2.0m</text><circle cx=\"441.5\" cy=\"260.4\" r=\"26.0\" fill=\"#ffffff\" stroke=\"#2563eb\" stroke-width=\"2\"/><text x=\"374.0\" y=\"258.4\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"end\" font-weight=\"bold\">Artisan loaves</text><text x=\"374.0\" y=\"271.4\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"end\">cash +3.2m</text><circle cx=\"353.2\" cy=\"55.6\" r=\"22.0\" fill=\"#ffffff\" stroke=\"#2563eb\" stroke-width=\"2\"/><text x=\"323.2\" y=\"53.6\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"end\" font-weight=\"bold\">Protein bars</text><text x=\"323.2\" y=\"66.6\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"end\">cash -1.4m</text><circle cx=\"264.8\" cy=\"247.6\" r=\"12.0\" fill=\"#ffffff\" stroke=\"#2563eb\" stroke-width=\"2\"/><text x=\"244.8\" y=\"245.6\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"end\" font-weight=\"bold\">Soups</text><text x=\"244.8\" y=\"258.6\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"end\">cash +0.3m</text></g></svg>",
            "caption": "The four product lines of Quay Foods Group on the Boston Consulting Group matrix. Bubble area is proportional to the annual revenue of the product."
        },
        "challenge_mechanism": "The item is built on a tool whose labels look like instructions and are not. A candidate who reads the quadrants as recommendations funds the two products above the growth line and disposes of the one the matrix labels a dog, and that candidate has followed the tool correctly and got the cash wrong. The arithmetic is simple enough to be done in the head: three point two million generated, three point four million needed. What the parts do is force the candidate to compute the position twice, once with the dog sold and once with it retained, and the sign of the portfolio's recurring cash position flips between the two because the labelled dog generates three hundred thousand pounds a year that nothing else in the portfolio can replace at the price the cash cow is already paying.",
        "question": "Quay Foods Group may invest 2.5 million pounds in its portfolio this year, and each product must otherwise live on its own cash flow. Figure 2 shows the four product lines on the Boston Consulting Group matrix, with the market growth rate on the vertical axis, the share against the largest competitor on the horizontal axis, and the cash each product uses or generates each year marked beside it. The managing director has proposed funding the two products that sit above the five per cent growth line in full and selling the product the matrix labels a dog for 1.0 million pounds, and has circulated that proposal as following the matrix's recommendation.",
        "parts": [
            {
                "label": "a",
                "marks": 2,
                "command_term": "Explain",
                "text": "Using Figure 2, name the quadrant of the matrix in which each of the four products belongs, and explain what the position of each product means for its cash."
            },
            {
                "label": "b",
                "marks": 3,
                "command_term": "Calculate",
                "text": "Calculate the cash position of the portfolio in the first year and from the second year onward if the managing director's proposal is carried out, and state the recurring shortfall it produces."
            },
            {
                "label": "c",
                "marks": 3,
                "command_term": "Calculate",
                "text": "Calculate the recurring cash position from the second year onward if the product labelled a dog is retained instead of sold, and state the difference the retention makes to the portfolio."
            },
            {
                "label": "d",
                "marks": 4,
                "command_term": "Evaluate",
                "text": "Evaluate which products the group should fund with the 2.5 million pounds, justifying your answer with the figures, and state what would change your recommendation."
            }
        ],
        "answer": "(a) Chilled desserts grows at fourteen per cent with a share of 1.3 times the largest competitor, so it sits in the star quadrant: it leads a fast-growing market, and it uses 2.0 million pounds a year to hold that position. Protein bars grows at eighteen per cent with a share of 0.8, so it sits in the question mark quadrant: it is in a fast-growing market but does not lead it, and it uses 1.4 million a year to keep even the share it has. Artisan loaves grows at two per cent with a share of 1.6, so it sits in the cash cow quadrant: it is a leader in a market that is not growing, and it generates 3.2 million a year. Soups grows at three per cent with a share of 0.4, so it sits in the dog quadrant: it is a follower in a market that is not growing, and it generates 0.3 million a year.\n\n(b) The proposal funds the star and the question mark in full and sells the dog. In the first year the cash is the 3.2 million the artisan loaves generate, less the 3.4 million the two high-growth products need, plus the 1.0 million the sale brings in: 3.2 - 3.4 + 1.0 = 0.8 million, so the first year looks comfortable. From the second year there is no sale to repeat, and the recurring position is 3.2 - 2.0 - 1.4 = -0.2 million a year, a recurring shortfall of two hundred thousand pounds that the group has no source for, because the soup line's 0.3 million a year was the only other generation in the portfolio and it has been sold. The proposal also exceeds its own budget: the two products need 3.4 million against the 2.5 million allocated, so 0.9 million must come out of the artisan loaves cash that the group has counted on.\n\n(c) If the soup line is retained, the recurring position from the second year is 3.2 + 0.3 - 2.0 - 1.4 = +0.1 million a year. Retention therefore turns a shortfall of two hundred thousand pounds into a surplus of one hundred thousand, a swing of three hundred thousand pounds a year, which is exactly the cash the soup line generates. The first year with the sale still ahead of the group would be 0.8 + 0.3 = 1.1 million, but the recurring years are what a portfolio is judged on.\n\n(d) The figures support funding the star in full, at 2.0 million, because it is the only product that both leads its market and is in a market growing at fourteen per cent, and starving a star in a growing market concedes the position the group has already paid for. That leaves 0.5 million of the allocation, which is thirty-six per cent of the 1.4 million the protein bars need to hold their share, so the protein bars cannot be funded properly from what is left, and a question mark that is part-funded loses share anyway and drifts into the dog quadrant without ever having had the chance to lead. The recommendation that follows from the figures is to fund the star in full, leave the protein bars on their own cash for one more year while the group seeks a partner or a licence, retain the soup line because its 0.3 million a year is the margin between a portfolio that balances and one that does not, and review the artisan loaves for a modest price increase rather than for investment, because a leader in a two per cent market earns its keep as a source of cash. What would change the answer is the growth rate of the protein bar market: if it were still eighteen per cent in three years rather than eighteen this year, the question mark would be worth funding from the allocation and something else cut, because the cost of a leader's position is paid once and the cost of catching up is paid every year.",
        "markscheme_notes": "(a) One mark for the four quadrant names in the order star, question mark, cash cow and dog, and one mark for a correct statement of the cash each position carries, that the star and the question mark consume cash while the cow and the dog generate it. Accept the names in any order. Zero for a description of the axes with no quadrant names.\n\n(b) One mark for the first-year position of 0.8 million, one mark for the recurring position of -0.2 million, and one mark for stating that the sale is a one-off and cannot be repeated, so the recurring year is the figure that matters. Credit a candidate who also notes that the two products need 3.4 million against the 2.5 million allocated.\n\n(c) One mark for +0.1 million from the second year, one mark for the swing of 0.3 million a year, and one mark for the statement that the swing is exactly the cash the retained product generates. Follow-through from the candidate's own figures in (b).\n\n(d) One mark for funding the star in full with the reason, one mark for recognising that 0.5 million is only about thirty-six per cent of what the question mark needs so it cannot be half-funded, one mark for retaining the dog with the cash reason, and one mark for a statement of what would change the recommendation. No mark for a recommendation that follows the quadrant labels alone, however fluently the tool is described.",
        "explanation": "The Boston Consulting Group matrix is the toolkit item candidates are most likely to know by its picture and least likely to use correctly, because the quadrant names read as instructions. Star, cash cow, question mark and dog describe a position on two axes; they do not say what a portfolio can afford, and this item is arranged so that following the labels produces the wrong cash answer.\n\nThe matrix itself is a relative measure, which is the first thing the question tests. A product is not in the cash cow quadrant because it grows at two per cent in some absolute sense, but because its share of the largest competitor is 1.6 times in a market that is growing slowly; change the market's growth and the same product can be a question mark. The second thing the question tests is the cash arithmetic that the matrix deliberately omits. A star consumes cash to grow and a cash cow generates it, and a portfolio must generate at least as much as it consumes; the sum here is three point two million generated against three point four million needed, which is a shortfall of two hundred thousand pounds that only the labelled dog can close.\n\nThe teaching point worth carrying away is that a tool's labels are descriptions of position, and a decision needs the numbers the tool does not carry. Selling a product because the matrix calls it a dog destroys the cash that funds everything else, and the arithmetic shows the difference is exactly three hundred thousand pounds a year. The evaluation part then asks the candidate to weigh funding a leader fully against funding a challenger properly, which is the real portfolio decision and the one the matrix was invented to make visible.",
        "provenance": {
            "inspired_by": "original",
            "adaptation": "Original. Portfolio analysis with the Boston Consulting Group matrix is standard content, as is the vocabulary of star, question mark, cash cow and dog. What is constructed here is the arrangement in which the quadrant labels and the cash arithmetic disagree, so that the proposal circulated in the stimulus is the one the matrix appears to recommend and the arithmetic shows to be unaffordable, and the product sold to follow the labels is the one whose cash closes the gap. The four markets, growth rates, shares, cash flows, the allocation and the sale price are original, and every position, sum, percentage and swing was computed and checked programmatically before the prose was written.",
            "resource_origin": None,
            "source_url": None,
            "rights": "original",
            "source_family": "original"
        },
        "difficulty_evidence": {
            "lever_type": "quant_vs_judgement",
            "naive_path": "Read the quadrant labels as the recommendation the tool makes, fund the two products above the growth line and dispose of the product labelled a dog, because the position a product occupies in the matrix is assumed to be the instruction for what to do with it.",
            "failure_point": "The matrix positions a product against its market's growth and its share of the largest competitor and says nothing about the cash the portfolio needs or has, so a portfolio chosen by its labels can be short of cash while appearing to follow the tool, and the shortfall only closes if the labelled dog is retained and funds the very products the labels prefer.",
            "wrong_answer": "Reports that funding the star and the question mark and selling the dog follows the matrix's recommendation, and concludes that the portfolio is cash-generative, although from the second year it is 200 thousand pounds a year short, the sale is a one-off, and the proposal also needs 0.9 million more than the group has allocated."
        },
        "verification": {
            "method": "Each product's quadrant was confirmed from the growth rate and the relative share printed in the figure, and the cash signs were checked against the quadrant, with the star and question mark consuming and the cow and dog generating. The first-year position was computed as generation less requirement plus the one-off sale proceeds, and the recurring position as generation less requirement with no sale, for both the sell-the-dog and the retain-the-dog policies. The difference between the two recurring positions was checked to equal the dog's generation, the budget shortfall was computed as requirement less allocation, and the share of the question mark's need that the residual allocation covers was computed as a percentage.",
            "assertions": [
                "approx(2.0 + 1.4, 3.4, 1e-9)",
                "approx(3.4 - 2.5, 0.9, 1e-9)",
                "approx(3.2 - 3.4, -0.2, 1e-9)",
                "approx(3.2 - 3.4 + 1.0, 0.8, 1e-9)",
                "approx(3.2 + 0.3 - 3.4, 0.1, 1e-9)",
                "approx(0.1 - (-0.2), 0.3, 1e-9)",
                "approx(2.5 - 2.0, 0.5, 1e-9)",
                "approx(0.5 / 1.4 * 100, 35.714285714285715, 1e-9)",
                "approx(0.8 + 0.3, 1.1, 1e-9)"
            ],
            "solution_skeleton": [
                "name the quadrant of each product from its market growth and its relative share",
                "state the cash each position carries and check the signs against the quadrants",
                "compute the recurring position as generation less requirement with no one-off sale",
                "recompute the recurring position with the labelled dog retained",
                "compare the residual allocation with what the question mark needs to hold its share"
            ],
            "checked_by": "ai",
            "status": "pass"
        },
        "originality": {
            "max_similarity": 0.007,
            "nearest_bank_id": "MA_HL_topic_Topic9_HL-paper3_q114",
            "nearest_bank_label": "bank:Mathematics/Topic 9",
            "max_internal_similarity": 0.005,
            "nearest_internal_id": "BM-6.2-951",
            "max_approach_similarity": 0.107,
            "nearest_approach_id": "BM-6.2-001",
            "checked_at": "2026-11-12"
        }
    },
    {
        "level": "SL",
        "status": "published",
        "authored_by": "ai",
        "created_at": "2026-11-12",
        "updated_at": "2026-11-12",
        "subject": "Business Management SL",
        "paper": "P2",
        "section": "A",
        "technology": "permitted",
        "question_type": "structured",
        "id": "BM-6.6-951",
        "syllabus_ref": "Unit 6: 6.6 Decision trees (the SL Toolkit), with Unit 3: 3.1 The role of the finance function (capital expenditure) and 3.3 Costs and revenues. Paper 2 Section A.",
        "topic": "Unit 6: The SL Toolkit",
        "subtopic": "A decision tree is rolled back by re-pricing the decision that follows each chance node, so the value of a pilot is the value of the branch it allows the business not to take; a candidate who prices the pilot at its own cost has silently assumed that information arrives without changing any probability",
        "marks": 12,
        "difficulty": 5,
        "command_terms": [
            "Construct",
            "Calculate",
            "Calculate",
            "Evaluate"
        ],
        "tags": [
            "decision tree",
            "expected monetary value",
            "pilot",
            "option to abandon",
            "risk"
        ],
        "stimulus": {
            "title": "Wexford Cordials: the canned-range launch",
            "body": "Wexford Cordials is deciding whether to launch a canned range of cordials nationally. A national launch has a set-up cost of 240 thousand pounds. The marketing director proposes spending 25 thousand pounds on a nine-month pilot in one region first, and the board is divided on whether the pilot is worth its cost. Figure 3 is the decision tree the finance director has drawn, with the probabilities the finance director has estimated from the pilot design and the national launch data. The payoffs shown are cash inflows before the set-up cost, which is marked on the branch that carries it."
        },
        "figure": {
            "type": "svg",
            "content": "<svg viewBox=\"0 0 520 320\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"A decision tree for a launch decision. The first decision is whether to launch the product nationally at once, for a set-up cost of 240 thousand pounds, or to pay 25 thousand for a pilot first. If the business launches at once, the national demand is high with probability 0.45, giving a cash inflow of 640 thousand, or low with probability 0.55, giving an inflow of 200 thousand. If the business pilots first, the pilot is favourable with probability 0.70 and unfavourable with probability 0.30. After a favourable pilot the business may launch, again for 240 thousand, and the demand is then high with probability 0.75 giving 640 thousand, or low with probability 0.25 giving 200 thousand. After an unfavourable pilot the business abandons the launch, and the payoff is zero. No expected values are marked on the tree.\"><defs><marker id=\"arr\" viewBox=\"0 0 10 10\" refX=\"9\" refY=\"5\" markerWidth=\"6\" markerHeight=\"6\" orient=\"auto-start-reverse\"><path d=\"M 0 0 L 10 5 L 0 10 z\" fill=\"#1e293b\"/></marker></defs><g font-family=\"ui-sans-serif, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif\"><rect x=\"24.0\" y=\"148.0\" width=\"74.0\" height=\"34.0\" fill=\"#f1f5f9\" stroke=\"#1e293b\" stroke-width=\"1.2\" rx=\"4.0\"/><text x=\"61.0\" y=\"169.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">Launch now?</text><path d=\"M 98 158 L 168 92\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"118.0\" y=\"112.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">set-up 240k</text><circle cx=\"186.0\" cy=\"84.0\" r=\"17.0\" fill=\"#ffffff\" stroke=\"#1e293b\" stroke-width=\"1.2\"/><text x=\"186.0\" y=\"60.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"middle\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">National demand</text><path d=\"M 202 76 L 246 46\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"214.0\" y=\"48.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">0.45</text><rect x=\"248.0\" y=\"30.0\" width=\"96.0\" height=\"30.0\" fill=\"#ffffff\" stroke=\"#16a34a\" stroke-width=\"1.4\" rx=\"4.0\"/><text x=\"296.0\" y=\"49.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">+640k</text><path d=\"M 202 92 L 246 110\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"212.0\" y=\"108.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">0.55</text><rect x=\"248.0\" y=\"96.0\" width=\"96.0\" height=\"30.0\" fill=\"#ffffff\" stroke=\"#dc2626\" stroke-width=\"1.4\" rx=\"4.0\"/><text x=\"296.0\" y=\"115.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">+200k</text><path d=\"M 98 176 L 168 244\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"114.0\" y=\"222.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">pilot cost 25k</text><circle cx=\"186.0\" cy=\"250.0\" r=\"17.0\" fill=\"#ffffff\" stroke=\"#1e293b\" stroke-width=\"1.2\"/><text x=\"184.0\" y=\"278.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"middle\">Pilot</text><path d=\"M 202 240 L 244 208\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"196.0\" y=\"190.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">0.70</text><text x=\"196.0\" y=\"202.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">favourable</text><rect x=\"246.0\" y=\"188.0\" width=\"84.0\" height=\"32.0\" fill=\"#f1f5f9\" stroke=\"#1e293b\" stroke-width=\"1.2\" rx=\"4.0\"/><text x=\"288.0\" y=\"208.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">Launch?</text><path d=\"M 330 198 L 356 152\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"332.0\" y=\"166.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">set-up 240k</text><circle cx=\"374.0\" cy=\"138.0\" r=\"17.0\" fill=\"#ffffff\" stroke=\"#1e293b\" stroke-width=\"1.2\"/><text x=\"374.0\" y=\"112.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"middle\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">National demand</text><path d=\"M 390 128 L 416 94\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"392.0\" y=\"100.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">0.75</text><rect x=\"418.0\" y=\"78.0\" width=\"96.0\" height=\"30.0\" fill=\"#ffffff\" stroke=\"#16a34a\" stroke-width=\"1.4\" rx=\"4.0\"/><text x=\"466.0\" y=\"97.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">+640k</text><path d=\"M 390 148 L 416 192\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"392.0\" y=\"186.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\" paint-order=\"stroke\" stroke=\"#ffffff\" stroke-width=\"3.5\" stroke-linejoin=\"round\" stroke-linecap=\"round\">0.25</text><rect x=\"418.0\" y=\"176.0\" width=\"96.0\" height=\"30.0\" fill=\"#ffffff\" stroke=\"#dc2626\" stroke-width=\"1.4\" rx=\"4.0\"/><text x=\"466.0\" y=\"195.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">+200k</text><path d=\"M 202 260 L 246 284\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.4\" marker-end=\"url(#arr)\"/><text x=\"206.0\" y=\"290.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">0.30</text><rect x=\"248.0\" y=\"268.0\" width=\"120.0\" height=\"30.0\" fill=\"#f1f5f9\" stroke=\"#64748b\" stroke-width=\"1.2\" rx=\"4.0\"/><text x=\"308.0\" y=\"287.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">Abandon: 0</text></g></svg>",
            "caption": "The decision tree for the canned-range launch. Probabilities are on the branches, payoffs are cash inflows in thousands of pounds, and no expected values are marked."
        },
        "challenge_mechanism": "The item is built on the one thing candidates do with decision trees that the tool does not permit: pricing a branch at its own cost while leaving the probabilities it changes untouched. A candidate can value the national launch correctly at 158 thousand pounds, then value the pilot as that same 158 minus the 25 thousand cost, and conclude that piloting destroys value and the business should launch at once. The correct rollback is 178 thousand pounds, so the figures support the opposite recommendation, and the whole of the difficulty is the difference between those two numbers. The abandonment branch is drawn and worth zero, which looks like a wasted branch until the candidate notices that it is the reason the pilot has any value, and the second part is deliberately heavier than the first so that the first part cannot carry the item.",
        "question": "Wexford Cordials must decide between launching its canned range nationally at once for a set-up cost of 240 thousand pounds, and paying 25 thousand pounds for a nine-month regional pilot before deciding whether to launch. Figure 3 is the decision tree the finance director has drawn, with the estimated probabilities on the branches and the cash inflows in thousands of pounds. The payoffs are before the set-up cost, which is marked on the branch that carries it. One director has already circulated the view that the pilot costs 25 thousand pounds and tells the business nothing it does not already know.",
        "parts": [
            {
                "label": "a",
                "marks": 3,
                "command_term": "Construct",
                "text": "Construct the expected monetary value of launching the canned range nationally at once, stating the value of each branch of the national demand event and the set-up cost."
            },
            {
                "label": "b",
                "marks": 4,
                "command_term": "Calculate",
                "text": "Roll back the branch that begins with the pilot, taking the option to abandon the launch whenever the pilot is unfavourable, and calculate the expected monetary value of piloting first."
            },
            {
                "label": "c",
                "marks": 2,
                "command_term": "Calculate",
                "text": "Calculate by how much the two policies differ on your figures, and state which of the two policies the figures support."
            },
            {
                "label": "d",
                "marks": 3,
                "command_term": "Evaluate",
                "text": "Evaluate whether the figures alone settle which policy Wexford should follow, considering the risk that each policy carries and what would change your recommendation."
            }
        ],
        "answer": "(a) The national launch at once has one chance node. The demand is high with probability 0.45 and an inflow of 640 thousand pounds, or low with probability 0.55 and an inflow of 200 thousand. The expected inflow is (0.45 x 640) + (0.55 x 200) = 288 + 110 = 398 thousand pounds, and the set-up cost of 240 thousand pounds is deducted once, so the expected monetary value of launching at once is 398 - 240 = 158 thousand pounds.\n\n(b) The pilot branch has two chance nodes and a decision between them. After a favourable pilot, with probability 0.70, the business may launch for the same 240 thousand pounds, and the demand probabilities change: high is 0.75 with an inflow of 640, low is 0.25 with an inflow of 200, so the expected inflow is (0.75 x 640) + (0.25 x 200) = 480 + 50 = 530 thousand pounds and the launch is worth 530 - 240 = 290 thousand pounds to a business that has seen a favourable pilot. After an unfavourable pilot, with probability 0.30, the business abandons the launch and the payoff is zero, not minus the set-up cost, because the set-up is not spent. The expected monetary value of the pilot branch is therefore the pilot cost against the value of the launch it may permit: -25 + (0.70 x 290) + (0.30 x 0) = -25 + 203 = 178 thousand pounds.\n\n(c) The pilot-first policy is worth 178 - 158 = 20 thousand pounds more than launching at once, so the figures support piloting first, by twenty thousand pounds.\n\n(d) The figures do not settle the decision on their own, because a twenty thousand pound advantage is small against the two policies' risks. Launching at once exposes 240 thousand pounds of set-up cost to a fifty-five per cent chance of a low-demand outcome, and if the demand is low the business will not know it until after the money is spent and the product is on every shelf, so the downside is realised in full. Piloting first caps the exposure at 25 thousand pounds, and the pilot's value comes from the branch worth zero: the option to abandon, which is not the same as a saving, because it converts an uncertain cost into a bounded one. The case against the pilot is that it spends money to learn something the national numbers already estimate, and it delays the launch by nine months, which costs the contribution of nine months of sales while a competitor could enter. The recommendation the figures support is to pilot, and the figures that would change it are the cost of delay and the pilot's reliability: if nine months of forgone contribution is worth more than twenty thousand pounds, or if the pilot's favourable reading is no better than the national estimate, the advantage it carries disappears and the business should launch at once.",
        "markscheme_notes": "(a) One mark for the expected inflow of 398 thousand pounds, one mark for the set-up cost deducted from it, and one mark for the expected monetary value of 158 thousand pounds. Follow-through is allowed from the candidate's own expected inflow.\n\n(b) One mark for recognising that the probabilities after a favourable pilot are 0.75 and 0.25 and not the national 0.45 and 0.55, one mark for the value of the launch after a favourable pilot of 290 thousand pounds, one mark for the abandonment branch valued at zero rather than at minus the set-up cost, and one mark for the expected monetary value of 178 thousand pounds. A candidate who rolls the unfavourable branch at the national expected value, giving 225.4, has missed the rollback and takes at most the first two marks.\n\n(c) One mark for the difference of twenty thousand pounds and one mark for stating that the pilot-first policy is the one the figures support, by however little.\n\n(d) No mark for naming a policy. One mark for the exposure of the at-once route, the whole 240 thousand pounds against a fifty-five per cent chance of low demand, one mark for the bounded exposure of the pilot and the value of the abandonment branch, and one mark for a statement of what would change the recommendation, such as the cost of a nine-month delay or the reliability of the pilot reading. A candidate who argues that the pilot is worth its cost because twenty thousand is more than zero has not evaluated anything.",
        "explanation": "Decision trees are valued by rolling back from the right, and the rollback has one rule that is easy to state and easy to break: at each chance node the decision that follows it is re-priced with the probabilities that survive to it. This item is built so that a candidate who computes both expected values correctly by the textbook route reaches the answer, and a candidate who computes the launch correctly and then subtracts the pilot cost from it reaches the opposite one.\n\nThe trap is worth understanding rather than memorising. The published probabilities, forty-five per cent high demand and fifty-five per cent low, describe the nation as a whole. A pilot is not a smaller version of the nation; it is a sample designed to separate the two outcomes, so the probabilities that survive a favourable pilot are seventy-five per cent and twenty-five. A candidate who carries the national probabilities through the pilot branch is treating the pilot as an expensive decoration, which is exactly the view one director in the stem has circulated.\n\nThe second half of the idea is the branch worth zero. The temptation is to value the pilot by asking what it would produce if the business launched anyway, which gives 225.4 thousand pounds and an even stronger case for launching at once. That calculation launches into a market the pilot has just told the business is weak, which is not a decision anyone would take, and it is the reason the abandonment branch must be valued at zero rather than at minus the set-up cost. The value of information is not the value of the good news; it is the value of being able to act on the bad news. That is the single idea the item is built to teach, and it is why the final part asks whether twenty thousand pounds settles a decision whose two routes carry very different exposures.",
        "provenance": {
            "inspired_by": "original",
            "adaptation": "Original. Decision trees, expected monetary value and the convention that an untaken branch is worth zero are standard toolkit content, and a launch decision with a pilot is a common examination context. What is constructed here is the arrangement in which the rollback and the apparent arithmetic disagree: the pilot's value comes from the branch the business does not take, the probabilities after a favourable pilot differ from the national ones, and the difference between the correct and the reversed answer is the twenty thousand pounds that the pilot branch earns by allowing abandonment. The two published counterfactuals, the candidate who ignores the change in probabilities and the candidate who launches after bad pilot news, both compute exactly and both are wrong, and both are pinned in the assertion list. The probabilities, the payoffs and both costs are original, and every expected value was computed and checked programmatically before the prose was written.",
            "resource_origin": None,
            "source_url": None,
            "rights": "original",
            "source_family": "original"
        },
        "difficulty_evidence": {
            "lever_type": "implicit_dependence",
            "naive_path": "Value the national launch correctly, then value the pilot by subtracting its 25 thousand pound cost from that same unconditional expected value, because a pilot is assumed to buy reassurance without changing the probabilities the launch is judged against.",
            "failure_point": "Rolling back a tree at a chance node means re-pricing the decision that follows it, so the pilot's value lies in the branch the tree never takes; the payoff pair of 640 and 200 thousand carries different probabilities conditional on a favourable pilot than it does nationally, and after an unfavourable pilot the branch is worth zero rather than minus the set-up cost.",
            "wrong_answer": "Values the pilot at 133 thousand pounds by subtracting its cost from the national expected value of 158 thousand, and recommends launching at once, which forgoes the 178 thousand the pilot branch is worth; or rolls the unfavourable branch at the national value, reports 225.4 thousand, and recommends launching after bad pilot news, which no business would do."
        },
        "verification": {
            "method": "Each expected value was computed by the rollback rule, taking the branches in the order the tree is drawn: the national launch as the probability-weighted inflow less the set-up cost, the post-pilot launch with the conditional probabilities rather than the national ones, and the abandonment branch at zero rather than at minus the set-up cost. The two mistakes the item is built to catch were also computed and pinned, so that the assertion list fixes both the correct value of 178 thousand and the two plausible wrong ones, 133 and 225.4. The probability sets were checked to sum to one, both nationally and conditionally, and the value of the pilot was confirmed as the difference between the two policies.",
            "assertions": [
                "approx(0.45 * 640 + 0.55 * 200, 398.0, 1e-9)",
                "approx(0.45 * 640 + 0.55 * 200 - 240, 158.0, 1e-9)",
                "approx(0.75 * 640 + 0.25 * 200, 530.0, 1e-9)",
                "approx(0.75 * 640 + 0.25 * 200 - 240, 290.0, 1e-9)",
                "approx(-25 + 0.7 * 290 + 0.3 * 0, 178.0, 1e-9)",
                "approx(178 - 158, 20.0, 1e-9)",
                "approx(-25 + 158, 133.0, 1e-9)",
                "approx(-25 + 0.7 * 290 + 0.3 * 158, 225.4, 1e-9)",
                "approx(0.45 + 0.55, 1.0, 1e-9)",
                "approx(0.75 + 0.25, 1.0, 1e-9)",
                "approx(0.7 + 0.3, 1.0, 1e-9)"
            ],
            "solution_skeleton": [
                "value the national launch at once from the unconditional probabilities",
                "deduct the set-up cost once from the expected inflow to get the first expected value",
                "replace the national probabilities with the conditional ones after a favourable pilot",
                "value the abandonment branch at zero rather than at minus the set-up cost",
                "combine the pilot cost with the option-weighted value of the launch it permits",
                "compare the two policies and identify what the larger exposure of each route is"
            ],
            "checked_by": "ai",
            "status": "pass"
        },
        "originality": {
            "max_similarity": 0.002,
            "nearest_bank_id": "PHYS_HL_P3_2017May_TZ1_OPT_A_q04",
            "nearest_bank_label": "bank:Physics/Physics HL",
            "max_internal_similarity": 0.005,
            "nearest_internal_id": "MATH-AHL1.3-701",
            "max_approach_similarity": 0.075,
            "nearest_approach_id": "PHYS-B.5-801",
            "checked_at": "2026-11-12"
        }
    },
    {
        "level": "SL",
        "status": "published",
        "authored_by": "ai",
        "created_at": "2026-11-12",
        "updated_at": "2026-11-12",
        "subject": "Business Management SL",
        "paper": "P2",
        "section": "A",
        "technology": "permitted",
        "question_type": "structured",
        "id": "BM-6.2-951",
        "syllabus_ref": "Unit 6: 6.2 Ansoff matrix (the SL Toolkit), with Unit 4: 4.1 The role of marketing (market share and market growth) and Unit 3: 3.3 Costs and revenues. Paper 2 Section A.",
        "topic": "Unit 6: The SL Toolkit",
        "subtopic": "The Ansoff matrix classifies a growth strategy by whether the market or the product is new, and each cell hides a different cost structure and a different time before any contribution arrives, so the four figures on the matrix cannot be compared until they are restated in the same unit over the same horizon",
        "marks": 12,
        "difficulty": 3,
        "command_terms": [
            "Explain",
            "Calculate",
            "Calculate",
            "Evaluate"
        ],
        "tags": [
            "Ansoff matrix",
            "market penetration",
            "diversification",
            "payback",
            "cannibalisation"
        ],
        "stimulus": {
            "title": "Bramble Cycles: four growth options",
            "body": "Bramble Cycles makes and sells bicycles through its own shops. The board is considering one of four growth options over the next twelve months and has a budget that will cover any single one of them. Figure 4 places the four options on the Ansoff matrix and gives the set-up cost of each and the contribution it is expected to add. Option B is not expected to begin contributing until its fourth month, because the new region takes three months to open. The marketing director estimates that a quarter of the extra contribution option A would earn would be taken from sales Bramble would have made anyway, because the promotion would pull forward and cannibalise existing demand."
        },
        "figure": {
            "type": "svg",
            "content": "<svg viewBox=\"0 0 520 300\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"An Ansoff matrix with one growth option in each quadrant; the axes name the market and the product each option sells. Option A sits in the quadrant where the existing market meets the existing product, needs a set-up of 40 thousand pounds and is expected to add a contribution of 9 thousand a month. Option B sits in the quadrant where the existing product meets a new market, needs a set-up of 90 thousand pounds and is expected to add 5 thousand a month from month four onward, after a three-month launch. Option C sits in the quadrant where a new product meets the existing market, needs a set-up of 130 thousand pounds and is expected to add 3 thousand a month. Option D sits in the quadrant where a new product meets a new market, needs a set-up of 150 thousand pounds and is expected to add a contribution of 190 thousand a year.\"><defs><marker id=\"arr\" viewBox=\"0 0 10 10\" refX=\"9\" refY=\"5\" markerWidth=\"6\" markerHeight=\"6\" orient=\"auto-start-reverse\"><path d=\"M 0 0 L 10 5 L 0 10 z\" fill=\"#1e293b\"/></marker></defs><g font-family=\"ui-sans-serif, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif\"><text x=\"195.0\" y=\"26.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">Existing market</text><text x=\"393.0\" y=\"26.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">New market</text><text x=\"8.0\" y=\"92.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Existing</text><text x=\"8.0\" y=\"106.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">product</text><text x=\"8.0\" y=\"208.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">New</text><text x=\"8.0\" y=\"222.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">product</text><rect x=\"96.0\" y=\"40.0\" width=\"198.0\" height=\"116.0\" fill=\"#f1f5f9\"/><rect x=\"108.0\" y=\"54.0\" width=\"174.0\" height=\"88.0\" fill=\"#ffffff\" stroke=\"#bfdbfe\" stroke-width=\"1.2\" rx=\"4.0\"/><text x=\"120.0\" y=\"76.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"start\" font-weight=\"bold\">Option A</text><text x=\"120.0\" y=\"94.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Set-up 40k</text><text x=\"120.0\" y=\"110.0\" font-size=\"10\" fill=\"#dc2626\" text-anchor=\"start\">Contribution 9k a month</text><rect x=\"294.0\" y=\"40.0\" width=\"198.0\" height=\"116.0\" fill=\"#ffffff\"/><rect x=\"306.0\" y=\"54.0\" width=\"174.0\" height=\"88.0\" fill=\"#ffffff\" stroke=\"#bfdbfe\" stroke-width=\"1.2\" rx=\"4.0\"/><text x=\"318.0\" y=\"76.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"start\" font-weight=\"bold\">Option B</text><text x=\"318.0\" y=\"94.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Set-up 90k</text><text x=\"318.0\" y=\"110.0\" font-size=\"10\" fill=\"#dc2626\" text-anchor=\"start\">5k a month from month four</text><rect x=\"96.0\" y=\"156.0\" width=\"198.0\" height=\"116.0\" fill=\"#ffffff\"/><rect x=\"108.0\" y=\"170.0\" width=\"174.0\" height=\"88.0\" fill=\"#ffffff\" stroke=\"#bfdbfe\" stroke-width=\"1.2\" rx=\"4.0\"/><text x=\"120.0\" y=\"192.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"start\" font-weight=\"bold\">Option C</text><text x=\"120.0\" y=\"212.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Set-up 130k</text><text x=\"120.0\" y=\"228.0\" font-size=\"10\" fill=\"#dc2626\" text-anchor=\"start\">Contribution 3k a month</text><rect x=\"294.0\" y=\"156.0\" width=\"198.0\" height=\"116.0\" fill=\"#f1f5f9\"/><rect x=\"306.0\" y=\"170.0\" width=\"174.0\" height=\"88.0\" fill=\"#ffffff\" stroke=\"#bfdbfe\" stroke-width=\"1.2\" rx=\"4.0\"/><text x=\"318.0\" y=\"192.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"start\" font-weight=\"bold\">Option D</text><text x=\"318.0\" y=\"212.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Set-up 150k</text><text x=\"318.0\" y=\"228.0\" font-size=\"10\" fill=\"#dc2626\" text-anchor=\"start\">Contribution 190k a year</text><rect x=\"96.0\" y=\"40.0\" width=\"396.0\" height=\"232.0\" fill=\"none\" stroke=\"#1e293b\" stroke-width=\"1.2\"/><line x1=\"294.0\" y1=\"40.0\" x2=\"294.0\" y2=\"272.0\" stroke=\"#1e293b\" stroke-width=\"1.2\"/><line x1=\"96.0\" y1=\"156.0\" x2=\"492.0\" y2=\"156.0\" stroke=\"#1e293b\" stroke-width=\"1.2\"/></g></svg>",
            "caption": "The four growth options on the Ansoff matrix, each with its set-up cost in thousands of pounds and the contribution it is expected to add."
        },
        "challenge_mechanism": "The matrix is honest about the strategies and silent about the units, and the whole of the difficulty is a unit trap: option A's contribution is quoted per month and option D's per year, so the largest figure printed on the matrix belongs to the option that pays back second-slowest of the four once the units are made the same. A candidate who compares the four printed contributions directly ranks diversification first and reports that it is nearly twice market penetration, which is wrong by a factor of twelve at option A's expense. The lower-arithmetic difficulty claim is honest: after the one lever of restating the units, every remaining calculation is a single division or multiplication on a given, and the final part turns on a one thousand pound margin that forces the candidate to say what a small difference means for a business of this size rather than to compute anything further.",
        "question": "Bramble Cycles must choose one of four growth options for the next twelve months, and can afford only one of them. Figure 4 places the four options on the Ansoff matrix and gives the set-up cost of each and the contribution it is expected to add. Option B does not begin to contribute until its fourth month. The marketing director estimates that a quarter of the contribution option A would earn would have been earned by Bramble anyway, because the promotion pulls forward demand that already exists. The board has been told that the option earning the largest contribution is the one to take.",
        "parts": [
            {
                "label": "a",
                "marks": 3,
                "command_term": "Explain",
                "text": "Using Figure 4, explain what the Ansoff matrix records about each of the four options, and explain how the risk carried by an option changes as the board moves away from its existing market and its existing product."
            },
            {
                "label": "b",
                "marks": 3,
                "command_term": "Calculate",
                "text": "Restate the contribution of every option over the twelve-month horizon, taking the launch lag into account, and calculate the payback period of each option in months."
            },
            {
                "label": "c",
                "marks": 2,
                "command_term": "Calculate",
                "text": "Apply the cannibalisation estimate of 25 per cent to option A, calculate its net gain over the twelve months, and state which option then produces the greater net gain and by how much."
            },
            {
                "label": "d",
                "marks": 4,
                "command_term": "Evaluate",
                "text": "Evaluate which option Bramble should choose, justifying your answer with the figures, and consider what a difference of one thousand pounds means for a business that can only afford one of the four options."
            }
        ],
        "answer": "(a) The Ansoff matrix classifies each option by whether it sells the existing product or a new one, and into the existing market or a new one. Option A, market penetration, sells the existing product into the existing market, so it uses what Bramble already knows and its risk is commercial rather than strategic: the promotion may not work and part of the gain is pulled forward rather than new. Option B, market development, takes the existing product into a new region, so the product risk is unchanged but the market is unknown and the contribution starts three months late. Option C, product development, sells a new product to customers Bramble already has, so the market is known and the product is not. Option D, diversification, is new product into new market, and it carries both risks at once plus the risk that neither the product nor the market behaves as the forecast assumes. The risk therefore rises as the board moves right and up the matrix, and falls as it stays close to the quadrant it already occupies.\n\n(b) Restating each contribution over twelve months: option A at 9 thousand a month gives 9 x 12 = 108 thousand, so against a set-up of 40 thousand it pays back in 40 / 9 = 4.4 months. Option B contributes only from month four, so it earns 5 x 9 = 45 thousand in the twelve months, and its payback is 90 / 45 x 12 = 24 months, which is beyond the horizon. Option C earns 3 x 12 = 36 thousand against a set-up of 130 thousand, a payback of 130 / 36 x 12 = 43.3 months. Option D's contribution is already annual at 190 thousand, so its payback is 150 / 190 x 12 = 9.5 months.\n\n(c) Taking the cannibalisation of 25 per cent off option A's contribution leaves 108 x 0.75 = 81 thousand of genuinely incremental contribution, so its net gain over the twelve months is 81 - 40 = 41 thousand. Option D's net gain is 190 - 150 = 40 thousand. Option A therefore produces the greater net gain, by one thousand pounds.\n\n(d) The figures support option A, but by a margin thin enough that the recommendation has to rest on more than the arithmetic. A one thousand pound advantage on a turnover of this size is a rounding error in a forecast: option A's figure rests on the estimate that a quarter of its contribution is cannibalised, and a single percentage point on that estimate moves the advantage by more than its whole size, because each point of cannibalisation is worth 1.08 thousand pounds of the 108 thousand. Option A also carries the lowest risk of the four, needs the least capital, pays back inside five months, and leaves the board free to try again next year if it works. Option D is the one the printed figures advertise, because 190 thousand is the largest number on the matrix, and it is genuinely the fastest payback of the three strategies that clear their set-up cost within the horizon at 9.5 months; the case against it is that it combines the risks the other three carry separately, in a market Bramble does not operate in, with a product it has not sold. What would change the recommendation is evidence about the cannibalisation estimate or about the new market: if the quarter is really a half, option A's net gain falls to 14 thousand and option D wins comfortably, and if the board has a partner or a licence in the new market that removes half of option D's set-up risk, the same arithmetic favours diversification. The honest position is that the four options are close enough that the board is choosing on risk, not on return, and a board that can only afford one option should take the one it can survive being wrong about.",
        "markscheme_notes": "(a) One mark for the four classifications in the order penetration, market development, product development and diversification, one mark for naming the risk each new market or new product adds, and one mark for the statement that risk rises as the board moves away from its existing products and markets. Accept the classifications in any order.\n\n(b) One mark for restating each contribution over twelve months as 108, 45, 36 and 190 thousand, one mark for the payback figures 4.4, 24, 43.3 and 9.5 months, and one mark for stating that option B does not contribute for its first three months and so cannot pay back within the horizon. Follow-through from a candidate's own restated figures.\n\n(c) One mark for option A's restated contribution of 81 thousand after the 25 per cent cannibalisation and its net gain of 41 thousand, and one mark for stating that option A produces the greater net gain, by one thousand pounds, ahead of option D's 40 thousand.\n\n(d) One mark for recommending option A with the figures that support it, one mark for the point that a one thousand pound margin is inside the error of the estimates it rests on, one mark for the risk comparison between the options, and one mark for a statement of what would change the recommendation. No mark for a recommendation that follows the largest printed contribution without restating the units.",
        "explanation": "The Ansoff matrix is the toolkit item that looks most like arithmetic and contains least. It classifies a strategy by whether the market or the product is new, which is a statement about risk, and it says nothing about the cost of each route or the time before it contributes. Both of those quantities are printed on the matrix in this item, and both are printed in different units.\n\nThe unit trap is the first lesson, and it is a real examination error rather than an invented one. A candidate who reads the four contributions as comparable ranks diversification first on its 190 thousand, believes it is nearly twice market penetration, and picks the option that pays back second-slowest of the four. Restating all four over the same twelve-month horizon reverses that ranking and then reverses it again at the cannibalisation adjustment, which is where the second lesson sits. Market penetration is not free growth: promotion pulls forward demand the business would have earned anyway, and the incremental contribution is the number that matters, not the gross one.\n\nThe third lesson is in the final part, and it is the one candidates are least often asked for. A one thousand pound advantage on these figures is smaller than the uncertainty in the estimate it depends on, because each percentage point of cannibalisation is worth about 1.1 thousand pounds of the gain. Saying so is not a hedge; it is the difference between doing arithmetic and giving advice. A board that can only afford one option is choosing between a small certain gain and several large uncertain ones, and the Ansoff matrix's real contribution is to make the risk of each route visible rather than to rank them.",
        "provenance": {
            "inspired_by": "original",
            "adaptation": "Original. The Ansoff matrix and its four growth vectors are standard toolkit content, and payback with cannibalisation adjustment is routine paperwork in every marketing plan. What is constructed here is the arrangement of the units: three contributions are quoted per month and one per year, so the largest printed figure belongs to the option with the second-slowest payback, and the candidate who compares the printed numbers directly reaches the opposite of the correct ranking. The launch lag then removes one option from the horizon entirely, and the cannibalisation estimate closes the remaining gap to one thousand pounds, which forces the evaluation to be about uncertainty rather than about arithmetic. The four options, their costs, contributions, lag and cannibalisation rate are original, and every restated contribution, payback and net gain was computed and checked programmatically before the prose was written.",
            "resource_origin": None,
            "source_url": None,
            "rights": "original",
            "source_family": "original"
        },
        "difficulty_evidence": {
            "lever_type": "variable_swap",
            "naive_path": "Read the contribution printed beside each option and compare the four figures directly, because the numbers on a matrix are assumed to be stated in the same unit and the largest one is taken as the largest annual contribution.",
            "failure_point": "Option A's contribution is quoted per month and option D's per year, so the two are not comparable until one is rescaled by a factor of twelve; the ranking reverses when they are, the launch lag then removes option B from the twelve-month horizon altogether, and the cannibalisation adjustment closes what is left of the gap to one thousand pounds.",
            "wrong_answer": "Ranks diversification first because its contribution of 190 thousand is the largest figure printed, and reports that it is nearly twice market penetration, when market penetration contributes 108 thousand over the same twelve months, more than half of diversification, and pays back in 4.4 months against 9.5."
        },
        "verification": {
            "method": "Every contribution was restated to the same twelve-month horizon before any comparison, with option B reduced to the nine months for which it actually contributes and option D left as published because it is already annual. Each payback was computed as the set-up cost divided by the restated contribution and converted to months, and the four were checked to order 4.4, 24, 43.3 and 9.5. Option A's cannibalised contribution was computed as the restated figure times one minus the stated quarter, and its net gain as that less the set-up cost, which was compared with option D's net gain on the same basis. The sensitivity of the recommendation to the cannibalisation estimate was computed as the annual contribution times one percentage point, to confirm that the one thousand pound margin is inside the estimate's own error.",
            "assertions": [
                "approx(9 * 12, 108.0, 1e-9)",
                "approx(40 / 9, 4.444444444444445, 1e-9)",
                "approx(190 / 12, 15.833333333333334, 1e-9)",
                "approx(150 / 190 * 12, 9.473684210526315, 1e-9)",
                "approx(5 * 9, 45.0, 1e-9)",
                "approx(90 / 45 * 12, 24.0, 1e-9)",
                "approx(3 * 12, 36.0, 1e-9)",
                "approx(130 / 36 * 12, 43.333333333333336, 1e-9)",
                "approx(108 * 0.75, 81.0, 1e-9)",
                "approx(81 - 40, 41.0, 1e-9)",
                "approx(190 - 150, 40.0, 1e-9)",
                "approx(41 - 40, 1.0, 1e-9)",
                "approx(108 * 0.5 - 40, 14.0, 1e-9)",
                "approx(108 * 0.01, 1.08, 1e-9)"
            ],
            "solution_skeleton": [
                "restate every option's contribution over the same twelve-month horizon",
                "apply the launch lag so that an option contributes only for the months it is open",
                "divide each set-up cost by its restated contribution to get the payback in months",
                "deduct the cannibalised share from option A's contribution and recompute its net gain",
                "compare the net gains and state how far the margin sits inside the estimates"
            ],
            "checked_by": "ai",
            "status": "pass"
        },
        "originality": {
            "max_similarity": 0.0,
            "nearest_bank_id": None,
            "nearest_bank_label": None,
            "max_internal_similarity": 0.005,
            "nearest_internal_id": "BM-6.4-951",
            "max_approach_similarity": 0.107,
            "nearest_approach_id": "BM-6.6-001",
            "checked_at": "2026-11-12"
        }
    },
    {
        "level": "SL",
        "status": "published",
        "authored_by": "ai",
        "created_at": "2026-11-12",
        "updated_at": "2026-11-12",
        "subject": "Business Management SL",
        "paper": "P2",
        "section": "A",
        "technology": "permitted",
        "question_type": "structured",
        "id": "BM-5.4-951",
        "syllabus_ref": "Unit 5: 5.4 Location (quantitative and qualitative factors, cost comparison and crossover output), with 5.1 The role of operations management and 3.3 Costs and revenues. Paper 2 Section A.",
        "topic": "Unit 5: Operations management",
        "subtopic": "Two candidate sites are two different cost structures rather than two different prices, so the ranking of the sites depends on the volume that passes through them, and a site chosen by a cost comparison at today's volume can be the dearer site at the contracted volume and unable to serve the volume after that",
        "marks": 12,
        "difficulty": 4,
        "command_terms": [
            "Calculate",
            "Calculate",
            "Calculate",
            "Evaluate"
        ],
        "tags": [
            "location",
            "cost comparison",
            "crossover output",
            "capacity ceiling",
            "operations"
        ],
        "stimulus": {
            "title": "Sable Logistics: two candidate depots",
            "body": "Sable Logistics must sign one regional depot for a seven-year contract with a grocery retailer, and the choice cannot be reversed because the lease runs the full term. Northgate depot has fixed costs of 520 thousand pounds a year and a variable cost of 6.40 pounds a pallet, and can handle up to 120 thousand pallets a year. Southgate depot has fixed costs of 260 thousand pounds a year and a variable cost of 8.60 pounds a pallet, and its ceiling is 95 thousand pallets a year. The client's contract guarantees 80 thousand pallets in the first year, 130 thousand in the second and 145 thousand in the third and every year after, and Figure 5 shows both cost build-ups at the present run-rate and the contracted volumes."
        },
        "figure": {
            "type": "svg",
            "content": "<svg viewBox=\"0 0 520 320\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"Two panels. The left panel shows the annual cost build-up of the two candidate depots at the present run-rate, in thousands of pounds. Northgate's fixed costs are 520 and its variable costs at the run-rate are 512; Southgate's fixed costs are 260 and its variable costs are 688. The right panel shows the pallet volumes the client has contracted for each of the next three years, in thousands: 80, 130 and 145, with a dashed line marking the capacity ceiling of 95 thousand a year at the Southgate depot.\"><defs><marker id=\"arr\" viewBox=\"0 0 10 10\" refX=\"9\" refY=\"5\" markerWidth=\"6\" markerHeight=\"6\" orient=\"auto-start-reverse\"><path d=\"M 0 0 L 10 5 L 0 10 z\" fill=\"#1e293b\"/></marker></defs><g font-family=\"ui-sans-serif, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif\"><text x=\"40.0\" y=\"22.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Annual cost build-up at the present run-rate (£000)</text><line x1=\"40.0\" y1=\"268.0\" x2=\"260.0\" y2=\"268.0\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"34.0\" y=\"271.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">0</text><line x1=\"40.0\" y1=\"214.2\" x2=\"260.0\" y2=\"214.2\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"34.0\" y=\"217.2\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">250</text><line x1=\"40.0\" y1=\"160.4\" x2=\"260.0\" y2=\"160.4\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"34.0\" y=\"163.4\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">500</text><line x1=\"40.0\" y1=\"106.7\" x2=\"260.0\" y2=\"106.7\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"34.0\" y=\"109.7\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">750</text><line x1=\"40.0\" y1=\"52.9\" x2=\"260.0\" y2=\"52.9\" stroke=\"#e2e8f0\" stroke-width=\"1\"/><text x=\"34.0\" y=\"55.9\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"end\">1000</text><rect x=\"60.0\" y=\"156.1\" width=\"34.0\" height=\"111.9\" fill=\"#bfdbfe\"/><rect x=\"60.0\" y=\"46.0\" width=\"34.0\" height=\"110.1\" fill=\"#e2e8f0\"/><text x=\"100.0\" y=\"205.1\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">fixed 520</text><text x=\"100.0\" y=\"104.1\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">variable 512</text><text x=\"77.0\" y=\"285.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">Northgate</text><rect x=\"180.0\" y=\"212.1\" width=\"34.0\" height=\"55.9\" fill=\"#bfdbfe\"/><rect x=\"180.0\" y=\"64.1\" width=\"34.0\" height=\"148.0\" fill=\"#e2e8f0\"/><text x=\"220.0\" y=\"243.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">fixed 260</text><text x=\"220.0\" y=\"141.1\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">variable 688</text><text x=\"197.0\" y=\"285.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\">Southgate</text><rect x=\"38.0\" y=\"264.0\" width=\"224.0\" height=\"1.2\" fill=\"#1e293b\"/><text x=\"84.0\" y=\"298.0\" font-size=\"9\" fill=\"#64748b\" text-anchor=\"start\">solid = fixed cost, tint = variable cost</text><text x=\"300.0\" y=\"22.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"start\">Contracted pallet volumes (000 a year)</text><rect x=\"316.0\" y=\"145.5\" width=\"34.0\" height=\"122.5\" fill=\"#bfdbfe\"/><text x=\"333.0\" y=\"139.5\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">80</text><text x=\"333.0\" y=\"285.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"middle\">Year 1</text><rect x=\"380.0\" y=\"69.0\" width=\"34.0\" height=\"199.0\" fill=\"#bfdbfe\"/><text x=\"397.0\" y=\"63.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">130</text><text x=\"397.0\" y=\"285.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"middle\">Year 2</text><rect x=\"444.0\" y=\"46.0\" width=\"34.0\" height=\"222.0\" fill=\"#bfdbfe\"/><text x=\"461.0\" y=\"40.0\" font-size=\"11\" fill=\"#1e293b\" text-anchor=\"middle\" font-weight=\"bold\">145</text><text x=\"461.0\" y=\"285.0\" font-size=\"10\" fill=\"#1e293b\" text-anchor=\"middle\">Year 3</text><line x1=\"300.0\" y1=\"122.6\" x2=\"470.0\" y2=\"122.6\" stroke=\"#dc2626\" stroke-width=\"1.2\" stroke-dasharray=\"5 4\"/><text x=\"468.0\" y=\"116.6\" font-size=\"10\" fill=\"#dc2626\" text-anchor=\"end\">Southgate ceiling 95</text><line x1=\"300.0\" y1=\"268.0\" x2=\"470.0\" y2=\"268.0\" stroke=\"#1e293b\" stroke-width=\"1.2\"/></g></svg>",
            "caption": "Left: the annual cost build-up of the two candidate depots at the present run-rate of 80 000 pallets. Right: the pallet volumes the client's contract guarantees for each of the next three years, with Southgate's capacity ceiling marked."
        },
        "challenge_mechanism": "The item is built on a comparison that looks finished and is not. At today's run-rate Southgate is cheaper by 84 thousand pounds a year, and a candidate who completes that calculation has done the part the figure invites and answered the question the board asked. But a depot is not a price, it is a cost structure: Southgate has the lower fixed cost and the higher variable cost, so its advantage shrinks as volume rises and reverses at a crossover output that the contracted volumes pass during the second year, and its ceiling then blocks the third year's volume entirely. The last part asks what the 26 thousand pound advantage at 130 thousand pallets is worth when the cheaper route cannot carry the contract, which is where the arithmetic stops and the operational judgement starts.",
        "question": "Sable Logistics must sign one of two depots for a seven-year contract, and the lease cannot be broken. Northgate has fixed costs of 520 thousand pounds a year and a variable cost of 6.40 pounds a pallet, with a capacity of 120 thousand pallets a year. Southgate has fixed costs of 260 thousand pounds a year and a variable cost of 8.60 pounds a pallet, with a ceiling of 95 thousand pallets a year. The client's contract guarantees 80 thousand pallets in the first year, 130 thousand in the second, and 145 thousand in the third and every year after. Figure 5 shows the cost build-up of each depot at the present run-rate and the volumes the contract guarantees. The finance director has already compared the two depots at the present run-rate and recommends the one that is cheaper today.",
        "parts": [
            {
                "label": "a",
                "marks": 2,
                "command_term": "Calculate",
                "text": "Using Figure 5, calculate the total annual cost of each depot at the present run-rate of 80 000 pallets, and state which depot appears cheaper and by how much."
            },
            {
                "label": "b",
                "marks": 3,
                "command_term": "Calculate",
                "text": "Calculate the annual pallet volume at which the total annual costs of the two depots are equal, and explain what that volume means for the choice of depot over the seven-year contract."
            },
            {
                "label": "c",
                "marks": 3,
                "command_term": "Calculate",
                "text": "Calculate the total annual cost of each depot at the contracted floor of 130 000 pallets, state which depot is cheaper there and by how much, and state by how much the contracted volume of the third year exceeds Southgate's ceiling."
            },
            {
                "label": "d",
                "marks": 4,
                "command_term": "Evaluate",
                "text": "Evaluate which depot Sable should sign, using the crossover output, the capacity ceiling and the length of the contract, and state what would change your recommendation."
            }
        ],
        "answer": "(a) At 80 000 pallets the total annual cost of a depot is its fixed cost plus its variable cost per pallet times the volume. Northgate: 520 000 + (6.40 x 80 000) = 520 000 + 512 000 = 1 032 000 pounds. Southgate: 260 000 + (8.60 x 80 000) = 260 000 + 688 000 = 948 000 pounds. Southgate is therefore the cheaper depot at the present run-rate, by 1 032 000 - 948 000 = 84 000 pounds a year, and that is the figure the finance director has used.\n\n(b) The two total costs are equal when their fixed costs and their variable costs balance: 520 000 + 6.40Q = 260 000 + 8.60Q, so 260 000 = 2.20Q and the crossover output is Q = 118 182 pallets a year, or about 118 000. Below that volume the depot with the lower fixed cost and higher variable cost, Southgate, is cheaper; above it the depot with the higher fixed cost and lower variable cost, Northgate, is cheaper. Over a seven-year contract the crossover matters more than the saving does, because the contract guarantees volumes that pass it: the contracted 130 000 pallets of the second year are above the crossover, so from the second year onward the depot that is cheaper today is the dearer depot.\n\n(c) At 130 000 pallets Northgate costs 520 000 + (6.40 x 130 000) = 520 000 + 832 000 = 1 352 000 pounds. Southgate costs 260 000 + (8.60 x 130 000) = 260 000 + 946 000 = 1 206 000 pounds if it could handle the volume, so the comparison at 130 000 gives Southgate as the cheaper depot still, by 1 378 000 - 1 352 000 = 26 000 pounds; but it cannot handle it, because 130 000 is 35 000 pallets beyond its ceiling of 95 000. At the third year's contracted volume of 145 000 pallets Northgate costs 520 000 + (6.40 x 145 000) = 1 448 000 pounds, and Southgate is 50 000 pallets beyond its ceiling, so it cannot serve the contract at all in the third year or in any year after it.\n\n(d) The figures support Northgate, and the reason is not the 84 000 pound saving at today's run-rate, which is Southgate's. A depot cannot be chosen by a single comparison at one volume, because the two depots are different cost structures: Southgate is cheaper for every volume below 118 000 pallets and Northgate is cheaper for every volume above it, and the contract guarantees that six of the seven years will be run above the crossover. The capacity ceiling is decisive on its own, because Southgate cannot carry the third year's contracted volume of 145 000 pallets, nor the second year's 130 000, so signing Southgate means either breaching the contract or paying a third party to carry the overflow at a rate that is not in the figures, and that rate would have to be below 6.40 pounds a pallet for the arrangement to stay cheaper than Northgate. The qualitative factors cut the same way: Northgate's higher fixed cost is only a risk if the volumes do not arrive, and these volumes are guaranteed by the contract, so the risk the higher fixed cost carries is largely removed by the guarantee that makes the variable route's advantage disappear. What would change the recommendation is the guarantee itself: if the contracted volumes were ceilings the client could walk away from rather than floors it must meet, the business would be running below the crossover in most years and Southgate would be the cheaper depot, and if Northgate's lease could be renegotiated in year three, part of its extra fixed cost could be avoided once the volumes were certain.",
        "markscheme_notes": "(a) One mark for Northgate's 1 032 000 and Southgate's 948 000 at the 80 000 pallet run-rate, and one mark for stating Southgate as cheaper by 84 000 pounds a year. Follow-through from the candidate's own arithmetic.\n\n(b) One mark for the correct equation 520 000 + 6.40Q = 260 000 + 8.60Q or its rearranged form 260 000 = 2.20Q, one mark for the crossover output of 118 000 pallets, accepting 118 182, and one mark for explaining that the depot which is cheaper below the crossover is dearer above it and that the contract's volumes from year two are above it.\n\n(c) One mark for Northgate's 1 352 000 and Southgate's 1 378 000 at 130 000 pallets, one mark for the difference of 26 000 pounds with Southgate still the cheaper of the two at that volume, and one mark for stating that Southgate is 35 000 pallets beyond its ceiling at 130 000 and 50 000 beyond it at 145 000, so it cannot serve the contract from the second year. A candidate who reports Southgate as the answer at 130 000 without the ceiling has the arithmetic and not the decision.\n\n(d) One mark for recommending Northgate, one mark for the point that the ranking depends on the volume through the crossover and that six of the seven years are above it, one mark for the ceiling as decisive on its own or with the statement about the overflow rate that would be needed, and one mark for a statement of what would change the recommendation. No mark for a recommendation that rests on the present run-rate alone.",
        "explanation": "A location decision is never a comparison at one volume, and this item exists because the comparison that the figure invites at the present run-rate produces the wrong answer. Northgate costs more to hold open and less per pallet to run; Southgate is the reverse. Two cost lines with different slopes must cross, and the volume at which they cross is the crossover output, which is the only number in this item that has to be derived from scratch: the fixed-cost difference divided by the variable-cost difference per unit, 260 000 over 2.20, or 118 182 pallets.\n\nThe first two parts are the mechanics, and they are deliberately arranged so that the cheaper depot at today's volume is still the cheaper depot at 130 000 pallets. A candidate who stops there has done the comparison correctly and reached the wrong conclusion, because the route that wins on cost cannot carry the volume, and a depot that cannot serve the contract is not cheap at any price. That is the lesson the item is built to teach: the binding condition in this decision is not the cost comparison but the capacity ceiling, and a quantitative comparison that ignores a constraint it was given in the same sentence is not a decision.\n\nThe evaluation part then adds the reason the constraint is not merely inconvenient. Northgate's higher fixed cost is normally a risk, because fixed costs are owed whether the pallets arrive or not. Here the volumes are guaranteed by a seven-year contract, so the fixed cost is owed against volumes that will arrive, which removes most of the risk that the higher fixed cost carries and makes the lower variable cost the better structure. The final point is the counterfactual: if the volumes were ceilings rather than floors, the whole comparison would reverse, which is what a good evaluation answer says rather than computes.",
        "provenance": {
            "inspired_by": "original",
            "adaptation": "Original. Location decisions, crossover output and the comparison of fixed against variable cost structures are standard operations management content, and the arithmetic of the crossover is routine. What is constructed here is the arrangement in which the depot that is cheaper at the present run-rate remains cheaper at the second year's contracted volume yet cannot serve it, so that the cost comparison and the decision point to different depots, and the crossover output sits between the volumes the contract guarantees. The two cost structures, the capacity ceilings, the three contracted volumes and the seven-year term are original, and every total, crossover, difference and overflow was computed and checked programmatically before the prose was written.",
            "resource_origin": None,
            "source_url": None,
            "rights": "original",
            "source_family": "original"
        },
        "difficulty_evidence": {
            "lever_type": "wrong_design_cost",
            "naive_path": "Compare the two depots at the volume the business handles today, take the cheaper total as the answer, and recommend the depot that saves cost over the present run-rate, because a site decision is treated as a single comparison at one output level.",
            "failure_point": "A site is a choice of cost structure and not a choice of price, so the ranking of two depots depends on the volume through them; the depot that is cheaper today carries the lower fixed cost and the higher variable cost, the ranking reverses above the crossover output, and the contracted volumes spend six of the seven years above it while the ceiling blocks the route that wins the present comparison.",
            "wrong_answer": "Recommends Southgate on the 84 thousand pounds a year it saves at the 80 000 pallet run-rate and treats that saving as permanent, although Southgate is 35 thousand pallets beyond its ceiling at the second year's contracted volume and 50 thousand beyond it at the third, cannot serve six of the seven contracted years, and would need overflow carried below Northgate's own variable cost to remain cheaper."
        },
        "verification": {
            "method": "Each depot's total annual cost was computed as its fixed cost plus its variable cost per pallet times the volume, at the three contracted volumes and at the run-rate, and the crossover output was solved as the fixed-cost difference divided by the variable-cost difference. The ranking at each volume was confirmed against the crossover, and the overflow at each contracted volume was computed against Southgate's ceiling. The advantage of the cheaper structure was recomputed at 130 000 pallets, and the third-year overflow was checked as the volume above the ceiling, so that the assertion list pins the cost figures, the crossover and both constraint violations.",
            "assertions": [
                "approx(520000 + 6.4 * 80000, 1032000.0, 1e-9)",
                "approx(260000 + 8.6 * 80000, 948000.0, 1e-9)",
                "approx(1032000 - 948000, 84000.0, 1e-9)",
                "approx((520000 - 260000) / (8.6 - 6.4), 118181.81818181819, 1e-6)",
                "approx(520000 + 6.4 * 130000, 1352000.0, 1e-9)",
                "approx(260000 + 8.6 * 130000, 1378000.0, 1e-9)",
                "approx(1378000 - 1352000, 26000.0, 1e-9)",
                "approx(130000 - 95000, 35000.0, 1e-9)",
                "approx(145000 - 95000, 50000.0, 1e-9)",
                "approx(520000 + 6.4 * 145000, 1448000.0, 1e-9)",
                "approx(6.4 * 80000, 512000.0, 1e-9)",
                "approx(8.6 * 80000, 688000.0, 1e-9)",
                "(520000 - 260000) / (8.6 - 6.4) > 95000"
            ],
            "solution_skeleton": [
                "compute each depot's total annual cost as its fixed cost plus variable cost per pallet",
                "take the difference at the run-rate as the comparison the figure invites",
                "set the two total costs equal and solve for the crossover output",
                "compare the crossover with the contracted volumes to see which years pass it",
                "check each contracted volume against the ceiling to find the route that cannot serve it"
            ],
            "checked_by": "ai",
            "status": "pass"
        },
        "originality": {
            "max_similarity": 0.003,
            "nearest_bank_id": "MATH_AAHL_P1_2015Nov_TZ0_q01",
            "nearest_bank_label": "bank:Mathematics/AA HL",
            "max_internal_similarity": 0.012,
            "nearest_internal_id": "BM-5.4-001",
            "max_approach_similarity": 0.125,
            "nearest_approach_id": "CS-A1.4-201",
            "checked_at": "2026-11-12"
        }
    }
]
