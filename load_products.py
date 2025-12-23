import json
import os
import psycopg2
from psycopg2.extras import execute_batch
from pathlib import Path

# Database connection parameters
DB_CONFIG = {
    "host": "localhost",
    "database": "products_db",
    "user": "importer",
    "password": "99999999",
    "port": "5432"
}

# Folder containing your JSON files
DATA_FOLDER = Path("data")

def load_products():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    # SQL for batch insert
    insert_sql = """
    INSERT INTO products (
        id, name, url_key, price, description,
        images_count, origin, material, warranty, brand_from_desc
    ) VALUES (
        %(id)s, %(name)s, %(url_key)s, %(price)s, %(description)s,
        %(images_count)s, %(origin)s, %(material)s, %(warranty)s, %(brand_from_desc)s
    )
    ON CONFLICT (id) DO NOTHING  -- Avoid duplicates if rerun
    """

    total_inserted = 0

    # Loop through all JSON files in data folder
    for json_file in DATA_FOLDER.glob("*.json"):
        print(f"Processing {json_file.name}...")
        
        with open(json_file, 'r', encoding='utf-8') as f:
            products = json.load(f)  # Expecting a list of dicts

        # Batch insert 1000 at a time (fast!)
        execute_batch(cur, insert_sql, products, page_size=1000)
        conn.commit()
        
        inserted = len(products)
        total_inserted += inserted
        print(f"   → Inserted {inserted} records")

    cur.close()
    conn.close()
    print(f"\nDone! Total records inserted: {total_inserted}")

if __name__ == "__main__":
    load_products()
