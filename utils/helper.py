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


