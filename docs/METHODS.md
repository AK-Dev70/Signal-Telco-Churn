# Data dictionary and methods

## Scope

One row represents one fictional customer. Churn = Yes indicates a departure in the last month. Account timestamps, exact feature availability dates, contact history, costs and profit margins are unavailable. This is a retrospective exercise. A random split cannot prove performance on future customers.

| Field | Treatment |
|---|---|
| customerID | Unique row key, excluded from the predictors |
| gender, SeniorCitizen, Partner, Dependents | Used for descriptive summaries only. Removing these fields does not rule out proxy effects |
| tenure | Whole months with the provider, including zero |
| MonthlyCharges, TotalCharges | Monthly bill and cumulative charges, shown in assumed USD |
| PhoneService, MultipleLines | Phone subscription and line status. Accounts without phone service require No phone service for the line field |
| InternetService | DSL, Fiber optic or No |
| OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies | Service flags, each set to No internet service when the customer lacks internet |
| Contract, PaperlessBilling, PaymentMethod | Contract duration, paperless billing status and payment type |
| Churn, left | Source outcome and 1/0 encoding, excluded from the predictors |
| Tenure band | Analytical grouping in months, excluded from the predictors |

## Quality and exploration

The pipeline checks the SHA-256 of the source before reading it. It rejects duplicate or missing IDs, negative charges, unexpected categories and inconsistent subscriptions. Whitespace-only total charges occur in 11 zero-tenure records. They remain missing for descriptive analysis. Numeric profiling uses the 1.5 IQR rule and finds no extreme values by this rule. Correlations use pairwise available observations. The 0.826 correlation between tenure and total charges motivates caution when interpreting individual weights.

![Distributions](../outputs/figures/distributions.png)
![Correlations](../outputs/figures/correlations.png)

The segment tables report Wilson 95% intervals for individual rates. Intervals are unadjusted for multiple comparisons. Extremely small groups have wide intervals. Each field separately partitions the same accounts, so adding groups across different fields double-counts customers.

## Hypothesis tests

All tests assume independent observations. The family-wise significance level is 0.05 and the three p-values are Holm-adjusted. Welch tests allow unequal group variance and compare churners minus stayers. Their 95% confidence intervals are pointwise. Every adjusted p-value is below 0.001.

| Null hypothesis | Statistic | Effect and interpretation |
|---|---:|---|
| Contract is independent of churn | χ²(2) = 1,184.60 | Cramér’s V = 0.410. The smallest expected count is 390.89 |
| Mean monthly charges are equal | Welch t = 18.41 | Churners averaged $13.18 more, 95% CI $11.77 to $14.58 |
| Mean tenure is equal | Welch t = −34.82 | Churners averaged 19.59 fewer months, 95% CI for the difference −20.69 to −18.49 |

The population is a fictional sample. Treat these as within-sample associations. A large statistic cannot establish that a service change prevents churn.

## Modeling protocol

- Use a stratified 20% test split, then allocate 25% of the remaining rows to validation. Both splits use seed 42. Keep exactly 15 predictors. Full-sample summaries are descriptive and do not supply transformation parameters.
- Fit a median imputer and standard scaler on the three training numeric columns. Fit one-hot encoding on the remaining training features. The batch validator checks known values before transformation. Median imputation may overstate total charges for brand-new accounts. Consider testing a zero-tenure missingness indicator on a new validation sample.
- Compare a prior-probability dummy, regularized logistic regression with the default L2 penalty, and a 220-tree random forest with at least six samples per leaf. Use the natural class mix. Select by validation ROC-AUC. The gap between classifiers is too small to claim reliable superiority on new samples.
- Maximize validation F1 per classifier using all unique validation scores as candidate thresholds. Classify a score equal to the threshold as positive. Keep the fitted training model for the test and exported logistic scorer. No refitting on the held-out accounts.
- Report ROC-AUC, average precision, precision, recall, F1, Brier score and confusion counts. For test-set permutation importance, shuffle each raw field six times and measure the average AUC drop. Correlations can produce unrealistic combinations. Importance is a diagnostic and does not estimate causal effects.
- Sort test probabilities in descending order. For each integer contact percentage, round the implied number to the nearest account. Divide selected precision by test prevalence to obtain lift. Sum monthly charge times probability for estimated exposure. Sum monthly bills of actual churn cases for observed exposure. Avoid summing the cumulative rows of the capacity table.

## Reproducibility and limitations

The dashboard embeds aggregate results and the logistic coefficients. The Python scorer and JavaScript scorer apply identical centering, scaling, category weights and sigmoid transformation. JSON keeps the model readable without requiring a serialized executable. The random forest is reproducible by rerunning the pipeline and is not used for the example scores. Small numerical differences may arise across platforms.

Before real-world use, add timestamped features, future outcomes, drift checks, calibration curves, subgroup audits and a controlled intervention study. Avoid feeding personally identifiable customer data into a portfolio project.
