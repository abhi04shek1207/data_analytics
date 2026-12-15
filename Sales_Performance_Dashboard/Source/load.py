"""Use a fresh Oracle schema. DDL commits automatically."""
import csv,oracledb,getpass
with oracledb.connect(user=input('User > '),password=getpass.getpass(),dsn=input('Host:port/service > ')) as db:
    with db.cursor() as c:
        for script in ['schema.sql','views.sql']:
            for query in open(script).read().split(';'):
                if query.strip(): c.execute(query.strip())
        for name in ['calendar','market','product','sale']:
            with open(name+'.csv',encoding='utf8',newline='') as f:
                rows=csv.reader(f)
                fields=next(rows)
                binds=','.join(':'+str(i+1) for i in range(len(fields)))
                c.executemany(f'insert into {name} values ({binds})',list(rows))
        c.execute('select count(*), sum(amount4) from sales_detail')
        result=c.fetchone()
        if result!=(9800,22615367827): raise ValueError(result)
        db.commit()
        print('Oracle verified',result)
