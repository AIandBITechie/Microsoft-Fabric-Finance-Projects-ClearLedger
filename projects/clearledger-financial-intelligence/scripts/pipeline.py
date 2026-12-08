"""Reference batch transform: integer cents, explicit grain, immutable source inputs."""
import csv, json, hashlib
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASOF=date(2026,11,30)
def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def save(path,rows,columns=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=columns or list(rows[0]));w.writeheader();w.writerows(rows)
def transform(rows,merchants,channels,bank,asof=ASOF):
    mids={int(m['MerchantKey']) for m in merchants}; cids={int(c['ChannelKey']) for c in channels}
    if len(mids)!=len(merchants) or len(cids)!=len(channels):raise ValueError('Duplicate dimension key')
    # Conflicting duplicate keys fail closed. An identical duplicate is counted separately.
    fingerprints=defaultdict(set)
    for r in rows:fingerprints[r['PaymentID']].add(json.dumps(r,sort_keys=True))
    conflicts={k for k,v in fingerprints.items() if len(v)>1}
    seen=set();facts=[];quarantine=[];dups=0
    bankmap={}
    for b in bank:
        if b['PaymentID'] in bankmap:raise ValueError('Duplicate bank credit key: '+b['PaymentID'])
        sd=date.fromisoformat(b['SettlementDate']); credit=int(b['BankCreditCents'])
        if credit<0:raise ValueError('Negative bank credit')
        if sd<=asof:bankmap[b['PaymentID']]=b
    for index,r in enumerate(rows,1):
        try:
            if r['PaymentID'] in conflicts:raise ValueError('conflicting payment key')
            stamp=datetime.fromisoformat(r['EventTime'].replace('Z','+00:00'));d=stamp.date()
            if stamp.tzinfo is None:raise ValueError('timezone missing')
            if not date(2026,6,3)<=d<=asof:raise ValueError('outside snapshot')
            amount=int(r['AmountCents']);fee=int(r['FeeCents']);mk=int(r['MerchantKey']);ck=int(r['ChannelKey'])
            due=date.fromisoformat(r['DueDate'])
            if amount<=0 or not 0<=fee<amount:raise ValueError('invalid monetary values')
            if mk not in mids or ck not in cids:raise ValueError('unknown dimension key')
            if r['Currency']!='USD':raise ValueError('unsupported currency')
            if r['Status'] not in ['Captured','Declined']:raise ValueError('unknown status')
            if r['Status']=='Declined' and fee:raise ValueError('declined payment has fee')
            if due<d:raise ValueError('due before payment')
        except (ValueError,KeyError) as ex:
            quarantine.append(dict(SourceRow=index,PaymentID=r.get('PaymentID',''),Reason=str(ex)));continue
        if r['PaymentID'] in seen:dups+=1;continue
        seen.add(r['PaymentID']);captured=r['Status']=='Captured';b=bankmap.get(r['PaymentID'])
        if b and not captured:raise ValueError('Bank credit for declined payment')
        if b and date.fromisoformat(b['SettlementDate'])<d:raise ValueError('Settlement before capture')
        is_settled=bool(b);expected=amount-fee if captured else 0;actual=int(b['BankCreditCents']) if b else 0
        variance=actual-expected if b else 0
        pending=expected if captured and not b else 0
        facts.append(dict(PaymentID=r['PaymentID'],DateKey=int(d.strftime('%Y%m%d')),MerchantKey=mk,ChannelKey=ck,Status=r['Status'],Captured=int(captured),AttemptCents=amount,ProcessedCents=amount if captured else 0,FeeCents=fee,ExpectedNetCents=expected,Settled=int(is_settled),ExpectedSettledCents=expected if b else 0,BankCreditCents=actual,VarianceCents=variance,OutstandingCents=pending,OverdueCents=pending if due<asof else 0,DueDate=due.isoformat(),SettlementDate=b['SettlementDate'] if b else '',LateSettlement=int(bool(b) and date.fromisoformat(b['SettlementDate'])>due),Exception=int(bool(variance)),ReviewReason='Bank shortfall' if variance<0 else ('Bank surplus' if variance>0 else ('Overdue settlement' if pending and due<asof else 'Clear'))))
    orphan=set(bankmap)-{r['PaymentID'] for r in facts}
    if orphan:raise ValueError('Unmatched bank keys: '+str(sorted(orphan)[:3]))
    return facts,quarantine,dups
