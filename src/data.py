"""Source, integrity and feature contract for the IBM telco sample."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'Telco-Customer-Churn.csv'
URL = 'https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv'
HASH = '16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91'
OUT = ROOT / 'outputs'
NUM = ['tenure','MonthlyCharges','TotalCharges']
ADDONS = ['OnlineSecurity','OnlineBackup','DeviceProtection','TechSupport','StreamingTV','StreamingMovies']
BINARY = ['No','Yes']
CATS = {
    'Contract':['Month-to-month','One year','Two year'],
    'InternetService':['DSL','Fiber optic','No'],
    'PaymentMethod':['Electronic check','Mailed check','Bank transfer (automatic)','Credit card (automatic)'],
    'PaperlessBilling':BINARY, 'PhoneService':BINARY, 'MultipleLines':BINARY+['No phone service'],
    **{k:BINARY+['No internet service'] for k in ADDONS}
}
FEATURES = NUM + list(CATS)

def validate(frame, labelled=False):
    d = frame.copy()
    required = ['customerID'] + FEATURES
    if labelled:
        required += ['gender','SeniorCitizen','Partner','Dependents','Churn']
    missing = sorted(set(required)-set(d))
    if missing or d.empty:
        raise ValueError(f'Require non-empty accounts. Missing columns {missing}')
    for c in required:
        d[c] = d[c].astype('string').str.strip().replace('',pd.NA)
        if c != 'TotalCharges' and d[c].isna().any():
            raise ValueError(f'Missing {c}')
    if d.customerID.duplicated().any():
        raise ValueError('Duplicate customerID')
    categories = CATS.copy()
    if labelled:
        categories.update(gender=['Male','Female'],SeniorCitizen=['0','1'],Partner=BINARY,
                          Dependents=BINARY,Churn=BINARY)
    for c, values in categories.items():
        if not d[c].isin(values).all():
            raise ValueError(f'Invalid {c}. Expected {values}')
    for c in NUM:
        d[c] = pd.to_numeric(d[c], errors='raise').astype(float)
        if (d[c]<0).any() or not np.isfinite(d[c].dropna()).all():
            raise ValueError(f'Invalid charge or tenure in {c}')
    if (d.tenure%1 != 0).any():
        raise ValueError('tenure must be whole months')
    if ((d.PhoneService=='No') != (d.MultipleLines=='No phone service')).any():
        raise ValueError('MultipleLines conflicts with PhoneService')
    for c in ADDONS:
        if ((d.InternetService=='No') != (d[c]=='No internet service')).any():
            raise ValueError(f'{c} conflicts with InternetService')
    return d

def load():
    if not RAW.exists():
        with urlopen(URL, timeout=45) as response:
            raw = response.read()
        if sha256(raw).hexdigest() != HASH:
            raise ValueError('IBM file changed. Check the source before updating the hash.')
        RAW.parent.mkdir(exist_ok=True)
        RAW.write_bytes(raw)
    if sha256(RAW.read_bytes()).hexdigest() != HASH:
        raise ValueError('Source checksum mismatch. Move the edited file aside, then rerun.')
    d = validate(pd.read_csv(RAW,dtype=str,keep_default_na=False),True)
    d['left'] = d.Churn.eq('Yes').astype(int)
    d['Tenure band'] = pd.cut(d.tenure,[-1,6,12,24,48,np.inf],
                               labels=['0–6','7–12','13–24','25–48','49+'])
    return d
