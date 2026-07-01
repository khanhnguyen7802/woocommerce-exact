import psycopg2
from psycopg2 import OperationalError

class PostgresConnection:
  def __init__(self, host, dbname, user, password):
    self.host = host
    self.dbname = dbname
    self.user = user
    self.password = password
    self.conn = None
  
  @property
  def conn(self):
    return getattr(self, "conn", None)

  @conn.setter
  def conn(self, value):
    self.conn = value
  
  def connect(self) -> None:
    """Open a connection (skip if already open)."""
    if self.conn is None or self.conn.closed:
      try:
        self.conn = psycopg2.connect(
          host=self.host,
          dbname=self.dbname,
          user=self.user,
          password=self.password
        )

        print("Connected to PostgreSQL.")
      except OperationalError as e:
          raise ConnectionError(f"Could not connect: {e}") from e
  
  def disconnect(self) -> None:
    """Close the connection."""
    if self.conn and not self.conn.closed:
      self.conn.close()
      print("Connection closed.")

    self.conn = None
  
  def is_connected(self) -> bool:
    return self.conn is not None and not self.conn.closed


  def __enter__(self):
    self.connect()
    return self
  
  def __exit__(self):
    self.disconnect()

  def __repr__(self):
    status = "open" if self.is_connected() else "closed"
    
    return f"<PostgreSQLConnection host={self.host} db={self.dbname} [{status}]>"


  
  def fetch_items_from_db(self, item_ids: list) -> dict:
    with self.conn.cursor() as cur:
      cur.execute("SELECT item_id, item_code, image_hash FROM item WHERE item_id = ANY(%s)", (item_ids,))
      return {
        row[0]: {"item_code": row[1], "image_hash": row[2]}
        for row in cur.fetchall()
      }
    
  def get_item_product_mapping(self) -> dict:
    with self.conn.cursor() as cur:
      cur.execute("SELECT item_id, product_id FROM item_product_mapping")
      return {row[0]: row[1] for row in cur.fetchall()}
    
  def update_item_hash_image(self, item_id: str, new_hash: str):
    with self.conn.cursor() as cur:
      cur.execute("UPDATE item SET image_hash = %s WHERE item_id = %s", (new_hash, item_id))
    self.conn.commit()

    
  def get_last_sync_time(self):
    with self.conn.cursor() as cur:
      cur.execute("SELECT last_sync FROM state ORDER BY id DESC LIMIT 1")
      row = cur.fetchone()
      return row[0] if row else None
    
  def update_last_sync_time(self, timestamp):
    with self.conn.cursor() as cur:
      cur.execute("INSERT INTO state (last_sync) VALUES (%s)", (timestamp,))
      self.conn.commit()