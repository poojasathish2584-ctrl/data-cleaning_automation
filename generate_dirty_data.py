import os
import csv
import random
from datetime import datetime, timedelta

def generate_dirty_dataset(output_path):
    print("Generating dirty dataset...")
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Messy column headers
    headers = [
        " Transaction ID ", 
        "DateOf_Purchase", 
        "Customer  Name", 
        "Product_Category", 
        "ProductName", 
        "Quantity_Sold", 
        " Unit_Price ", 
        "Store Location"
    ]
    
    customers = [
        "Alice Smith", "Bob Johnson", "Charlie Brown", "Diana Prince", "Evan Wright",
        "Fiona Gallagher", "George Clark", "Hannah Abbott", "Ian Malcolm", "Julia Roberts",
        "Kevin Bacon", "Laura Croft", "Michael Scott", "Nancy Drew", "Oscar Wilde"
    ]
    
    categories_and_products = {
        "Electronics": ["Laptop", "Smartphone", "Headphones", "Smartwatch", "Tablet"],
        "Home & Kitchen": ["Blender", "Coffee Maker", "Toaster", "Air Fryer", "Vacuum Cleaner"],
        "Office Supplies": ["Notebook", "Gel Pen Set", "Desk Organizer", "Stapler", "Whiteboard"],
        "Apparel": ["T-Shirt", "Hoodie", "Sneakers", "Jeans", "Jacket"]
    }
    
    regions = ["North", "South", "East", "West"]
    
    # Seed for reproducibility
    random.seed(42)
    
    start_date = datetime(2026, 1, 1)
    
    data = []
    
    # Helper to generate a messy date
    def get_messy_date(base_date):
        fmt_type = random.choice([1, 2, 3, 4, 5, 6])
        if fmt_type == 1:
            return base_date.strftime("%Y-%m-%d")  # 2026-07-19
        elif fmt_type == 2:
            return base_date.strftime("%m/%d/%Y")  # 07/19/2026
        elif fmt_type == 3:
            return base_date.strftime("%d-%b-%Y")  # 19-Jul-2026
        elif fmt_type == 4:
            return base_date.strftime("%B %d, %Y")  # July 19, 2026
        elif fmt_type == 5:
            return base_date.strftime("%Y.%m.%d")  # 2026.07.19
        else:
            return "N/A"  # Unparseable/Missing
            
    # Helper to generate messy category
    def get_messy_category(cat):
        casing = random.choice([1, 2, 3, 4])
        if casing == 1:
            return cat.lower()
        elif casing == 2:
            return cat.upper()
        elif casing == 3:
            return f"  {cat}  "  # leading/trailing spaces
        else:
            return cat
            
    # Helper to generate messy price
    def get_messy_price(price):
        fmt = random.choice([1, 2, 3, 4, 5])
        if fmt == 1:
            return f"${price:,.2f}"  # $1,200.00
        elif fmt == 2:
            return f"  ${price:.2f}  "  # leading/trailing spaces
        elif fmt == 3:
            return f"{price:.2f}"  # raw float
        elif fmt == 4:
            return f"${price:.1f}"  # single decimal
        else:
            return ""  # Missing value
            
    # Generate ~200 rows of baseline transactions
    for i in range(1, 201):
        tx_id = f"TX{1000 + i}"
        
        # 5% chance of missing Transaction ID
        if random.random() < 0.05:
            tx_id = ""
            
        # Purchase date
        days_offset = random.randint(0, 180)
        purchase_date = start_date + timedelta(days=days_offset)
        date_str = get_messy_date(purchase_date)
        
        # Customer
        customer = random.choice(customers)
        if random.random() < 0.08:
            customer = random.choice(["", "N/A", "null", "  "])
        elif random.random() < 0.1:
            # mess up casing/spaces
            customer = f"  {customer.lower()} "
            
        # Category and Product
        category = random.choice(list(categories_and_products.keys()))
        product = random.choice(categories_and_products[category])
        
        category_str = get_messy_category(category)
        
        # Quantity
        quantity = random.randint(1, 10)
        # Missing values or anomalies in quantity
        if random.random() < 0.05:
            quantity = ""
        elif random.random() < 0.03:
            quantity = -1  # Negative outlier
        elif random.random() < 0.05:
            quantity = str(quantity)  # As string
            
        # Unit Price
        base_prices = {
            "Laptop": 1200.00, "Smartphone": 800.00, "Headphones": 150.00, "Smartwatch": 250.00, "Tablet": 450.00,
            "Blender": 89.99, "Coffee Maker": 120.00, "Toaster": 49.99, "Air Fryer": 150.00, "Vacuum Cleaner": 299.99,
            "Notebook": 4.50, "Gel Pen Set": 12.00, "Desk Organizer": 25.00, "Stapler": 8.50, "Whiteboard": 45.00,
            "T-Shirt": 19.99, "Hoodie": 45.00, "Sneakers": 85.00, "Jeans": 55.00, "Jacket": 120.00
        }
        price_str = get_messy_price(base_prices[product])
        
        # Store Location
        location = random.choice(regions)
        if random.random() < 0.05:
            location = ""
        elif random.random() < 0.1:
            location = location.lower()
            
        data.append([tx_id, date_str, customer, category_str, product, quantity, price_str, location])
        
    # Inject exact duplicates
    # Let's copy 10 random rows and append them
    duplicate_rows = random.sample(data, 10)
    data.extend(duplicate_rows)
    
    # Inject near-duplicates (same transaction id, but slightly different formatting in text)
    for _ in range(5):
        row_to_dup = random.choice(data)
        if row_to_dup[0]: # only if tx_id is valid
            near_dup = row_to_dup.copy()
            # change casing of customer or product slightly
            near_dup[2] = f"  {near_dup[2].strip().upper()}  "
            data.append(near_dup)
            
    # Shuffle slightly so duplicates aren't all at the end
    random.shuffle(data)
    
    # Write to CSV
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(data)
        
    print(f"Dataset generated successfully at {output_path} with {len(data)} rows.")

if __name__ == "__main__":
    out_file = os.path.join(os.path.dirname(__file__), "raw_sales_data.csv")
    generate_dirty_dataset(out_file)
