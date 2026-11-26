**Q1.1**

The result of running the *ex1.py* script is the following:

```
Public key sizes:
RSA-3072: 422 bytes /  3376 bits
ECDSA P-256: 91 bytes 728 bits
Ed25519: 44 bytes 352 bits

Signature sizes:
RSA-PSS: 384 bytes / 3376 bits
ECDSA: 71 bytes / 568 bits
Ed25519: 64 bytes / 512 bits
```

We can see the eliptic curve algorithms have much smaller keys, keeping the same 128 bits of security. This confirms the information presented in the slides.


**Q1.2**

This is the result of running *ex1_2.py*:

```
EXECUTION TIMES (milliseconds)
Algorithm       Key Generation     Signing      Verification
RSA-3072        2373.337           8.404        0.320
ECDSA P-256     0.520              0.173        0.229
Ed25519         0.671              0.140        0.309
```

We can see the RSA algorithm takes a significant ammount of time to generate a key or to sign a message, when compared to eliptic curve algorithms. In a server using TLS, this would mean a lot more time and CPU would be used when making operations, which could lead to unavailibity when there are a lot of clients. 