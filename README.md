<img src="banner.svg" alt="Data Analyst AI Agent" width="100%">

<a href="https://data-analyst-ai-agent-28.streamlit.app/">
  <img src="https://readme-typing-svg.demolab.com?font=Georgia&weight=700&size=24&duration=2500&pause=1200&color=2DD4BF&width=600&height=45&lines=%E2%96%B6+Open+the+Live+Demo;Run+the+AI+Agent+Now" alt="Open the Live Demo">
</a>

## Overview

An LLM agent that answers plain-English questions about a CSV file with a table, a chart and a short summary.

**Demo question:** should the first gate in Cookie Cats move from level 30 to 40?

## Live Demo

- [Open the app](https://data-analyst-ai-agent-28.streamlit.app/)
- [Tableau dashboard](https://public.tableau.com/app/profile/kugan.j/viz/CookieCats_AB_Test/Dashboard2)
- [Agent code](app.py)

## Key Results

| Metric | gate_30 | gate_40 | p-value |
|---|---|---|---|
| Day 1 retention | 44.82% | 44.23% | 0.076 |
| Day 7 retention | 19.02% | 18.20% | **0.0016** |

> **Decision: keep the gate at level 30.**

## How the Agent Works

```mermaid
flowchart LR
  Q[Question] --> L[LLM makes a plan]
  L --> P[pandas calculates]
  P --> C[Table and chart]
  C --> S[LLM summary]
```

The LLM only plans and explains. pandas does every calculation.

## Dataset

| Item | Details |
|---|---|
| Source | Cookie Cats A/B test (Kaggle) |
| Rows | 90,189 users |
| Columns | userid, version, sum_gamerounds, retention_1, retention_7 |
| Quality checks | 0 duplicate users, 0 missing values |

## Limitations

- Handles one metric, one grouping and one filter per question.
- The group split (44,700 vs 45,489) differs from 50:50 (p ≈ 0.009), so assignment should be checked.
- LLM answers can be wrong; verify important numbers.

## Run Locally

```bash
pip install -r requirements.txt
# .streamlit/secrets.toml: GEMINI_API_KEY = "your-key"
streamlit run app.py
```

## Author

**Kugan J**  
Data Analyst | SQL · Power BI · Excel · Python  
[LinkedIn](https://linkedin.com/in/kugan-j) · [Portfolio](https://kugan-29.github.io/portfolio)
