import sqlite3

# Connect to SQLite database
conn = sqlite3.connect("products.db")
cursor = conn.cursor()

# Delete old table if it exists
cursor.execute("DROP TABLE IF EXISTS products")

# Create products table
cursor.execute("""
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    brand TEXT NOT NULL,
    price INTEGER NOT NULL,
    color TEXT NOT NULL,
    ram TEXT NOT NULL,
    storage TEXT NOT NULL,
    battery TEXT NOT NULL,
    camera TEXT NOT NULL,
    stock INTEGER NOT NULL,
    description TEXT
)
""")

# 10 unique mobile products
products = [
    (
        "Samsung Galaxy S24",
        "Samsung",
        249999,
        "Black",
        "8GB",
        "256GB",
        "4000mAh",
        "50MP",
        8,
        "Premium Samsung smartphone with AMOLED display and powerful camera."
    ),

    (
        "Apple iPhone 15",
        "Apple",
        279999,
        "Blue",
        "6GB",
        "128GB",
        "3349mAh",
        "48MP",
        5,
        "Apple smartphone featuring the A16 Bionic chip and advanced camera system."
    ),

    (
        "Google Pixel 8",
        "Google",
        189999,
        "Hazel",
        "8GB",
        "128GB",
        "4575mAh",
        "50MP",
        7,
        "Google smartphone known for clean Android experience and AI photography."
    ),

    (
        "OnePlus 12",
        "OnePlus",
        224999,
        "Emerald Green",
        "12GB",
        "256GB",
        "5400mAh",
        "50MP",
        6,
        "High-performance smartphone with fast charging and flagship processor."
    ),

    (
        "Xiaomi 14",
        "Xiaomi",
        199999,
        "White",
        "12GB",
        "512GB",
        "4610mAh",
        "50MP",
        9,
        "Compact flagship smartphone with Leica camera system."
    ),

    (
        "Vivo V30",
        "Vivo",
        139999,
        "Green",
        "12GB",
        "256GB",
        "5000mAh",
        "50MP",
        12,
        "Slim smartphone with strong portrait photography and AMOLED display."
    ),

    (
        "Oppo Reno 11",
        "Oppo",
        129999,
        "Grey",
        "12GB",
        "256GB",
        "5000mAh",
        "50MP",
        10,
        "Stylish mid-range smartphone with portrait camera and fast charging."
    ),

    (
        "Realme 12 Pro",
        "Realme",
        119999,
        "Blue",
        "8GB",
        "256GB",
        "5000mAh",
        "50MP",
        14,
        "Mid-range smartphone with strong camera performance and premium design."
    ),

    (
        "Infinix Note 40",
        "Infinix",
        64999,
        "Black",
        "8GB",
        "256GB",
        "5000mAh",
        "108MP",
        18,
        "Affordable smartphone with large storage and high-resolution camera."
    ),

    (
        "Tecno Camon 30",
        "Tecno",
        57999,
        "White",
        "8GB",
        "256GB",
        "5000mAh",
        "50MP",
        20,
        "Budget-friendly smartphone focused on photography and everyday performance."
    )
]

# Insert products
cursor.executemany("""
INSERT INTO products (
    name,
    brand,
    price,
    color,
    ram,
    storage,
    battery,
    camera,
    stock,
    description
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", products)

# Save database
conn.commit()

print("Mobile product database created successfully!")
print("10 mobile phones added.\n")

# Display all products
cursor.execute("SELECT * FROM products")

for product in cursor.fetchall():
    print(product)

conn.close()