import os
import subprocess
import sys
import pandas as pd

def main():
    print("====================================================")
    print("STARTING COMPLETE AUTOMATED DATA PROJECT WORKFLOW")
    print("====================================================\n")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Run Data Generation Script
    print("[STEP 1/6] Running Data Generation Script...")
    import generate_dirty_data
    raw_csv = os.path.join(script_dir, "raw_sales_data.csv")
    generate_dirty_data.generate_dirty_dataset(raw_csv)
    print("Step 1 Complete.\n")
    
    # 2. Run Notebook Building Script
    print("[STEP 2/6] Building Jupyter Notebook Outline...")
    import create_notebook
    notebook_path = os.path.join(script_dir, "data_cleaning_automation.ipynb")
    create_notebook.build_notebook(notebook_path)
    print("Step 2 Complete.\n")
    
    # 3. Execute Cleaning Pipeline
    print("[STEP 3/6] Running Cleaning & Excel Pipeline...")
    import data_cleaning
    cleaned_csv = os.path.join(script_dir, "cleaned_sales_data.csv")
    cleaned_xlsx = os.path.join(script_dir, "cleaned_sales_data.xlsx")
    cleaned_df, audit_log = data_cleaning.run_cleaning_pipeline(raw_csv, cleaned_csv, cleaned_xlsx)
    print("Step 3 Complete.\n")
    
    # 4. Generate Visualization Charts
    print("[STEP 4/6] Generating Visualization Charts for Report...")
    generate_charts(cleaned_df)
    print("Step 4 Complete.\n")
    
    # 5. Compile PDF & Markdown Reports
    print("[STEP 5/6] Compiling Academic PDF & Markdown Reports...")
    import generate_report
    report_md = os.path.join(script_dir, "report.md")
    report_pdf = os.path.join(script_dir, "automated_report.pdf")
    generate_report.generate_markdown_report(audit_log, cleaned_df, report_md)
    generate_report.generate_pdf_report(audit_log, cleaned_df, report_pdf)
    print("Step 5 Complete.\n")
    
    # 6. Execute Notebook programmatically (to ensure cell outputs are saved in-place)
    print("[STEP 6/6] Executing Jupyter Notebook In-Place...")
    try:
        # Check if nbconvert is available
        subprocess.run(
            ["python", "-m", "nbconvert", "--to", "notebook", "--execute", "--inplace", "data_cleaning_automation.ipynb"],
            check=True,
            cwd=script_dir
        )
        print("Jupyter Notebook executed and outputs saved successfully.")
    except Exception as e:
        print(f"Warning: Could not execute notebook in-place via nbconvert: {e}")
        print("Note: You can open and run the notebook manually inside the Jupyter interface.")
    
    print("\n====================================================")
    print("ALL PROJECT DELIVERABLES GENERATED SUCCESSFULLY!")
    print("====================================================")
    print(f"Project Folder: {script_dir}")
    print("Files created:")
    print(" 1. raw_sales_data.csv            (Original raw dataset)")
    print(" 2. data_cleaning.py              (Modular cleaning pipeline code)")
    print(" 3. cleaned_sales_data.csv        (Cleaned sales data in CSV format)")
    print(" 4. cleaned_sales_data.xlsx       (Styled Excel spreadsheet with Pivot Dashboard)")
    print(" 5. data_cleaning_automation.ipynb(Interactive walkthrough notebook)")
    print(" 6. charts/                       (Visual analytics PNGs)")
    print(" 7. report.md                     (3-5 page Academic Report in Markdown)")
    print(" 8. automated_report.pdf          (3-5 page Styled PDF Academic Report)")
    print("====================================================")

