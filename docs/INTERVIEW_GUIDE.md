# Interview guide

## Thirty-second walkthrough

“I wanted to understand which telecom customers were leaving and how to prioritize a limited outreach budget. I analyzed 7,043 IBM sample accounts and found that 55.2% of month-to-month customers in their first six months had left. I compared logistic regression with a random forest and selected the model using validation ROC-AUC. In a held-out group, the top 10% of risk scores captured 104 of 374 churners. I would test whether onboarding actually helps using a randomized pilot.”

Practice explaining each step with the notebook open. Use only claims you can demonstrate yourself.

## Questions to prepare

**Why is this useful for an analyst role?** It combines quality checks, segmentation, statistical inference, stakeholder communication and a decision under a budget. The classifier helps translate the segment findings into a ranked list.

**Why did you keep 11 blank rows?** All had zero tenure. Removing them could distort the new-customer segment. The imputer uses the training median. This can overstate spend, so a useful sensitivity analysis would compare zero imputation with a missingness flag.

**Why use ROC-AUC when churn is less frequent?** Ranking matters when capacity can change. Average precision and lift at 10% give complementary information about the positive class. With a permanent fixed budget, a future study could preselect precision at that capacity as the primary metric.

**Why do precision and recall differ across dashboard tabs?** Model report applies a fixed cutoff near 34.6%. Outreach planner contacts a fixed share of the highest scores. It reaches fewer people and has higher precision at a 10% budget.

**Did the model save money?** No campaign was run. The dollar figures describe charges and hypothetical exposure. The only measured outcomes here are historical labels and model performance.

**What would make you reconsider the model?** A future cohort with lower lift, poor calibration, uneven outcomes across groups or a larger competing model advantage. Check these on a later time window.

## Suggested résumé bullet after completing your review

Analyzed 7,043 IBM Telco accounts with Python, pandas and SciPy, compared logistic regression and random forest models, and built an interactive dashboard showing 2.78× churn lift in the highest-risk test decile (ROC-AUC 0.842).
