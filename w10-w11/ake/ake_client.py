"""Client of the authenticated post-quantum key exchange of the weeks 10-11 practical.

Run inside pki/henrique, with the e-mail address of the server's student as argument:
    python3 ../../ake/ake_client.py up<number>@up.pt
"""
import base64
import datetime
import hashlib
import os
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, mlkem
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

ROOT = '../root/root.crt'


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


def check_server(root, issuer, cert, expected_email, transcript, signature):
    """Raise an exception unless all three checks below pass."""
    now = datetime.datetime.now(datetime.timezone.utc)
    # 1. The chain: root signed issuer, issuer is a CA, issuer signed cert, all valid now.
    issuer.verify_directly_issued_by(root)
    if not issuer.extensions.get_extension_for_class(x509.BasicConstraints).value.ca:
        raise ValueError('the issuer is not a CA')
    cert.verify_directly_issued_by(issuer)
    for crt in (root, issuer, cert):
        if not crt.not_valid_before_utc <= now <= crt.not_valid_after_utc:
            raise ValueError(f'certificate not valid now: {crt.subject.rfc4514_string()}')

    # 2. The e-mail address (Step 4.2 removes this check).
    san = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    emails = san.get_values_for_type(x509.RFC822Name)
    if expected_email not in emails:
        raise ValueError(f'certificate is for {emails}, expected {expected_email}')

    # 3. The signature on the transcript.
    cert.public_key().verify(signature, transcript, ec.ECDSA(hashes.SHA256()))


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python3 ake_client.py up<number>@up.pt')
    expected_email = sys.argv[1]
    root = x509.load_pem_x509_certificate(open(ROOT, 'rb').read())

    dk = mlkem.MLKEM768PrivateKey.generate()
    ek = dk.public_key().public_bytes_raw()
    print('Send message 1 to the server.')
    send(1, ek)

    c, signature, cert_der, issuer_der = receive(2)
    cert = x509.load_der_x509_certificate(cert_der)
    issuer = x509.load_der_x509_certificate(issuer_der)
    check_server(root, issuer, cert, expected_email, ek + c, signature)
    key = session_key(dk.decapsulate(c), ek, c)

    text = input('Server checked. Type a message for the server: ')
    nonce = os.urandom(12)
    print('Send message 3 to the server.')
    send(3, nonce, AESGCM(key).encrypt(nonce, text.encode(), None))


if __name__ == '__main__':
    main()
