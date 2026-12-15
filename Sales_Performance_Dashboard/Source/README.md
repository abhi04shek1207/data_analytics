# Sales Performance Dashboard
Abhishek Bhardwaj · B.Tech CSE · ABES Engineering College

Open the parent folder’s **Dashboard.html** in Chrome or Edge after extracting the ZIP. It works offline. Read **Report.pdf** for the problem statement, star schema, metric definitions, insights and quality review. **Demo.mp4** is a 35-second captioned walkthrough of the HTML dashboard.

![Dashboard](overview.png)

## Reproduce the results
Use Python 3.11+ in this directory. Run these commands in a terminal.

    python -m pip install -r requirements.txt
    python build.py
    python powerbi.py

Source is Rohit Sahoo's [Superstore Sales Dataset](https://www.kaggle.com/datasets/rohitsahoo/sales-forecasting), train.csv. Keep the original file unchanged. Check source redistribution rights before sharing publicly. The raw data contains names. Use a private repository for coursework.

build.py reads day/month/year dates, keeps the first occurrence of each Row ID and sends repeat IDs, missing required values, invalid dates and negative sales to exceptions.csv for review. It retains sales with missing postal codes. Repeated Order IDs are legitimate line items. The script asserts the supplied CSV reconciles without loss. For a replacement source with rejected lines, investigate exceptions before proceeding. Prices use integer ten-thousandths of a dollar. The calendar stores ISO dates for portable joins. Product dimension grain is name, category and subcategory. The ranking combines identical product names. See audit.txt and the monthly, ranking and regional CSVs. Report and demo are fixed snapshots for the included dataset. Run python report.py to recreate the PDF with the included overview image.

## Oracle
Use a fresh schema with table, tablespace and view privileges. Run python load.py and enter your own database user, password and host:port/service. The loader creates schema.sql and views.sql objects, loads the four CSV tables using bound parameters and commits only after the join matches the baseline. DDL commits separately. Run queries.sql in SQL Developer for KPI, ranking, monthly window and regional results. Save the output as evidence. Oracle execution is pending.

## Power BI Desktop for Windows
The editable PBIP is generated source, untested in Desktop. Keep both sibling folders beside Retail.pbip. Open PowerBI/Retail.pbip in Desktop with project support enabled, refresh the embedded CSV model, verify the visuals and use Save As to create Retail.pbix. No native PBIX is included.

Fallback if Desktop rejects the project or to connect to Oracle directly

1. Import detail.csv via Text/CSV or the SALES_DETAIL Oracle view. Rename the table Retail and use the lowercase headers in detail.csv. Set order_date to Date, amount4 to Whole Number, month_start to Text. Add a calculated column with Year = FORMAT(Retail[order_date],"yyyy").
2. Add each definition in Measures.dax separately with New measure. Use the first five measures on cards. Create slicers for region, category, segment and Year.
3. Use month_start ascending and Sales on a line chart. Place region followed by state on a bar chart axis with Sales as the value. Enable drill mode and click West. California should lead at $446,306.46. Drill up and clear filters.
4. Use product_name and Top sales on a horizontal bar chart, sort descending and hide blanks. Compare to ranking.csv rows 1–10. Check November 2018 at $117,938.155 against monthly.csv. Use the PDF as a layout reference.
5. Clear all filters. Show Sales at four decimals and Variance as percent. Expect 9,800 lines and $2,261,536.7827. Capture the unfiltered results. Compare all 48 monthly totals and the top ten to the Oracle query outputs. Only mark complete after both platforms agree and absolute variance is at most 0.1%. Save the PBIX.

## Publish to GitHub
The bundle contains the source commit. From the Source folder use the following commands with Git and GitHub CLI installed. Copy the finished PBIX and verification evidence into the cloned folder before committing them.

    git clone ../Retail.bundle Sales-Performance
    cd Sales-Performance
    gh auth login
    git add .
    git commit -m "Add verified Power BI report and reconciliation evidence"
    gh repo create Sales-Performance --private --source=. --push

Invite your evaluator if required. No remote repository was created.
