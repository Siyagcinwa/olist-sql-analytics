# Olist E-Commerce Analytics (SQL Server + Python)

> Analysing 100k+ orders from a Brazilian online marketplace to find what drives revenue, how late deliveries hurt customer reviews, and how many customers come back.

## Business questions
1. How has monthly revenue and order volume changed over time?
2. Which product categories bring in the most revenue?
3. How often are orders delivered late, and does lateness hurt review scores?
4. What share of customers come back for a second order?

## Data
Brazilian E-Commerce Public Dataset by Olist (Kaggle): about 100k orders from 2016 to 2018 across 9 related tables. Download the CSVs and place them in `data/` (not committed to Git).

All money values are in Brazilian reais (R$). Revenue is the item price only (shipping excluded).

## Tools
SQL Server (T-SQL: joins, aggregations, GROUP BY / HAVING, CASE, subqueries), SQL Server Management Studio (SSMS), Python (pandas, SQLAlchemy, pyodbc) for loading the data, Power BI or Tableau Public for the dashboard.

## Project structure
```
data/        raw CSVs (ignored by Git)
sql/         T-SQL analysis queries
notebooks/   Python analysis and charts
visuals/     exported charts and dashboard screenshots
load_data.py loads the CSVs into the OlistAnalytics database
```

## How to run
1. Install SQL Server (Express or LocalDB), SSMS, and the ODBC Driver 17 or 18 for SQL Server.
2. In SSMS, create the database: `CREATE DATABASE OlistAnalytics;`
3. `pip install pandas sqlalchemy pyodbc matplotlib`
4. Put the Olist CSVs in `data/`
5. Set the `SERVER` line near the top of `load_data.py` to your server name (for example `(localdb)\MSSQLLocalDB` or `localhost\SQLEXPRESS`), then run `python load_data.py`
6. Open `sql/01_analysis_queries.sql` in SSMS and run the queries one at a time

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

## Limitations
- Data runs from late 2016 to August 2018. 2016 and the months after August 2018 have very low volumes, so trends use 2017 to Aug 2018.
- The late-delivery result shows a strong link, not proof of cause. Late orders may also involve other problems.
- Review counts are used, not order counts, so the few orders with multiple reviews are counted more than once.
- The category query (query 3) includes all order statuses, while the other queries use delivered orders only.
- "Repeat customer" means more than one delivered order. Some customers may simply not have returned yet within the two-year window.

## Dashboard / screenshots
<img width="1223" height="501" alt="dashboard" src="https://github.com/user-attachments/assets/0d4e540c-70d1-45d6-ab7d-d9c66dfaad31" />
The dashboard was built in Power BI from the results of the SQL queries. The Power BI file is olist_dashboard.pbix.

