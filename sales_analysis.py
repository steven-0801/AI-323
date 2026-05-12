"""
E-Commerce Sales Data Analysis
--------------------------------
This script analyzes e-commerce sales data to answer three business questions:
1. Which month has the highest sales?
2. Which product category has the lowest profit margin?
3. What are the characteristics of repeat customers?
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import argparse
import logging
import sys
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set plot style
sns.set_style("whitegrid")

# Constants
SALES_COL_CANDIDATES = ['total_amount', 'sales', 'revenue', 'Sales']
PROFIT_COL_CANDIDATES = ['profit_margin', 'profit', 'Profit']
CATEGORY_COL_CANDIDATES = ['category', 'product_category', 'sub_category']
CUSTOMER_COL_CANDIDATES = ['customer_id', 'CustomerID', 'customerid']
DATE_COL_CANDIDATES = ['order_date', 'OrderDate', 'date']


def load_data(file_path: str) -> pd.DataFrame:
    """Load CSV data from file path."""
    logger.info(f"Loading data from {file_path}")
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Successfully loaded {len(df)} rows, {len(df.columns)} columns")
        return df
    except FileNotFoundError:
        logger.error(f"File not found: {file_path}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error loading file: {e}")
        sys.exit(1)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the dataset: handle missing values, duplicates, and outliers."""
    logger.info("Starting data cleaning...")
    df_clean = df.copy()
    initial_rows = len(df_clean)
    
    # Remove duplicates
    df_clean = df_clean.drop_duplicates()
    logger.info(f"Removed {initial_rows - len(df_clean)} duplicate rows")
    
    # Find and convert date column
    date_col = None
    for col in DATE_COL_CANDIDATES:
        if col in df_clean.columns:
            date_col = col
            break
    
    if date_col:
        df_clean[date_col] = pd.to_datetime(df_clean[date_col], errors='coerce')
        df_clean = df_clean.dropna(subset=[date_col])
        logger.info(f"Converted date column: {date_col}")
        
        # Extract time features
        df_clean['month'] = df_clean[date_col].dt.month
        df_clean['year'] = df_clean[date_col].dt.year
    else:
        logger.warning("No date column found")
    
    # Filter negative sales (if sales column exists)
    sales_col = None
    for col in SALES_COL_CANDIDATES:
        if col in df_clean.columns:
            sales_col = col
            break
    
    if sales_col:
        df_clean = df_clean[df_clean[sales_col] >= 0]
        logger.info(f"Filtered rows with negative {sales_col}")
    
    logger.info(f"Cleaning complete. Final size: {len(df_clean)} rows, {len(df_clean.columns)} columns")
    return df_clean, sales_col, date_col


