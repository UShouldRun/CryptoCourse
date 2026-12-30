
# Applied Cryptography — PKI Assignment

> The commands below use the file names from the assignment. In this repo, `pki/me` is `pki/<student>`, `issuer.crt` is `issuer-subca-gm.crt`, `msg.txt`, `msg.p7m` and `bad.p7m` are in `signed-messages/`, and `pki/subca` is `pki/subca-ge`. See `pki/README.md`.

## Section 1 — Your Group's SubCA

### Q1.1 — The CSR is signed with `subca.key`. What does this signature prove, and to whom?

It proves to the Root CA (the professors) that whoever made the request holds the private key matching the public key in the CSR, and that the request was not changed after signing.

It does not prove who the requester is: anyone can create a key pair and write our name in a CSR.

### Q1.2 — Why are the basic constraints and the key usage marked critical?

A verifier that does not understand a critical extension must reject the certificate instead of ignoring the extension.

These two extensions say whether the key may sign certificates. If they were ignored, a student could use their own certificate as a CA and issue certificates for any name.

### Q1.3 — What does `pathlen:0` forbid?

It forbids any other CA below our SubCA. The SubCA can issue certificates to students, but a chain that passes through another CA certificate issued by it is invalid.

---

## Section 2 — Issuing Certificates

### Q2.1 — What must the Registration Authority check before issuing a certificate, and how?

- **The requester holds the private key:** verify the CSR signature with `openssl req -in request.csr -noout -verify`.
- **The name is the requester's:** compare the CSR subject with their student card, in person.
- **The e-mail address is theirs:** send a random code to `up<number>@up.pt` and ask for it back.
- **The CSR is the one they sent:** compare its hash with the requester in person, in case it was swapped on the way.

### Q2.2 — Why must `issuer.crt` be given with `-untrusted` and not with `-CAfile`?

`-CAfile` is for certificates we already trust, and only the Root is trusted. `issuer.crt` came together with the certificate we are checking, so it could be fake.

With `-untrusted`, OpenSSL only uses it to build the chain, and still checks that the Root signed it. Trusting it directly would let anyone send a fake SubCA along with a fake certificate.

### Step 2.3 — Personal Certificate Verification

After receiving the certificates from the partner group's SubCA, the following files were saved in `pki/me/`:

- `my.key` — Personal ECDSA P-256 private key.
- `my.csr` — Personal Certificate Signing Request.
- `my.crt` — Personal certificate issued by the partner group's SubCA.
- `issuer.crt` — Certificate of the issuing SubCA.

The certificate chain was verified using:

```bash
openssl verify -CAfile ../root/root.crt -untrusted issuer.crt my.crt
```

**Output:**

```text
my.crt: OK
```

The certificate's identity information was inspected using:

```bash
openssl x509 -in my.crt -noout -subject -issuer -ext subjectAltName
```

**Output:**

```text
subject=C=PT, O=UNIVERSITY OF PORTO, OU=MSI, CN=Gustavo-Rebouças-dos-Santos-Novais-de-Oliveira
issuer=C=PT, O=UNIVERSITY OF PORTO, OU=MSI, CN=SUBCA GM CRYPTO 2027
X509v3 Subject Alternative Name:
    email:up202510347@up.pt
```

**Conclusion:**

The certificate chain was successfully verified against the trusted Root CA. The personal certificate was issued by `SUBCA GM CRYPTO 2027` and contains the expected institutional email address, `up202510347@up.pt`.

---

## Section 3 — Signed E-mail

### Step 3.1 — Digitally Signed Email

The certificate was recognized as valid by macOS, with the following certificate chain:

- ROOT CA CRYPTO 2027
- SUBCA GM CRYPTO 2027
- Gustavo-Rebouças-dos-Santos-Novais-de-Oliveira

The personal certificate expires on January 25, 2027.

### Q3.1 — Which certificates did the recipient have to obtain beforehand, and which ones came with the message?

The recipient must obtain and trust the Root CA certificate (`root.crt`) beforehand.

The signed email includes the sender's personal certificate (`my.crt`) and the issuing SubCA certificate (`issuer.crt`).

The recipient uses these certificates to validate the chain of trust up to the trusted Root CA and then verify the message's digital signature.

### Step 3.2 — Signing and Verifying with OpenSSL

A message was created and digitally signed using the personal ECDSA private key and certificate.

The following commands were executed in the `pki/me` directory:

```bash
gustavooliveira@MacBook-Air-5 me % echo "This is a digitally signed message for Applied Cryptography." > msg.txt

gustavooliveira@MacBook-Air-5 me % openssl cms -sign -in msg.txt -signer my.crt -inkey my.key -certfile issuer.crt \
  -out msg.p7m

gustavooliveira@MacBook-Air-5 me % ls -l msg.txt msg.p7m
-rw-r--r--@ 1 gustavooliveira  staff  2779 Dec 26 13:59 msg.p7m
-rw-r--r--  1 gustavooliveira  staff    61 Dec 26 13:59 msg.txt

gustavooliveira@MacBook-Air-5 me % openssl cms -verify -in msg.p7m -CAfile ../root/root.crt -out received.txt
CMS Verification successful

gustavooliveira@MacBook-Air-5 me % cat received.txt
This is a digitally signed message for Applied Cryptography.
```

