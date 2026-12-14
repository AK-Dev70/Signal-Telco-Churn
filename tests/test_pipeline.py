import json
import unittest
import tempfile
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from src.data import ROOT, OUT, FEATURES, validate, load
from src.model import SEED, partitions, estimator, score, choose_threshold
from score import run

class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load()
        cls.examples = pd.read_csv(ROOT/'examples/profiles.csv',dtype=str,keep_default_na=False)
        cls.train,cls.val,cls.test = partitions(cls.d)
        cls.lr = json.loads((OUT/'logistic.json').read_text(encoding='utf8'))
        cls.metrics = pd.read_csv(OUT/'metrics.csv')

    def test_snapshot(self):
        self.assertEqual(len(self.d),7043)
        self.assertEqual(self.d.left.sum(),1869)
        self.assertEqual(self.d.TotalCharges.isna().sum(),11)
        self.assertTrue((self.d.loc[self.d.TotalCharges.isna(),'tenure']==0).all())
        self.assertAlmostEqual(self.d.loc[self.d.left==1,'MonthlyCharges'].sum(),139130.85)

    def test_bad_input(self):
        for key,value in [('MonthlyCharges','-1'),('Contract','Annual'),('tenure','0.25'),
                          ('TechSupport','No internet service'),('MultipleLines','No phone service'),
                          ('MonthlyCharges','inf'),('TotalCharges','unknown'),('PhoneService','')]:
            bad=self.examples.copy()
            bad.loc[0,key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):
                validate(bad)
        with self.assertRaises(ValueError):
            validate(pd.concat([self.examples,self.examples]))

    def test_isolation(self):
        self.assertFalse(set(FEATURES)&{'Churn','left','gender','SeniorCitizen','customerID','Partner','Dependents'})
        ids=[set(x.customerID) for x in [self.train,self.val,self.test]]
        self.assertEqual(list(map(len,ids)),[4225,1409,1409])
        self.assertEqual(len(set.union(*ids)),len(self.d))
        self.assertEqual(self.lr['num']['TotalCharges']['median'],self.train.TotalCharges.median())

    def test_model_parity_and_threshold(self):
        model=estimator(LogisticRegression(max_iter=2000,random_state=SEED)).fit(self.train[FEATURES],self.train.left)
        p=model.predict_proba(self.val[FEATURES])[:,1]
        cut=choose_threshold(self.val.left,p)
        rows=self.metrics.query("model=='Logistic regression'")
        np.testing.assert_allclose(rows.threshold,cut,atol=1e-8)
        for d in [self.test,validate(self.examples)]:
            np.testing.assert_allclose(model.predict_proba(d[FEATURES])[:,1],score(d,self.lr),atol=1e-12)
        self.assertGreater(rows.query("split=='test'").iloc[0].auc,.80)

    def test_reconcile(self):
        segments=pd.read_csv(OUT/'segments.csv').groupby('field')
        self.assertTrue((segments.n.sum()==len(self.d)).all())
        self.assertTrue((segments.churn.sum()==self.d.left.sum()).all())
        cap=pd.read_csv(OUT/'capacity.csv')
        self.assertTrue(cap.caught.is_monotonic_increasing)
        self.assertAlmostEqual(cap.iloc[-1].lift,1)
        self.assertEqual(cap.iloc[9].caught,104)
        self.assertEqual(cap.iloc[-1].caught,self.test.left.sum())
        self.assertAlmostEqual(cap.iloc[-1].observed,self.test.loc[self.test.left==1,'MonthlyCharges'].sum())
        for _,m in self.metrics.iterrows():
            self.assertEqual(m.tp+m.tn+m.fp+m.fn,1409)
        self.assertTrue((pd.read_csv(OUT/'hypotheses.csv').p_holm<.05).all())

    def test_batch(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'test.csv'
            run(ROOT/'examples/profiles.csv',path)
            scores=pd.read_csv(path)
            self.assertEqual(scores.customerID.tolist(),['DEMO-A','DEMO-C','DEMO-B'])
            self.assertAlmostEqual(scores.iloc[0].probability,.73757824,places=5)
            with self.assertRaises(ValueError):
                run(path,path)

    def test_dashboard(self):
        html=(ROOT/'Dashboard.html').read_text(encoding='utf8')
        report=json.loads(html.split('type="application/json">')[1].split('</script>')[0])
        self.assertEqual(report['lr'],self.lr)
        self.assertEqual(report['winner'],'Logistic regression')
        self.assertNotIn('<script src=',html)
        self.assertFalse(any(i in html for i in self.d.customerID))