def generate_charts(df):
    import matplotlib.pyplot as plt
    import seaborn as sns
    
    # Set style
    sns.set_theme(style="whitegrid")
    plt.rcParams["font.family"] = "sans-serif"
    
    charts_dir = "charts"
    os.makedirs(charts_dir, exist_ok=True)
    
    # 1. Bar Chart: Total Sales Revenue by Product Category
    plt.figure(figsize=(10, 5.5))
    category_sales = df.groupby('product_category')['total_revenue'].sum().sort_values(ascending=False).reset_index()
    barplot = sns.barplot(
        data=category_sales, 
        x='product_category', 
        y='total_revenue', 
        palette='Blues_r',
        edgecolor='gray'
    )
    for p in barplot.patches:
        barplot.annotate(
            f"${p.get_height():,.2f}",
            (p.get_x() + p.get_width() / 2., p.get_height()),
            ha='center', va='center',
            xytext=(0, 8),
            textcoords='offset points',
            fontsize=10,
            fontweight='bold'
        )
    plt.title('Total Sales Revenue by Product Category', fontsize=14, fontweight='bold', pad=15, color='#1F4E79')
    plt.xlabel('Product Category', fontsize=12, fontweight='bold')
    plt.ylabel('Total Sales ($)', fontsize=12, fontweight='bold')
    plt.ylim(0, category_sales['total_revenue'].max() * 1.15)
    plt.tight_layout()
    plt.savefig(os.path.join(charts_dir, 'bar_category_sales.png'), dpi=300)
    plt.close()
    
    # 2. Pie Chart: Sales Revenue Distribution by Store Region
    plt.figure(figsize=(7, 7))
    region_sales = df.groupby('store_location')['total_revenue'].sum()
    colors = ['#1F4E79', '#2E86C1', '#5DADE2', '#AED6F1']
    plt.pie(
        region_sales, 
        labels=region_sales.index, 
        autopct='%1.1f%%', 
        startangle=140, 
        colors=colors, 
        textprops={'fontsize': 11, 'fontweight': 'bold', 'color': 'black'},
        wedgeprops={'edgecolor': 'w', 'linewidth': 2, 'antialiased': True}
    )
    plt.title('Sales Revenue Distribution by Store Location (Region)', fontsize=14, fontweight='bold', pad=15, color='#1F4E79')
    plt.tight_layout()
    plt.savefig(os.path.join(charts_dir, 'pie_region_sales.png'), dpi=300)
    plt.close()
    
    # 3. Line Chart: Monthly Sales Trend
    plt.figure(figsize=(11, 5))
    df['purchase_date'] = pd.to_datetime(df['dateof_purchase'])
    df['year_month'] = df['purchase_date'].dt.to_period('M')
    monthly_sales = df.groupby('year_month')['total_revenue'].sum().reset_index()
    monthly_sales['year_month'] = monthly_sales['year_month'].astype(str)
    
    lineplot = sns.lineplot(
        data=monthly_sales, 
        x='year_month', 
        y='total_revenue', 
        marker='o', 
        markersize=8,
        color='#1F4E79', 
        linewidth=3
    )
    for x_idx, y_val in enumerate(monthly_sales['total_revenue']):
        plt.text(
            x_idx, y_val + (monthly_sales['total_revenue'].max() * 0.03),
            f"${y_val:,.0f}",
            ha='center', fontsize=9, fontweight='bold'
        )
    plt.title('Monthly Sales Revenue Trend (Jan - Jun 2026)', fontsize=14, fontweight='bold', pad=15, color='#1F4E79')
    plt.xlabel('Month', fontsize=12, fontweight='bold')
    plt.ylabel('Total Sales ($)', fontsize=12, fontweight='bold')
    plt.ylim(0, monthly_sales['total_revenue'].max() * 1.15)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(charts_dir, 'line_monthly_trend.png'), dpi=300)
    plt.close()
    
    # 4. Histogram: Distribution of Transaction Sizes
    plt.figure(figsize=(9, 5.5))
    sns.histplot(df['total_revenue'], bins=12, kde=True, color='#2E86C1', edgecolor='black')
    plt.title('Distribution of Sales Transaction Sizes (Revenue per Order)', fontsize=14, fontweight='bold', pad=15, color='#1F4E79')
    plt.xlabel('Transaction Amount ($)', fontsize=12, fontweight='bold')
    plt.ylabel('Number of Transactions (Frequency)', fontsize=12, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(charts_dir, 'hist_revenue_distribution.png'), dpi=300)
    plt.close()

if __name__ == "__main__":
    main()
