from datetime import datetime, timezone

from dotenv import load_dotenv
from ExactOnlineAuth import ExactOnlineAuth
from ExactOnlineClient import ExactOnlineClient
from utils.helper import fetch_item_from_db, get_item_product_mapping, get_last_sync_time, parse_edm_binary_literal, hash_image_bytes, update_item_hash_image, update_last_sync_time
from WordPressMedia import WordPressMedia
from WooCommerceClient import WooCommerceClient



load_dotenv()


if __name__ == "__main__":
     
  auth = ExactOnlineAuth(
      client_id="your_client_id_here",
      client_secret="your_client_secret_here"
  ).authenticate()
  current_division = auth.get_current_division()
  exact_client = ExactOnlineClient(auth, current_division)

  conn = psycopg.connect(
    host="localhost",
    dbname=postgres_db,
    user=postgres_user,
    password=postgres_password
  )

  last_sync_time = get_last_sync_time(conn)
  all_modified_items = exact_client.get_modified_items(last_sync_time)
  changed_ids = [item["ID"] for item in all_modified_items]
  
  wordpress_media = WordPressMedia(username="your_username", password="your_password")
  woocommerce_client = WooCommerceClient(consumer_key="your_consumer_key", consumer_secret="your_consumer_secret")
  
  
  item_product_mapping = get_item_product_mapping(conn)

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
    state = fetch_item_from_db(conn, item_id)
    stored_hash = state.get(item_id, {}).get("image_hash")

    if stored_hash == new_hash:
      continue  # No change in image, skip to next item

    
    # else upload to wp media
    wordpress_media_response = wordpress_media.upload_image(filename=picture_name, data=image_bytes)
    media_id = wordpress_media_response["id"]

    # update in WooCommerce (PUT request)
    product_id = item_product_mapping.get(item_id)
    if product_id:
      woocommerce_client.update_product(product_id=product_id, media_id=media_id)

    # Update the stored hash in the database
    update_item_hash_image(conn, item_id, new_hash)

  update_last_sync_time(conn, run_started_at)