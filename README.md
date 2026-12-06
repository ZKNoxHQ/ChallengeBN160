# BN-ECDLP challenges "thisistheend"

Two discrete logarithm problems on Barreto-Naehrig curves, at 160 and 192 bits. The curves are the ones published in Appendix A of the original BN paper. In each challenge the target point is the string `thisistheend` hashed to the curve with Keccak-256. **Nobody knows the solutions, including the organiser**: there is no secret seed and no commitment, and one command recomputes each instance.

Common to both challenges: find the integer k ∈ [0, n) such that **k·G = Q** on E: y² = x³ + 3 over F_p, with G = (1, 2). E(F_p) has prime order n (cofactor 1) and embedding degree 12.

## BN160

| | Value |
|---|---|
| p | `0xffffffda48afd02cccf4fe550dc1ddf3f4046e43` (160 bits) |
| n | `0xffffffda48afd02cccf3fe550dd4bad595810cdd` (160 bits, prime) |
| Q | x = `0x6947cc72724f671c2fad911e383afc35dcace0e0`, y = `0x41a5cb3756b22f3b9221d752deb64385b52ed726` |

- Instance: [`bn160/bn160-ecdlp-thisistheend.json`](bn160/bn160-ecdlp-thisistheend.json)
- Nothing up my sleeve, origin of every parameter: [`bn160/NOTHING-UP-MY-SLEEVE.md`](bn160/NOTHING-UP-MY-SLEEVE.md)
- Estimated cost: [`bn160/COST.md`](bn160/COST.md). Pollard rho: about 2^78.5 point additions. TNFS in F_{p¹²} (1920 bits): 2^77 to 2^84.

## BN192

| | Value |
|---|---|
| p | `0xfffffff526bac3d523661124f38543e91f0186c1f247719b` (192 bits) |
| n | `0xfffffff526bac3d523661123f38543ee8ba2eb5d35910e65` (192 bits, prime) |
| Q | x = `0x48a155b3b102956115d46e13591860376276d2b8fa863e6c`, y = `0x86bdeaa464be978fb65a96176b748a9515ca8fc420a24e64` |

- Instance: [`bn192/bn192-ecdlp-thisistheend.json`](bn192/bn192-ecdlp-thisistheend.json)
- Nothing up my sleeve, origin of every parameter: [`bn192/NOTHING-UP-MY-SLEEVE.md`](bn192/NOTHING-UP-MY-SLEEVE.md)
- Estimated cost: [`bn192/COST.md`](bn192/COST.md). Pollard rho: about 2^94.5 point additions. TNFS in F_{p¹²} (2304 bits): 2^85 to 2^91, below rho.

The two challenges hash the same string on two different curves. A solution of one gives no information about the other.

## Checking an instance, submitting a solution

```
python3 tools/bn_ecdlp_challenge.py check bn160/bn160-ecdlp-thisistheend.json
python3 tools/bn_ecdlp_challenge.py check bn192/bn192-ecdlp-thisistheend.json
python3 tools/bn_ecdlp_challenge.py verify bn192/bn192-ecdlp-thisistheend.json <k>
```

`check` recomputes the whole instance, in under a second and with the Python standard library only. `verify` tests k·G = Q (k in decimal or hexadecimal 0x…). It first recomputes the instance and refuses a modified JSON file. A submission states k, the team, the route (rho or TNFS), the hardware and the computation time.

## Files

| Path | Contents |
|---|---|
| [`bn160/`](bn160/), [`bn192/`](bn192/) | one directory per challenge: instance (JSON), `NOTHING-UP-MY-SLEEVE.md`, `COST.md` |
| [`tools/bn_ecdlp_challenge.py`](tools/bn_ecdlp_challenge.py) | `generate` (with `--bits`, `--message`, `--origine`), `check` (full recomputation), `verify` (checks k·G = Q) |
| [`VERSION.md`](VERSION.md) | changelog |
| [`DECISIONS.md`](DECISIONS.md) | design decisions |
| `SHA256SUMS` | checksums |

The script's messages, the JSON field descriptions, `VERSION.md` and `DECISIONS.md` are in French.

Other sizes: `generate --bits 224` and `--bits 256` use the remaining curves of Appendix A. Sizes absent from the appendix (`--bits 96`, `--bits 128`, etc.) use Algorithm 1 of the paper. A BN ladder from 64 to 160 bits, on the model of the HQC challenge, would therefore combine Algorithm 1 curves below 160 bits with the Appendix A curve at 160 bits.

Reference: P. Barreto, M. Naehrig, *Pairing-Friendly Elliptic Curves of Prime Order*, SAC 2005, [eprint 2005/133](https://eprint.iacr.org/2005/133). The other references are listed in the `COST.md` files.
