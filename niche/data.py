"""Decision matrix: freelance niches x criteria, scored 1-5 from documented notes.

Every cell carries a source key and a one-line reason. Nothing here is a new
measurement: the scores are judgments read off research notes written on
2026-10-29, 2026-12-03, 2026-12-04 and 2026-12-05 (see SOURCES).

Scales (all 1-5):
  speed     speed to first cash        5 = paid within ~1-3 weeks, 1 = > 6 weeks / free pilots first
  margin    margin after AI            5 = high ticket, agents do most of the work; 1 = $35-100 commodity
  evidence  demand evidence strength   5 = many live, paid listings with budgets; 1 = none
  compet    competition intensity      COST criterion: 5 = crowded / price floor visible, 1 = almost empty
  fit       asset fit                  5 = existing pipeline/portfolio does most of it
  career    career compounding         5 = directly builds the applied-AI / OR evidence file
  learning  learning value             1 + number of skill gaps (G1-G6 below) the work forces him to close

Skill gaps for `learning` (from the gap table in N, section 2):
  G1 discovery / customer workshop   G2 LLM evaluation      G3 ERP/MES integration
  G4 OR modelling on a real cost function (quoting algorithms, solvers)
  G5 React / web front end           G6 anonymised before/after case on a real shop's production data
"""

SOURCES = {
    "T": "Nakit_Firsat_Taramasi_2026-12-04.md — buyer-first cash-offer scan; 8 kept offers scored "
         "1-5 on speed (H), margin (M), evidence (K), asset fit (V), career (B); killed list in section 2",
    "N": "Nis_Konumlanma_Endustriyel_AI_2026-12-05.md — niche falsification: cheap-tools gap falsified, "
         "recommended bet = measured material & quote audit (section 7); skill-gap table (section 2)",
    "P": "Nakit_Akisi_Plani_2026-12-03.md — earlier service menu: sign mockups $45/$120/$280, "
         "listing image sets $60/$150/$300, room renders; 17 cold emails sent, channel stalled",
    "H02": "Lab report H02 2026-10-29 — sign mockup / shop-drawing pricing, 12 price points, median ~$191-195, "
           "Fiverr floor $15-40",
    "R": "Sovereign_Asimetri_Rubrik_ve_Degerlendirme_Araci.md — 1-5 rubric, veto rule: any dimension <=1.5 eliminates",
}

CRITERIA = [
    # key, label, kind
    ("speed", "Speed to first cash", "benefit"),
    ("margin", "Margin after AI", "benefit"),
    ("evidence", "Demand evidence", "benefit"),
    ("compet", "Competition intensity", "cost"),
    ("fit", "Asset fit", "benefit"),
    ("career", "Career compounding (AI/OR)", "benefit"),
    ("learning", "Learning value", "benefit"),
]

