import sqlite3

def init_db():
    conn = sqlite3.connect("cafe.db")
    cursor = conn.cursor()
    
    # 1. Create Sales Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT,
        category TEXT,
        quantity INTEGER,
        price_per_unit REAL,
        order_date TEXT
    )""")
    
    # 2. Insert Dummy Cafe Transactions
    mock_data = [
        ('Pav Bhaji', 'Fast Food', 3, 120.0, '2026-07-01'),
        ('Samosa', 'Snacks', 5, 20.0, '2026-07-01'),
        ('Masala Chai', 'Beverages', 10, 15.0, '2026-07-02'),
        ('Burger', 'Fast Food', 4, 80.0, '2026-07-02'),
        ('Pav Bhaji', 'Fast Food', 2, 120.0, '2026-07-03'),
        ('Samosa', 'Snacks', 8, 20.0, '2026-07-03'),
        ('Cold Coffee', 'Beverages', 6, 60.0, '2026-07-04')
    ]
    
    cursor.executemany("""
    INSERT INTO sales (item_name, category, quantity, price_per_unit, order_date) 
    VALUES (?, ?, ?, ?, ?)""", mock_data)
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database cafe.db initialized successfully!")
