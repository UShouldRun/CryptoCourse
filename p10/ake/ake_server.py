"""Server of the authenticated post-quantum key exchange of the weeks 10-11 practical.

Run inside pki/henrique, which holds my.key, my.crt and issuer-subca-gm.crt:
    python3 ../../ake/ake_server.py
"""
import base64
import hashlib
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, mlkem
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF


def send(n, *fields):
    """Print message n: its fields in base64, separated by '.', in lines of 64 characters."""
    text = '.'.join(base64.b64encode(f).decode() for f in fields)
    print(f'-----BEGIN MESSAGE {n}-----')
    for i in range(0, len(text), 64):
        print(text[i:i + 64])
    print(f'-----END MESSAGE {n}-----', flush=True)


def receive(n):
    """Read message n, pasted with its BEGIN and END lines, and return its fields."""
    print(f'Paste message {n}, from its BEGIN line to its END line:', flush=True)
    parts = []
    while True:
        line = sys.stdin.readline()
        if not line:
            sys.exit(f'Input ended before the END line of message {n}.')
        line = ''.join(line.split())
        if line == f'-----ENDMESSAGE{n}-----':
            break
        if line and not line.startswith('-----BEGIN'):
            parts.append(line)
    return [base64.b64decode(f) for f in ''.join(parts).split('.')]


def session_key(K, ek, c):
    """The session key: HKDF of the ML-KEM key K, salted with the hash of the transcript."""
    return HKDF(algorithm=hashes.SHA256(), length=32,
                salt=hashlib.sha256(ek + c).digest(),
                info=b'crypto-2627 AKE').derive(K)


def der(path):
    """The certificate in the PEM file at path, in DER."""
    cert = x509.load_pem_x509_certificate(open(path, 'rb').read())
    return cert.public_bytes(serialization.Encoding.DER)


def main():
    sk = serialization.load_pem_private_key(open('my.key', 'rb').read(), password=None)

    (ek,) = receive(1)
    K, c = mlkem.MLKEM768PublicKey.from_public_bytes(ek).encapsulate()
    signature = sk.sign(ek + c, ec.ECDSA(hashes.SHA256()))
    print('Send message 2 to the client.')
    send(2, c, signature, der('my.crt'), der('issuer-subca-gm.crt'))
    key = session_key(K, ek, c)

    nonce, ciphertext = receive(3)
    print('Message from the client:', AESGCM(key).decrypt(nonce, ciphertext, None).decode())


if __name__ == '__main__':
    main()
