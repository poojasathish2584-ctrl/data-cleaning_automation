import pandas as pd
import numpy as np
import os

def load_dataset(filepath):
    """Loads a CSV file into a pandas DataFrame."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    print(f"Loading dataset from: {filepath}")
    return pd.read_csv(filepath)

def standardize_column_names(df):
    """Cleans column headers: lowercases, strips whitespace, and replaces spaces/special characters with underscores."""
    original_columns = list(df.columns)
    
    # Strip spaces, replace double spaces, replace space/dot/hyphen with underscore, remove trailing/leading underscores
    cleaned_columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r'\s+', '_', regex=True)
        .str.replace(r'[.\-\/\\]', '_', regex=True)
        .str.replace(r'_+', '_', regex=True)
    )
    
    df.columns = cleaned_columns
    print("\n--- Column Standardization ---")
    for orig, clean in zip(original_columns, cleaned_columns):
        print(f"  '{orig}' -> '{clean}'")
    return df

def clean_currency_columns(df, col_name):
    """Converts a currency string column (e.g. '$1,200.00') to float."""
    if col_name not in df.columns:
        return df
    
    initial_nulls = df[col_name].isna().sum()
    
    # Cast to string first, then remove $, commas, whitespace, and convert empty/none to NaN
    df[col_name] = df[col_name].astype(str).str.replace('$', '', regex=False)
    df[col_name] = df[col_name].str.replace(',', '', regex=False)
    df[col_name] = df[col_name].str.strip()
    
    # Replace empty strings or string representation of nulls with NaN
    df[col_name] = df[col_name].replace(['nan', 'none', '', 'null', 'n/a', 'N/A'], np.nan)
    
    # Convert to numeric
    df[col_name] = pd.to_numeric(df[col_name], errors='coerce')
    
    cleaned_nulls = df[col_name].isna().sum()
    print(f"Cleaned currency column '{col_name}': converted text to numeric. (Null count: {cleaned_nulls})")
    return df

def clean_date_column(df, col_name):
    """Parses date strings with mixed formats into standard datetime format YYYY-MM-DD."""
    if col_name not in df.columns:
        return df, 0
    
    # Keep track of unparseable dates
    initial_nulls = df[col_name].isna().sum()
    
    # Standardize string representations
    df[col_name] = df[col_name].astype(str).str.strip()
    df[col_name] = df[col_name].replace(['nan', 'none', '', 'null', 'n/a', 'N/A'], np.nan)
    
    # Parse dates flexibly
    parsed_dates = pd.to_datetime(df[col_name], errors='coerce')
    
    # For rows where parsing failed but the original wasn't null, count as invalid dates
    unparseable_count = (df[col_name].notna() & parsed_dates.isna()).sum()
    
    # Impute missing/invalid dates with median date of valid rows
    valid_dates = parsed_dates[parsed_dates.notna()]
    if not valid_dates.empty:
        median_date = valid_dates.sort_values().iloc[len(valid_dates) // 2]
        # Format median date to standard string
        median_date_str = median_date.strftime('%Y-%m-%d')
    else:
        median_date = pd.Timestamp.now()
        median_date_str = median_date.strftime('%Y-%m-%d')
        
    # Replace NaN/NaT with median date
    df[col_name] = parsed_dates.fillna(median_date)
    
    # Convert to YYYY-MM-DD string or standard format
    df[col_name] = df[col_name].dt.strftime('%Y-%m-%d')
    
    print(f"Cleaned date column '{col_name}': parsed mixed formats. Invalid dates coerced to median date ({median_date_str}): {unparseable_count} records.")
    return df, unparseable_count

def clean_text_columns(df, text_cols):
    """Standardizes text fields by trimming whitespaces and setting consistent casing (Title Case)."""
    for col in text_cols:
        if col in df.columns:
            # Force conversion to string, handle nulls first
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace(['nan', 'none', '', 'null', 'n/a', 'N/A'], 'Unknown')
            df[col] = df[col].str.title()
    print(f"Cleaned text columns: {text_cols} (trimmed whitespace, standardized casing to Title Case)")
    return df

def clean_quantity_column(df, col_name):
    """Standardizes quantity sold: converts to integer, handles negative values and missing values."""
    if col_name not in df.columns:
        return df, 0
    
    # Convert to string and handle nulls
    df[col_name] = df[col_name].astype(str).str.strip()
    df[col_name] = df[col_name].replace(['nan', 'none', '', 'null', 'n/a', 'N/A'], np.nan)
    
    df[col_name] = pd.to_numeric(df[col_name], errors='coerce')
    
    # Median quantity for imputation
    valid_quantities = df[col_name][df[col_name].notna() & (df[col_name] > 0)]
    median_quantity = int(valid_quantities.median()) if not valid_quantities.empty else 1
    
    # Record number of imputed or fixed quantities
    imputed_count = df[col_name].isna().sum()
    df[col_name] = df[col_name].fillna(median_quantity)
    
    # Fix negative values or zero
    negative_mask = df[col_name] <= 0
    negatives_count = negative_mask.sum()
    df.loc[negative_mask, col_name] = median_quantity
    
    # Cast to integer
    df[col_name] = df[col_name].astype(int)
    
    total_quantity_corrections = imputed_count + negatives_count
    print(f"Cleaned quantity column '{col_name}': resolved {imputed_count} nulls and {negatives_count} negative/zero values using median quantity ({median_quantity}).")
    return df, total_quantity_corrections

def impute_missing_prices(df, price_col, product_col):
    """Imputes missing prices based on product median price. Falls back to overall median if product is missing."""
    if price_col not in df.columns or product_col not in df.columns:
        return df, 0
    
    # Calculate median price per product
    product_medians = df.groupby(product_col)[price_col].median()
    overall_median = df[price_col].median()
    if pd.isna(overall_median):
        overall_median = 0.0
        
    imputed_count = 0
    
    # Loop over rows to impute missing prices
    missing_indices = df[df[price_col].isna()].index
    for idx in missing_indices:
        prod = df.loc[idx, product_col]
        # Get product specific median or fall back to overall
        fill_price = product_medians.get(prod, overall_median)
        if pd.isna(fill_price):
            fill_price = overall_median
            
        df.loc[idx, price_col] = fill_price
        imputed_count += 1
        
    print(f"Imputed missing values in '{price_col}': filled {imputed_count} empty records using product-specific median prices.")
    return df, imputed_count

def run_cleaning_pipeline(input_path, output_csv_path, output_excel_path):
    """Executes the entire automated data cleaning pipeline and returns audit logs and clean data."""
    print("=========================================")
    print("STARTING DATA CLEANING AUTOMATION PIPELINE")
    print("=========================================")
    
    df = load_dataset(input_path)
    
    # 1. Audit check: Initial missing values
    missing_before = df.isna().sum().to_dict()
    initial_shape = df.shape
    
    # 2. Standardize columns
    df = standardize_column_names(df)
    
    # Determine the column names map based on current clean columns
    # In raw data:
    # Transaction ID -> transaction_id
    # DateOf_Purchase -> dateof_purchase
    # Customer  Name -> customer_name
    # Product_Category -> product_category
    # ProductName -> productname
    # Quantity_Sold -> quantity_sold
    # Unit_Price -> unit_price
    # Store Location -> store_location
    
    # 3. Handle critical key column (Transaction ID)
    tx_id_col = 'transaction_id'
    dropped_tx_ids = 0
    if tx_id_col in df.columns:
        df[tx_id_col] = df[tx_id_col].astype(str).str.strip()
        df[tx_id_col] = df[tx_id_col].replace(['nan', 'none', '', 'null', 'n/a', 'N/A'], np.nan)
        # Record shape before dropping
        shape_before_drop = df.shape
        df = df.dropna(subset=[tx_id_col])
        dropped_tx_ids = shape_before_drop[0] - df.shape[0]
        print(f"\n--- Critical Key Handling ---")
        print(f"  Dropped {dropped_tx_ids} rows with missing critical Transaction IDs.")
        
    # 4. Standardize text casing and spacing
    text_cols = ['customer_name', 'product_category', 'productname', 'store_location']
    df = clean_text_columns(df, text_cols)
    
    # 5. Clean numeric currency and quantity fields
    df = clean_currency_columns(df, 'unit_price')
    df, imputed_quantities = clean_quantity_column(df, 'quantity_sold')
    df, imputed_prices = impute_missing_prices(df, 'unit_price', 'productname')
    
    # 6. Clean and standardize date format
    df, invalid_dates = clean_date_column(df, 'dateof_purchase')
    
    # 7. Add Calculated Column: Total Revenue (Quantity * Unit Price)
    df['total_revenue'] = (df['quantity_sold'] * df['unit_price']).round(2)
    print("\nAdded calculated column 'total_revenue' (quantity_sold * unit_price).")
    
    # 8. Deduplicate data (now that formats, text casing, and spacing are standardized)
    # Check exact duplicates
    duplicates_before = df.duplicated().sum()
    df = df.drop_duplicates()
    duplicates_removed = duplicates_before
    print(f"\n--- Deduplication ---")
    print(f"  Removed {duplicates_removed} duplicate records.")
    
    # Final audit check
    missing_after = df.isna().sum().to_dict()
    final_shape = df.shape
    
    print("\n=========================================")
    print("DATA CLEANING PIPELINE COMPLETED")
    print(f"Initial Dataset Shape: {initial_shape}")
    print(f"Final Dataset Shape:   {final_shape}")
    print("=========================================")
    
    # Create the output directory if it doesn't exist
    out_dir = os.path.dirname(output_csv_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    
    # Save to CSV
    df.to_csv(output_csv_path, index=False)
    print(f"Cleaned CSV saved to: {output_csv_path}")
    
    # Save to styled Excel
    export_styled_excel(df, output_excel_path)
    
    # Compile Audit Summary Metrics
    audit_summary = {
        'initial_rows': initial_shape[0],
        'initial_cols': initial_shape[1],
        'final_rows': final_shape[0],
        'final_cols': final_shape[1],
        'missing_values_before': missing_before,
        'missing_values_after': missing_after,
        'duplicates_removed': int(duplicates_removed),
        'dropped_tx_ids': int(dropped_tx_ids),
        'imputed_quantities': int(imputed_quantities),
        'imputed_prices': int(imputed_prices),
        'invalid_dates_handled': int(invalid_dates)
    }
    
    return df, audit_summary

def export_styled_excel(df, excel_path):
    """Exports a pandas DataFrame to Excel with professional formatting."""
    try:
        # Create Excel writer with openpyxl engine
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Sales Data', index=False)
            
            # Format workbook
            workbook = writer.book
            worksheet = writer.sheets['Sales Data']
            
            # Formatting constants
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            from openpyxl.utils import get_column_letter
            
            header_font = Font(name='Segoe UI', size=11, bold=True, color='FFFFFF')
            header_fill = PatternFill(start_color='1F4E79', end_color='1F4E79', fill_type='solid') # Deep blue
            header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            
            data_font = Font(name='Segoe UI', size=10)
            data_alignment_left = Alignment(horizontal='left', vertical='center')
            data_alignment_right = Alignment(horizontal='right', vertical='center')
            data_alignment_center = Alignment(horizontal='center', vertical='center')
            
            # Border styles
            thin_border_side = Side(border_style="thin", color="D3D3D3")
            thin_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
            
            # Zebra striping fill
            zebra_fill = PatternFill(start_color='F2F5F8', end_color='F2F5F8', fill_type='solid')
            
            # Header styling
            for col_num in range(1, len(df.columns) + 1):
                cell = worksheet.cell(row=1, column=col_num)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border
            
            # Data row styling
            for row_num in range(2, len(df) + 2):
                is_even = (row_num % 2 == 0)
                for col_num in range(1, len(df.columns) + 1):
                    cell = worksheet.cell(row=row_num, column=col_num)
                    cell.font = data_font
                    cell.border = thin_border
                    
                    if is_even:
                        cell.fill = zebra_fill
                        
                    # Apply specific alignments and formats based on column name
                    col_name = df.columns[col_num - 1]
                    if col_name in ['transaction_id', 'dateof_purchase', 'store_location']:
                        cell.alignment = data_alignment_center
                    elif col_name in ['quantity_sold', 'unit_price', 'total_revenue']:
                        cell.alignment = data_alignment_right
                        if col_name in ['unit_price', 'total_revenue']:
                            cell.number_format = '$#,##0.00'
                        else:
                            cell.number_format = '#,##0'
                    else:
                        cell.alignment = data_alignment_left
                        
            # Set row heights
            worksheet.row_dimensions[1].height = 28
            for row_num in range(2, len(df) + 2):
                worksheet.row_dimensions[row_num].height = 20
                
            # Auto-fit column widths
            for col in worksheet.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                
                # Check lengths of values in column
                for cell in col:
                    if cell.value:
                        # Format unit prices and total revenue as currency for width check
                        val_str = str(cell.value)
                        if cell.number_format == '$#,##0.00' and isinstance(cell.value, (int, float)):
                            val_str = f"${cell.value:,.2f}"
                        max_len = max(max_len, len(val_str))
                
                worksheet.column_dimensions[col_letter].width = max(max_len + 4, 12)
                
            # Add summary statistics sheet (Summary KPI)
            # This demonstrates additional Excel automation!
            create_summary_sheet(workbook, df)
            
        print(f"Cleaned styled Excel saved to: {excel_path}")
    except Exception as e:
        print(f"Error generating styled Excel: {e}. Saving unstyled Excel instead.")
        df.to_excel(excel_path, index=False)

def create_summary_sheet(workbook, df):
    """Creates a second tab in Excel containing a dashboard report of KPIs and category summaries."""
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
    
    # Create the sheet
    summary_sheet = workbook.create_sheet(title="Dashboard & KPIs")
    summary_sheet.views.sheetView[0].showGridLines = True
    
    # Styling fonts
    title_font = Font(name='Segoe UI', size=16, bold=True, color='1F4E79')
    section_font = Font(name='Segoe UI', size=12, bold=True, color='1F4E79')
    header_font = Font(name='Segoe UI', size=11, bold=True, color='FFFFFF')
    kpi_val_font = Font(name='Segoe UI', size=18, bold=True, color='2C3E50')
    kpi_lbl_font = Font(name='Segoe UI', size=9, italic=True, color='7F8C8D')
    
    # Fills
    kpi_fill = PatternFill(start_color='EAEDED', end_color='EAEDED', fill_type='solid')
    header_fill = PatternFill(start_color='1F4E79', end_color='1F4E79', fill_type='solid')
    zebra_fill = PatternFill(start_color='F8F9F9', end_color='F8F9F9', fill_type='solid')
    
    # Borders
    thin_border_side = Side(border_style="thin", color="BDC3C7")
    thin_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
    double_bottom_border = Border(bottom=Side(style='double', color='1F4E79'), top=Side(style='thin', color='BDC3C7'))
    
    # 1. Sheet Title
    summary_sheet['A1'] = "Sales Analytics Summary Dashboard"
    summary_sheet['A1'].font = title_font
    
    # 2. Key Performance Indicators (KPIs)
    # KPI 1: Total Revenue
    total_rev = df['total_revenue'].sum()
    summary_sheet.merge_cells('B3:C3')
    summary_sheet.merge_cells('B4:C4')
    summary_sheet['B3'] = "TOTAL REVENUE"
    summary_sheet['B3'].font = kpi_lbl_font
    summary_sheet['B3'].alignment = Alignment(horizontal='center')
    summary_sheet['B4'] = total_rev
    summary_sheet['B4'].font = kpi_val_font
    summary_sheet['B4'].number_format = '$#,##0.00'
    summary_sheet['B4'].alignment = Alignment(horizontal='center')
    
    # KPI 2: Total Transactions
    total_tx = len(df)
    summary_sheet.merge_cells('E3:F3')
    summary_sheet.merge_cells('E4:F4')
    summary_sheet['E3'] = "TOTAL TRANSACTIONS"
    summary_sheet['E3'].font = kpi_lbl_font
    summary_sheet['E3'].alignment = Alignment(horizontal='center')
    summary_sheet['E4'] = total_tx
    summary_sheet['E4'].font = kpi_val_font
    summary_sheet['E4'].number_format = '#,##0'
    summary_sheet['E4'].alignment = Alignment(horizontal='center')
    
    # KPI 3: Average Order Value (AOV)
    avg_order = df['total_revenue'].mean()
    summary_sheet.merge_cells('H3:I3')
    summary_sheet.merge_cells('H4:I4')
    summary_sheet['H3'] = "AVERAGE TRANSACTION VALUE"
    summary_sheet['H3'].font = kpi_lbl_font
    summary_sheet['H3'].alignment = Alignment(horizontal='center')
    summary_sheet['H4'] = avg_order
    summary_sheet['H4'].font = kpi_val_font
    summary_sheet['H4'].number_format = '$#,##0.00'
    summary_sheet['H4'].alignment = Alignment(horizontal='center')
    
    # Border & Fill the KPI blocks
    for col in ['B', 'C', 'E', 'F', 'H', 'I']:
        for row in [3, 4]:
            cell = summary_sheet[f"{col}{row}"]
            cell.fill = kpi_fill
            cell.border = thin_border
            
    # 3. Category Sales Summary table
    summary_sheet['A7'] = "Sales Performance by Product Category"
    summary_sheet['A7'].font = section_font
    
    cat_summary = df.groupby('product_category').agg(
        total_sales=('total_revenue', 'sum'),
        items_sold=('quantity_sold', 'sum'),
        orders=('transaction_id', 'count')
    ).reset_index().sort_values(by='total_sales', ascending=False)
    
    headers = ["Product Category", "Total Sales", "Items Sold", "Orders Count"]
    for col_num, h in enumerate(headers, 1):
        cell = summary_sheet.cell(row=8, column=col_num)
        cell.value = h
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border
        
    for i, row_data in enumerate(cat_summary.itertuples(), 9):
        is_even = (i % 2 == 0)
        c1 = summary_sheet.cell(row=i, column=1, value=row_data.product_category)
        c2 = summary_sheet.cell(row=i, column=2, value=row_data.total_sales)
        c3 = summary_sheet.cell(row=i, column=3, value=row_data.items_sold)
        c4 = summary_sheet.cell(row=i, column=4, value=row_data.orders)
        
        c1.alignment = Alignment(horizontal='left')
        c2.alignment = Alignment(horizontal='right')
        c3.alignment = Alignment(horizontal='right')
        c4.alignment = Alignment(horizontal='right')
        
        c2.number_format = '$#,##0.00'
        c3.number_format = '#,##0'
        c4.number_format = '#,##0'
        
        for c in [c1, c2, c3, c4]:
            c.font = Font(name='Segoe UI', size=10)
            c.border = thin_border
            if is_even:
                c.fill = zebra_fill
                
    # Add Total Row
    total_row_idx = 8 + len(cat_summary) + 1
    t1 = summary_sheet.cell(row=total_row_idx, column=1, value="Total")
    t2 = summary_sheet.cell(row=total_row_idx, column=2, value=f"=SUM(B9:B{total_row_idx-1})")
    t3 = summary_sheet.cell(row=total_row_idx, column=3, value=f"=SUM(C9:C{total_row_idx-1})")
    t4 = summary_sheet.cell(row=total_row_idx, column=4, value=f"=SUM(D9:D{total_row_idx-1})")
    
    t1.font = Font(name='Segoe UI', size=10, bold=True)
    t1.alignment = Alignment(horizontal='left')
    
    for t in [t2, t3, t4]:
        t.font = Font(name='Segoe UI', size=10, bold=True)
        t.alignment = Alignment(horizontal='right')
        t.border = double_bottom_border
        
    t2.number_format = '$#,##0.00'
    t3.number_format = '#,##0'
    t4.number_format = '#,##0'
    t1.border = double_bottom_border
    
    # 4. Regional Sales Summary table
    start_row_reg = total_row_idx + 3
    summary_sheet.cell(row=start_row_reg, column=1, value="Sales Performance by Region").font = section_font
    
    reg_summary = df.groupby('store_location').agg(
        total_sales=('total_revenue', 'sum'),
        orders=('transaction_id', 'count')
    ).reset_index().sort_values(by='total_sales', ascending=False)
    
    reg_headers = ["Store Location", "Total Sales", "Orders Count"]
    for col_num, h in enumerate(reg_headers, 1):
        cell = summary_sheet.cell(row=start_row_reg+1, column=col_num)
        cell.value = h
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border
        
    for i, row_data in enumerate(reg_summary.itertuples(), start_row_reg+2):
        is_even = (i % 2 == 0)
        c1 = summary_sheet.cell(row=i, column=1, value=row_data.store_location)
        c2 = summary_sheet.cell(row=i, column=2, value=row_data.total_sales)
        c3 = summary_sheet.cell(row=i, column=3, value=row_data.orders)
        
        c1.alignment = Alignment(horizontal='left')
        c2.alignment = Alignment(horizontal='right')
        c3.alignment = Alignment(horizontal='right')
        
        c2.number_format = '$#,##0.00'
        c3.number_format = '#,##0'
        
        for c in [c1, c2, c3]:
            c.font = Font(name='Segoe UI', size=10)
            c.border = thin_border
            if is_even:
                c.fill = zebra_fill
                
    # Add Regional Total Row
    total_reg_row_idx = start_row_reg + 2 + len(reg_summary)
    tr1 = summary_sheet.cell(row=total_reg_row_idx, column=1, value="Total")
    tr2 = summary_sheet.cell(row=total_reg_row_idx, column=2, value=f"=SUM(B{start_row_reg+2}:B{total_reg_row_idx-1})")
    tr3 = summary_sheet.cell(row=total_reg_row_idx, column=3, value=f"=SUM(C{start_row_reg+2}:C{total_reg_row_idx-1})")
    
    tr1.font = Font(name='Segoe UI', size=10, bold=True)
    tr1.alignment = Alignment(horizontal='left')
    tr1.border = double_bottom_border
    
    for tr in [tr2, tr3]:
        tr.font = Font(name='Segoe UI', size=10, bold=True)
        tr.alignment = Alignment(horizontal='right')
        tr.border = double_bottom_border
        
    tr2.number_format = '$#,##0.00'
    tr3.number_format = '#,##0'
    
    # Auto-adjust summary sheet column widths
    for col in summary_sheet.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                # avoid counting title and merged cell labels as max lengths to prevent huge column widths
                if cell.row in [1, 3, 4] and col_letter in ['B', 'C', 'E', 'F', 'H', 'I']:
                    continue
                max_len = max(max_len, len(str(cell.value)))
        summary_sheet.column_dimensions[col_letter].width = max(max_len + 4, 15)

if __name__ == "__main__":
    # Test execution
    script_dir = os.path.dirname(__file__)
    inp = os.path.join(script_dir, "raw_sales_data.csv")
    out_c = os.path.join(script_dir, "cleaned_sales_data.csv")
    out_e = os.path.join(script_dir, "cleaned_sales_data.xlsx")
    if os.path.exists(inp):
        run_cleaning_pipeline(inp, out_c, out_e)
    else:
        print("Test file not found. Run generate_dirty_data.py first.")