# (score, source, reason)
ALTERNATIVES = {
    "sign3d": {
        "label": "3D sign mockups + DXF",
        "short": "Sign mockups",
        "speed": (4, "P", "portfolio ready (5 sign projects); Upwork 1-4 wk, Fiverr 2-6 wk"),
        "margin": (2, "P/H02", "own menu $45/$120/$280; Fiverr floor $15-40; Blender work is manual hours"),
        "evidence": (3, "H02/P", "12 market price points (median ~$195/sheet) but 17 own cold emails, no paid reply logged"),
        "compet": (4, "H02", "Fiverr gigs from $15-100; marketplace sign design $20-150"),
        "fit": (5, "P", "5 sign projects on site, Blender rig, DXF pipeline"),
        "career": (1, "N", "touches none of the applied-AI / OR role requirements in N section 2"),
        "learning": (1, "N", "closes 0 of gaps G1-G6"),
    },
    "etsyimg": {
        "label": "Etsy/Amazon listing image sets",
        "short": "Listing images",
        "speed": (4, "P", "13-image product gallery ready; same Upwork/Fiverr channels"),
        "margin": (2, "P/T", "own menu $60/$150/$300; T section 0: listing labour collapsed ($75 for 500 products)"),
        "evidence": (2, "T", "no paid listing found for image sets; bulk listing work on T's killed list"),
        "compet": (4, "T", "Etsy SEO catalogues $15/$35/$65 (T killed list)"),
        "fit": (4, "P", "existing listing gallery + render pipeline"),
        "career": (1, "N", "not on the applied-AI / OR path"),
        "learning": (1, "N", "closes 0 of gaps G1-G6"),
    },
    "drawx": {
        "label": "Drawing → structured data (accuracy report)",
        "short": "Drawing → ERP data",
        "speed": (4, "T", "T #1 H=4; first dollar 1-3 weeks"),
        "margin": (4, "T", "T #1 M=4; pilot $150 → setup $600-1,800 → $1.5-4/drawing"),
        "evidence": (4, "T", "T #1 K=4; ongoing 30 h/wk listing, client spent $37K, 83 hires"),
        "compet": (2, "T", "T #1: one direct competitor catalogue ($100/$300/$600), 'rakip var ama tek tük'"),
        "fit": (5, "T", "T #1 V=5; drawing reading + DXF/PDF pipeline exists"),
        "career": (4, "T", "T #1 B=4"),
        "learning": (3, "N", "G2 accuracy eval + G3 ERP import format"),
    },
    "invoice": {
        "label": "Supplier invoice/PO → ERP",
        "short": "Invoice/PO → ERP",
        "speed": (4, "T", "T #2 H=4; first dollar 1-3 weeks"),
        "margin": (4, "T", "T #2 M=4; $450 / $1,200 / $2,800 + $150-400/mo"),
        "evidence": (5, "T", "T #2 K=5; highest listing volume, NetSuite distributor, $1,000 and $500 fixed jobs"),
        "compet": (3, "T", "header-only is commodity (Docparser $39-159/mo, Fiverr $35-90); line-item + PO match less so"),
        "fit": (3, "T", "T #2 V=3"),
        "career": (4, "T", "T #2 B=4"),
        "learning": (3, "N", "G2 accuracy eval + G3 ERP push"),
    },
    "quote": {
        "label": "DXF quoting tool for laser/sign shops",
        "short": "DXF quoting tool",
        "speed": (3, "T", "T #3 H=3; first dollar 3-6 weeks, first delivery 15-40 h"),
        "margin": (3, "N", "T #3 gave M=5; N section 3: the exact target buyer pays $250 fixed [55]; tools $20-425/mo"),
        "evidence": (4, "T/N", "T #3 K=4; laser-shop listing + r/Machinists threads; N confirms buyers exist"),
        "compet": (5, "N", ">=8 tools at $19-425/mo + free Deepnest/Nestbolt; the $250 listing drew 50+ proposals"),
        "fit": (5, "T", "T #3 V=5; DXF pipeline, nesting, sign-shop knowledge"),
        "career": (5, "T", "T #3 B=5"),
        "learning": (4, "N", "G4 cost-model calibration + G5 web app + G6 deviation vs 10 past quotes"),
    },
    "audit": {
        "label": "Measured material & quote audit",
        "short": "Material & quote audit",
        "speed": (1, "N", "N section 7: first 5 shops free; first paid offer planned for week 8 (late Jan)"),
        "margin": (3, "N", "price deliberately not set ('no invented number'); scored at scale midpoint"),
        "evidence": (2, "N", "one expert-tier listing with 'beat real production' test [56] + forum pains; no buyer has paid; nesting pain partly falsified"),
        "compet": (2, "N", "expert tier is sparse; tools sell software, not measured audits"),
        "fit": (5, "N", "own nesting study [103]: 109 real faces, 4 sheets → 2"),
        "career": (5, "N", "N section 0/7: FDE/OR evidence file + FCT NOVA research data"),
        "learning": (4, "N", "G1 discovery interviews + G4 OR on shop cost function + G6 before/after case"),
    },
    "evals": {
        "label": "LLM eval suites for AI startups",
        "short": "LLM eval suites",
        "speed": (3, "T", "T #6 H=3"),
        "margin": (4, "T", "T #6 M=4; $450 / $1,100 / $2,500"),
        "evidence": (3, "T", "T #6 K=3; $450 eval-set listing, Reddit 'vibe check' threads; some US-only"),
        "compet": (3, "T", "Fiverr from €28.68 / $263.75; free tiers of Langfuse/Braintrust"),
        "fit": (3, "T", "T #6 V=3"),
        "career": (5, "T", "T #6 B=5, 'strongest career compounding'"),
        "learning": (2, "N", "G2 LLM evaluation"),
    },
    "agency": {
        "label": "White-label subcontracting for AI agencies",
        "short": "Agency subcontracting",
        "speed": (5, "T", "T #7 H=5; no selling, 1-3 weeks"),
        "margin": (2, "T", "T #7 M=2; $15-45/h"),
        "evidence": (5, "T", "T #7 K=5; four live agency listings (FR, AU, UK, US)"),
        "compet": (4, "T", "T #7: 50+ proposals, fast replies expected"),
        "fit": (3, "T", "T #7 V=3"),
        "career": (2, "T", "T #7 B=2, 'no brand accumulates'"),
        "learning": (1, "N", "closes 0 of gaps G1-G6"),
    },
    "smb": {
        "label": "Generic SMB automation (n8n/Make)",
        "short": "Generic SMB automation",
        "speed": (4, "T", "T section 0: many fixed-price jobs posted weekly"),
        "margin": (1, "T", "T section 0: $100 fixed for 150-200 invoices/month; Fiverr from $35"),
        "evidence": (5, "T", "T section 0: ai-automation ~2,096 open jobs, n8n ~408"),
        "compet": (5, "T", "T section 0: 598 Fiverr services from $35; killed in T section 2"),
        "fit": (3, "T", "same n8n build skills as T #7 (V=3)"),
        "career": (2, "T", "same work as T #7 (B=2)"),
        "learning": (1, "N", "closes 0 of gaps G1-G6"),
    },
    "feed": {
        "label": "E-commerce catalog & AI-shopping feed ops",
        "short": "Catalog/feed ops",
        "speed": (4, "T", "T #5 H=4"),
        "margin": (5, "T", "T #5 M=5; $250 audit / $900 / $2,400, ~90% agent work"),
        "evidence": (3, "T", "T #5 K=3; $1,300 and $4,000 listings, but 'GEO' payoff unproven (weak signal)"),
        "compet": (3, "T", "feed tools $64-239/mo, AI description apps $15-19/mo; $4,000 job drew 50+ proposals"),
        "fit": (3, "T", "T #5 V=3"),
        "career": (3, "T", "T #5 B=3"),
        "learning": (1, "N", "closes 0 of gaps G1-G6"),
    },
}

