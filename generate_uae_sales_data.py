import csv
import random
from datetime import datetime, timedelta

# Configuration
NUM_ROWS = 12500
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2025, 12, 31)

# UAE-specific data lists
EMIRATES = {
    "Dubai": ["Dubai", "Jumeirah", "Marina", "Deira", "Downtown"],
    "Abu Dhabi": ["Abu Dhabi", "Al Ain", "Yas Island", "Khalifa City"],
    "Sharjah": ["Sharjah", "Al Majaz", "Muwaileh"],
    "Northern Emirates": ["Ajman", "Ras Al Khaimah", "Fujairah", "Umm Al Quwain"]
}

CUSTOMER_NAMES = [
    # Arabic / UAE National names
    ("Ahmed Al-Mansoori", "Consumer"),
    ("Fatima Al-Hashimi", "Consumer"),
    ("Mohammed Al-Suwaidi", "Consumer"),
    ("Mariam Al-Kaabi", "Consumer"),
    ("Sultan Al-Dhaheri", "Consumer"),
    ("Aisha Al-Marzooqi", "Consumer"),
    ("Zayed Al-Nahyan", "Corporate"),
    ("Latifa Al-Maktoum", "Corporate"),
    # Expat names
    ("John Smith", "Consumer"),
    ("Sarah Connor", "Consumer"),
    ("Rajesh Kumar", "Corporate"),
    ("Priya Sharma", "Consumer"),
    ("Michael Chang", "Consumer"),
    ("Yasmin Khan", "Home Office"),
    ("David Johnson", "Home Office"),
    ("Elena Petrova", "Consumer"),
    ("Ali Reza", "Consumer"),
    ("Mustafa Haddad", "Corporate"),
    ("Rin Oishi", "Consumer"),
    ("Carlos Mendez", "Consumer")
]

# Add B2B corporate entities for corporate segment
CORPORATE_ENTITIES = [
    "Emaar Properties PJSC",
    "Al Futtaim Group",
    "Adnoc Distribution",
    "DP World",
    "Emirates Group",
    "Damas Jewellery",
    "Sharaf Group",
    "Al Tayer Group",
    "Jumeirah Hotels",
    "Sobha Realty"
]

PRODUCTS = [
    # Category, Sub-Category, Product Name, Base Cost, Base Price
    ("Fresh Food & Groceries", "Fresh Produce", "Al Ain Organic Dates 1kg", 25.0, 45.0),
    ("Fresh Food & Groceries", "Fresh Produce", "Local Hydroponic Tomatoes 500g", 4.5, 9.0),
    ("Fresh Food & Groceries", "Beverages", "Al Ain Water Bottled 12x500ml", 5.0, 12.0),
    ("Fresh Food & Groceries", "Beverages", "Al Rawabi Fresh Orange Juice 1L", 6.0, 11.5),
    ("Fresh Food & Groceries", "Bakery", "Premium Khobz Arabic Bread 5pcs", 1.5, 3.25),
    ("Fresh Food & Groceries", "Pantry", "Al Ghazal Basmati Rice 5kg", 32.0, 55.0),
    ("Fresh Food & Groceries", "Pantry", "Afia Corn Oil 1.5L", 12.0, 22.0),
    
    ("Electronics & Appliances", "Smartphones", "iPhone 15 Pro Max 256GB", 3800.0, 4799.0),
    ("Electronics & Appliances", "Smartphones", "Samsung Galaxy S24 Ultra", 3500.0, 4499.0),
    ("Electronics & Appliances", "Home Entertainment", "Samsung Neo QLED 4K TV 65\"", 2200.0, 3499.0),
    ("Electronics & Appliances", "Home Entertainment", "Sony PlayStation 5 Slim", 1450.0, 1849.0),
    ("Electronics & Appliances", "Accessories", "Apple AirPods Pro 2nd Gen", 550.0, 849.0),
    ("Electronics & Appliances", "Accessories", "Anker PowerCore 20k mAh", 90.0, 169.0),
    ("Electronics & Appliances", "Home Appliances", "Philips Airfryer XXL", 380.0, 699.0),

    ("Apparel & Fashion", "Men's Clothing", "Lacoste Classic L1212 Polo", 180.0, 399.0),
    ("Apparel & Fashion", "Men's Clothing", "Levi's 501 Original Fit Jeans", 120.0, 299.0),
    ("Apparel & Fashion", "Women's Clothing", "Zara Linen Blend Blazer", 150.0, 349.0),
    ("Apparel & Fashion", "Women's Clothing", "Mango Pleated Midi Dress", 110.0, 269.0),
    ("Apparel & Fashion", "Footwear", "Adidas Ultraboost Light Running", 350.0, 699.0),
    ("Apparel & Fashion", "Footwear", "Nike Air Force 1 '07", 220.0, 449.0),
    
    ("Home & Living", "Furniture", "IKEA Billy Bookcase White", 150.0, 245.0),
    ("Home & Living", "Furniture", "Home Centre King Size Bed Frame", 850.0, 1599.0),
    ("Home & Living", "Cookware", "Tefal Non-Stick Cookware Set 10pc", 240.0, 499.0),
    ("Home & Living", "Bedding", "Dusk & Dawn Cotton Bed Sheet Set", 75.0, 179.0),
    ("Home & Living", "Home Decor", "Pan Emirates Ceramic Vase", 30.0, 89.0)
]

