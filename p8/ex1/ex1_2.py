
import time
from cryptography.hazmat.primitives.asymmetric import rsa, ec, ed25519, padding
from cryptography.hazmat.primitives import hashes, serialization

message = b"This is the message to be signed."

# RSA-3072 key generation
start = time.perf_counter()
rsa_private = rsa.generate_private_key(public_exponent=65537, key_size=3072)
rsa_public = rsa_private.public_key()
rsa_keygen_time = time.perf_counter() - start

# ECDSA P-256 key generation
start = time.perf_counter()
ec_private = ec.generate_private_key(ec.SECP256R1())
ec_public = ec_private.public_key()
ec_keygen_time = time.perf_counter() - start

# Ed25519 key generation
start = time.perf_counter()
ed_private = ed25519.Ed25519PrivateKey.generate()
ed_public = ed_private.public_key()
ed_keygen_time = time.perf_counter() - start


# RSA-PSS signing
start = time.perf_counter()
rsa_signature = rsa_private.sign(
    message,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)
rsa_sign_time = time.perf_counter() - start

# ECDSA signing
start = time.perf_counter()
ec_signature = ec_private.sign(message, ec.ECDSA(hashes.SHA256()))
ec_sign_time = time.perf_counter() - start

# Ed25519 signing
start = time.perf_counter()
ed_signature = ed_private.sign(message)
ed_sign_time = time.perf_counter() - start


# RSA-PSS verification
start = time.perf_counter()
rsa_public.verify(
    rsa_signature, message,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)
rsa_verify_time = time.perf_counter() - start

# ECDSA verification
start = time.perf_counter()
ec_public.verify(ec_signature, message, ec.ECDSA(hashes.SHA256()))
ec_verify_time = time.perf_counter() - start

# Ed25519 verification
start = time.perf_counter()
ed_public.verify(ed_signature, message)
ed_verify_time = time.perf_counter() - start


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


print("\nEXECUTION TIMES (milliseconds)")
print(f"{'Algorithm':<15} {'Key Generation':<18} {'Signing':<12} {'Verification'}")

print(f"{'RSA-3072':<15} {rsa_keygen_time*1000:<18.3f} {rsa_sign_time*1000:<12.3f} {rsa_verify_time*1000:.3f}")
print(f"{'ECDSA P-256':<15} {ec_keygen_time*1000:<18.3f} {ec_sign_time*1000:<12.3f} {ec_verify_time*1000:.3f}")
print(f"{'Ed25519':<15} {ed_keygen_time*1000:<18.3f} {ed_sign_time*1000:<12.3f} {ed_verify_time*1000:.3f}")