# Two documented offers held back for the rank-reversal "add an alternative" test.
EXTRA = {
    "param": {
        "label": "Parametric product family → DXF generator",
        "short": "Parametric DXF generator",
        "speed": (2, "T", "T #4 H=2; 4-8 weeks, realistic from January"),
        "margin": (5, "T", "T #4 M=5; $1,500 / $3,500 / $7,000"),
        "evidence": (3, "T", "T #4 K=3"),
        "compet": (3, "T", "CAD + Python intersection sparse, but the vanity listing drew 50+ proposals"),
        "fit": (5, "T", "T #4 V=5"),
        "career": (4, "T", "T #4 B=4"),
        "learning": (2, "N", "G5 web form tier"),
    },
    "reorder": {
        "label": "Reorder / purchasing dashboard",
        "short": "Reorder dashboard",
        "speed": (3, "T", "T #8 H=3"),
        "margin": (2, "T", "T #8 M=2; catalogue floor $50-450"),
        "evidence": (3, "T", "T #8 K=3"),
        "compet": (4, "T", "catalogues $50/$150/$350 and 50+ proposals"),
        "fit": (4, "T", "T #8 V=4"),
        "career": (3, "T", "T #8 B=3"),
        "learning": (1, "N", "'simple, no AI model'; closes 0 gaps"),
    },
}

# The quoting tool as scored on 2026-12-04, before the 12-05 note falsified the
# "cheap tools gap". Used to show how much one evidence update moves the result.
QUOTE_DEC4 = {"margin": 5, "compet": 3}

WEIGHT_PROFILES = {
    "equal": {k: 1 / 7 for k, _, _ in CRITERIA},
    "career-heavy (owner-like)": {"speed": .10, "margin": .10, "evidence": .10, "compet": .10,
                                  "fit": .15, "career": .30, "learning": .15},
    "cash-heavy": {"speed": .30, "margin": .20, "evidence": .20, "compet": .10,
                   "fit": .10, "career": .05, "learning": .05},
}


def matrix(alts=None, include_extra=()):
    """Return (ids, labels, X[n,m], kinds) for the chosen alternatives."""
    import numpy as np
    pool = dict(ALTERNATIVES)
    for k in include_extra:
        pool[k] = EXTRA[k]
    ids = list(alts) if alts is not None else list(pool)
    X = np.array([[pool[a][c][0] for c, _, _ in CRITERIA] for a in ids], dtype=float)
    kinds = np.array([1 if kind == "benefit" else -1 for _, _, kind in CRITERIA])
    labels = [pool[a]["label"] for a in ids]
    return ids, labels, X, kinds
