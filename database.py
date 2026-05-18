import sqlite3

def init_db():
    conn = sqlite3.connect("linox_bot.db")
    cursor = conn.cursor()

    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            role TEXT NOT NULL,
            language TEXT NOT NULL,
            phone_number TEXT
        )
    """)

    # Create services table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY,
            name_en TEXT NOT NULL,
            name_ku TEXT,
            name_ar TEXT,
            name_syr TEXT
        )
    """)

    # Create orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            service_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            details TEXT,
            customer_location TEXT,
            driver_id INTEGER,
            total_amount REAL,
            payment_method TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES users(id),
            FOREIGN KEY (driver_id) REFERENCES users(id),
            FOREIGN KEY (service_id) REFERENCES services(id)
        )
    """)

    # Create partners table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS partners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT,
            contact_info TEXT,
            service_id INTEGER NOT NULL,
            FOREIGN KEY (service_id) REFERENCES services(id)
        )
    """)

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
