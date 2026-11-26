from cryptography.hazmat.primitives.asymmetric import ec, ed25519
from cryptography.hazmat.primitives import hashes

message = b"Secret message for ex3"

# Generate ECDSA P-256 key pair
ec_private = ec.generate_private_key(ec.SECP256R1())
ec_public = ec_private.public_key()

# Sign the same message twice with ECDSA
ec_sig1 = ec_private.sign(message, ec.ECDSA(hashes.SHA256()))
ec_sig2 = ec_private.sign(message, ec.ECDSA(hashes.SHA256()))

print("ECDSA signatures:")
print("Signature 1:", ec_sig1.hex())
print("Signature 2:", ec_sig2.hex())


# Generate Ed25519 key pair
ed_private = ed25519.Ed25519PrivateKey.generate()
ed_public = ed_private.public_key()

# Sign the same message twice with Ed25519
ed_sig1 = ed_private.sign(message)
ed_sig2 = ed_private.sign(message)

print("\nEd25519 signatures:")
print("Signature 1:", ed_sig1.hex())
print("Signature 2:", ed_sig2.hex())
