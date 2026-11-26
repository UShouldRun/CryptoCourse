**Q3.1**

```
ECDSA signatures:
Signature 1: 3044022050bac46c00da636f43f4233989a66ed998da46cd2bcd4caeb5a5c5c5d85f9a5602204bfb704a5e382732042b7791fac1943fb55a57308387e5963a405788a2daef45
Signature 2: 304502210097393665a768464c0348f48c0b376d7d92e47e49bae6332dd0f3c135cc24ae9d022005bb49df8f2d965338aebd4e4ef659c3e35e462ff6d2c6d7576f31617ea69c09

Ed25519 signatures:
Signature 1: 192a2fdaabc5ef44c382071b827d4c31f6f11032e07f8bb1bf1b7257b2a5c726b0d37acb3fe0dda8404f6cd53d619e1f2aa6d5b19eaee281e285a12fabaea90f
Signature 2: 192a2fdaabc5ef44c382071b827d4c31f6f11032e07f8bb1bf1b7257b2a5c726b0d37acb3fe0dda8404f6cd53d619e1f2aa6d5b19eaee281e285a12fabaea90f
```

ECDSA generated different ciphers because a random number (k) is generated in every encryption, making the result different.

Ed25519 is deterministic because it only uses the private key when signing, so signing the same message with the same key will produce the same cipher.


**Q3.2**

After running the *ex3_2.py* script, the message, public key and signature are created. They can be verified with ```openssl dgst -sha256 -verify pub.pem -signature sig.bin msg.txt``` which returns ```Verified OK```.


**Q3.3**

After running the *ex3_3.py* script, the message, public key and signature are created. They can be verified with ```openssl pkeyutl -verify -pubin -inkey pub.pem -rawin -in msg.txt -sigfile sig.bin``` which returns ```Signature Verified Successfully```.

Ed25519 doesn't need and external hash function to be specified because it already has one integrated in the signature algorithm, specifically SHA-512. 