# Retention pilot | Decision brief

## Decision

Start with a randomized onboarding pilot for month-to-month customers during months 0–6. Offer help with setup, a first-bill review and a service check. Give customers a way to decline further contact. Avoid rolling out an expensive blanket discount before measuring its incremental effect.

## Why start here?

Among 7,043 fictional accounts, 1,869 left. Month-to-month contracts accounted for 1,655 departures, or 88.6% of all churn. That concentration reflects both the size of the group and its 42.7% churn rate. One-year and two-year contracts had 11.3% and 2.8% churn.

The combination of a monthly contract and 0–6 months of tenure isolates a group of 1,413 accounts. Its 780 departures represent 41.7% of sample churn and $49,681.30 in monthly bills. Churn in this group was 55.2%, with a 95% Wilson interval of 52.6% to 57.8%. Even on monthly contracts, churn fell to 26.0% among customers with at least 49 months of tenure. Survivorship and self-selection could account for part of this pattern.

Two follow-up questions deserve investigation.

- **Support team** — Internet subscribers without technical support had 41.6% churn versus 15.2% with it. Test a guided setup session. People who already choose support may differ from other subscribers.
- **Billing team** — Electronic check users had 45.3% churn. Inspect payment failures and bill queries before recommending any payment change. Payment method may reflect contract mix or other customer differences.

## How much outreach is feasible?

The strategy above identifies a candidate pilot group in the full data. The ranking exercise below uses the entire held-out test population. Its precision cannot be assumed to carry over to a restricted pilot group.

| Strategy | Accounts flagged | Churners reached | Stayers flagged | Churners missed |
|---|---:|---:|---:|---:|
| Logistic cutoff of approximately 34.6% | 485 | 264 | 221 | 110 |
| Highest-risk 10% | 141 | 104 | 37 | 270 |

At the lower contact budget, random selection would reach about 37 churners on average. The model reaches 104. This tests the quality of prioritization. A customer at high risk may still be unlikely to respond to help.

## What is at stake?

All dollar amounts assume USD. Test-set risk-weighted monthly exposure was $27,858.59. Monthly bills of actual test-set churners totaled $27,214.90. The two amounts being close in aggregate does not guarantee well-calibrated probabilities for individual groups.

For the top 141 accounts, estimated exposure was $8,397.60 and observed churner bills totaled $8,449.55. Assume a contact costs $3 and the intervention prevents 10% of would-be churn at an equal rate across selected customers. Under those assumptions, the one-month scenario yields $839.76 in retained charges less $423 in contact costs, or **$416.76 before margins and other costs**. Breaking even on these simplified terms requires preventing roughly 5.0% of the selected exposure. These are hypothetical outcomes. Change the assumptions in the dashboard to see how quickly they move.

## How to establish impact

1. Freeze features at the decision date and define churn over the following 30 days. Remove customers who already canceled or opted out of contact. Confirm stable performance on a later cohort.
2. Estimate the minimum detectable effect, choose a sample size using the eligible population’s baseline rate and agree on a stopping date in advance.
3. Randomly assign eligible accounts to outreach or usual care, stratifying by risk band. Analyze everyone as assigned, including nonresponders.
4. Estimate the absolute 30-day churn difference between groups with a confidence interval. Report incremental contribution after service, incentive and contact costs. Monitor complaints and opt-outs by group.
5. Expand only if the measured benefit covers costs and the guardrails hold. Recheck model calibration and drift before each rollout.
