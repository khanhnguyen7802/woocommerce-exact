import os
import re
from ExactOnlineAuth import ExactOnlineAuth
from ExactOnlineClient import ExactOnlineClient
from WooCommerceClient import WooCommerceClient
import psycopg


postgres_user = os.getenv("POSTGRES_USER")
postgres_password = os.getenv("POSTGRES_PASSWORD")
postgres_db = os.getenv("POSTGRES_DB")


guid_pattern = re.compile(r"^guid'([0-9a-fA-F-]{36})'$")


if __name__ == "__main__":
  # for Exact Online
  auth = ExactOnlineAuth(
      client_id="your_client_id_here",
      client_secret="your_client_secret_here"
  ).authenticate()
  current_division = auth.get_current_division()
  client = ExactOnlineClient(auth, current_division)
  items = client.get_items() # get all items from Exact Online
  
  # for WooCommerce
  woocommerce_client = WooCommerceClient(
    consumer_key="your_consumer_key", 
    consumer_secret="your_consumer_secret"
  )
  products = woocommerce_client.get_all_products() # list of json

  
  product_rows = [ (product["id"], product["sku"]) for product in products ]
  item_rows = [ (guid_pattern.match(item["ID"]).group(1), item["Code"]) for item in items ]

  # init db 
  conn = psycopg.connect(
      host="localhost",
      dbname=postgres_db,
      user=postgres_user,
      password=postgres_password
  )

  with open("sql/init_db.sql", "r") as f:
    sql = f.read()
    
  with conn.cursor() as cur:
    # WooCommerce products
    cur.execute(
      """
        CREATE TABLE IF NOT EXISTS product (
          product_id BIGINT PRIMARY KEY,
          sku TEXT
        )
      """
    )

    # Exact Online items
    cur.execute(
      """
      CREATE TABLE IF NOT EXISTS item (
          item_id UUID PRIMARY KEY,
          item_code TEXT,
          image_hash TEXT,
        )
      """
    )

    # state table to store last sync timestamp
    cur.execute(
      """
      CREATE TABLE IF NOT EXISTS state (
        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        last_sync TIMESTAMP
      )
      """
    )

    # insert WooCommerce products
    cur.executemany(
        """
        INSERT INTO product (product_id, sku)
        VALUES (%s, %s)
        ON CONFLICT (product_id)
        DO UPDATE SET sku = EXCLUDED.sku
        """,
        product_rows
    )

    # insert Exact Online items
    cur.executemany(
      """
        INSERT INTO item (item_id, item_code)
        VALUES (%s, %s)
        ON CONFLICT (item_id)
        DO UPDATE SET item_code = EXCLUDED.item_code
      """, 
      item_rows
    )

    cur.execute(sql)


  conn.commit()
  conn.close()