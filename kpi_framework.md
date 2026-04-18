# KPI Framework — Amman Digital Market

Define 5 KPIs for the Amman Digital Market. At least 2 must be time-based and 1 must be cohort-based.

---

## KPI 1

- **Name: Monthly Revenue Growth**
- **Definition: Total gross revenue from all successful orders per month.**
- **Formula:** ∑ (quantity × unit_price)
- **Data Source (tables/columns):** order_items, products, orders
- **Baseline Value:** See output/kpi_1_monthly_revenue.png
- **Interpretation:** Measures the financial growth and monthly scale of the market.

---

## KPI 2

- **Name: Weekly Order Volume**
- **Definition: The total count of unique orders processed every week.**
- **Formula:** count(order_id) resampled by week
- **Data Source (tables/columns):** orders (order_id, order_date)
- **Baseline Value:** See output/kpi_2_weekly_orders.png
- **Interpretation:** Monitors active demand and identifies peak weekly traffic periods.

---

## KPI 3

- **Name: Revenue by City**
- **Definition: Total revenue generated segmented by the customer's registered city.**
- **Formula:** ∑ (line_total) grouped by city
- **Data Source (tables/columns):** order_items, orders, customers (city)
- **Baseline Value:** See output/kpi_3_city_revenue.png
- **Interpretation:** Identifies which geographic cohorts are driving the most value.

---

## KPI 4

- **Name: Average Order Value (AOV)**
- **Definition: The average revenue generated per single order.**
- **Formula:** Total Revenue / Total Orders
- **Data Source (tables/columns):** order_items, orders
- **Baseline Value:** See output/kpi_5_revenue_boxplot.png
- **Interpretation:** Helps understand customer spending power and average purchase size.

---

## KPI 5

- **Name: Category Performance**
- **Definition: Revenue contribution from different product categories.**
- **Formula:** ∑ (line_total) grouped by category
- **Data Source (tables/columns):** order_items, products (category)
- **Baseline Value:** See output/kpi_4_category_revenue.png
- **Interpretation:** Shows which product segments are most successful in the catalog.