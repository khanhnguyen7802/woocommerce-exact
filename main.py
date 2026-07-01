from datetime import datetime, timezone
import os

from dotenv import load_dotenv
from ExactOnlineAuth import ExactOnlineAuth
from ExactOnlineClient import ExactOnlineClient
from utils.helper import fetch_item_from_db, get_item_product_mapping, get_last_sync_time, parse_edm_binary_literal, hash_image_bytes, update_item_hash_image, update_last_sync_time
from WordPressMedia import WordPressMedia
from WooCommerceClient import WooCommerceClient
from PostgresConnection import PostgreSQLConnection


load_dotenv()

# load env variables
postgres_db = os.getenv("POSTGRES_DB")
postgres_user = os.getenv("POSTGRES_USER")
postgres_password = os.getenv("POSTGRES_PASSWORD")
client_id = os.getenv("EXACT_CLIENT_ID")
client_secret = os.getenv("EXACT_CLIENT_SECRET")
consumer_key = os.getenv("WOOCOMMERCE_CONSUMER_KEY")
consumer_secret = os.getenv("WOOCOMMERCE_CONSUMER_SECRET")
wordpress_media_username = os.getenv("WORDPRESS_MEDIA_USERNAME")
wordpress_media_password = os.getenv("WORDPRESS_MEDIA_PASSWORD")

def init_clients() -> ExactOnlineClient:
  auth = ExactOnlineAuth(
      client_id=client_id,
      client_secret=client_secret
  ).authenticate()
  current_division = auth.get_current_division()
  exact_client = ExactOnlineClient(auth, current_division)

  wordpress_media = WordPressMedia(username=wordpress_media_username, password=wordpress_media_password)
  woocommerce_client = WooCommerceClient(consumer_key=consumer_key, consumer_secret=consumer_secret)
  
  return exact_client, woocommerce_client, wordpress_media

def init_db_connection():

  db = PostgreSQLConnection(
    host="localhost",
    dbname=postgres_db,
    user=postgres_user,
    password=postgres_password
  )
  db.connect()
  
  return db

if __name__ == "__main__":
     
  exact_client, woocommerce_client, wordpress_media = init_clients()
  db = init_db_connection()

  last_sync_time = db.get_last_sync_time()
  all_modified_items = exact_client.get_modified_items(last_sync_time)
  changed_ids = [item["ID"] for item in all_modified_items]
  stored_items = db.fetch_items_from_db(changed_ids)
  
  item_product_mapping = db.get_item_product_mapping()

  run_started_at = datetime.now(timezone.utc)
  for modified_item in all_modified_items:
    item_id = modified_item["ID"]
    picture_name = modified_item["PictureName"]
    picture_literal = modified_item["Picture"]

    # Convert EDM.Binary literal (hex part) to bytes
    image_bytes = parse_edm_binary_literal(picture_literal)

    # Hash the image bytes
    new_hash = hash_image_bytes(image_bytes)

    # Retrieve stored hash for this item
    stored_hash = stored_items.get(item_id, {}).get("image_hash")

    if stored_hash is not None and stored_hash == new_hash:
      continue  # No change in image, skip to next item

    
    # else upload to wp media
    wordpress_media_response = wordpress_media.upload_image(filename=picture_name, data=image_bytes)
    media_id = wordpress_media_response["id"]

    # update in WooCommerce (PUT request)
    product_id = item_product_mapping.get(item_id)
    if product_id:
      woocommerce_client.update_product(product_id=product_id, media_id=media_id)

    # Update the stored hash in the database
    db.update_item_hash_image(item_id, new_hash)

  db.update_last_sync_time(run_started_at)