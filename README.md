# Signal | Customer churn analysis and prediction

**If a telecom provider can contact just 10% of its accounts, which customers should it prioritize for a retention pilot?**

In a held-out sample of 1,409 accounts, the 141 highest logistic regression scores included **104 of the 374 churners**. That gives the team **73.8% precision** and **2.78× the expected yield of random selection**. The trade-off is that 270 churners fall outside this contact budget.

**[Open the interactive dashboard](https://ak-dev70.github.io/Signal-Telco-Churn/)** · [Business case](docs/CASE_STUDY.md) · [Executed notebook](analysis/Churn_Analysis.ipynb) · [Data and methods](docs/METHODS.md) · [Windows instructions](START_HERE.txt) · [Interview guide](docs/INTERVIEW_GUIDE.md)

![Churn rates by contract type and tenure band](outputs/figures/segments.png)

## What the data show

| Measure | Result | Interpretation |
|---|---:|---|
| Accounts | 7,043 | Each ID occurs once in IBM’s fictional sample |
| Churn | 1,869 (26.54%) | Customers who left in the last month |
| Churners’ monthly charges | $139,130.85 | Sum of their monthly bills, 30.5% of all charges |
| Early month-to-month churn | 55.2% | 780 of 1,413 accounts with 0–6 months of tenure |
| Risk-weighted bills in the top decile | $8,397.60 | Estimated monthly exposure for 141 test accounts |

USD is an illustrative unit. The CSV does not specify currency. No exchange-rate conversion was applied. Monthly charges are a billing proxy. The data contain no observed retention campaign or realized savings.

## Model comparison

Stratified train, validation and test samples contain 4,225, 1,409 and 1,409 accounts respectively. Each classifier uses its own validation F1 cutoff. Ranking performance on validation determined the selection before scoring the test set.

| Model | Validation ROC-AUC | Test ROC-AUC | Test AP | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Constant probability | 0.5000 | 0.5000 | 0.265 | 26.5% | 100% | 0.420 |
| **Logistic regression** | **0.8359** | **0.8417** | 0.633 | 54.4% | 70.6% | 0.615 |
| Random forest | 0.8357 | 0.8372 | 0.639 | 54.7% | 72.5% | 0.624 |

The two validation AUCs are close. Random forest scores a little higher on test F1 and average precision (AP). Logistic regression powers both the contact ranking and the offline scorer.

![Test ROC and coverage curves](outputs/figures/performance.png)

## Explore locally

Download and extract the project. Open **Dashboard.html** directly in Edge, Chrome or Firefox. No server, account or Python environment is needed for this step. If a code-hosting site displays the HTML source, download the file first. Explore all five tabs, change the outreach budget and try a fictional customer.

On Windows with Python 3.12, double-click **Run_Windows.cmd** to rebuild the analysis and run the checks. For a manual install, use a virtual environment. On macOS or Linux run the following from the repository root.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python pipeline.py
python -m unittest discover -s tests -v
python score.py examples/profiles.csv
```

If the raw CSV is absent, the pipeline retrieves it from IBM and checks its SHA-256 before parsing. Python dependencies require internet access on first install. The laptop bundle includes the CSV. The optional JavaScript check runs with Node 22 or newer via `node tests/dashboard.cjs`. The notebook can be viewed on GitHub or rerun with an IPython kernel in VS Code.

## How the project fits together

| Path | Purpose |
|---|---|
| [src/data.py](src/data.py) | Verify the IBM file, validate inputs, clean charges and construct analysis fields |
| [src/explore.py](src/explore.py) | Numeric profile, correlations, group rates, Wilson intervals and hypothesis tests |
| [src/model.py](src/model.py) | Split, preprocess, compare models, rank test accounts and export logistic weights |
| [src/plots.py](src/plots.py) | Generate four figures with Matplotlib and Seaborn |
| [pipeline.py](pipeline.py) | Rebuild the offline dashboard from [its template](web/template.html) and the analysis |
| [outputs](outputs) | Aggregate CSVs, figures and a portable logistic model in JSON |
| [score.py](score.py) | Score a new CSV matching [the sample schema](examples/profiles.csv) |
| [tests](tests) | Verify data quality, split integrity, prediction parity, dashboard logic and reconciliations |

The project uses Python, pandas, NumPy, SciPy, scikit-learn, Matplotlib, Seaborn and vanilla JavaScript. The analysis is retrospective. Future deployment would require time-based validation and a randomized intervention study.

## Source and attribution

The sample comes from [IBM’s Telco Customer Churn project](https://github.com/IBM/telco-customer-churn-on-icp4d). See [source notes](data/README.md) and the [upstream license](data/IBM-LICENSE.txt). All demonstration profiles are fictional. Local customer lists, raw data and environments are excluded by Git rules.