def run(root=ROOT):
    raw=root/'data/raw'; gold=root/'data/gold';gold.mkdir(parents=True,exist_ok=True)
    merchants=read(raw/'merchants.csv');channels=read(raw/'channels.csv');rows=read(raw/'payments.csv');bank=read(raw/'bank_credits.csv')
    facts,bad,dups=transform(rows,merchants,channels,bank)
    dates=[];start=date(2026,6,3)
    for offset in range((ASOF-start).days+1):
        d=start+timedelta(days=offset);dates.append(dict(DateKey=int(d.strftime('%Y%m%d')),Date=d.isoformat(),Month=d.strftime('%Y-%m'),Weekday=d.strftime('%a')))
    save(gold/'FactPayment.csv',facts);save(gold/'DimMerchant.csv',merchants);save(gold/'DimChannel.csv',channels);save(gold/'DimDate.csv',dates)
    save(gold/'Quarantine.csv',bad,['SourceRow','PaymentID','Reason'])
    audit=[dict(Rule=k,Rows=v) for k,v in [('Raw attempts',len(rows)),('Identical duplicates removed',dups),('Quarantined rows',len(bad)),('Accepted attempts',len(facts)),('Bank credits',len(bank))]];save(gold/'DataQuality.csv',audit)
    # A balanced operational clearing journal. Not a company-wide GL or statutory P&L.
    journal=[]
    for p in facts:
        if not p['Captured']:continue
        def line(kind,account,debit,credit,dt):journal.append(dict(JournalID=p['PaymentID']+'-'+kind,PaymentID=p['PaymentID'],JournalDate=dt,Account=account,DebitCents=debit,CreditCents=credit))
        dt=str(p['DateKey']);dt=dt[:4]+'-'+dt[4:6]+'-'+dt[6:]
        line('CAP','Processor receivable',p['ProcessedCents'],0,dt);line('CAP','Sales clearing',0,p['ProcessedCents'],dt)
        if p['Settled']:
            sd=p['SettlementDate'];line('SET','Bank cash',p['BankCreditCents'],0,sd);line('SET','Processing expense',p['FeeCents'],0,sd)
            if p['VarianceCents']<0:line('SET','Settlement suspense',-p['VarianceCents'],0,sd)
            if p['VarianceCents']>0:line('SET','Settlement suspense',0,p['VarianceCents'],sd)
            line('SET','Processor receivable',0,p['ProcessedCents'],sd)
    save(gold/'Journal.csv',journal)
    totals={k:sum(p[k] for p in facts) for k in ['Captured','ProcessedCents','FeeCents','ExpectedNetCents','BankCreditCents','ExpectedSettledCents','VarianceCents','OutstandingCents','OverdueCents','Settled','LateSettlement','Exception']}
    totals.update(Attempts=len(facts),RawRows=len(rows),Quarantined=len(bad),Duplicates=dups,JournalDebits=sum(j['DebitCents'] for j in journal),JournalCredits=sum(j['CreditCents'] for j in journal))
    assert totals['ExpectedNetCents']==totals['ExpectedSettledCents']+totals['OutstandingCents']
    assert totals['BankCreditCents']==totals['ExpectedSettledCents']+totals['VarianceCents']
    assert totals['JournalDebits']==totals['JournalCredits']
    (root/'data/expected_totals.json').write_text(json.dumps(totals,indent=2)+'\n')
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(raw.iterdir()) if p.is_file()}
    (root/'data/source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    bundle=dict(asOf=ASOF.isoformat(),payments=facts,merchants=merchants,channels=channels,quality=audit,totals=totals,events=[json.loads(l) for l in (raw/'payment_events.jsonl').read_text().splitlines()])
    (root/'dashboard/dist').mkdir(parents=True,exist_ok=True)
    (root/'dashboard/dist/data.json').write_text(json.dumps(bundle,separators=(',',':')))
    print(json.dumps(totals,indent=2));return bundle
if __name__=='__main__':run()