def analyze_monthly_sales(df: pd.DataFrame, sales_col: str) -> tuple:
    """Question 1: Find the month with highest sales."""
    logger.info("Analyzing monthly sales...")
    
    if sales_col is None or 'month' not in df.columns:
        logger.error("Sales column or month column not found")
        return None, None
    
    monthly_sales = df.groupby('month')[sales_col].sum().sort_values(ascending=False)
    top_month = monthly_sales.index[0]
    top_sales = monthly_sales.iloc[0]
    
    print("\n" + "="*50)
    print("QUESTION 1: Highest Sales Month")
    print("="*50)
    print(f"Highest sales month: Month {top_month}")
    print(f"Total sales: {top_sales:,.2f}")
    
    # Create visualization
    plt.figure(figsize=(12, 6))
    colors = ['#FF6B6B' if i == top_month else '#4ECDC4' for i in monthly_sales.index]
    bars = plt.bar(monthly_sales.index.astype(str), monthly_sales.values / 10000, color=colors)
    plt.title('Monthly Sales Distribution', fontsize=16, fontweight='bold')
    plt.xlabel('Month', fontsize=12)
    plt.ylabel('Sales (10K)', fontsize=12)
    
    max_bar = bars[0]
    plt.text(max_bar.get_x() + max_bar.get_width()/2, max_bar.get_height() + 5,
             f'Highest: {top_sales/10000:.1f} (10K)', ha='center', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('monthly_sales.png', dpi=150, bbox_inches='tight')
    plt.show()
    
    return top_month, monthly_sales


def analyze_profit_margin(df: pd.DataFrame, sales_col: str, category_col: str = None) -> tuple:
    """Question 2: Find category with lowest profit margin."""
    logger.info("Analyzing profit margins by category...")
    
    # Auto-detect category column if not provided
    if category_col is None:
        for col in CATEGORY_COL_CANDIDATES:
            if col in df.columns:
                category_col = col
                break
    
    # Auto-detect profit column
    profit_col = None
    for col in PROFIT_COL_CANDIDATES:
        if col in df.columns:
            profit_col = col
            break
    
    if category_col is None or profit_col is None or sales_col is None:
        logger.error("Category, profit, or sales column not found")
        return None, None
    
    # Calculate margin by category
    category_data = df.groupby(category_col).agg({
        profit_col: 'sum',
        sales_col: 'sum'
    }).reset_index()
    category_data['margin_rate'] = category_data[profit_col] / category_data[sales_col] * 100
    
    lowest = category_data.loc[category_data['margin_rate'].idxmin()]
    
    print("\n" + "="*50)
    print("QUESTION 2: Lowest Profit Margin Category")
    print("="*50)
    print(f"Category: {lowest[category_col]}")
    print(f"Profit margin: {lowest['margin_rate']:.2f}%")
    print(f"Total profit: {lowest[profit_col]:,.2f}")
    print(f"Total sales: {lowest[sales_col]:,.2f}")
    
    # Create visualization
    plt.figure(figsize=(12, 6))
    sorted_data = category_data.sort_values('margin_rate')
    colors = ['#FF6B6B' if i == 0 else '#95A5A6' for i in range(len(sorted_data))]
    
    bars = plt.barh(sorted_data[category_col], sorted_data['margin_rate'], color=colors)
    plt.title('Profit Margin by Product Category', fontsize=16, fontweight='bold')
    plt.xlabel('Profit Margin (%)', fontsize=12)
    plt.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
    
    min_bar = bars[0]
    plt.text(min_bar.get_width() + 0.5, min_bar.get_y() + min_bar.get_height()/2,
             f'Lowest: {sorted_data["margin_rate"].iloc[0]:.1f}%', va='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('profit_margin_analysis.png', dpi=150, bbox_inches='tight')
    plt.show()
    
    return lowest, category_data


def analyze_repeat_customers(df: pd.DataFrame) -> dict:
    """Question 3: Analyze repeat customer characteristics."""
    logger.info("Analyzing repeat customers...")
    
    # Auto-detect customer ID column
    customer_col = None
    for col in CUSTOMER_COL_CANDIDATES:
        if col in df.columns:
            customer_col = col
            break
    
    if customer_col is None:
        logger.error("Customer ID column not found")
        return None
    
    # Calculate purchase frequency
    customer_orders = df.groupby(customer_col).size().reset_index(name='order_count')
    customer_orders['is_repeat'] = customer_orders['order_count'] > 1
    repeat_rate = customer_orders['is_repeat'].mean() * 100
    
    repeat_customers = customer_orders[customer_orders['is_repeat']][customer_col].tolist()
    repeat_df = df[df[customer_col].isin(repeat_customers)] if repeat_customers else None
    
    print("\n" + "="*50)
    print("QUESTION 3: Repeat Customer Analysis")
    print("="*50)
    print(f"Overall repeat purchase rate: {repeat_rate:.2f}%")
    print(f"Number of repeat customers: {len(repeat_customers)}")
    
    results = {
        'repeat_rate': repeat_rate,
        'repeat_count': len(repeat_customers),
        'repeat_df': repeat_df
    }
    
    # Analyze characteristics if repeat customers exist
    if repeat_df is not None and len(repeat_df) > 0:
        if 'region' in df.columns:
            region_dist = repeat_df['region'].value_counts(normalize=True).head(3)
            print("\nTop 3 regions of repeat customers:")
            for region, pct in region_dist.items():
                print(f"  - {region}: {pct*100:.1f}%")
            results['top_regions'] = region_dist
        
        if 'customer_age' in df.columns:
            avg_age = repeat_df['customer_age'].mean()
            print(f"\nAverage age of repeat customers: {avg_age:.1f} years")
            results['avg_age'] = avg_age
        
        if 'payment_method' in df.columns:
            payment_dist = repeat_df['payment_method'].value_counts().head(3)
            print("\nTop 3 payment methods:")
            for method, count in payment_dist.items():
                print(f"  - {method}: {count} times")
            results['top_payments'] = payment_dist
    
    # Create visualization
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Repeat rate pie chart
    repeat_counts = customer_orders['is_repeat'].value_counts()
    axes[0].pie(repeat_counts.values, labels=['One-time', 'Repeat'], autopct='%1.1f%%',
               colors=['#95A5A6', '#FF6B6B'], explode=(0, 0.05))
    axes[0].set_title(f'Customer Repeat Purchase Rate\nOverall: {repeat_rate:.1f}%', fontsize=12)
    
    # Purchase frequency distribution
    order_dist = customer_orders['order_count'].value_counts().sort_index()
    axes[1].bar(order_dist.index[:10], order_dist.values[:10], color='#4ECDC4')
    axes[1].set_title('Purchase Frequency Distribution (Top 10)', fontsize=12)
    axes[1].set_xlabel('Number of Purchases', fontsize=10)
    axes[1].set_ylabel('Number of Customers', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('repeat_customer_analysis.png', dpi=150, bbox_inches='tight')
    plt.show()
    
    return results


def generate_report(results: dict) -> str:
    """Generate a summary report."""
    report = f"""
================================================================================
                    E-COMMERCE SALES ANALYSIS REPORT
================================================================================

【Key Business Insights】

1. SALES SEASONALITY
   - Highest sales month: Month {results.get('top_month', 'N/A')}
   - Recommendation: Increase marketing and inventory before this month

2. PRODUCT PERFORMANCE
   - Lowest margin category: {results.get('lowest_category', 'N/A')}
   - Margin rate: {results.get('lowest_margin', 'N/A')}%
   - Recommendation: Review pricing strategy and supplier costs

3. CUSTOMER BEHAVIOR
   - Repeat purchase rate: {results.get('repeat_rate', 'N/A')}%
   - Number of repeat customers: {results.get('repeat_count', 'N/A')}
   - Top region: {results.get('top_region', 'N/A')}
   - Average age: {results.get('avg_age', 'N/A')} years

【Action Items】
- ✓ Prepare marketing campaign for Month {results.get('top_month', 'N/A')}
- ✓ Audit {results.get('lowest_category', 'N/A')} category pricing
- ✓ Launch loyalty program in {results.get('top_region', 'N/A')}
- ✓ Target customers aged {results.get('avg_age', '25-40')} with personalized offers

【Charts Generated】
- monthly_sales.png
- profit_margin_analysis.png  
- repeat_customer_analysis.png

================================================================================
"""
    return report


def main():
    parser = argparse.ArgumentParser(description='Analyze e-commerce sales data')
    parser.add_argument('--input', '-i', type=str, required=True,
                       help='Path to input CSV file')
    parser.add_argument('--output', '-o', type=str, default='analysis_report.txt',
                       help='Path to output report file')
    args = parser.parse_args()
    
    # Check if input file exists
    if not Path(args.input).exists():
        logger.error(f"Input file not found: {args.input}")
        sys.exit(1)
    
    # Run analysis pipeline
    df = load_data(args.input)
    df_clean, sales_col, date_col = clean_data(df)
    
    # Question 1: Monthly sales
    top_month, monthly_sales = analyze_monthly_sales(df_clean, sales_col)
    
    # Question 2: Profit margin by category
    lowest, category_data = analyze_profit_margin(df_clean, sales_col)
    
    # Question 3: Repeat customers
    repeat_results = analyze_repeat_customers(df_clean)
    
    # Compile results
    results = {
        'top_month': top_month,
        'lowest_category': lowest.iloc[0] if lowest is not None else 'N/A',
        'lowest_margin': f"{lowest['margin_rate']:.2f}" if lowest is not None else 'N/A',
        'repeat_rate': f"{repeat_results['repeat_rate']:.1f}" if repeat_results else 'N/A',
        'repeat_count': repeat_results.get('repeat_count', 'N/A') if repeat_results else 'N/A',
        'top_region': repeat_results.get('top_regions', {}).index[0] if repeat_results and repeat_results.get('top_regions') is not None and len(repeat_results['top_regions']) > 0 else 'N/A',
        'avg_age': f"{repeat_results['avg_age']:.1f}" if repeat_results and repeat_results.get('avg_age') else 'N/A'
    }
    
    # Generate and save report
    report = generate_report(results)
    with open(args.output, 'w') as f:
        f.write(report)
    
    print(report)
    logger.info(f"Report saved to {args.output}")
    logger.info("Analysis complete!")


if __name__ == '__main__':
    main()