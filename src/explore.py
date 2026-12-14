"""Descriptive statistics, Wilson intervals, and prespecified comparisons."""
import numpy as np
import pandas as pd
from scipy import stats
from .data import NUM, CATS, OUT

def summarize(g):
    n = len(g)
    k = int(g.left.sum())
    p = k/n
    z = stats.norm.ppf(.975)
    center = (p+z*z/(2*n))/(1+z*z/n)
    width = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return dict(n=n, churn=k, rate=p, lower=max(0,center-width), upper=min(1,center+width),
                charges=round(float(g.MonthlyCharges.sum()),2),
                exposed=round(float(g.loc[g.left==1,'MonthlyCharges'].sum()),2))

def hypotheses(d):
    table = pd.crosstab(d.Contract,d.left)
    chi = stats.chi2_contingency(table)
    rows = [dict(feature='Contract',test='Pearson chi-square',statistic=chi.statistic,
                 df=chi.dof,p=chi.pvalue,effect=np.sqrt(chi.statistic/len(d)),
                 unit="Cramer's V",min_expected=chi.expected_freq.min())]
    for col in ['MonthlyCharges','tenure']:
        a,b = (d.loc[d.left==i,col] for i in [1,0])
        test = stats.ttest_ind(a,b,equal_var=False)
        ci = test.confidence_interval(.95)
        rows.append(dict(feature=col,test='Welch t (two-sided)',statistic=test.statistic,
                         df=test.df,p=test.pvalue,effect=a.mean()-b.mean(),unit='left minus stayed',
                         lower=ci.low,upper=ci.high))
    result = pd.DataFrame(rows)
    ranked = result.p.sort_values()
    result['p_holm'] = (ranked*np.arange(len(rows),0,-1)).cummax().clip(upper=1)
    result.to_csv(OUT/'hypotheses.csv',index=False)
    return result

def explore(d):
    profile = d[NUM].describe().T
    iqr = profile['75%'] - profile['25%']
    profile['low_fence'] = profile['25%'] - 1.5*iqr
    profile['high_fence'] = profile['75%'] + 1.5*iqr
    profile['outside_fences'] = ((d[NUM]<profile.low_fence)|(d[NUM]>profile.high_fence)).sum()
    profile['missing'] = d[NUM].isna().sum()
    profile.to_csv(OUT/'numeric_profile.csv')
    corr = d[NUM+['left']].corr()
    corr.to_csv(OUT/'correlations.csv')
    rows = []
    for c in ['Contract','Tenure band','InternetService','TechSupport','PaymentMethod',
              *[k for k in CATS if k not in ('Contract','InternetService','TechSupport','PaymentMethod')],
              'gender','SeniorCitizen','Partner','Dependents']:
        for value,g in d.groupby(c, observed=True):
            rows.append(dict(field=c,group=str(value),**summarize(g)))
    groups = pd.DataFrame(rows)
    groups.to_csv(OUT/'segments.csv',index=False)
    cross = pd.DataFrame([dict(contract=c,band=str(t),**summarize(g))
                          for (c,t),g in d.groupby(['Contract','Tenure band'],observed=True)])
    cross.to_csv(OUT/'tenure_contract.csv',index=False)
    tests = hypotheses(d)
    return dict(all=summarize(d),groups=rows,cross=cross.to_dict('records'),
                tests=tests.fillna('').to_dict('records')), corr
