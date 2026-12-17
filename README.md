# When does the income gap widen?

**John Bernard Conteh** · R, ggplot2, Quarto, Python and Streamlit
# England Income Explorer

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://england-income-explorer.streamlit.app/)

Among adults with a bachelor's degree in a modified England household sample, the difference in median annual income was **£50 at ages 18–24** and **£24,000 at 35–44**. The dashboard lets readers explore whether the same pattern holds at other education levels.

[Read the Quarto source](income.qmd) · [Streamlit source](app.py) · [Grouped evidence](data/summary.csv)

Open `index.html` locally for a standalone reading copy. It combines the Quarto narrative with Python charts. The Quarto version uses ggplot2.

## Results at a glance

| Population | People | Female median | Male median | Difference |
|---|---:|---:|---:|---:|
| Adults with recorded income | 20,089 | £28,060 | £13,600 | £14,460 |
| Adults with positive income | 18,180 | £30,000 | £16,800 | £13,200 |

The highest medians occur at ages 45–54, while the largest age-band difference occurs at 55–64. The female median exceeds the male median in all 29 age-by-education comparisons meeting the minimum group size. This finding depends on the coding in the course brief. It describes annual income in the teaching file and cannot establish national pay patterns or causes.

## Run locally

Use Python 3.12 from the project root.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# On macOS or Linux use source .venv/bin/activate instead
python -m pip install -r requirements.txt
python test_app.py
python -m streamlit run app.py
```

Choose Interactive Explorer. Try Education with age set to 18–24, then 35–44. Switch to Positive only to explore how the definition of income affects the results. The top metrics always describe all adults in the chosen scope.

## Publish

1. Extract the ZIP. Create a GitHub repository named `england-income-explorer`. Upload the contents of this folder at the repository root. Keep the data folder intact. Check that the only CSV is `data/summary.csv`.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create an app from the repository. Select your branch, set the entry point to `app.py` and choose Python 3.12. Deploy and add the resulting URL to the repository description.
3. Optionally enable GitHub Pages from the root of the same branch to serve `index.html`.

## Reproduce the analysis

Install R, Quarto and the R packages tidyverse, scales and knitr. Run `quarto render income.qmd` from the root. The default route uses grouped data. For an independent computation in R, put the authorised original file at `datasets/data.csv` locally before rendering. To rebuild the public summaries with Python, run `python prepare.py datasets/data.csv`. To regenerate the reading copy, install matplotlib and markdown2 and run `python preview.py`. The prose and tests refer to this specific snapshot. Review both before changing datasets.

The grouped file contains overlapping summaries by scope, age, education and their intersections. Never add counts across levels. Each median and quartile was calculated directly from individual records. Comparisons with fewer than 30 people in either group are withheld. The threshold is a reporting choice, not a statistical test or disclosure guarantee.

## Source and boundaries

University of Wolverhampton, 7CS034 Data Science, modified 2021 England household teaching sample. The brief defines INC as annual income in pounds and Female = 0 as yes. The other binary category is displayed as male. Household and person identifiers jointly identify records. Observations within a household may be related. No survey weights or causal assumptions were used.

This is a portfolio redevelopment of coursework. The original microdata, assessment brief and student number are excluded. Confirm permission to publish derived summaries before making the repository public.

