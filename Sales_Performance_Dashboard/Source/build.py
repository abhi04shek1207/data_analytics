"""Run from this directory. Money is stored in ten-thousandths of a dollar."""
import pandas as pd, sqlite3,json,csv
from decimal import Decimal
from pathlib import Path
def clean(d):
    d=d.copy()
    dates=pd.to_datetime(d['Order Date'],format='%d/%m/%Y',errors='coerce')
    n=pd.to_numeric(d.Sales,errors='coerce')
    reason=pd.Series('',index=d.index)
    reason[d['Row ID'].duplicated()]='duplicate ID'
    reason[dates.isna()]='invalid date'
    reason[n.lt(0)]='negative - investigate return'
    reason[n.isna() | d.drop(columns='Postal Code').isna().any(axis=1)]='missing or invalid field'
    bad=d[reason!=''].assign(reason=reason[reason!=""])
    good=d[reason==''].copy()
    good['Order Date']=dates.dt.strftime('%Y-%m-%d')
    good['Postal Code']=good['Postal Code'].fillna('Unknown')
    good['amount4']=good.Sales.map(lambda x:int(Decimal(x)*10000))
    return good,bad
raw=pd.read_csv('train.csv',dtype=str)
test=raw.head(5).copy()
test.loc[1,'Sales']='-1'
test.loc[2,'Order Date']='31/02/2018'
test.loc[3,'Customer ID']=None
test.loc[4,'Row ID']=test.loc[0,'Row ID']
assert clean(test)[1].reason.nunique()==4
d,bad=clean(raw)
bad.to_csv('exceptions.csv',index=False)
d.columns=[x.lower().replace(' ','_').replace('-','_') for x in d]
tables={}
for table,key,fields in [('calendar','day_key',['order_date']),('product','product_key',['product_name','category','sub_category']),('market','market_key',['region','state','city'])]:
    dim=d[fields].drop_duplicates().sort_values(fields).reset_index(drop=True)
    dim.insert(0,key,dim.index+1)
    tables[table]=dim
    d=d.merge(dim,validate='many_to_one')
tables['sale']=d['row_id order_id customer_id segment day_key product_key market_key amount4'.split()]
db=sqlite3.connect(':memory:')
for name,t in tables.items():
    t.to_csv(name+'.csv',index=False)
    t.to_sql(name,db,index=False)
db.executescript(Path('views.sql').read_text())
out=pd.read_sql('select * from sales_detail order by row_id',db)
out.to_csv('detail.csv',index=False)
for field,file in [('month_start','monthly'),('product_name','ranking'),('region','regional')]:
    t=pd.read_sql(f'select {field}, sum(amount4) as amount4 from sales_detail group by {field} order by '+(field if file=='monthly' else 'amount4 desc, '+field),db)
    expected=d.groupby(d.order_date.str[:7] if file=='monthly' else field).amount4.sum().to_dict()
    assert dict(t.values.tolist())==expected
    t['usd']=t.amount4/10000
    t.to_csv(file+'.csv',index=False)
    print(t.nlargest(1,'usd'))
total=sum(Decimal(x['Sales']) for x in csv.DictReader(open('train.csv',encoding='utf8')))
assert len(raw)==len(out)==out.row_id.nunique() and int(out.amount4.sum())==total*10000
print(total,out.order_id.nunique(),out.customer_id.nunique())
Path('audit.txt').write_text(f"""CSV rows {len(raw)} | pandas {len(d)} | SQLite joined {len(out)}
CSV USD {total} | joined USD {Decimal(int(out.amount4.sum()))/10000} | variance 0%
Missing postal codes {raw['Postal Code'].isna().sum()} | repeated IDs {raw['Row ID'].duplicated().sum()} | rejected {len(bad)}
All monthly, regional and product group sums match. Four injected defect checks passed.
Oracle and Power BI pending independent execution.""")
Path('Dashboard.html').write_text(Path('template.html').read_text().replace('DATA_HERE',out.to_json(orient='values').replace('</','<\\/')))
