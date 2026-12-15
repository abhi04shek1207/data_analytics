from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
import csv
c=Canvas('Report.pdf',pagesize=A4)
c.setTitle('Sales performance | Abhishek Bhardwaj')
c.setAuthor('Abhishek Bhardwaj')
navy='#102F45';teal='#0C756B';pale='#E9F5F2'
def rect(x,y,w,h,col):
 c.setFillColor(col);c.rect(x,y,w,h,stroke=0,fill=1)
def txt(x,y,s,size=11,color=navy,b=False):
 c.setFont('Helvetica-Bold' if b else 'Helvetica',size);c.setFillColor(color);c.drawString(x,y,s)
def page(n,title):
 rect(0,739,596,104,navy);txt(38,805,'RETAIL ANALYTICS     /     SUPERSTORE                                       2015  -  2018',10,'#81DCCB',True)
 txt(38,761,title,26,'white',True)
 txt(38,26,'ABHISHEK BHARDWAJ     /     B.TECH CSE     /     ABES ENGINEERING COLLEGE',9,teal,True);txt(535,26,str(n).zfill(2),10)
def para(y,h,s):
 txt(38,y,h,15,teal,True)
 for i,line in enumerate(simpleSplit(s,'Helvetica',11,518)):txt(38,y-21-i*15,line)
page(1,'Sales performance dashboard')
para(706,'Business question','Which regions, products and months generate the most sales? Retail managers need a consistent way to compare order activity across markets, spot demand peaks and avoid counting a multi-line order more than once.')
c.drawImage('overview.png',35,307,525,328)
para(289,'Sales grew 20.3% in 2018','Annual sales climbed from $600,193 in 2017 to $722,052 in 2018. November 2018 led all 48 months at $117,938. Use November as a planning checkpoint and compare prior years before changing inventory commitments.')
para(187,'The West led, with California accounting for 62.8% of its sales','The West recorded $710,220, ahead of the East by $40,701. California alone contributed $446,306. Review California separately when comparing the two regions to avoid treating one large state as representative of the entire West.')
txt(38,65,'Source    Rohit Sahoo, Superstore Sales Dataset, Kaggle  /  train.csv',10,teal,True)
c.linkURL('https://www.kaggle.com/datasets/rohitsahoo/sales-forecasting',(38,58,520,78))
c.showPage()
page(2,'How sales are measured')
para(706,'Grain and relationships','Each fact row represents one source line. The three dimension keys are unique on the dimension side. Multiple lines can share an order ID, customer ID or product.')
for x,name,fields in [(38,'CALENDAR','day_key  /  order_date'),(217,'PRODUCT','product_key  /  name, category'),(396,'MARKET','market_key  /  region, state, city')]:
 rect(x,563,162,61,pale);txt(x+9,599,name,11,teal,True);txt(x+9,578,fields,9)
 c.setStrokeColor(teal);c.line(x+81,563,x+81,516);txt(x+86,551,'1',9);txt(x+86,522,'N',9)
rect(38,456,520,60,navy);txt(49,493,'SALE    /    row_id (PK)     +     day_key, product_key, market_key (FK)',12,'white',True)
txt(49,471,'order_id     /     customer_id     /     segment     /     amount4',11,'white')
para(425,'KPI definitions','All five measures respond to region, category, customer segment and year. Order value uses only the selected lines of each order. Distinct counts cannot be added across categories.')
for i,(k,f,v) in enumerate([('Total sales','Sum of amount4 divided by 10,000','$2,261,536.78'),('Orders','Distinct order IDs','4,922'),('Customers','Distinct customer IDs','793'),('Average order value','Selected sales divided by distinct orders','$459.48'),('Sales lines','Count of accepted rows','9,800')]):
 y=350-34*i;rect(38,y-9,520,31,pale if i%2==0 else '#F5F8FA');txt(45,y,k,10,navy,True);txt(174,y,f,10);txt(464,y,v,10,teal,True)
para(168,'Ranking and trend rules','Products are grouped by displayed name, sorted by exact sales descending and then by name ascending. Monthly totals use the order date, grouped by calendar year and month. Dollars are assumed from the US geography. Display rounding is applied only after aggregation.')
c.showPage()
page(3,'Quality checks and findings')
para(706,'Row and sales reconciliation','The source sum was recomputed with decimal arithmetic. The local join used SQLite and the same view definition provided for Oracle. Acceptance requires matching counts and absolute sales variance of at most 0.1%.')
for i,(stage,num,val,status) in enumerate([('Stage','Lines','Sales in USD','Result'),('Kaggle CSV','9,800','2,261,536.7827','Baseline'),('pandas','9,800','2,261,536.7827','Pass'),('Local SQL join','9,800','2,261,536.7827','Pass'),('Oracle / Power BI','Pending','Pending','Unverified')]):
 y=625-i*23;rect(38,y-6,520,22,pale);[txt(x,y,s,10,navy,i==0) for x,s in zip([46,205,295,465],[stage,num,val,status])]
para(501,'Exceptions and coverage','Eleven blank postal codes were labelled Unknown during cleaning. All had valid regions. No duplicate row IDs, negative amounts or invalid order dates were found. Four deliberately altered test rows exercised the rejection rules. All product, month and region totals matched the pandas groups.')
para(394,'Technology contributed 36.6% of sales','Technology generated $827,456. The leading copier alone represented 2.7% of all sales. Check order frequency and margins before committing to extra stock. The source lacks cost and quantity, so sales alone cannot establish profitability or unit demand.')
for i,r in enumerate(list(csv.DictReader(open('ranking.csv')))[:10]):
 y=301-23*i;rect(38,y-6,520,22,pale if i%2==0 else '#F5F8FA');txt(44,y,str(i+1),9,teal,True);txt(65,y,r['product_name'],9);txt(482,y,'$'+format(float(r['usd']),',.2f'),10,teal,True)
c.save()
