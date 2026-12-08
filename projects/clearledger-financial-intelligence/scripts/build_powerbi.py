"""Generate editable PBIP/PBIR report source; native Desktop validation is a separate gate."""
import csv,json,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'powerbi';BASE='https://developer.microsoft.com/json-schemas/'
def save(path,obj):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,indent=2)+'\n')
def schema(p):return BASE+p+'/schema.json'
def expr(v):return {'expr':{'Literal':{'Value':v}}}
def col(t,c):return {'Column':{'Expression':{'SourceRef':{'Entity':t}},'Property':c}}
def meas(m):return {'Measure':{'Expression':{'SourceRef':{'Entity':'FactPayment'}},'Property':m}}
USD='$#,0.00;($#,0.00);$0.00'
MEASURES={
'Attempts':('COUNTROWS(FactPayment)','#,0'),
'Captured Payments':('SUM(FactPayment[Captured])','#,0'),
'Capture Rate':('DIVIDE([Captured Payments], [Attempts])','0.0%'),
'Captured Volume':('DIVIDE(SUM(FactPayment[ProcessedCents]),100)',USD),
'Processing Fees':('DIVIDE(SUM(FactPayment[FeeCents]),100)',USD),
'Effective Fee Rate':('DIVIDE([Processing Fees],[Captured Volume])','0.00%'),
'Expected Net Receipts':('DIVIDE(SUM(FactPayment[ExpectedNetCents]),100)',USD),
'Expected Settled':('DIVIDE(SUM(FactPayment[ExpectedSettledCents]),100)',USD),
'Cash Received':('DIVIDE(SUM(FactPayment[BankCreditCents]),100)',USD),
'Outstanding Net':('DIVIDE(SUM(FactPayment[OutstandingCents]),100)',USD),
'Overdue Net':('DIVIDE(SUM(FactPayment[OverdueCents]),100)',USD),
'Bank Difference':('DIVIDE(SUM(FactPayment[VarianceCents]),100)',USD),
'Bank Exceptions':('SUM(FactPayment[Exception])','#,0'),
'Settled Payments':('SUM(FactPayment[Settled])','#,0'),
'On Time Settlement':('IF([Settled Payments]>0,1-DIVIDE(SUM(FactPayment[LateSettlement]),[Settled Payments]))','0.0%'),
'Reconciliation Residual':('DIVIDE(SUMX(FactPayment,FactPayment[ProcessedCents]-FactPayment[FeeCents]-FactPayment[OutstandingCents]+FactPayment[VarianceCents]-FactPayment[BankCreditCents]),100)',USD),
'Active Merchants':('DISTINCTCOUNT(FactPayment[MerchantKey])','#,0'),
'Average Captured Ticket':('DIVIDE([Captured Volume],[Captured Payments])',USD),
'Scenario Fee Change':('[Captured Volume]*SELECTEDVALUE(FeeScenario[BasisPoints],0)/10000',USD),
'Scenario Total Fees':('[Processing Fees]+[Scenario Fee Change]',USD),
'Forecast Cash':('DIVIDE(SUM(Forecast[PredictedCents]),100)',USD),
'Actual Validation Cash':('IF(SELECTEDVALUE(Forecast[Phase])="Validation",DIVIDE(SUM(Forecast[ActualCents]),100))',USD),
'Journal Imbalance':('DIVIDE(SUM(Journal[DebitCents])-SUM(Journal[CreditCents]),100)',USD),
}
def main():
    tables=[];contracts={}
    for p in sorted((ROOT/'data/gold').glob('*.csv')):
        rows=list(csv.DictReader(p.open()));names=list(rows[0]);types={}
        for k in names:
            if k in ['Date','DueDate','SettlementDate','JournalDate']:typ='dateTime'
            elif k.endswith('Cents') or k.endswith('Key') or k in ['Captured','Settled','LateSettlement','Exception','Rows','SourceRow','FeeBps']:typ='int64'
            else:typ='string'
            types[k]=typ
        contracts[p.stem]=types
        mtypes={'dateTime':'type date','int64':'Int64.Type','string':'type text'}
        conv=', '.join('{"'+k+'", '+mtypes[t]+'}' for k,t in types.items());datecols=[k for k,t in types.items() if t=='dateTime']
        normalize='Table.ReplaceValue(Raw,"",null,Replacer.ReplaceValue,{'+','.join('"'+k+'"' for k in datecols)+'})' if datecols else 'Raw'
        m=f'''let
    Raw = if SourceMode = "Fabric" then Sql.Database(FabricServer,FabricDatabase){{[Schema="dbo",Item="{p.stem.lower()}"]}}[Data]
          else Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/{p.name}"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),[PromoteAllScalars=true]),
    Normalized = {normalize},
    Typed = Table.TransformColumnTypes(Normalized,{{{conv}}},"en-US")
in Typed'''
        columns=[]
        for k,t in types.items():
            c={'name':k,'dataType':t,'sourceColumn':k,'summarizeBy':'none','lineageTag':str(uuid.uuid5(uuid.NAMESPACE_URL,'clearledger/'+p.stem+'/'+k))}
            if k.endswith('Key') or k.endswith('Cents'):c['isHidden']=True
            if t=='dateTime':c['formatString']='yyyy-MM-dd'
            columns.append(c)
        tab={'name':p.stem,'columns':columns,'partitions':[{'name':p.stem,'mode':'import','source':{'type':'m','expression':m.splitlines()}}]}
        if p.stem=='FactPayment':tab['measures']=[{'name':n,'expression':dax,'formatString':fmt,'displayFolder':'Finance desk','description':'See docs/metric-contract.md. Money stored in cents; measures show dollars.'} for n,(dax,fmt) in MEASURES.items()]
        tables.append(tab)
    tables.append({'name':'FeeScenario','columns':[{'name':'BasisPoints','dataType':'int64','sourceColumn':'BasisPoints','summarizeBy':'none'}],'partitions':[{'name':'FeeScenario','mode':'import','source':{'type':'m','expression':['let Values = Table.FromList(List.Numbers(-50,21,5),Splitter.SplitByNothing(),{"BasisPoints"}), Typed=Table.TransformColumnTypes(Values,{{"BasisPoints",Int64.Type}}) in Typed']}}]})
    params=[{'name':n,'kind':'m','expression':json.dumps(v)+' meta [IsParameterQuery=true,Type="Text",IsParameterQueryRequired=true]'} for n,v in [('DataFolder','C:/ClearLedger/data/gold'),('SourceMode','Local'),('FabricServer','REPLACE_WITH_WAREHOUSE_SQL_ENDPOINT'),('FabricDatabase','clearledger_wh')]]
    model={'name':'ClearLedger','compatibilityLevel':1600,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','sourceQueryCulture':'en-US','tables':tables,'expressions':params,'relationships':[{'name':str(uuid.uuid5(uuid.NAMESPACE_URL,'clearledger'+d)),'fromTable':'FactPayment','fromColumn':d+'Key','toTable':'Dim'+d,'toColumn':d+'Key','crossFilteringBehavior':'oneDirection'} for d in ['Date','Merchant','Channel']],'roles':[{'name':'SouthRegionExample','modelPermission':'read','tablePermissions':[{'name':'DimMerchant','filterExpression':'[Region] = "South"'},{'name':'Forecast','filterExpression':'FALSE()'},{'name':'Journal','filterExpression':'FALSE()'},{'name':'Quarantine','filterExpression':'FALSE()'},{'name':'DataQuality','filterExpression':'FALSE()'}]}]}}
    save(OUT/'ClearLedger.SemanticModel/model.bim',model)
    save(OUT/'ClearLedger.SemanticModel/definition.pbism',{'$schema':schema('fabric/item/semanticModel/definitionProperties/1.0.0'),'version':'4.0','settings':{}})
    save(OUT/'ClearLedger.pbip',{'$schema':schema('fabric/pbip/pbipProperties/1.0.0'),'version':'1.0','artifacts':[{'report':{'path':'ClearLedger.Report'}}],'settings':{'enableAutoRecovery':True}})
    report=OUT/'ClearLedger.Report';save(report/'definition.pbir',{'$schema':schema('fabric/item/report/definitionProperties/2.0.0'),'version':'4.0','datasetReference':{'byPath':{'path':'../ClearLedger.SemanticModel'}}})
    save(report/'definition/version.json',{'$schema':schema('fabric/item/report/definition/versionMetadata/1.0.0'),'version':'4.0.0'})
    save(report/'definition/report.json',{'$schema':schema('fabric/item/report/definition/report/3.0.0'),'themeCollection':{}})
    pages=[('overview','01 Payment-to-cash overview'),('settlement','02 Settlement and controls'),('fees','03 Fees and scenarios'),('merchants','04 Merchant performance'),('forecast','05 Cash forecast — global'),('quality','06 Data confidence — global'),('explorer','07 Payment explorer')]
    save(report/'definition/pages/pages.json',{'$schema':schema('fabric/item/report/definition/pagesMetadata/1.0.0'),'pageOrder':[x[0] for x in pages],'activePageName':'overview'})
    count=0
    for name,title in pages:
        folder=report/'definition/pages'/name
        save(folder/'page.json',{'$schema':schema('fabric/item/report/definition/page/2.0.0'),'name':name,'displayName':title,'displayOption':'FitToPage','height':960,'width':1440,'objects':{'background':[{'properties':{'color':{'solid':{'color':expr("'#F3F6F8'")}},'transparency':expr('0D')}}]}})
        n=0
        def visual(kind,title,x,y,w,h,fields,sync=None):
            nonlocal n,count
            n+=1;count+=1;vn=name+'_'+str(n).zfill(2)
            query={role:{'projections':[{'field':field,'queryRef':ref,'nativeQueryRef':ref.split('.')[-1]} for field,ref in fs]} for role,fs in fields.items()}
            v={'visualType':kind,'query':{'queryState':query},'visualContainerObjects':{'title':[{'properties':{'show':expr('true'),'text':expr("'"+title.replace("'","''")+"'"),'fontSize':expr('14D'),'fontColor':{'solid':{'color':expr("'#183143'")}}}}],'background':[{'properties':{'show':expr('true'),'color':{'solid':{'color':expr("'#FFFFFF'")}},'transparency':expr('0D')}}]}}
            if sync:v['syncGroup']={'groupName':sync,'fieldChanges':True,'filterChanges':True}
            save(folder/'visuals'/vn/'visual.json',{'$schema':schema('fabric/item/report/definition/visualContainer/2.4.0'),'name':vn,'position':{'x':x,'y':y,'z':n,'width':w,'height':h,'tabOrder':n},'visual':v})
        def c(t,k):return(col(t,k),t+'.'+k)
        def m(k):return(meas(k),'FactPayment.'+k)
        if name not in ['forecast','quality']:
            for i,(t,k) in enumerate([('DimDate','Month'),('DimMerchant','Region'),('DimChannel','Channel'),('DimMerchant','Sector')]):visual('slicer',k,20+i*355,15,335,90,{'Values':[c(t,k)]},k)
            cards={'settlement':['Outstanding Net','Overdue Net','Bank Difference','On Time Settlement'],'fees':['Processing Fees','Effective Fee Rate','Scenario Fee Change','Scenario Total Fees'],'merchants':['Active Merchants','Captured Volume','Capture Rate','Overdue Net']}.get(name,['Captured Volume','Cash Received','Outstanding Net','Capture Rate'])
            for i,k in enumerate(cards):visual('card',k,20+i*355,125,335,120,{'Values':[m(k)]})
        if name=='overview':
            visual('lineChart','Payment-date cohort: captured volume and cash received',20,265,850,300,{'Category':[c('DimDate','Date')],'Y':[m('Captured Volume'),m('Cash Received')]})
            visual('clusteredBarChart','Captured volume by sector',890,265,530,300,{'Category':[c('DimMerchant','Sector')],'Y':[m('Captured Volume')]})
            visual('tableEx','Settlement bridge — amounts in USD, not company revenue',20,585,1400,345,{'Values':[c('DimChannel','Channel'),m('Captured Volume'),m('Processing Fees'),m('Outstanding Net'),m('Bank Difference'),m('Cash Received'),m('Reconciliation Residual')]})
        elif name=='settlement':
            visual('clusteredBarChart','Outstanding and overdue by region',20,265,690,260,{'Category':[c('DimMerchant','Region')],'Y':[m('Outstanding Net'),m('Overdue Net')]})
            visual('clusteredBarChart','Bank exceptions by channel',730,265,690,260,{'Category':[c('DimChannel','Channel')],'Y':[m('Bank Exceptions')]})
            visual('tableEx','Review by payment — filter ReviewReason to focus the queue',20,545,1400,385,{'Values':[c('FactPayment','PaymentID'),c('DimMerchant','Merchant'),c('FactPayment','DueDate'),c('FactPayment','SettlementDate'),c('FactPayment','ReviewReason'),m('Outstanding Net'),m('Bank Difference')]})
        elif name=='fees':
            visual('slicer','Rate change, bps — select one; default 0',20,265,400,180,{'Values':[c('FeeScenario','BasisPoints')]})
            visual('clusteredBarChart','Fees by channel',440,265,980,260,{'Category':[c('DimChannel','Channel')],'Y':[m('Processing Fees')]})
            visual('tableEx','Sensitivity only — fixed fees and volume held unchanged',20,545,1400,385,{'Values':[c('DimChannel','Channel'),m('Captured Volume'),m('Processing Fees'),m('Effective Fee Rate'),m('Scenario Fee Change'),m('Scenario Total Fees')]})
        elif name=='merchants':
            visual('clusteredBarChart','Capture rate by region',20,265,690,260,{'Category':[c('DimMerchant','Region')],'Y':[m('Capture Rate')]})
            visual('clusteredBarChart','Overdue net by sector',730,265,690,260,{'Category':[c('DimMerchant','Sector')],'Y':[m('Overdue Net')]})
            visual('tableEx','Merchant scorecard',20,545,1400,385,{'Values':[c('DimMerchant','Merchant'),c('DimMerchant','Sector'),m('Captured Volume'),m('Capture Rate'),m('Outstanding Net'),m('Bank Exceptions')]})
        elif name=='forecast':
            visual('slicer','Phase — global scope, independent of payment filters',20,20,1400,90,{'Values':[c('Forecast','Phase')]})
            visual('lineChart','Bank-date cash baseline — actuals only exist in Validation phase',20,130,1400,420,{'Category':[c('Forecast','Date')],'Y':[m('Forecast Cash'),m('Actual Validation Cash')]})
            visual('tableEx','Daily validation / forecast — see model card for error metrics',20,570,1400,360,{'Values':[c('Forecast','Date'),c('Forecast','Phase'),m('Forecast Cash'),m('Actual Validation Cash')]})
        elif name=='quality':
            visual('card','Full-batch journal imbalance — expected zero',20,20,600,120,{'Values':[m('Journal Imbalance')]})
            visual('tableEx','Full-batch source row accounting',20,160,690,330,{'Values':[c('DataQuality','Rule'),c('DataQuality','Rows')]})
            visual('tableEx','Quarantined input rows',730,160,690,330,{'Values':[c('Quarantine','SourceRow'),c('Quarantine','PaymentID'),c('Quarantine','Reason')]})
            visual('tableEx','Operational clearing journal — amounts in cents',20,510,1400,420,{'Values':[c('Journal','JournalID'),c('Journal','Account'),c('Journal','DebitCents'),c('Journal','CreditCents')]})
        else:visual('tableEx','Payment details — filter or select an ID',20,265,1400,665,{'Values':[c('FactPayment','PaymentID'),c('DimDate','Date'),c('DimMerchant','Merchant'),c('DimChannel','Channel'),c('FactPayment','Status'),c('FactPayment','ReviewReason'),m('Captured Volume'),m('Processing Fees'),m('Cash Received'),m('Outstanding Net')]})
    save(ROOT/'docs/table-contract.json',contracts)
    save(OUT/'ClearLedger-theme.json',{'name':'ClearLedger','dataColors':['#006E68','#BC7137','#244252','#84CDB4','#AE3940'],'background':'#F3F6F8','foreground':'#183143','tableAccent':'#006E68'})
    (OUT/'measures.dax').write_text('\n\n'.join(n+' =\n'+d for n,(d,_) in MEASURES.items())+'\n')
    print(f'Built {len(pages)} native report pages, {count} visuals, {len(MEASURES)} measures, {len(tables)} tables.')
if __name__=='__main__':main()
