from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization

message = b"Message to be signed."

# Generate P-256 key pair
private_key = ec.generate_private_key(ec.SECP256R1())
public_key = private_key.public_key()

# Sign message using ECDSA with SHA-256
signature = private_key.sign(
    message,
    ec.ECDSA(hashes.SHA256())
)

# Save signature
with open("sig.bin", "wb") as f:
    f.write(signature)

# Save public key 
public_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

with open("pub.pem", "wb") as f:
    f.write(public_pem)

# Save message 
with open("msg.txt", "wb") as f:
    f.write(message)