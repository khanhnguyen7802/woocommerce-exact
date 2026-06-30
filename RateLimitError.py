import time

class RateLimitError(Exception):
  def __init__(self, message, headers):
    self.message = message
    self.headers = headers
    # Check for minutely-specific headers first
    self.minutely_remaining = headers.get('X-RateLimit-Minutely-Remaining')
    self.minutely_reset = headers.get('X-RateLimit-Minutely-Reset')
    # Fall back to daily headers
    self.daily_remaining = headers.get('X-RateLimit-Remaining')
    self.daily_reset = headers.get('X-RateLimit-Reset')
    super().__init__(message)

  @property
  def is_minutely_limit(self):
    return self.minutely_remaining is not None

  @property
  def reset_time(self):
    if self.is_minutely_limit:
      return int(self.minutely_reset) if self.minutely_reset else 0
    
    return int(self.daily_reset) if self.daily_reset else 0

class RateLimitedClient:
  def __init__(self, client):
    self.client = client

  def execute_with_retry(self, func, *args, max_retries=3, **kwargs):
    """Execute API call with automatic rate limit handling."""
    retries = 0

    while retries < max_retries:
      try:
        return func(*args, **kwargs)
      except RateLimitError as e:
        retries += 1

        if not e.is_minutely_limit:
          # Daily limit - can't retry today
          raise Exception(
            "Daily rate limit exceeded. "
            f"Resets at {time.ctime(e.reset_time)}"
          )

        # Minutely limit - wait and retry
        wait_time = max(60, e.reset_time - int(time.time()))
        print(f"Minutely rate limited. Waiting {wait_time}s...")
        time.sleep(wait_time)

    raise Exception("Max retries exceeded")