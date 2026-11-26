"""
ECIES: keygen, encaps, decaps, encrypt, decrypt
Implements ECIES as a KEM-DEM on the NIST P-256 curve:
  KEM: R = rG, K = HKDF(R || x(rP))      (hashed ElGamal)
  DEM: AES-256-GCM with key K

Keys are PEM-encoded via the `cryptography` library.
Points are encoded uncompressed (65 bytes). Ciphertexts are R || AES-GCM output.
"""

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


CURVE = ec.SECP256R1()
POINT_LEN = 65
NONCE = bytes(12)


# ---------------------------------------------------------------------------
# Key Generation
# ---------------------------------------------------------------------------

def keygen() -> tuple[bytes, bytes]:
    """
    Generate a P-256 key pair: secret scalar d, public point P = dG.

    Returns:
        (public_key_pem, private_key_pem) as byte arrays (PEM-encoded).
    """
    private_key = ec.generate_private_key(CURVE)

    private_key_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    public_key_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    return public_key_pem, private_key_pem


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _encode_point(public_key: ec.EllipticCurvePublicKey) -> bytes:
    return public_key.public_bytes(
        encoding=serialization.Encoding.X962,
        format=serialization.PublicFormat.UncompressedPoint,
    )


def _decode_point(data: bytes) -> ec.EllipticCurvePublicKey:
    """Raises ValueError if data is not a point on the curve."""
    return ec.EllipticCurvePublicKey.from_encoded_point(CURVE, data)


def _kdf(R: bytes, shared_x: bytes) -> bytes:
    return HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"ECIES",
    ).derive(R + shared_x)


# ---------------------------------------------------------------------------
# KEM
# ---------------------------------------------------------------------------

def encaps(public_key_pem: bytes) -> tuple[bytes, bytes]:
    """
    Encapsulate a fresh key under the recipient's public key P.

    Args:
        public_key_pem: PEM-encoded P-256 public key.

    Returns:
        (K, R): 32-byte key K and the encapsulation R = rG (65 bytes).
    """
    P = serialization.load_pem_public_key(public_key_pem)

    r = ec.generate_private_key(CURVE)
    R = _encode_point(r.public_key())
    shared_x = r.exchange(ec.ECDH(), P)          # x coordinate of rP

    return _kdf(R, shared_x), R


def decaps(private_key_pem: bytes, R: bytes) -> bytes:
    """
    Recover the key encapsulated in R.

    Args:
        private_key_pem: PEM-encoded P-256 private key.
        R:               Encapsulation, 65-byte uncompressed point.

    Returns:
        The 32-byte key K.
    """
    d = serialization.load_pem_private_key(private_key_pem, password=None)

    shared_x = d.exchange(ec.ECDH(), _decode_point(R))   # x coordinate of dR

    return _kdf(R, shared_x)


# ---------------------------------------------------------------------------
# KEM-DEM
# ---------------------------------------------------------------------------

def encrypt(public_key_pem: bytes, m: bytes) -> bytes:
    """
    Encrypt m: (K, R) <- encaps(P), C2 <- AES-GCM(K, m).

    Returns:
        Ciphertext R || C2.
    """
    K, R = encaps(public_key_pem)
    return R + AESGCM(K).encrypt(NONCE, m, None)


def decrypt(private_key_pem: bytes, c: bytes) -> bytes:
    """
    Decrypt R || C2: K <- decaps(d, R), m <- AES-GCM decryption of C2.

    Returns:
        The plaintext m. Raises an exception if c is invalid.
    """
    R, C2 = c[:POINT_LEN], c[POINT_LEN:]
    K = decaps(private_key_pem, R)
    return AESGCM(K).decrypt(NONCE, C2, None)


# ---------------------------------------------------------------------------
# Quick self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=== ECIES Demo ===\n")

    # 1. Key generation
    pub_pem, priv_pem = keygen()
    print("[ keygen ] Generated P-256 key pair.")
    print(f"  Public key  : {len(pub_pem)} bytes (PEM)")
    print(f"  Private key : {len(priv_pem)} bytes (PEM)\n")

    # 2. Encrypt
    m = b"Attack at dawn"
    c = encrypt(pub_pem, m)
    print(f"[ encrypt ] m           : {m}")
    print(f"            c (hex[:16]): {c.hex()[:32]}...  ({len(c)} bytes)\n")

    # 3. Decrypt
    m_recovered = decrypt(priv_pem, c)
    print(f"[ decrypt ] m recovered : {m_recovered}")
    print(f"\nRoundtrip OK: {m == m_recovered}")
    
    #Q2.5
    # Encrypt a message
    # C=R||C2, len(R)==65, C2 is the AES encrypted message
    c = encrypt(pub_pem, m)

    # Test 1: Modify one byte in the AES-GCM part
    modified_c2 = bytearray(c)
    modified_c2[65] ^= 1

    try:
        decrypt(priv_pem, bytes(modified_c2))
        print("AES-GCM modification: Decryption succeeded")
    except Exception as e:
        print("AES-GCM modification: Decryption failed")
        print(type(e).__name__)

    # Test 2: Modify one byte in R
    modified_R = bytearray(c)
    modified_R[10] ^= 1

    try:
        decrypt(priv_pem, bytes(modified_R))
        print("R modification: Decryption succeeded")
    except Exception as e:
        print("R modification: Decryption failed")
        print(type(e).__name__)