**Result:** `CMS Verification successful`.

**Conclusion:** The CMS signature was successfully verified using the trusted Root CA. This confirms that the signed content was validated and that the certificate chain could be verified.

### Step 3.3 — Modifying a Signed Message

First, a copy of the original signed message was created:

```bash
cp msg.p7m bad.p7m
```

A small Python script was then used to modify a single byte of the signed content, replacing `Cryptography` with `Cryptographx` while preserving the original file size:

```python
from pathlib import Path

p = Path("bad.p7m")
data = p.read_bytes()

old = b"Cryptography"
new = b"Cryptographx"

assert data.count(old) == 1, "Expected message text not found exactly once"
p.write_bytes(data.replace(old, new, 1))
```

The modified message was then verified using OpenSSL:

```bash
gustavooliveira@MacBook-Air-5 me % openssl cms -verify -in bad.p7m -CAfile ../root/root.crt -out bad-received.txt
CMS Verification failure
80A153ED01000000:error:1700009E:CMS routines:CMS_SignerInfo_verify_ex:verification failure:crypto/cms/cms_sd.c:1439:
80A153ED01000000:error:1700006D:CMS routines:CMS_verify:content verify error:crypto/cms/cms_smime.c:501:
```

**Result:** `CMS Verification failure`, with a `content verify error`.

### Q3.2 — What happens, and why?

The verification fail because modifying the signed content invalidates its digital signature.

A digital signature binds the message content to the signer's private key. When the message changes, its cryptographic hash also changes, causing signature verification to fail.

This demonstrates the integrity protection provided by digital signatures.

### Step 3.4 — Verification with a Fake Root CA

First, a separate directory was created for the fake Root CA:

```bash
gustavooliveira@MacBook-Air-5 me % mkdir -p ../fake
```

A new ECDSA P-256 key pair and self-signed certificate were generated using the same subject name as the legitimate Root CA:

```bash
gustavooliveira@MacBook-Air-5 me % openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -noenc \
  -keyout ../fake/root.key -out ../fake/root.crt \
  -subj "/C=PT/O=UNIVERSITY OF PORTO/OU=MSI/CN=ROOT CA CRYPTO 2027"
-----
```

The original signed message was then verified using the fake Root CA certificate:

```bash
gustavooliveira@MacBook-Air-5 me % openssl cms -verify -in msg.p7m \
  -CAfile ../fake/root.crt -out fake-received.txt
CMS Verification failure
80A153ED01000000:error:17000064:CMS routines:cms_signerinfo_verify_cert:certificate verify error:crypto/cms/cms_smime.c:329:Verify error: unable to get local issuer certificate
```

**Result:** `CMS Verification failure`.

### Q3.3 — What happens, and why?

The verification fails because the fake Root CA does not establish a valid certificate chain.

Although the fake Root CA has exactly the same subject name as the legitimate Root CA, it has a different cryptographic key pair.

The issuing SubCA certificate was signed by the legitimate Root CA's private key. Consequently, its signature cannot be validated using the fake Root CA's public key.

The error `unable to get local issuer certificate` indicates that OpenSSL could not build a valid chain of trust to the supplied fake Root CA.

This demonstrates that **trust in a Certificate Authority depends on its cryptographic identity and valid certificate signatures, not simply its name**.


### Q3.4 — Which key would have to be certified, and with which algorithm?

The recipient's (the colleague's) public encryption key, with **ML-KEM** (e.g. ML-KEM-768). Their certified ECDSA key can only be used for signatures.

The sender encapsulates a symmetric key under the ML-KEM public key and encrypts the e-mail with it. ML-KEM is post-quantum, so e-mails stored today stay secret even against a future quantum computer.

### Q3.5 — Recall harvest now, decrypt later: why is stored e-mail a particularly good target?

Email messages can be stored for long periods on servers, devices, and backups.

An attacker can collect encrypted emails today and store them until future cryptographic advances, including sufficiently powerful quantum computers, make the key-establishment or encryption mechanisms vulnerable.

Because stored emails can remain sensitive for many years, decrypting them in the future may still expose valuable confidential information.

This makes long-term email confidentiality an important concern in the harvest-now-decrypt-later scenario.

### Q3.6 — Why is signing with ECDSA still acceptable today?

ECDSA is considered secure against currently practical classical attacks when correctly implemented with appropriate parameters.

Although a sufficiently powerful quantum computer could break ECDSA, digital signatures primarily provide authenticity and integrity at the time of verification.

Unlike confidentiality, which may need to be maintained for many years, authentication can often rely on shorter certificate validity periods and appropriate trust-management mechanisms.

Therefore, ECDSA remains acceptable in the current threat model, although long-term authentication systems must plan for migration to post-quantum digital signatures.

---
