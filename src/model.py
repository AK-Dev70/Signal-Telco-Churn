"""Validation selects the model and operating points. Test results are descriptive."""
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.inspection import permutation_importance
from sklearn.metrics import (roc_auc_score, average_precision_score, brier_score_loss,
    precision_recall_curve, confusion_matrix, roc_curve, precision_score, recall_score, f1_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from .data import FEATURES, NUM, CATS, OUT

SEED = 42

def partitions(d):
    a, test = train_test_split(d,test_size=.20,random_state=SEED,stratify=d.left)
    train, valid = train_test_split(a,test_size=.25,random_state=SEED,stratify=a.left)
    return train,valid,test

def estimator(clf):
    numeric = make_pipeline(SimpleImputer(strategy='median'),StandardScaler())
    prep = ColumnTransformer([('num',numeric,NUM),('cat',OneHotEncoder(handle_unknown='ignore'),list(CATS))])
    return make_pipeline(prep,clf)

def choose_threshold(y,p):
    pr,re,cut = precision_recall_curve(y,p)
    f1 = 2*pr[:-1]*re[:-1]/np.maximum(pr[:-1]+re[:-1],1e-15)
    return float(cut[np.argmax(f1)])

def metrics(y,p,t):
    predicted = p>=t
    tn,fp,fn,tp = confusion_matrix(y,predicted,labels=[0,1]).ravel()
    return dict(auc=roc_auc_score(y,p),ap=average_precision_score(y,p),
                brier=brier_score_loss(y,p),threshold=t,
                precision=precision_score(y,predicted,zero_division=0),
                recall=recall_score(y,predicted),f1=f1_score(y,predicted),
                tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp))

def portable(model):
    trans, lr = model.steps[0][1],model.steps[1][1]
    imp,scaler = trans.named_transformers_['num'].steps
    coef = iter(lr.coef_[0].tolist())
    numbers = {key:dict(median=median,mean=mean,sd=sd,w=next(coef))
               for key,median,mean,sd in zip(NUM,imp[1].statistics_,scaler[1].mean_,scaler[1].scale_)}
    cats = {key:{v:next(coef) for v in vals} for key,vals in
            zip(CATS,trans.named_transformers_['cat'].categories_)}
    return dict(intercept=lr.intercept_[0],num=numbers,cat=cats)

def score(d,lr):
    logit = np.full(len(d),lr['intercept'])
    for c,v in lr['num'].items():
        logit += ((d[c].fillna(v['median']).to_numpy()-v['mean'])/v['sd'])*v['w']
    for c,weights in lr['cat'].items():
        logit += d[c].map(weights).to_numpy(dtype=float)
    return 1/(1+np.exp(-np.clip(logit,-700,700)))

def fit(d):
    train,val,test = partitions(d)
    models = {'Baseline': DummyClassifier(strategy='prior'),
              'Logistic regression': LogisticRegression(max_iter=2000,random_state=SEED),
              'Random forest': RandomForestClassifier(n_estimators=220,min_samples_leaf=6,
                                                     max_features='sqrt',random_state=SEED,n_jobs=1)}
    fitted,validation = {},{}
    for name,clf in models.items():
        m = estimator(clf).fit(train[FEATURES],train.left)
        p = m.predict_proba(val[FEATURES])[:,1]
        validation[name] = metrics(val.left,p,choose_threshold(val.left,p))
        fitted[name] = m
    best = max(list(models)[1:],key=lambda key:validation[key]['auc'])
    lr = portable(fitted['Logistic regression'])
    (OUT/'logistic.json').write_text(json.dumps(lr,indent=2),encoding='utf8')
    curves,results,scores = {},{},{}
    for name,m in fitted.items():
        p = m.predict_proba(test[FEATURES])[:,1]
        results[name] = metrics(test.left,p,validation[name]['threshold'])
        scores[name] = p
        curves[name] = roc_curve(test.left,p)[:2]
    np.testing.assert_allclose(score(test,lr),scores['Logistic regression'],atol=1e-12,rtol=0)
    pd.DataFrame([dict(split=split,model=name,**r)
                  for split,values in [('validation',validation),('test',results)]
                  for name,r in values.items()]).to_csv(OUT/'metrics.csv',index=False)
    # Permute complete raw fields so one-hot columns remain internally coherent.
    perm = permutation_importance(fitted[best],test[FEATURES],test.left,scoring='roc_auc',
                                  n_repeats=6,random_state=SEED)
    drivers = pd.DataFrame(dict(feature=FEATURES,drop=perm.importances_mean,
                                sd=perm.importances_std)).sort_values('drop',ascending=False)
    drivers.to_csv(OUT/'importance.csv',index=False)
    ranked = test[['left','MonthlyCharges']].copy()
    ranked['p'] = scores[best]
    ranked = ranked.sort_values('p',ascending=False,kind='stable')
    ranked['exposure'] = ranked.p*ranked.MonthlyCharges
    capacity = []
    for pct in range(1,101):
        g = ranked.head(round(pct*len(ranked)/100))
        capacity.append(dict(pct=pct,n=len(g),caught=int(g.left.sum()),precision=g.left.mean(),
                             recall=g.left.sum()/ranked.left.sum(),lift=g.left.mean()/ranked.left.mean(),
                             expected=g.p.sum(),exposure=g.exposure.sum(),
                             observed=g.loc[g.left==1,'MonthlyCharges'].sum()))
    pd.DataFrame(capacity).to_csv(OUT/'capacity.csv',index=False)
    return dict(winner=best,validation=validation,results=results,lr=lr,capacity=capacity,
                drivers=drivers.to_dict('records'),sizes=[len(train),len(val),len(test)]),curves
