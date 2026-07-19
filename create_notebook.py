import json
import os

def build_notebook(filepath):
    print(f"Building Jupyter Notebook at {filepath}...")
    
    cells = []
    
    # 1. Introduction
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# Data Cleaning & Reporting Automation\n",
            "**Course:** Introduction to Data Analytics / College Level Project\n",
            "**Author:** Data Analytics Student\n",
            "**Objective:** Demonstrate automation of data preprocessing (cleaning), aggregation, and visualization using Python (Pandas/Seaborn) and Microsoft Excel.\n",
            "\n",
            "### Project Requirements Covered:\n",
            "1. Import a messy CSV dataset with missing, duplicate, and inconsistent data.\n",
            "2. Modular, reusable data cleaning functions implemented in `data_cleaning.py`.\n",
            "3. Step-by-step programmatic cleaning execution.\n",
            "4. Generation of summary statistics and visual analytics (Bar, Pie, Line, and Histogram charts).\n",
            "5. Exporting results to styled Excel workbook (with KPIs & formatting) and CSV."
        ]
    })
    
    # 2. Imports and Environment Setup
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## Step 1: Environment Setup & Library Imports\n",
            "We import the required analytical libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`) and our custom cleaning module `data_cleaning`."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import pandas as pd\n",
            "import numpy as np\n",
            "import matplotlib.pyplot as plt\n",
            "import seaborn as sns\n",
            "import os\n",
            "import sys\n",
            "\n",
            "# Set aesthetic parameters for Seaborn\n",
            "sns.set_theme(style=\"whitegrid\")\n",
            "plt.rcParams[\"font.family\"] = \"sans-serif\"\n",
            "\n",
            "# Import custom modules\n",
            "import data_cleaning as dc\n",
            "print(\"Libraries and cleaning module successfully imported!\")"
        ]
    })
    
    # 3. Loading Messy Data
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## Step 2: Load the Messy Raw Dataset\n",
            "We read the simulation sales CSV (`raw_sales_data.csv`) and inspect its structural composition and data anomalies."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "raw_df = pd.read_csv('raw_sales_data.csv')\n",
            "print(f\"Raw dataset shape: {raw_df.shape} (Rows, Columns)\")\n",
            "print(\"\\nFirst 5 rows of the dirty dataset:\")\n",
            "raw_df.head(5)"
        ]
    })
    
    # 4. Profile Dirty Data
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### Initial Data Profiling\n",
            "Let's identify the missing values, data types, and exact duplicate count in the raw dataset."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print(\"=== Missing Values Summary ===\")\n",
            "print(raw_df.isnull().sum())\n",
            "\n",
            "print(\"\\n=== Exact Duplicates ===\")\n",
            "print(f\"Number of exact duplicate rows: {raw_df.duplicated().sum()}\")\n",
            "\n",
            "print(\"\\n=== Column Data Types ===\")\n",
            "print(raw_df.dtypes)"
        ]
    })
    
    # 5. Column Standardization
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## Step 3: Execute Cleaning Pipeline\n",
            "Rather than performing manual ad-hoc corrections, we execute the automated cleaning pipeline using our custom reusable module `data_cleaning.py`."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# We run the pipeline which standardizes names, handles duplicates, parses dates, fixes currency, and exports results\n",
            "cleaned_df, audit_log = dc.run_cleaning_pipeline(\n",
            "    input_path='raw_sales_data.csv',\n",
            "    output_csv_path='cleaned_sales_data.csv',\n",
            "    output_excel_path='cleaned_sales_data.xlsx'\n",
            ")"
        ]
    })
    
    # 6. Audit logs display
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### Verification of Cleaned Dataset\n",
            "Let's review the final shapes and check if there are any remaining null values or structural issues."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print(f\"Cleaned dataset shape: {cleaned_df.shape}\")\n",
            "print(\"\\nMissing values count in cleaned dataset:\")\n",
            "print(cleaned_df.isnull().sum())\n",
            "\n",
            "print(\"\\nPost-Cleaning Column Types:\")\n",
            "print(cleaned_df.dtypes)\n",
            "\n",
            "print(\"\\nFirst 5 rows of cleaned data:\")\n",
            "cleaned_df.head(5)"
        ]
    })
    
    # 7. Summary Statistics
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## Step 4: Summary Statistics & Business KPIs\n",
            "Let's output the descriptive statistics for our cleaned numerical features."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print(\"=== Descriptive Statistics (Numeric Features) ===\")\n",
            "cleaned_df.describe().round(2)"
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print(\"=== Descriptive Statistics (Categorical Features) ===\")\n",
            "cleaned_df.describe(include=['O'])"
        ]
    })
    
    # 8. Visualizations
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## Step 5: Data Visualizations\n",
            "We generate and export the 4 required charts: Bar chart, Pie chart, Line chart, and Histogram."
        ]
    })
    
    # Bar Chart
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### 1. Bar Chart: Total Sales Revenue by Product Category\n",
            "Shows which product category contributes the most to overall revenue."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "plt.figure(figsize=(10, 5.5))\n",
            "category_sales = cleaned_df.groupby('product_category')['total_revenue'].sum().sort_values(ascending=False).reset_index()\n",
            "\n",
            "barplot = sns.barplot(\n",
            "    data=category_sales, \n",
            "    x='product_category', \n",
            "    y='total_revenue', \n",
            "    palette='Blues_r',\n",
            "    edgecolor='gray'\n",
            ")\n",
            "\n",
            "# Adding data labels on top of bars\n",
            "for p in barplot.patches:\n",
            "    barplot.annotate(\n",
            "        f\"${p.get_height():,.2f}\",\n",
            "        (p.get_x() + p.get_width() / 2., p.get_height()),\n",
            "        ha='center', va='center',\n",
            "        xytext=(0, 8),\n",
            "        textcoords='offset points',\n",
            "        fontsize=10,\n",
            "        fontweight='bold'\n",
            "    )\n",
            "\n",
            "plt.title('Total Sales Revenue by Product Category', fontsize=14, fontweight='bold', pad=15, color='#1F4E79')\n",
            "plt.xlabel('Product Category', fontsize=12, fontweight='bold')\n",
            "plt.ylabel('Total Sales ($)', fontsize=12, fontweight='bold')\n",
            "plt.ylim(0, category_sales['total_revenue'].max() * 1.15)\n",
            "plt.tight_layout()\n",
            "os.makedirs('charts', exist_ok=True)\n",
            "plt.savefig('charts/bar_category_sales.png', dpi=300)\n",
            "plt.show()"
        ]
    })
    
    # Pie Chart
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### 2. Pie Chart: Sales Revenue Distribution by Store Region\n",
            "Displays the proportion of sales generated by each regional store."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "plt.figure(figsize=(7, 7))\n",
            "region_sales = cleaned_df.groupby('store_location')['total_revenue'].sum()\n",
            "colors = ['#1F4E79', '#2E86C1', '#5DADE2', '#AED6F1']\n",
            "\n",
            "plt.pie(\n",
            "    region_sales, \n",
            "    labels=region_sales.index, \n",
            "    autopct='%1.1f%%', \n",
            "    startangle=140, \n",
            "    colors=colors, \n",
            "    textprops={'fontsize': 11, 'fontweight': 'bold', 'color': 'black'},\n",
            "    wedgeprops={'edgecolor': 'w', 'linewidth': 2, 'antialiased': True}\n",
            ")\n",
            "\n",
            "plt.title('Sales Revenue Distribution by Store Location (Region)', fontsize=14, fontweight='bold', pad=15, color='#1F4E79')\n",
            "plt.tight_layout()\n",
            "plt.savefig('charts/pie_region_sales.png', dpi=300)\n",
            "plt.show()"
        ]
    })
    
    # Line Chart
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### 3. Line Chart: Monthly Sales Trend\n",
            "Illustrates the timeline progression of sales over the months."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "plt.figure(figsize=(11, 5))\n",
            "cleaned_df['purchase_date'] = pd.to_datetime(cleaned_df['dateof_purchase'])\n",
            "cleaned_df['year_month'] = cleaned_df['purchase_date'].dt.to_period('M')\n",
            "monthly_sales = cleaned_df.groupby('year_month')['total_revenue'].sum().reset_index()\n",
            "monthly_sales['year_month'] = monthly_sales['year_month'].astype(str)\n",
            "\n",
            "lineplot = sns.lineplot(\n",
            "    data=monthly_sales, \n",
            "    x='year_month', \n",
            "    y='total_revenue', \n",
            "    marker='o', \n",
            "    markersize=8,\n",
            "    color='#1F4E79', \n",
            "    linewidth=3\n",
            ")\n",
            "\n",
            "# Adding data labels\n",
            "for x_idx, y_val in enumerate(monthly_sales['total_revenue']):\n",
            "    plt.text(\n",
            "        x_idx, y_val + (monthly_sales['total_revenue'].max() * 0.03),\n",
            "        f\"${y_val:,.0f}\",\n",
            "        ha='center', fontsize=9, fontweight='bold'\n",
            ")\n",
            "\n",
            "plt.title('Monthly Sales Revenue Trend (Jan - Jun 2026)', fontsize=14, fontweight='bold', pad=15, color='#1F4E79')\n",
            "plt.xlabel('Month', fontsize=12, fontweight='bold')\n",
            "plt.ylabel('Total Sales ($)', fontsize=12, fontweight='bold')\n",
            "plt.ylim(0, monthly_sales['total_revenue'].max() * 1.15)\n",
            "plt.grid(True, linestyle='--', alpha=0.5)\n",
            "plt.tight_layout()\n",
            "plt.savefig('charts/line_monthly_trend.png', dpi=300)\n",
            "plt.show()"
        ]
    })
    
    # Histogram
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### 4. Histogram: Distribution of Transaction Sizes\n",
            "Displays how transactions are distributed by revenue size (to see common purchase values)."
        ]
    })
    
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "plt.figure(figsize=(9, 5.5))\n",
            "sns.histplot(cleaned_df['total_revenue'], bins=12, kde=True, color='#2E86C1', edgecolor='black')\n",
            "\n",
            "plt.title('Distribution of Sales Transaction Sizes (Revenue per Order)', fontsize=14, fontweight='bold', pad=15, color='#1F4E79')\n",
            "plt.xlabel('Transaction Amount ($)', fontsize=12, fontweight='bold')\n",
            "plt.ylabel('Number of Transactions (Frequency)', fontsize=12, fontweight='bold')\n",
            "plt.tight_layout()\n",
            "plt.savefig('charts/hist_revenue_distribution.png', dpi=300)\n",
            "plt.show()"
        ]
    })
    
    # Conclusion of Notebook
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## Summary of Findings & Key Insights\n",
            "1. **Primary Category**: Electronics represent the highest sales revenue contributor in our transaction database.\n",
            "2. **Strongest Regional Store**: The North region accounts for the largest proportion of total sales.\n",
            "3. **Sales Distribution**: A majority of orders represent lower-priced, transactional items ($10 - $200 range), with a few high-value outliers (e.g. Laptops and Smartphones) forming the right tail of the histogram.\n",
            "\n",
            "### Automated Excel Features:\n",
            "- Excel spreadsheet **`cleaned_sales_data.xlsx`** is styled and contains a secondary tab named **`Dashboard & KPIs`** containing key business indicators (Total Revenue, Transactions Count, and Average Transaction Value) along with auto-calculated Pivot tables for category and regional breakouts."
        ]
    })
    
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(notebook, f, indent=1)
    print("Notebook built successfully!")

if __name__ == "__main__":
    out_nb = os.path.join(os.path.dirname(__file__), "data_cleaning_automation.ipynb")
    build_notebook(out_nb)
