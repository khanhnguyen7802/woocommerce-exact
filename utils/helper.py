import re 
import hashlib


# binary'4869' or X'4869' — case-sensitive prefix, no space before the quote
EDM_BINARY_LITERAL = re.compile(r"^(binary|X)'([A-Fa-f0-9]*)'$")

def parse_edm_binary_literal(literal: str) -> bytes:
  """
  Parse an Edm.Binary literal — binary'<hex>' or X'<hex>' — into raw bytes.
  Raises ValueError if the literal is malformed.
  """
  if not isinstance(literal, str):
      raise ValueError(f"Expected string literal, got {type(literal)}")

  match = EDM_BINARY_LITERAL.match(literal.strip())
  if not match:
      raise ValueError(f"Not a valid Edm.Binary literal: {literal!r}")

  hex_digits = match.group(1) # the hex part of the literal
  if len(hex_digits) % 2 != 0:
      raise ValueError(f"Odd number of hex digits in literal: {literal!r}")

  return bytes.fromhex(hex_digits) # convert hex to bytes


def hash_image_bytes(data: bytes) -> str:
  return hashlib.sha256(data).hexdigest()


def fetch_item_from_db(conn, item_id: str):
  with conn.cursor() as cur:
    cur.execute("SELECT item_id, item_code, image_hash FROM item WHERE item_id = ANY(%s)", (item_id,))
    return {row[0]: row[1] for row in cur.fetchall()}
  
def get_item_product_mapping(conn):
  with conn.cursor() as cur:
    cur.execute("SELECT item_id, product_id FROM item_product_mapping")
    return {row[0]: row[1] for row in cur.fetchall()}
  
def update_item_hash_image(conn, item_id: str, new_hash: str):
  with conn.cursor() as cur:
    cur.execute("UPDATE item SET image_hash = %s WHERE item_id = %s", (new_hash, item_id))
  conn.commit()

  
def get_last_sync_time(conn):
  with conn.cursor() as cur:
    cur.execute("SELECT last_sync FROM state ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    return row[0] if row else None
  
def update_last_sync_time(conn, timestamp):
  with conn.cursor() as cur:
    cur.execute("INSERT INTO state (last_sync) VALUES (%s)", (timestamp,))
    conn.commit()