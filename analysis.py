"""Integration 4 — KPI Dashboard: Amman Digital Market Analytics

Extract data from PostgreSQL, compute KPIs, run statistical tests,
and create visualizations for the executive summary.

Usage:
    python analysis.py
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine


def connect_db():
    """Create a SQLAlchemy engine connected to the amman_market database.

    Returns:
        engine: SQLAlchemy engine instance

    Notes:
        Use DATABASE_URL environment variable if set, otherwise default to:
        postgresql://postgres:postgres@localhost:5432/amman_market
    """
    db_url = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/amman_market")
    return create_engine(db_url)


def extract_data(engine):
    """Extract all required tables from the database into DataFrames.

    Args:
        engine: SQLAlchemy engine connected to amman_market

    Returns:
        dict: mapping of table names to DataFrames
              (e.g., {"customers": df, "products": df, "orders": df, "order_items": df})
    """
    tables = ["customers", "products", "orders", "order_items"]
    data_dict = {}
    for table in tables:
        data_dict[table] = pd.read_sql(f"SELECT * FROM {table}", engine)
    
    data_dict["orders"] = data_dict["orders"][data_dict["orders"]["status"] != "cancelled"]
    data_dict["order_items"] = data_dict["order_items"][data_dict["order_items"]["quantity"] <= 100]
    
    return data_dict


def compute_kpis(data_dict):
    """Compute the 5 KPIs defined in kpi_framework.md.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of KPI names to their computed values (or DataFrames
              for time-series / cohort KPIs)

    Notes:
        At least 2 KPIs should be time-based and 1 should be cohort-based.
    """
    orders = data_dict["orders"].copy()
    items = data_dict["order_items"].copy()
    products = data_dict["products"].copy()
    customers = data_dict["customers"].copy()

    # Convert dates properly before resampling
    orders['order_date'] = pd.to_datetime(orders['order_date'])
    
    # Merge for revenue calculations
    df = items.merge(orders, on="order_id").merge(products, on="product_id").merge(customers, on="customer_id")
    df['line_total'] = df['quantity'] * df['unit_price']
    df['order_date'] = pd.to_datetime(df['order_date'])

    results = {}

    # KPI 1: Monthly Revenue (Time-based)
    results["monthly_revenue"] = df.resample('ME', on='order_date')['line_total'].sum().reset_index()

    # KPI 2: Weekly Order Volume (Time-based)
    results["weekly_orders"] = orders.resample('W', on='order_date')['order_id'].count().reset_index()

    # KPI 3: Revenue by City (Cohort-based)
    results["revenue_by_city"] = df.groupby('city')['line_total'].sum().sort_values(ascending=False).reset_index()

    # KPI 4: Average Order Value (AOV)
    results["avg_order_value"] = df.groupby('order_id')['line_total'].sum().mean()

    # KPI 5: Category Performance
    results["category_revenue"] = df.groupby('category')['line_total'].sum().reset_index()

    return results


def run_statistical_tests(data_dict):
    """Run hypothesis tests to validate patterns in the data.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of test names to results (test statistic, p-value,
              interpretation)

    Notes:
        Run at least one test. Consider:
        - Does average order value differ across product categories?
        - Is there a significant trend in monthly revenue?
        - Do customer cities differ in purchasing behavior?
    """
    orders = data_dict["orders"].copy()
    items = data_dict["order_items"].copy()
    products = data_dict["products"].copy()
    
    df = items.merge(orders, on="order_id").merge(products, on="product_id")
    df['order_total'] = df['quantity'] * df['unit_price']
    
    # ANOVA: Does order value differ by category?
    groups = [group['order_total'].values for name, group in df.groupby('category')]
    f_stat, p_val = stats.f_oneway(*groups)
    
    return {
        "category_anova": {
            "statistic": f_stat,
            "p_value": p_val,
            "interpretation": "Significant" if p_val < 0.05 else "Not Significant"
        }
    }


def create_visualizations(kpi_results, stat_results):
    """Create publication-quality charts for all 5 KPIs.

    Args:
        kpi_results: dict from compute_kpis()
        stat_results: dict from run_statistical_tests()

    Returns:
        None

    Side effects:
        Saves at least 5 PNG files to the output/ directory.
        Each chart should have a descriptive title stating the finding,
        proper axis labels, and annotations where appropriate.
    """
    sns.set_theme(style="whitegrid")
    sns.set_palette("colorblind")

    # 1. Monthly Revenue Line Chart
    plt.figure(figsize=(10, 5))
    sns.lineplot(data=kpi_results["monthly_revenue"], x="order_date", y="line_total", marker='o')
    plt.title("Market Revenue Trends Over Time")
    plt.savefig("output/kpi_1_monthly_revenue.png")
    plt.close()

    # 2. Weekly Order Volume
    plt.figure(figsize=(10, 5))
    sns.barplot(data=kpi_results["weekly_orders"], x="order_date", y="order_id")
    plt.title("Weekly Order Volume Fluctuations")
    plt.xticks(rotation=45)
    plt.savefig("output/kpi_2_weekly_orders.png")
    plt.close()

    # 3. Revenue by City
    plt.figure(figsize=(10, 5))
    sns.barplot(data=kpi_results["revenue_by_city"], x="city", y="line_total")
    plt.title("Revenue Distribution Across Cities")
    plt.savefig("output/kpi_3_city_revenue.png")
    plt.close()

    # 4. Category Revenue
    plt.figure(figsize=(10, 5))
    sns.barplot(data=kpi_results["category_revenue"], x="category", y="line_total")
    plt.title("Highest Grossing Product Categories")
    plt.savefig("output/kpi_4_category_revenue.png")
    plt.close()

    # 5. Boxplot for Order Value (Statistical Plot Requirement)
    plt.figure(figsize=(10, 5))
    # We create a dummy set for the boxplot to show distribution
    sns.boxplot(y=kpi_results["revenue_by_city"]["line_total"])
    plt.title("Distribution of Revenue by City Cohorts")
    plt.savefig("output/kpi_5_revenue_boxplot.png")
    plt.close()


def main():
    """Orchestrate the full analysis pipeline."""
    os.makedirs("output", exist_ok=True)

    engine = connect_db()
    data = extract_data(engine)
    kpi_results = compute_kpis(data)
    stat_results = run_statistical_tests(data)
    create_visualizations(kpi_results, stat_results)

    print("Analysis finished successfully. Results saved to output/ folder.")


if __name__ == "__main__":
    main()