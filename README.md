# 🧪 A/B Test Decision Engine

An interactive dashboard that turns A/B test evidence into a shipping decision —
with proper statistical rigor (power analysis, confidence intervals, effect size).

**🔗 Live demo:** ab-test-decision-engine-belearodkkdo4dcxs7vktq

## Problem

Product teams run experiments constantly, but "p < 0.05" alone doesn't tell you
whether to ship. This tool answers the real question: *given the observed data,
should we roll this out, stop it, or gather more data?*

## Data

**Cookie Cats** mobile game experiment (Kaggle): 90,189 players randomly assigned
to a gate at level 30 (control) or level 40 (treatment). Metrics: 1-day and 7-day
retention.

## Approach

- Two-proportion z-test for significance
- 95% confidence interval for the absolute lift
- Power analysis (required sample size for a 5% relative MDE at 80% power)
- Decision logic:
  - **Ship** only if p < 0.05 *and* the CI is entirely above zero
  - **Stop** if p < 0.05 *and* the CI is entirely below zero
  - Otherwise **need more data**

## Results (Cookie Cats)

| Metric | Control | Treatment | Lift (rel) | p-value | 95% CI | Decision |
|--------|---------|-----------|-----------|---------|--------|----------|
| retention_1 | 44.82% | 44.23% | −1.3% | 0.074 | (−1.24%, +0.06%) | ⏳ Need more data |
| retention_7 | 19.02% | 18.20% | −4.3% | **0.0016** | (−1.33%, −0.31%) | 🛑 Stop |

**Key insight**: moving the gate from level 30 to 40 looks harmless on 1-day
retention but *significantly hurts* 7-day retention — the metric that matters for
long-term revenue. A naive "p > 0.05, ship it" reading of retention_1 would have
been wrong.

## Features

- **Three input modes** with prominent sidebar buttons:
  - 📊 Cookie Cats dataset (real experiment)
  - ✏️ Manual input (sliders for any A/B test)
  - 📁 Upload CSV (your own experiment data)
- Live statistical evidence: z-stat, p-value, CI, relative lift
- Color-coded decision card
- Power check: flags underpowered experiments so "not significant" isn't misread

### Upload CSV format

Either one row per user:
```csv
group,converted
control,1
treatment,0

Tech Stack
Python · pandas · statsmodels · Streamlit

Run locally
pip install -r requirements.txt
streamlit run app.py
