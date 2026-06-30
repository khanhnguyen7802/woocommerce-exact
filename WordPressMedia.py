import requests
import base64

class WordPressMedia:
  def __init__(self, username, password):
    self.username = username
    self.password = password
    self.base_url = f"https://your-site.com/wp-json/wp/v2/media"  # Replace with your WooCommerce site URL

  def upload_image(self, filename: str, data: bytes) -> dict:
    
    b64_auth = base64.b64encode(f"{self.username}:{self.password}".encode()).decode()
    
    headers = {
      'Authorization': f"Basic {b64_auth}",
      'Content-Disposition': f"attachment; filename={filename}",
      'Content-Type': 'image/jpg'
    }
  

    response = requests.post(url=f'https://{self.base_url}',
                              headers=headers,
                              data=data)
    
    return response.json()  

