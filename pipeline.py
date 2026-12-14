"""Build every aggregate, chart, portable model and offline dashboard."""
import json
from src.data import ROOT, OUT, load
from src.explore import explore
from src.model import fit
from src.plots import plots

def main():
    OUT.mkdir(exist_ok=True)
    d = load()
    report,corr = explore(d)
    model,curves = fit(d)
    report.update(model)
    report['missing'] = int(d.TotalCharges.isna().sum())
    plots(d,report,corr,curves)
    html = (ROOT/'web'/'template.html').read_text(encoding='utf8')
    payload = json.dumps(report,ensure_ascii=False,allow_nan=False).replace('</','<\\/')
    (ROOT/'Dashboard.html').write_text(html.replace('__DATA__',payload),encoding='utf8')
    print('Rows:',len(d),'| selected:',report['winner'],'| test:',report['results'][report['winner']])
    print('Open', ROOT/'Dashboard.html')

if __name__ == '__main__':
    main()
