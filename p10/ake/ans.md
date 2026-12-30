# Section 4: Authenticated post-quantum key exchange

Code: the skeletons `ake_server.py` (already complete) and `ake_client.py`, where we
completed `check_server`. Run them from inside `pki/henrique` (needs
`cryptography>=48`):

```
python3 ../../ake/ake_server.py                    # my.key, my.crt, issuer-subca-gm.crt
python3 ../../ake/ake_client.py up<number>@up.pt   # ../root/root.crt
```

## Q4.1: Can the attacker decrypt the recorded session?

No. The ECDSA key only signs, it does not encrypt anything. The session key comes
from $K$, which is protected by ML-KEM-768, and ML-KEM is believed to resist
quantum computers. The client's ML-KEM private key was used once and never sent.

## Q4.2: Can it impersonate the server?

No. It can forge the server's signatures, but the certificate has expired, so the
client rejects the chain. The recorded session is already over, so a forged
signature cannot change it either.

## Q4.3: Why does ECDSA need to resist attacks only while the certificate is valid, but ML-KEM for as long as the session must stay secret?

A signature is checked at the moment of the key exchange. To cheat, the attacker
must forge it while clients still accept the certificate; a later break is too late.

Confidentiality can be attacked later: the attacker stores $ek$, $c$ and the
encrypted messages today, and decrypts them whenever ML-KEM is broken (harvest
now, decrypt later).

## Q4.4: Without the e-mail check, show how a student from another group can impersonate your server.

Remove check 2 (the e-mail address) from `check_server` in `ake_client.py`. Then Mallory:

1. intercepts $ek$, sent by the client that wants to talk to Alice;
2. runs the normal `ake_server.py` with **their own** `my.key`, `my.crt` and
   issuer certificate: encapsulates under $ek$ and signs $(ek, c)$;
3. sends the result to the client.

The chain is valid up to the Root and the signature is valid under the key in the
certificate, so the client accepts and shares a session key with Mallory. The
client only learned that the server is *some* certified student.

We tested this with a local test PKI, with the client expecting `up1@up.pt` (Alice):

- Without the check: the client accepts Mallory, who decrypts the client's message.
- With the check: `ValueError: certificate is for ['up2@up.pt'], expected up1@up.pt`

## Q4.5: With the check back, can a group still impersonate your server, using only its own SubCA?

Yes. The group generates a new key pair and uses its SubCA to issue a certificate
for that key with **your** e-mail address. The chain, the e-mail and the signature
are all valid, so the client accepts. This also worked in our test PKI. The client
trusts every SubCA certified by the Root for every address.

## Q4.6: What would prevent this in practice?

**Name constraints**: the Root adds a critical `nameConstraints` extension to each
SubCA certificate, listing the only addresses it may certify (those of the partner
group). Clients that check it reject any other address.

Certificate Transparency also helps, but it only detects the fake certificate: all
certificates go to a public log, where the victim can see it and have it revoked.

## Q4.7: Who must act, and what must they publish?

Our SubCA, because it issued the certificate. Once the student reports the theft, it
must revoke the certificate and publish that, signed with the SubCA key: a CRL
(list of revoked serial numbers) or an OCSP response.

## Q4.8: What must the recipient's mail client check to reject these e-mails?

The revocation status of the sender's certificate: get a recent CRL or OCSP response
from the SubCA, verify its signature, and reject if the serial number is revoked.
Checking only the chain, the signature and the address is not enough, since all
three are valid.

## Q4.9: Our certificates support no such check: until when can the thief sign?

Until the certificate expires (`notAfter`), so at most 30 days after it was issued.
