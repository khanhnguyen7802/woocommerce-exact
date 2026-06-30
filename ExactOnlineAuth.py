import requests
import base64
from urllib.parse import urlencode
import os 
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file
exact_client_id = os.getenv("EXACT_CLIENT_ID")
exact_client_secret = os.getenv("EXACT_CLIENT_SECRET")
exact_base_url = os.getenv("EXACT_BASE_URL")

class ExactOnlineAuth:
  def __init__(self, client_id, client_secret, access_token=None):
    self.client_id = client_id
    self.client_secret = client_secret
    self.base_url = exact_base_url
    self.access_token = access_token

  def authenticate(self):
    """Authenticate with Exact Online and obtain an access token."""
    r = requests.get("http://localhost:3000/oauth/token")
    r.raise_for_status()
    access_token = r.json()["accessToken"]
  
    auth = ExactOnlineAuth(
        client_id="your_client_id_here", 
        client_secret="your_client_secret_here", 
        access_token=access_token
    )
    return auth
    

  def get_current_division(self):
    """Fetch the user's current division."""
    if not self.access_token:
      raise Exception("Not authenticated")

    headers = {
      'Authorization': f"Bearer {self.access_token}",
      'Accept': 'application/json'
    }

    response = requests.get(
      f"{self.base_url}/api/v1/current/Me",
      headers=headers
    )

    if response.status_code != 200:
      raise Exception(f"Failed to fetch user info: {response.text}")

    user_data = response.json()
    return user_data['d']['results'][0]['CurrentDivision']