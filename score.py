"""Apply the fitted logistic model to an unlabelled CSV without loading executable artifacts."""
import argparse
from pathlib import Path
import json
import pandas as pd
from src.data import OUT, validate
from src.model import score

def run(source,destination):
    if source.resolve()==destination.resolve():
        raise ValueError('Choose a separate output file.')
    frame=pd.read_csv(source,dtype=str,keep_default_na=False)
    if 'Churn' in frame:
        raise ValueError('Provide unlabelled profiles only. Remove Churn.')
    d=validate(frame)
    model=json.loads((OUT/'logistic.json').read_text(encoding='utf8'))
    p=score(d,model)
    out=pd.DataFrame(dict(customerID=d.customerID,probability=p,
                          monthly_exposure=p*d.MonthlyCharges))
    out=out.sort_values('probability',ascending=False,kind='stable')
    destination.parent.mkdir(exist_ok=True,parents=True)
    out.to_csv(destination,index=False,float_format='%.8f')
    print(f'Ranked {len(d)} profiles in {destination}')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('--out',type=Path,default=OUT/'local'/'scores.csv')
    args=parser.parse_args()
    run(args.input,args.out)
