# generate_keys.py

# This file generates RSA keys and saves them to disk

from crypto_utils import generate_keys, save_keys

private_key, public_key = generate_keys()
save_keys(private_key, public_key)

print("Keys generated successfully!")