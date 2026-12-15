"""Generate an editable PBIP with embedded data. Refresh in Desktop before use."""
import json,base64,zlib,csv
from pathlib import Path
def put(path,obj):
    f=Path('PowerBI',path)
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(json.dumps(obj,indent=2),encoding='utf8')
put('Retail.pbip',dict(version='1.0',artifacts=[dict(report=dict(path='Retail.Report'))],settings=dict(enableAutoRecovery=True)))
put('Retail.Report/definition.pbir',dict(version='1.0',datasetReference=dict(byPath=dict(path='../Retail.SemanticModel'))))
put('Retail.SemanticModel/definition.pbism',dict(version='1.0',settings={}))
cols=next(csv.reader(open('detail.csv')))
blob=base64.b64encode(zlib.compress(Path('detail.csv').read_bytes())[2:-4]).decode()
expr=['let','  Bytes = Binary.Decompress(Binary.FromText(Text.Combine({'+','.join('"'+blob[i:i+24000]+'"' for i in range(0,len(blob),24000))+'}),BinaryEncoding.Base64),Compression.Deflate),','  Source = Table.PromoteHeaders(Csv.Document(Bytes,[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv])),','  Typed = Table.TransformColumnTypes(Source,{{"amount4",Int64.Type},{"order_date",type date}},"en-US"),','  Years = Table.AddColumn(Typed,"Year",each Date.ToText([order_date],"yyyy"),type text)','in Years']
measures={'Sales':'DIVIDE(SUM(Retail[amount4]),10000)','Orders':'DISTINCTCOUNT(Retail[order_id])','Customers':'DISTINCTCOUNT(Retail[customer_id])','Average order':'DIVIDE([Sales],[Orders])','Lines':'COUNTROWS(Retail)','Variance':'DIVIDE([Sales]-2261536.7827,2261536.7827)','Top sales':'IF(CONTAINS(TOPN(10,ALLSELECTED(Retail[product_name]),[Sales],DESC,Retail[product_name],ASC),Retail[product_name],SELECTEDVALUE(Retail[product_name])),[Sales])'}
Path('Measures.dax').write_text('\n\n'.join(k+' = '+v for k,v in measures.items()))
table=dict(name='Retail',columns=[dict(name=k,sourceColumn=k,dataType={'amount4':'int64','order_date':'dateTime'}.get(k,'string'),summarizeBy='none') for k in cols+['Year']],partitions=[dict(name='Retail',mode='import',source=dict(type='m',expression=expr))],measures=[dict(name=k,expression=v,formatString='0.0000%' if k=='Variance' else '$#,0.00' if k in ['Sales','Average order','Top sales'] else '#,0') for k,v in measures.items()])
put('Retail.SemanticModel/model.bim',dict(name='Retail',compatibilityLevel=1567,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=[table])))
visuals=[]
def add(kind,x,y,w,h,roles,sort=None):
    j=len(visuals)
    pos=dict(x=x,y=y,z=j,width=w,height=h,tabOrder=j)
    sel=[]; projections={}
    for role,keys in roles.items():
        projections[role]=[]
        for key in keys:
            ref='Retail.'+key
            field={'Measure' if key in measures else 'Column':dict(Expression=dict(SourceRef=dict(Source='r')),Property=key)}
            sel.append(dict(**field,Name=ref))
            projections[role].append(dict(queryRef=ref))
    q=dict(Version=2,From=[dict(Name='r',Entity='Retail',Type=0)],Select=sel)
    if sort!=None:q['OrderBy']=[dict(Direction=1 if sort==0 else 2,Expression={k:v for k,v in sel[sort].items() if k!='Name'})]
    single=dict(visualType=kind,projections=projections,prototypeQuery=q,drillFilterOtherVisuals=True)
    config=dict(name=f'{j+1:020x}',layouts=[dict(id=0,position=pos)],singleVisual=single)
    visuals.append(dict(**pos,config=json.dumps(config),filters='[]'))
for i,k in enumerate(['region','category','segment','Year']):add('slicer',i*320,0,315,135,{'Values':[k]})
for i,k in enumerate(list(measures)[:5]):add('card',i*256,140,250,110,{'Values':[k]})
add('lineChart',0,260,670,225,{'Category':['month_start'],'Y':['Sales']},0)
add('barChart',0,490,670,225,{'Category':['region','state'],'Y':['Sales']},2)
add('barChart',680,260,595,455,{'Category':['product_name'],'Y':['Top sales']},1)
put('Retail.Report/report.json',dict(config=json.dumps(dict(version='5.55',activeSectionIndex=0,settings=dict(useStylableVisualContainerHeader=True))),layoutOptimization=0,resourcePackages=[],sections=[dict(name='ReportSection',displayName='Sales performance',filters='[]',ordinal=0,visualContainers=visuals,config='{}',displayOption=1,width=1280,height=720)]))
assert zlib.decompress(base64.b64decode(blob),-15)==Path('detail.csv').read_bytes()
