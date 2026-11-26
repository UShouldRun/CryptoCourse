**Q2.1**

**r:** -> r = ec.generate_private_key(CURVE)

**R** -> R = _encode_point(r.public_key())

**P:** -> P = serialization.load_pem_public_key(public_key_pem)

**d:** -> d = serialization.load_pem_private_key(private_key_pem, password=None)

**dR in encaps():** -> shared_x = d.exchange(ec.ECDH(), _decode_point(R))

**rP in decaps():** ->  shared_x = r.exchange(ec.ECDH(), P)


**Q2.2**

Using ***R*** makes sure the key doesnt depend only on the shared secret, but also on the ephemeral public key, improving the security.


**Q2.3**

Contrary to plain AES-GCM, a fixed nonce is not a problem here because in every encryption a new ***r*** is created. A new AES key ***K*** is also created. So the nonce can repeat because the key always changes.


**Q2.4**

```
Attack at dawn : 040673bd83da5a0346cb428284eb1ac1...

Attack at dawn : 04ee55a901772d86ac88613ea25d792b......
```

Again, the ciphertexts are different beacause in every encryption a new ***K*** is derived, chaning the result of the AES-CGM operation.



**Q2.5**

Both changes result in a decryption error:

```
AES-GCM modification: Decryption failed
InvalidTag

R modification: Decryption failed
ValueError
```

In the AES-CGM change, the error occurs in the authentication tag verification, because changing the ciphertext changed the tag. The problem is in the AES-GCM authentication part.

The error in the R change occurs because it made R become an invalid eliptic curve point, so decoding it fails. The problem is in eliptic curve validation part.