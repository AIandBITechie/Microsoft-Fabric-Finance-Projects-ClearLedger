"""Generate tenant-portable learning assets. IDs/connections must be supplied by the learner."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def nb(name,title,cells):
    contents=[{'cell_type':'markdown','metadata':{},'source':[title+'\n']}]
    for text,code,params in cells:
        contents.append({'cell_type':'markdown','metadata':{},'source':[text+'\n']})
        contents.append({'cell_type':'code','metadata':{'tags':['parameters']} if params else {},'source':[s+'\n' for s in code.strip().splitlines()],'outputs':[],'execution_count':None})
    (ROOT/'fabric/notebooks'/name).write_text(json.dumps({'nbformat':4,'nbformat_minor':5,'metadata':{'kernelspec':{'display_name':'Synapse PySpark','language':'python','name':'synapse_pyspark'},'language_info':{'name':'python'}},'cells':contents},indent=2)+'\n')
params='''# Attach the SAME default Lakehouse to all three notebooks before running.
project_path = "/lakehouse/default/Files/clearledger_project"
batch_id = "review_001"'''
nb('00_bronze_snapshot.ipynb','# 00 · Keep the evidence',[("Parameters. Upload data/raw, scripts and docs/table-contract.json below project_path. A batch ID must never be reused for changed inputs.",params,True),("Validate a safe batch ID, hash raw sources and code, then preserve the original input files.",'''
from pathlib import Path
import hashlib, json, shutil, re
source=Path(project_path)
assert re.fullmatch(r"[A-Za-z0-9_-]{1,64}", batch_id), "Unsafe batch ID"
files=list((source/"data/raw").glob("*"))+list((source/"scripts").glob("*.py"))+[source/"docs/table-contract.json"]
manifest={str(p.relative_to(source)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files) if p.is_file()}
assert len(manifest)>=10, "Missing source files"
bronze=Path('/lakehouse/default/Files/clearledger_bronze')/batch_id
marker=bronze/'manifest.json'
if marker.exists():
    assert json.loads(marker.read_text())==manifest, 'Batch is immutable; choose a new batch_id'
    for relative, digest in manifest.items():
        assert hashlib.sha256((bronze/relative).read_bytes()).hexdigest()==digest, 'Snapshot was modified'
else:
    assert not bronze.exists(), 'Partial snapshot: use a new batch ID after investigating'
    bronze.mkdir(parents=True)
    for relative in manifest:
        dest=bronze/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source/relative,dest)
    marker.write_text(json.dumps(manifest,indent=2))
print('Bronze ready:',batch_id,len(manifest),'files')
''',False)])
nb('01_validate_publish.ipynb','# 01 · From messy attempts to explicit facts',[("Use the same batch_id as the bronze notebook.",params,True),("Verify the frozen inputs, execute the portable reference transform, then publish explicitly typed Delta tables. The small sample uses Python on the driver for auditability; scale-out production transformations belong in Spark.",'''
from pathlib import Path
import sys, json, shutil, hashlib, re
assert re.fullmatch(r"[A-Za-z0-9_-]{1,64}",batch_id)
bronze=Path('/lakehouse/default/Files/clearledger_bronze')/batch_id
manifest=json.loads((bronze/'manifest.json').read_text())
for relative,digest in manifest.items():
    assert hashlib.sha256((bronze/relative).read_bytes()).hexdigest()==digest, 'Bronze integrity failure'
work=Path('/lakehouse/default/Files/clearledger_runs')/batch_id
(work/'data/raw').mkdir(parents=True,exist_ok=True)
for p in (bronze/'data/raw').iterdir(): shutil.copy2(p,work/'data/raw'/p.name)
sys.path.insert(0,str(bronze/'scripts'))
import pipeline, importlib
importlib.reload(pipeline)
bundle=pipeline.run(work)
from pyspark.sql.types import StructType, StructField, StringType, LongType, DateType
contract=json.loads((bronze/'docs/table-contract.json').read_text())
types={'string':StringType(),'int64':LongType(),'dateTime':DateType()}
for path in sorted((work/'data/gold').glob('*.csv')):
    struct=StructType([StructField(k,types[v],True) for k,v in contract[path.stem].items()])
    frame=spark.read.option('header',True).option('mode','FAILFAST').schema(struct).csv(str(path))
    frame.write.format('delta').mode('overwrite').option('overwriteSchema','true').saveAsTable(path.stem.lower())
print('Validated and published',bundle['totals']['Attempts'],'attempts. Quarantine is a separate table.')
# The small teaching load replaces each table. Do not expose partial multi-table updates to readers.
# A production pipeline needs staged versioned tables, an atomic publish pointer and lineage/run controls.
''',False)])
nb('02_cash_forecast.ipynb','# 02 · A baseline we can explain',[("Same Lakehouse and batch ID. Run only after notebook 01 succeeds.",params,True),("Run the chronological validation, compare two baselines and log each candidate to a Fabric MLflow experiment. Forecast is global and does not inherit payment filters.",'''
from pathlib import Path
import sys,re,importlib
assert re.fullmatch(r"[A-Za-z0-9_-]{1,64}",batch_id)
bronze=Path('/lakehouse/default/Files/clearledger_bronze')/batch_id
work=Path('/lakehouse/default/Files/clearledger_runs')/batch_id
sys.path.insert(0,str(bronze/'scripts'))
import forecast
importlib.reload(forecast)
result=forecast.run(work)
import mlflow
mlflow.set_experiment('ClearLedger cash baseline')
for candidate in result['runs']:
    with mlflow.start_run(run_name=candidate['method']+'-'+batch_id):
        mlflow.log_params({'batch_id':batch_id,'method':candidate['method'],'training_end':result['trainEnd'],'validation_days':14,'forecast_days':7})
        mlflow.log_metrics({'validation_mae_usd':candidate['maeCents']/100,'validation_wape':candidate['wape']})
        mlflow.log_artifact(str(work/'data/forecast.json'))
from pyspark.sql.types import StructType,StructField,DateType,LongType,StringType
schema=StructType([StructField('Date',DateType()),StructField('ActualCents',LongType()),StructField('PredictedCents',LongType()),StructField('Phase',StringType())])
spark.read.option('header',True).schema(schema).csv(str(work/'data/gold/Forecast.csv')).write.format('delta').mode('overwrite').option('overwriteSchema','true').saveAsTable('forecast')
print('Selected:',result['selected'])
''',False)])
# Warehouse DDL, refresh and reconciliation. Same-workspace cross-database reads.
contract=json.loads((ROOT/'docs/table-contract.json').read_text())
sql=['-- Run in a dedicated Fabric Warehouse. Replace clearledger_lh with YOUR Lakehouse SQL database name.','-- First-time setup. Tables are intentionally not dropped automatically.']
for name,columns in contract.items():
    defs=',\n  '.join('['+c+'] '+{'string':'varchar(200)','int64':'bigint','dateTime':'date'}[t]+' NULL' for c,t in columns.items())
    sql.append(f'CREATE TABLE dbo.[{name.lower()}] (\n  {defs}\n);')
(ROOT/'fabric/warehouse/01_create_tables.sql').write_text('\n\n'.join(sql)+'\n')
loads=['-- Run after all notebooks and SQL endpoint synchronization have completed.','-- Full sample snapshot refresh, inside one transaction. Never use this against production tables.','BEGIN TRANSACTION;']
for name,columns in contract.items():
    cols=', '.join('['+c+']' for c in columns)
    loads+= [f'DELETE FROM dbo.[{name.lower()}];',f'INSERT INTO dbo.[{name.lower()}] ({cols}) SELECT {cols} FROM [clearledger_lh].[dbo].[{name.lower()}];']
loads+=['COMMIT TRANSACTION;']
(ROOT/'fabric/warehouse/02_load_snapshot.sql').write_text('\n'.join(loads)+'\n')
recon='''-- Full-batch identity: all residuals should be 0. Integer cents prevent floating-point drift.
SELECT SUM(ProcessedCents-FeeCents-OutstandingCents+VarianceCents-BankCreditCents) AS CashBridgeResidualCents,
       SUM(ExpectedNetCents-ExpectedSettledCents-OutstandingCents) AS NetReceiptResidualCents,
       SUM(BankCreditCents-ExpectedSettledCents-VarianceCents) AS BankResidualCents
FROM dbo.factpayment;
-- Per-payment journal control: zero rows expected.
SELECT JournalID, SUM(DebitCents-CreditCents) AS ImbalanceCents
FROM dbo.journal GROUP BY JournalID HAVING SUM(DebitCents-CreditCents) <> 0;
-- Stable grain: zero rows expected.
SELECT PaymentID, COUNT(*) AS RowsPerPayment FROM dbo.factpayment GROUP BY PaymentID HAVING COUNT(*)<>1;
-- Review only; a bank difference is not evidence of fraud.
SELECT TOP 100 PaymentID, DueDate, SettlementDate, OutstandingCents, VarianceCents, ReviewReason
FROM dbo.factpayment WHERE Exception=1 OR OverdueCents>0 ORDER BY OverdueCents DESC, VarianceCents;
'''
(ROOT/'fabric/warehouse/03_reconcile.sql').write_text(recon)
activities=[]
for i,name in enumerate(['BronzeSnapshot','ValidatePublish','CashForecast']):
    activities.append({'name':name,'type':'TridentNotebook','dependsOn':[] if i==0 else [{'activity':['BronzeSnapshot','ValidatePublish'][i-1],'dependencyConditions':['Succeeded']}],'policy':{'timeout':'0.00:30:00','retry':0,'retryIntervalInSeconds':30},'typeProperties':{'notebookId':f'REPLACE_NOTEBOOK_{i}_ID','workspaceId':'REPLACE_WORKSPACE_ID','parameters':{'batch_id':{'value':{'value':'@pipeline().parameters.batch_id','type':'Expression'},'type':'string'},'project_path':{'value':'/lakehouse/default/Files/clearledger_project','type':'string'}}}})
(ROOT/'fabric/pipelines/notebook-chain.template.json').write_text(json.dumps({'properties':{'parameters':{'batch_id':{'type':'string','defaultValue':'review_001'}},'activities':activities}},indent=2)+'\n')
print('Created 3 notebooks, Warehouse DDL/load/reconciliation and pipeline authoring template.')
