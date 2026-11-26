
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization

message = b"Message to be signed."

# Generate Ed25519 key pair
private_key = ed25519.Ed25519PrivateKey.generate()
public_key = private_key.public_key()

# Sign message
signature = private_key.sign(message)

with open("sig.bin", "wb") as f:
    f.write(signature)

# Save public key
public_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

with open("pub.pem", "wb") as f:
    f.write(public_pem)

with open("msg.txt", "wb") as f:
    f.write(message)

