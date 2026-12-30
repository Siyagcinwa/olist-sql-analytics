# Olist E-Commerce Analytics (SQL Server + Power BI)

> Analysing 100k+ orders from a Brazilian online marketplace to find what drives revenue, how late deliveries hurt customer reviews, and how many customers come back.

![Olist dashboard](visuals/dashboard.png)

## Business questions
1. How has monthly revenue and order volume changed over time?
2. Which product categories bring in the most revenue?
3. How often are orders delivered late, and does lateness hurt review scores?
4. What share of customers come back for a second order?

## Data
Brazilian E-Commerce Public Dataset by Olist (Kaggle): about 100k orders from 2016 to 2018 across 9 related tables. Download the CSVs and place them in `data/` (not committed to Git).

All money values are in Brazilian reais (R$). Revenue is the item price only (shipping excluded).

## Tools
SQL Server (T-SQL: joins, aggregations, GROUP BY / HAVING, CASE, subqueries), SQL Server Management Studio (SSMS), Python (pandas, SQLAlchemy, pyodbc) for loading the data, Power BI for the dashboard.

## Project structure
```
data/                   raw CSVs (ignored by Git)
sql/                    T-SQL analysis queries
results/                query results exported to CSV (used by the dashboard)
visuals/                dashboard screenshot
load_data.py            loads the CSVs into the OlistAnalytics database
olist_dashboard.pbix    Power BI dashboard file
```

## How to run
1. Install SQL Server (Express or LocalDB), SSMS, and the ODBC Driver 17 or 18 for SQL Server.
2. In SSMS, create the database: `CREATE DATABASE OlistAnalytics;`
3. `pip install pandas sqlalchemy pyodbc`
4. Put the Olist CSVs in `data/`
5. Set the `SERVER` line near the top of `load_data.py` to your server name (for example `(localdb)\MSSQLLocalDB` or `localhost\SQLEXPRESS`), then run `python load_data.py`
6. Open `sql/01_analysis_queries.sql` in SSMS and run the queries one at a time
7. To view the dashboard, open `olist_dashboard.pbix` in Power BI Desktop. The dashboard was built from the query results exported to CSV, which are in `results/`.

## Key findings

**1. Fast growth in 2017, then a plateau.**
Monthly orders grew from 750 (Jan 2017) to about 7,000 (Jan 2018) and then stayed between roughly 6,100 and 7,100 per month through Aug 2018. Revenue followed the same pattern, peaking at about R$978k in May 2018.

**2. November 2017 was the standout month.**
Orders jumped 63% from October (4,478 to 7,289) and revenue rose 52% (R$648k to R$988k), likely driven by Black Friday. December then fell 24%, so it looks like a one-off peak rather than a new baseline.

**3. Growth came from order volume, not bigger baskets.**
Comparing January to August of each year (a like-for-like comparison, since 2018 only runs to August), revenue grew about 141% (R$3.0M to R$7.2M) and orders about 140%. Average revenue per order stayed flat at about R$137.

**4. Category leaders differ by volume and by value.**
Health & beauty (R$1.26M) and watches & gifts (R$1.21M) earn the most. Watches & gifts earns almost as much from about half the items (avg ~R$201 per item vs ~R$130). Bed, bath & table sells the most units (11,115) but ranks third on revenue at ~R$93 per item.

**5. Late deliveries are linked to much worse reviews.**
About 8% of reviewed delivered orders arrived after the estimated date. These averaged a review score of 2.57 vs 4.29 for on-time orders, a gap of about 1.7 stars.

**6. Very few customers return.**
Only 3.0% of customers (2,801 of 93,358) placed a second order, so about 97% bought once and never came back.

## Recommendations
1. **Set more realistic delivery estimates and track late deliveries.** Customers react strongly to missed delivery promises. Adding a buffer to estimates and monitoring late-delivery rates by seller and region would protect review scores.
2. **Run a retention campaign after the first delivered order.** With only 3% repeat customers, a follow-up email or voucher offer is the cheapest way to lift revenue without needing new customers.
3. **Prepare for peak periods like Black Friday.** November 2017 showed demand can jump over 60% in a month, so stock and delivery capacity should be planned ahead.

## Dashboard
The Power BI dashboard (screenshot at the top) shows total revenue and orders, monthly revenue from January 2017, the top 10 categories by revenue, and average review score for late vs on-time deliveries, with the key findings alongside.

## Data notes
How the data was filtered, so the numbers can be reproduced:
- Revenue, order and delivery queries use **delivered orders only** (`order_status = 'delivered'`).
- Late deliveries compare the actual delivery date with the estimated delivery date. Orders without a delivery date are excluded.
- Review scores are counted per review, so the few orders with more than one review count more than once.
- Repeat customers are identified by `customer_unique_id`, because `customer_id` changes with every order.
- The category query (query 3) includes all order statuses.
- The geolocation table is not loaded because none of the queries use it.
- The dashboard's monthly chart starts in January 2017, because 2016 has very low volumes.

## Limitations
- Data runs from late 2016 to August 2018. 2016 and the months after August 2018 have very low volumes, so trends use 2017 to Aug 2018.
- The late-delivery result shows a strong link, not proof of cause. Late orders may also involve other problems.
- "Repeat customer" means more than one delivered order. Some customers may simply not have returned yet within the two-year window.

## Possible next steps
- Break late deliveries down by state or seller to see where delays happen.
- Test whether a late first order lowers the chance of a repeat purchase.
- Add year and category slicers to the dashboard.
- Add data-quality checks (duplicates, missing values) and document the results.
  
## Dashboard Screenshots

![Olist dashboard](visuals/dashboard.png)

