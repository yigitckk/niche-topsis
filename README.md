# Choosing a freelance niche with TOPSIS (and where weighted sums lie)

**Headline:** on ten freelance niches scored from my own dated research notes, *drawing → structured ERP data* is the only niche that stays in the top 3 under almost any weighting (94% of 20,000 random weight vectors; 88% near my career-heavy weights). The niche that wins at my own weights, a DXF quoting tool, wins by 0.031 in TOPSIS closeness, is #1 in only 50% of nearby weight draws, and loses #1 to the weighted sum, VIKOR and PROMETHEE II, which all pick the drawing-data niche. The plain sum of scores in my 4 Dec note ranked the quoting tool first by one point. One day later, new evidence (a $250 fixed-price job with 50+ proposals, eight tools at $19–425 a month) removed that lead.

**Write-up:** <https://yigitc.tech/blog/choosing-a-freelance-niche-with-topsis> · **Interactive demo:** <https://yigitc.tech/demos/topsis-niche/>

## Who this is for

- **Me first.** This is a real decision with a deadline: which freelance line to put my limited evening hours into this winter. The inputs are my own notes, not a toy dataset.
- **Anyone hiring for decision support** (operations research, forward-deployed and solutions roles) who wants to see MCDM applied with honest sensitivity analysis rather than a single ranked list.
- **Not** a market study. MCDM structures judgement. It doesn't create data, and every score here is a judgement read off a note.

## Result (`python run.py`)

TOPSIS closeness (1 = ideal) under three weight profiles:

| rank | equal weights | career-heavy (owner-like) | cash-heavy |
|---:|---|---|---|
| 1 | Drawing → ERP data 0.744 | DXF quoting tool 0.773 | Invoice/PO → ERP 0.748 |
| 2 | Invoice/PO → ERP 0.695 | Drawing → ERP data 0.742 | Drawing → ERP data 0.745 |
| 3 | DXF quoting tool 0.627 | Material & quote audit 0.734 | Catalog/feed ops 0.690 |
| 4 | Material & quote audit 0.580 | Invoice/PO → ERP 0.701 | Agency subcontracting 0.630 |
| 5 | LLM eval suites 0.572 | LLM eval suites 0.685 | LLM eval suites 0.552 |
| 10 | Listing images 0.301 | Listing images 0.192 | Material & quote audit 0.319 |

