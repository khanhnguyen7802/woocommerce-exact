from WooCommerce import API

class WooCommerceClient:
  def __init__(self, consumer_key: str, consumer_secret: str):
    self.client = API(
        url=f"https://your-site.com/wp-json/wc/v3", # replace with your site
        consumer_key=consumer_key,
        consumer_secret=consumer_secret,
        wp_api=True,
        version="wc/v3",
        query_string_auth=True,
    )
  

  
  def get_product(self, product_id: int) -> dict:
    response = self.client.get(f"products/{product_id}")
    response.raise_for_status()
    
    return response.json()
  
  def get_all_products(self) -> list:
    response = self.client.get("products")
    response.raise_for_status()
    
    return response.json()

  def update_product(self, product_id: int, media_id: int) -> dict:
    existing_images = self.get_product(product_id).get("images", []) # "images": [{}, {}, ...]
    existing_images.append({"id": media_id})  # add new image to existing images
    
    response = self.client.put(f"products/{product_id}", data={"images": existing_images})
    response.raise_for_status()
    
    return response.json() # return the updated product data