"""Small, auditable forecasting experiment. Chronological holdout; no random split."""
import csv,json
from datetime import date,timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def predictions(train,horizon,method):
    if len(train)<7:raise ValueError('At least seven training days required')
    history=list(train);out=[]
    for _ in range(horizon):
        p=history[-7] if method=='Weekly seasonal' else round(sum(history[-7:])/7)
        out.append(p);history.append(p)
    return out
def run(root=ROOT):
    rows=list(csv.DictReader((root/'data/gold/FactPayment.csv').open()));bydate={}
    for r in rows:
        if int(r['Settled']):bydate[r['SettlementDate']]=bydate.get(r['SettlementDate'],0)+int(r['BankCreditCents'])
    start=date(2026,6,3);end=date(2026,11,30);days=[start+timedelta(days=i) for i in range((end-start).days+1)]
    values=[bydate.get(d.isoformat(),0) for d in days];train=values[:-14];actual=values[-14:];runs=[]
    for method in ['Weekly seasonal','Trailing seven-day']:
        pred=predictions(train,14,method);errors=[abs(a-p) for a,p in zip(actual,pred)]
        runs.append(dict(method=method,maeCents=round(sum(errors)/14),wape=sum(errors)/sum(actual),predicted=pred))
    best=min(runs,key=lambda r:r['maeCents']);forward=predictions(values,7,best['method'])
    result=dict(target='Daily bank cash by settlement date; all merchants',trainEnd=days[-15].isoformat(),holdoutStart=days[-14].isoformat(),holdoutEnd=end.isoformat(),selected=best['method'],runs=runs,history=[dict(date=d.isoformat(),actualCents=v) for d,v in zip(days,values)],holdout=[dict(date=d.isoformat(),actualCents=a,predictedCents=p) for d,a,p in zip(days[-14:],actual,best['predicted'])],future=[dict(date=(end+timedelta(days=i+1)).isoformat(),predictedCents=v) for i,v in enumerate(forward)],note='Illustrative baseline, not a cash guarantee. Holdout is used to choose the model, so it is validation evidence, not an untouched final test.')
    (root/'data/forecast.json').write_text(json.dumps(result,indent=2)+'\n')
    out=[dict(Date=r['date'],ActualCents=r['actualCents'],PredictedCents=r['predictedCents'],Phase='Validation') for r in result['holdout']]+[dict(Date=r['date'],ActualCents=0,PredictedCents=r['predictedCents'],Phase='Forecast') for r in result['future']]
    with (root/'data/gold/Forecast.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    (root/'dashboard/dist/forecast.json').write_text(json.dumps(result,separators=(',',':')))
    print('Selected',best['method'],'validation MAE dollars',best['maeCents']/100);return result
if __name__=='__main__':run()
