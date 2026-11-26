
from cryptography.hazmat.primitives.asymmetric import (
    rsa, ec, ed25519, padding
)
from cryptography.hazmat.primitives import hashes, serialization

# Message to sign
message = b"Public and private key week 8 exercise 1"

# 1. Generate RSA-3072 key pair
rsa_private = rsa.generate_private_key(
    public_exponent=65537,
    key_size=3072
)
rsa_public = rsa_private.public_key()

# 2. Generate ECDSA P-256 key pair
ec_private = ec.generate_private_key(ec.SECP256R1())
ec_public = ec_private.public_key()

# 3. Generate Ed25519 key pair
ed_private = ed25519.Ed25519PrivateKey.generate()
ed_public = ed_private.public_key()

# Sign the same message with all three algorithms

# RSA-PSS with SHA-256
rsa_signature = rsa_private.sign(
    message,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

# ECDSA with SHA-256
ec_signature = ec_private.sign(
    message,
    ec.ECDSA(hashes.SHA256())
)

# Ed25519
ed_signature = ed_private.sign(message)

# Serialize public keys
rsa_pub_bytes = rsa_public.public_bytes(
    serialization.Encoding.DER,
    serialization.PublicFormat.SubjectPublicKeyInfo
)

ec_pub_bytes = ec_public.public_bytes(
    serialization.Encoding.DER,
    serialization.PublicFormat.SubjectPublicKeyInfo
)

ed_pub_bytes = ed_public.public_bytes(
    serialization.Encoding.DER,
    serialization.PublicFormat.SubjectPublicKeyInfo
)

# Display sizes
print("Public key sizes:")
print("RSA-3072:", len(rsa_pub_bytes), "bytes / ", len(rsa_pub_bytes) * 8, "bits")
print("ECDSA P-256:", len(ec_pub_bytes), "bytes", len(ec_pub_bytes) * 8, "bits")
print("Ed25519:", len(ed_pub_bytes), "bytes", len(ed_pub_bytes) * 8, "bits")

print("\nSignature sizes:")
print("RSA-PSS:", len(rsa_signature), "bytes /", len(rsa_pub_bytes) * 8, "bits")
print("ECDSA:", len(ec_signature), "bytes /", len(ec_signature) * 8, "bits")
print("Ed25519:", len(ed_signature), "bytes /", len(ed_signature) * 8, "bits")

