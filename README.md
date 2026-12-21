# Who Locks the Door? Digital Safety Gap Explorer

An interactive Streamlit app on education gaps in mobile phone protection across 74 low- and
middle-income economies, built on the World Bank **Global Findex 2025** data.

Where the mobile phone is also the bank account, a screen lock guards the money behind it. The app
lets anyone explore who locks their phone, who can change that lock without help, and who is
targeted by scams, by education level and by economy.

It accompanies the working paper *Who Locks the Door? Education Gaps in Mobile Phone Protection
across 74 Economies* by Prajwal Chand (work in progress, 2026).

## What's inside

| Page | What it shows |
| --- | --- |
| 100 doors | 100 adults as 100 doors: how many lock their phone, primary vs tertiary (or secondary) education |
| Guess first | Guess the share for your economy, then reveal the real answer |
| Country explorer | Locking, PIN self-efficacy and scam exposure by education for any of the 74 economies, against the all-economy average |
| World map | Choropleth of lock rates, the education gap, self-efficacy, scam exposure or internet use |
| Rankings | Dumbbell chart of the locking gap in every economy, filterable by region |
| Access or skills? | How much of each education gap disappears when people have the same internet use, account and smartphone, plus eight robustness checks |
| Internet and the gap | Economy-level education slopes against internet use, with the two-step regression line |
| The scam paradox | Educated adults are targeted more often but do not send money more often |
| About & cite | Data, method, limits and how to cite |

Choose an economy once in the sidebar and every page follows it (Nepal is the default).

## Run it on your computer

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

## Put it online (free, Streamlit Community Cloud)

1. Push this folder to a public GitHub repository.
2. Go to https://share.streamlit.io, sign in with GitHub and click **Create app**.
3. Pick the repository and branch, set **Main file path** to `app.py`, and under **Advanced
   settings** choose Python 3.12.
4. Click **Deploy**. You get a public link such as `https://<your-app-name>.streamlit.app`.

## Repository layout

```
app.py                      the Streamlit app
requirements.txt            pinned packages
.streamlit/config.toml      colours and theme
data/                       aggregated results only (no microdata)
  economy_rates.csv         weighted rates by economy, outcome and education, with sample sizes
  economy_profile.csv       internet, account and smartphone shares; lock rates by education group
  overall_rates.csv         rates for all 74 economies together
  ames.csv                  average marginal effects from the logit models (Models 1 and 2)
  economy_slopes.csv        education slope in each economy (two-step analysis, stage 1)
  twostep_lines.csv         stage-2 meta-regression lines
  robustness.csv            the gap under eight alternative specifications
scripts/build_app_data.py   rebuilds the CSV files from the microdata
```

## Data and method

- **Source:** World Bank (2025). *The Global Findex Database 2025*. Ref. WLD_2024_FINDEX_v02_M,
  doi:[10.48529/bk9n-8r43](https://doi.org/10.48529/bk9n-8r43). Free to download from the
  [World Bank Microdata Library](https://microdata.worldbank.org/catalog/7860).
- **Only aggregated results are in this repository.** The individual microdata are not
  redistributed. To rebuild the CSV files, download the microdata, run the analysis pipeline's
  `step1_prepare.py` to create `analysis.pkl`, then run
  `python scripts/build_app_data.py <analysis-folder> data`.
- **Rates** are survey-weighted, with weights rescaled to a mean of one within each economy.
  Numbers based on fewer than 50 people are marked with an asterisk.
- **Gaps** are average marginal effects from survey-weighted logit models with economy fixed effects
  and controls for gender, age, income, work status and rural residence, estimated with a
  Newton–Raphson routine and checked against statsmodels; standard errors are clustered by economy.
- **Limits:** cross-sectional data (associations, not causal effects) and self-reported answers.

## Cite

> Chand, P. (2026). *Who Locks the Door? Digital Safety Gap Explorer* [Interactive web app].
> Data: World Bank Global Findex Database 2025.
