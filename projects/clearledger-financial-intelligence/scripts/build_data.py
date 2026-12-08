"""Deterministic fictional payments. No accounts, card numbers or real people."""
import csv, json, random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ASOF = date(2026, 11, 30)
def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def business_day(d, n):
    while n:
        d+=timedelta(days=1)
        if d.weekday()<5: n-=1
    return d
def main():
    rng=random.Random(601); raw=ROOT/'data/raw'; raw.mkdir(parents=True,exist_ok=True)
    merchants=[dict(MerchantKey=i,Merchant=f'Merchant {i:03}',Sector=['Essentials','Travel','Services','Digital'][i%4],Region=['Central','East','South','West'][(i//4)%4]) for i in range(1,49)]
    channels=[dict(ChannelKey=i,Channel=n,FeeBps=b,FixedFeeCents=30) for i,n,b in [(1,'In person',175),(2,'Online',235),(3,'Partner API',210)]]
    write_csv(raw/'merchants.csv', merchants); write_csv(raw/'channels.csv',channels)
    payments=[]; bank=[]; k=0
    for offset in range(181):
        d=date(2026,6,3)+timedelta(days=offset)
        count=64+offset//6+rng.randint(-12,20)+(20 if d.weekday() in (4,5) else 0)
        for _ in range(count):
            k+=1; m=rng.choice(merchants); c=rng.choices(channels,[4,5,2])[0]
            amount=rng.randint(1500,85000) if m['Sector']!='Travel' else rng.randint(35000,240000)
            incident=c['Channel']=='Partner API' and date(2026,10,19)<=d<=date(2026,10,23)
            status='Declined' if rng.random()<(0.28 if incident else 0.055+(0.025 if c['Channel']=='Online' else 0)) else 'Captured'
            fee=(amount*c['FeeBps']+5000)//10000+30 if status=='Captured' else 0
            due=business_day(d,2)
            delay=rng.choices([0,1,2,4],[88,7,4,1])[0]+(2 if incident else 0)
            settled=business_day(due,delay)
            timestamp=datetime(d.year,d.month,d.day,rng.randrange(6,23),rng.randrange(60),rng.randrange(60),tzinfo=timezone.utc).isoformat().replace('+00:00','Z')
            p=dict(PaymentID=f'PAY{k:06}',EventTime=timestamp,MerchantKey=m['MerchantKey'],ChannelKey=c['ChannelKey'],Currency='USD',Status=status,AmountCents=amount,FeeCents=fee,DueDate=due.isoformat())
            payments.append(p)
            if status=='Captured' and settled<=ASOF:
                expected=amount-fee
                variance=-rng.choice([125,250,500,1000]) if k%89==0 else 0
                bank.append(dict(PaymentID=p['PaymentID'],SettlementDate=settled.isoformat(),BankCreditCents=expected+variance,BankReference=f'SYN-BANK-{k:06}'))
    # Explicit fixtures: identical duplicates are safe to deduplicate. Invalid rows are quarantined.
    contaminated=payments+[dict(p) for p in payments[100:112]]
    for i,field,value in [(1,'AmountCents',-50),(2,'MerchantKey',999),(3,'Currency','EUR'),(4,'EventTime','not-a-date'),(5,'FeeCents',999999),(6,'Status','Unknown')]:
        bad=dict(payments[i]); bad['PaymentID']=f'BAD{i:03}'; bad[field]=value; contaminated.append(bad)
    write_csv(raw/'payments.csv',contaminated); write_csv(raw/'bank_credits.csv',bank)
    events=[]; start=datetime(2026,12,1,14,tzinfo=timezone.utc)
    for i in range(360):
        incident=140<=i<200; ts=start+timedelta(seconds=i*20)
        status='Declined' if rng.random()<(0.38 if incident else 0.06) else 'Captured'
        e=dict(EventID=f'EVT{i:05}',EventTime=ts.isoformat().replace('+00:00','Z'),ReceivedTime=(ts+timedelta(seconds=240 if i%47==0 else 2)).isoformat().replace('+00:00','Z'),Channel='Partner API' if incident else rng.choice(['Online','In person','Partner API']),Status=status,AmountCents=rng.randint(1000,180000),LatencyMs=rng.randint(1400,3200) if incident else rng.randint(90,650))
        events.append(e)
        if i%31==0: events.append(dict(e))
    events.sort(key=lambda e:e['ReceivedTime'])
    (raw/'payment_events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
    print(f'Generated {len(payments)} valid attempts, {len(bank)} bank credits, {len(events)} replay events.')
if __name__=='__main__': main()
