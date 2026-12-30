# PKI files

We are group E. The two paired groups certify each other's students:

```
ROOT CA (professors)
├── SUBCA GM (partner group) ── issued the certificates of Henrique and Gustavo
└── SUBCA GE (our group) ────── issued the certificates of Daniel (up202304957), Diogo (up202511282) and Gabriel (up202306287)
```

| Path | What it is |
|---|---|
| `root/root.crt` | Root certificate, the only one we trust directly |
| `<student>/my.crt` | the student's own certificate, issued by SUBCA GM |
| `<student>/issuer-subca-gm.crt` | certificate of the partner group's SubCA |
| `<student>/signed-messages/` | Section 3: `msg.txt`, signed `msg.p7m`, tampered `bad.p7m` |
| `gustavo/ans.md` | group answers to Sections 1-3 |
| `gustavo/fake/root.crt` | fake Root of step 3.4 |
| `subca-ge/` | our group's SubCA |
| `subca-ge/issued/up<number>-<name>/` | request and certificate of a partner student |

Private keys (`.key`) are never committed.
