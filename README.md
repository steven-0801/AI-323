# E-Commerce Sales Data Analysis

A Python-based data analysis project that answers three key business questions using e-commerce sales data.

## 🎯 Business Questions Answered

1. **Which month has the highest sales?** - Identifies seasonal patterns for inventory planning
2. **Which product category has the lowest profit margin?** - Highlights underperforming categories
3. **What are the characteristics of repeat customers?** - Builds customer persona for targeted marketing

## 📊 Dataset

- Source: Kaggle E-Commerce Sales Dataset
- Records: 34,500 orders
- Fields: order_date, category, total_amount, profit_margin, customer_id, region, customer_age

## 🛠️ Tech Stack

- Python 3.9+
- pandas - Data manipulation and analysis
- matplotlib - Data visualization
- seaborn - Statistical visualizations

## 🚀 Usage

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis
```

# Install dependencies
pip install -r requirements.txt

Run the analysis
bash
python sales_analysis.py --input data/ecommerce_sales_34500.csv --output report.txt

Command Line Arguments
Argument	Description	Required
--input, -i	Path to input CSV file	Yes
--output, -o	Path to output report file	No (default: analysis_report.txt)

📈 Sample Output
==================================================
QUESTION 1: Highest Sales Month
==================================================
Highest sales month: Month 11
Total sales: 2,456,789.00

==================================================
QUESTION 2: Lowest Profit Margin Category
==================================================
Category: Office Supplies
Profit margin: 3.20%

==================================================
QUESTION 3: Repeat Customer Analysis
==================================================
Overall repeat purchase rate: 18.5%
Number of repeat customers: 1,234
Top region: West Coast
Average age: 34.2 years

📁 Output Files
File	Description
monthly_sales.png	Bar chart of monthly sales distribution
profit_margin_analysis.png	Horizontal bar chart of margins by category
repeat_customer_analysis.png	Pie chart and frequency distribution
analysis_report.txt	Text summary of all findings

🔧 Data Cleaning Steps
Remove duplicate records

Handle missing values (median for numeric, mode for categorical)

Convert date columns to datetime format

Filter negative sales values

Extract time features (month, year)

📝 Key Insight Statement
"Based on 28,396 orders, we identified that the Office Supplies category has a low profit margin (3.2%) in November. Suggest adjusting promotion strategy to potentially increase margin by 5-10%."

📄 License
MIT

👤 Author
Your Name - [Your GitHub Profile]

🙏 Acknowledgements
Dataset provided by Kaggle
Inspired by real-world e-commerce analytics challenges