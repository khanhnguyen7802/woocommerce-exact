import requests
from ExactOnlineAuth import ExactOnlineAuth
from RateLimitError import RateLimitError


class ExactOnlineClient:
  def __init__(self, auth: ExactOnlineAuth, division_id: str):
    self.auth = auth
    self.division_id = division_id
    self.base_url = f"{auth.base_url}/api/v1/{division_id}"

  def _get_headers(self):
    return {
      'Authorization': f"Bearer {self.auth.access_token}",
      'Accept': 'application/json',
      'Content-Type': 'application/json'
    }
  

  def get_items(self, top=60, skip=0, filter_expr=None, order_by=None):
    """
    Fetch items with OData parameters.
    """
    url = f"{self.base_url}/logistics/Items"

    # get 60 items per page by default
    params = {
      '$top': top,
      '$skip': skip,
      '$select': 'ID,Code,PictureName,Picture,Modified'
    }

    if filter_expr:
        params['$filter'] = filter_expr
    if order_by:
        params['$orderby'] = order_by

    all_items = []

    while url: 
      response = requests.get(url, headers=self._get_headers(), params=params)

      if response.status_code == 429:
        # Rate limited - check headers for retry info
        raise RateLimitError("Rate limit exceeded", response.headers)

      if response.status_code != 200:
        raise Exception(f"API error: {response.text}")

      data = response.json()['d']

      all_items.extend(data.get('results', []))

      # return a hyperlink (with required params) for the next page
      # return None if no more pages 
      url = data.get('__next')

      params = None  # reset params for next page, as __next already has them

    return all_items
  

  def get_modified_items(self, last_sync_time):
    """
    Fetch items modified since last_sync_time.
    """
    filter_expr = f"Modified gt datetime'{last_sync_time}'"
    return self.get_items(filter_expr=filter_expr)
  