ORDER_PRIORITIES = ["Low", "Medium", "High", "Critical"]

def get_random_date(start, end):
    delta = end - start
    int_delta = (delta.days * 24 * 60 * 60) + delta.seconds
    random_second = random.randrange(int_delta)
    return start + timedelta(seconds=random_second)

def generate_data():
    data = []
    
    # Pre-generate some customer IDs to represent recurring customers
    customer_db = {}
    for i in range(1, 351):
        name_tuple = random.choice(CUSTOMER_NAMES)
        cust_name = name_tuple[0]
        segment = name_tuple[1]
        
        # If segment is corporate, sometimes use corporate entity
        if segment == "Corporate" and random.random() < 0.7:
            cust_name = random.choice(CORPORATE_ENTITIES)
            
        customer_db[f"CUST-{1000 + i:04d}"] = {
            "name": cust_name,
            "segment": segment
        }
    
    cust_ids = list(customer_db.keys())
    
    order_id_counter = 10001
    
    for i in range(NUM_ROWS):
        order_date = get_random_date(START_DATE, END_DATE)
        
        # Seasonality factors: Ramadan/Eid (roughly April/May or March/April in these years), 
        # White Friday (November), and End of Year (December)
        month = order_date.month
        day = order_date.day
        
        # Determine quantity multiplier and high-value order probability based on month
        seasonal_multiplier = 1.0
        if month == 11:  # White Friday / Dubai Shopping Festival
            seasonal_multiplier = 1.35
        elif month == 12:  # End of year holidays
            seasonal_multiplier = 1.25
        elif month in [3, 4]:  # Ramadan / Eid seasons in 22-25
            seasonal_multiplier = 1.15
            
        # Select customer
        cust_id = random.choice(cust_ids)
        cust_info = customer_db[cust_id]
        cust_name = cust_info["name"]
        segment = cust_info["segment"]
        
        # Select product
        product = random.choice(PRODUCTS)
        category, sub_cat, prod_name, base_cost, base_price = product
        
        # Product ID based on subcat
        prod_id = f"PROD-{sub_cat[:3].upper()}-{random.randint(100, 999)}"
        
        # Quantity based on segment and seasonality
        if segment == "Corporate":
            qty = random.randint(5, int(25 * seasonal_multiplier))
        elif segment == "Home Office":
            qty = random.randint(1, int(6 * seasonal_multiplier))
        else:  # Consumer
            qty = random.randint(1, int(4 * seasonal_multiplier))
            
        # Discount logic: higher during November/December promotions
        discount = 0.0
        discount_rand = random.random()
        if month == 11:
            if discount_rand < 0.6:
                discount = round(random.choice([0.05, 0.10, 0.15, 0.20, 0.25]), 2)
        elif month == 12:
            if discount_rand < 0.4:
                discount = round(random.choice([0.05, 0.10, 0.15]), 2)
        else:
            if discount_rand < 0.25:
                discount = round(random.choice([0.05, 0.10]), 2)
                
        # Calculate pricing
        # Introduce a few data quality errors to clean in Power Query:
        # 1. 2% of the time, make category spelling slightly different (e.g. "Electronics" instead of "Electronics & Appliances")
        # 2. 1.5% of the time, make segment lowercase
        # 3. 1% of the time, set ship date before order date (easy anomaly detection)
        # 4. Introduce minor null values in "Order Priority" or "Discount"
        
        final_category = category
        if random.random() < 0.02:
            if category == "Electronics & Appliances":
                final_category = "Electronics"
            elif category == "Fresh Food & Groceries":
                final_category = "Groceries"
                
        final_segment = segment
        if random.random() < 0.015:
            final_segment = segment.lower()
            
        # Ship date: normally 1 to 5 days after order date
        ship_delay = random.randint(1, 5)
        if random.random() < 0.005:  # Anomaly: Ship date before Order Date
            ship_date = order_date - timedelta(days=2)
        else:
            ship_date = order_date + timedelta(days=ship_delay)
            
        # Priority
        priority = random.choice(ORDER_PRIORITIES)
        if random.random() < 0.01:
            priority = ""  # Null value to clean
            
        # Standard financial math
        gross_sales = base_price * qty
        discount_amount = round(gross_sales * discount, 2)
        sales_revenue = round(gross_sales - discount_amount, 2)
        total_cost = round(base_cost * qty, 2)
        profit = round(sales_revenue - total_cost, 2)
        
        # Region & City selector (UAE geography)
        region = random.choices(list(EMIRATES.keys()), weights=[0.45, 0.30, 0.15, 0.10])[0]
        city = random.choice(EMIRATES[region])
        
        # Order ID format: MAF-[Year]-[Counter]
        order_id = f"MAF-{order_date.year}-{order_id_counter}"
        # Increment order ID every 1-3 rows to simulate multiple items per order
        if random.random() < 0.4:
            order_id_counter += 1
            
        data.append({
            "Order ID": order_id,
            "Order Date": order_date.strftime("%Y-%m-%d"),
            "Ship Date": ship_date.strftime("%Y-%m-%d"),
            "Customer ID": cust_id,
            "Customer Name": cust_name,
            "Customer Segment": final_segment,
            "Region": region,
            "City / Area": city,
            "Product ID": prod_id,
            "Product Name": prod_name,
            "Category": final_category,
            "Sub-Category": sub_cat,
            "Quantity": qty,
            "Sales / Revenue": sales_revenue,
            "Discount": discount if discount > 0 else "",  # Some blanks
            "Profit": profit,
            "Cost": total_cost,
            "Order Priority": priority
        })
        
    return data

def write_to_csv():
    filename = "/Users/divyanshgupta/Desktop/Data Analyst/maf_carrefour_uae_sales.csv"
    headers = [
        "Order ID", "Order Date", "Ship Date", "Customer ID", "Customer Name",
        "Customer Segment", "Region", "City / Area", "Product ID", "Product Name",
        "Category", "Sub-Category", "Quantity", "Sales / Revenue", "Discount",
        "Profit", "Cost", "Order Priority"
    ]
    
    data = generate_data()
    
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)
        
    print(f"Successfully generated {NUM_ROWS} rows of UAE sales data and saved to: {filename}")

if __name__ == "__main__":
    write_to_csv()