- **#1 by method.** Equal weights: all four methods pick drawing → data. Career-heavy: TOPSIS picks the quoting tool; weighted sum, VIKOR and PROMETHEE II pick drawing → data, and VIKOR's acceptable-advantage test fails (its compromise set is {drawing → data, quoting tool, audit}). Cash-heavy: TOPSIS picks invoice/PO by 0.003; the other three pick drawing → data.
- **TOPSIS vs weighted sum.** Over random weights they disagree on #1 in **20%** of draws (uniform), **23%** near the career-heavy profile and **35%** near the cash-heavy profile.
- **Rank acceptability** (20,000 Dirichlet draws, % ranked #1 / top 3):

| niche | any weights | near career-heavy | any weights + scores ±1 |
|---|---:|---:|---:|
| Drawing → ERP data | 47 / 94 | 28 / 88 | 40 / 78 |
| Invoice/PO → ERP | 17 / 73 | 2 / 36 | 21 / 62 |
| DXF quoting tool | 17 / 48 | 50 / 85 | 16 / 49 |
| Material & quote audit | 9 / 37 | 17 / 63 | 13 / 43 |
| LLM eval suites | 3 / 14 | 4 / 27 | 5 / 25 |
| Catalog/feed ops | 5 / 20 | 0 / 0 | 4 / 21 |
| Agency subcontracting | 2 / 12 | 0 / 0 | 1 / 11 |
| Sign mockups, listing images, generic SMB automation | 0 / ≤2 | 0 / 0 | ≤1 / ≤4 |

- **Stability of the career-heavy #1 (quoting tool).** Moving one weight at a time (others rescaled), it stays #1 only while speed is 4–17%, margin ≤ 15%, competition ≤ 13%, evidence ≤ 27% and career ≥ 24%. Past most of those edges the drawing-data niche takes over.
- **Rank reversal.** TOPSIS's vector normalisation depends on which alternatives are in the set. Under the career-heavy weights, removing the quoting tool *or* the LLM-eval niche swaps drawing → data and the audit. Under cash-heavy weights, removing generic SMB automation reorders sign mockups against two other niches. Adding the two held-back offers (parametric DXF generator, reorder dashboard) caused no reversals. 13 add/remove checks per profile.
- **Unknown cell.** The audit's price is undocumented (scored 3, the midpoint). Sweeping it 1–5 moves the audit between #2 and #5 under career-heavy weights; it never changes #1.

Figures in `figures/`, all numbers in `results/summary.json`, full console report in `results/run_log.txt`.

## Method

- **Matrix:** 10 alternatives × 7 criteria (`niche/data.py`). Each cell has a score, a source key and a one-line reason; `results/evidence.csv` lists all 84 cells, including two held-back alternatives.
  - Sources: T = cash-offer scan 2026-12-04 (8 offers already scored 1–5 on speed, margin, evidence, asset fit, career), N = niche falsification 2026-12-05, P = service menu 2026-12-03, H02 = sign-pricing lab report 2026-10-29.
  - Where N contradicts T (the quoting tool's margin), the later evidence wins and the cell says so. `vintage_dec4_quote` in the summary re-runs with the 12-04 values.
  - *Learning value* uses a counted rule: 1 + the number of skill gaps from N's gap table (discovery, LLM eval, ERP integration, OR on a real cost function, React, before/after case) that the work forces.
- **Weights:** equal; career-heavy (career 30%, fit 15%, learning 15%, the rest 10%); cash-heavy (speed 30%, margin 20%, evidence 20%, competition 10%, fit 10%, career 5%, learning 5%).
- **TOPSIS:** vector normalisation, competition treated as a cost criterion.
- **Comparison methods:** weighted sum on the fixed 1–5 scale, VIKOR (v = 0.5, with the acceptable-advantage and acceptable-stability checks), and PROMETHEE II (V-shape preference, p = 2 scale points).
- **Sensitivity:**
  - Dirichlet weight sampling, both uniform (α = 1) and concentrated around a profile (α = 30·w), giving rank acceptability (P(#1), P(top 3)).
  - The same with ±1 score noise (each cell −1 / +1 with probability 25% each).
  - One-at-a-time stability intervals for the #1.
  - Rank reversal: remove each alternative and add the held-back ones.
- **Browser demo:** `demo/index.html` (built by `build_demo.py`) runs the same TOPSIS and Monte Carlo in JavaScript. `node validate.mjs` extracts the engine from the HTML and checks it against Python: scores match to < 1e-6 (the reference is rounded to 6 decimals), and Monte-Carlo acceptability agrees within 2 standard errors at worst (46/46 checks).

## Usage

```bash
pip install -r requirements.txt
python run.py          # ~3 s: results/, figures/
python build_demo.py   # demo/index.html with the data inlined
node validate.mjs      # JS engine vs Python reference
```

## Limits

- **The scores are judgements, mostly by one person and from one week of desk research.** Several rest on listing counts, prices and forum threads, not on paid conversions. Nothing in this repo adds data; it only shows how much the conclusion depends on the weights and on ±1 errors in the scores.
- **Criteria are not independent.** Career compounding and learning value overlap, and so do asset fit and speed. Overlap double-counts whatever they share.
- **Ordinal 1–5 scores treated as interval data.** TOPSIS, the weighted sum and VIKOR all assume a 4→5 step is worth as much as a 1→2 step. PROMETHEE's V-shape softens this, but it doesn't remove it.
- **The weight profiles are mine, not elicited** with a formal method (AHP, swing weights). The Monte-Carlo runs exist because of this.
- **Rank reversal is a property of TOPSIS with vector normalisation**, and it shows up here: adding or removing a niche can swap two others.
- **Speed to first cash is a forecast.** Nobody has paid for any of these lines yet. The first real signal (proposals → interviews → paid pilots) should replace these scores within weeks.

## What's next

- Re-score after four weeks of proposal and interview data. Speed and evidence become measured, not read off listings.
- If the decision holds, the drawing-data and quoting-tool lines share one engine (PDF/DXF parsing + accuracy report). The sensible plan is to start where the method-robust choice and cash overlap (drawing → data), and use its accuracy reports as evidence for the quoting/audit line.

## License

MIT — see [LICENSE](LICENSE).
