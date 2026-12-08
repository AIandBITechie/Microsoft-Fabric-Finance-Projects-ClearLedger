import csv,json,sys,unittest
from collections import defaultdict
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from pipeline import transform,read
from forecast import predictions
class FinanceControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.raw=read(ROOT/'data/raw/payments.csv');cls.m=read(ROOT/'data/raw/merchants.csv');cls.c=read(ROOT/'data/raw/channels.csv');cls.b=read(ROOT/'data/raw/bank_credits.csv');cls.f,cls.q,cls.dups=transform(cls.raw,cls.m,cls.c,cls.b)
 def test_row_accounting(self):self.assertEqual(len(self.raw),len(self.f)+len(self.q)+self.dups);self.assertEqual((len(self.q),self.dups),(6,12))
 def test_stable_payment_grain(self):self.assertEqual(len(self.f),len({p['PaymentID'] for p in self.f}))
 def test_cash_identity_for_every_payment(self):
  for p in self.f:self.assertEqual(p['ProcessedCents']-p['FeeCents']-p['OutstandingCents']+p['VarianceCents'],p['BankCreditCents'])
 def test_declined_has_no_financial_posting(self):
  for p in self.f:
   if not p['Captured']:self.assertEqual(sum(p[k] for k in ['ProcessedCents','FeeCents','ExpectedNetCents','BankCreditCents','OutstandingCents']),0)
 def test_pending_and_settled_are_exclusive(self):
  for p in self.f:
   self.assertFalse(p['Settled'] and p['OutstandingCents']);self.assertEqual(p['ExpectedNetCents'],p['ExpectedSettledCents']+p['OutstandingCents'])
 def test_no_future_bank_credit(self):self.assertTrue(all(not p['SettlementDate'] or date.fromisoformat(p['SettlementDate'])<=date(2026,11,30) for p in self.f))
 def test_duplicate_bank_fails(self):
  with self.assertRaisesRegex(ValueError,'Duplicate bank'):transform(self.raw,self.m,self.c,self.b+[self.b[0]])
 def test_duplicate_dimension_fails(self):
  with self.assertRaisesRegex(ValueError,'Duplicate dimension'):transform(self.raw,self.m+[self.m[0]],self.c,self.b)
 def test_orphan_bank_fails(self):
  b=dict(self.b[0],PaymentID='NOT-A-PAYMENT')
  with self.assertRaisesRegex(ValueError,'Unmatched bank'):transform(self.raw,self.m,self.c,self.b+[b])
 def test_conflicting_payment_fails_closed(self):
  original=next(r for r in self.raw if r['Status']=='Declined');other=dict(original,AmountCents=str(int(original['AmountCents'])+1))
  facts,bad,_=transform([original,other],self.m,self.c,[])
  self.assertEqual(len(facts),0);self.assertEqual(len(bad),2)
 def test_bank_before_capture_fails(self):
  bank=[dict(self.b[0],SettlementDate='2026-01-01')]+self.b[1:]
  with self.assertRaisesRegex(ValueError,'before capture'):transform(self.raw,self.m,self.c,bank)
 def test_each_journal_balances(self):
  journals=defaultdict(int)
  for r in read(ROOT/'data/gold/Journal.csv'):journals[r['JournalID']]+=int(r['DebitCents'])-int(r['CreditCents'])
  self.assertTrue(journals);self.assertTrue(all(v==0 for v in journals.values()))
 def test_totals_match_reference(self):
  t=json.loads((ROOT/'data/expected_totals.json').read_text())
  self.assertEqual(sum(r['BankCreditCents'] for r in self.f),t['BankCreditCents']);self.assertEqual(t['ProcessedCents'],1009111663)
 def test_warehouse_style_queries_locally(self):
  import sqlite3
  conn=sqlite3.connect(':memory:');conn.execute('CREATE TABLE fact (processed INT,fee INT,outstanding INT,variance INT,bank INT)')
  conn.executemany('INSERT INTO fact VALUES (?,?,?,?,?)',[(r['ProcessedCents'],r['FeeCents'],r['OutstandingCents'],r['VarianceCents'],r['BankCreditCents']) for r in self.f])
  self.assertEqual(conn.execute('SELECT SUM(processed-fee-outstanding+variance-bank) FROM fact').fetchone()[0],0)
 def test_forecast_has_no_holdout_leak(self):
  f=json.loads((ROOT/'data/forecast.json').read_text());train=[r['actualCents'] for r in f['history'] if r['date']<=f['trainEnd']]
  for r in f['runs']:self.assertEqual(r['predicted'],predictions(train,14,r['method']))
  self.assertLess(f['trainEnd'],f['holdoutStart']);self.assertGreater(f['future'][0]['date'],f['holdoutEnd'])
 def test_forecast_baseline_weekly(self):self.assertEqual(predictions([10,20,30,40,50,0,0],9,'Weekly seasonal'),[10,20,30,40,50,0,0,10,20])
 def test_raw_hash_manifest(self):
  import hashlib
  for name,digest in json.loads((ROOT/'data/source-manifest.json').read_text()).items():self.assertEqual(hashlib.sha256((ROOT/'data/raw'/name).read_bytes()).hexdigest(),digest)
 def test_bronze_snapshot_idempotent_and_immutable(self):
  import tempfile,shutil
  nb=json.loads((ROOT/'fabric/notebooks/00_bronze_snapshot.ipynb').read_text())
  code=''.join([c for c in nb['cells'] if c['cell_type']=='code'][-1]['source'])
  with tempfile.TemporaryDirectory() as tmp:
   folder=Path(tmp);source=folder/'project'
   shutil.copytree(ROOT/'data/raw',source/'data/raw');shutil.copytree(ROOT/'scripts',source/'scripts',ignore=shutil.ignore_patterns('__pycache__'))
   (source/'docs').mkdir();shutil.copy2(ROOT/'docs/table-contract.json',source/'docs/table-contract.json')
   local=code.replace('/lakehouse/default/Files/clearledger_bronze',str(folder/'bronze'))
   env={'project_path':str(source),'batch_id':'test_001'}
   exec(compile(local,'bronze-local-check','exec'),env);exec(compile(local,'bronze-local-check','exec'),env)
   with (source/'data/raw/payments.csv').open('a') as f:f.write('\n')
   with self.assertRaisesRegex(AssertionError,'immutable'):exec(compile(local,'bronze-local-check','exec'),env)
if __name__=='__main__':unittest.main()
