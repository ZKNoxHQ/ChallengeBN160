# BN160: estimated cost

[Main README](../README.md) · [Instance file](bn160-ecdlp-thisistheend.json) · [Origin of the parameters](NOTHING-UP-MY-SLEEVE.md) · [BN192](../bn192/COST.md)

## Pollard rho on E(F_p)

n ≈ 2¹⁶⁰ is prime, so Pohlig-Hellman does not apply. Rho needs √(πn/4) ≈ **2^79.8** point additions, or 2^79.3 with the negation map. The full automorphism group of order 6 (j = 0) brings this to about **2^78.5** in theory. For reference:

- prime-field ECDLP with rho: 112 bits (secp112r1, Bos et al., 2009); 114 bits on a 114-bit BN curve (Kusaka et al., 2017, about 6 months on 2000 cores);
- largest full-group ECDLP: 117.35 bits (binary curve over F_{2¹²⁷}, Bernstein et al., 2016, FPGAs);
- largest interval ECDLP: Bitcoin puzzle #135, a secp256k1 key in an interval of width 2¹³⁴, solved with Pollard's kangaroo method on 28 July 2026 (announced by its solver as about 5 months on 200 GPUs). With the constant K = 1.15 of the solver's software, the expected cost is 1.15·2⁶⁷ ≈ 2^67.2 group operations.

BN160 needs about 2^23 times the effort of the BN114 record (roughly ten million times) and about 2^11 times the expected cost of puzzle #135 (roughly 2,600 times). At 8·10⁹ additions per second and per GPU (the figure published for RCKangaroo on an RTX 4090, for secp256k1), 2^78.5 additions amount to about 1.7 million GPU-years.

## Discrete logarithm in F_{p¹²} (via the pairing)

e(Q, H) = e(G, H)^k moves the problem into the order-n subgroup of F_{p¹²}*, a 1920-bit field. Since p = P(u) is a low-degree polynomial with small coefficients, the special variant of the TNFS sieve (SexTNFS) applies, with complexity L_Q[1/3, (32/9)^{1/3}]. The raw formula gives 2^90.3 for this field. Its o(1) term is unknown, so the formula is calibrated on published estimates for other BN fields, by subtracting the same number of bits:

| Calibration point | Raw formula | Published estimate | Result for BN160 |
|---|---|---|---|
| 5534-bit BN field (Barbulescu and Duquesne, 128-bit security) | 2^140.8 | 2^128 | 2^77.5 |
| BN with a 256-bit p, 3072-bit field (Barbulescu and Duquesne) | 2^110.1 | 2^99.7 | 2^79.8 |
| BN254, 3048-bit field (Aranha, El Housni and Guillevic) | 2^109.8 | 2^103 | 2^83.5 |

The estimate therefore lies between 2^77 and 2^84, and the two calibration points closest in size give 2^80 to 2^84. Rho, at 2^78.5, is probably the cheaper route. The two costs are in different units: point additions for rho; sieving, linear algebra modulo n and an individual logarithm for TNFS. No discrete logarithm computation in an F_{p¹²} of this size has been published.

## Attacks that do not apply

n ≠ p, so the curve is not anomalous. Only G and Q are published, so Cheon's algorithm for the discrete logarithm with auxiliary input has nothing to work with. Sakemi et al. (PKC 2012) solved such a problem on a pairing-friendly curve of 160-bit order in 1314 core-days; that computation needed the auxiliary points and is unrelated to the present instance.

## Conclusion

Out of reach of any academic computation to date: about 2,600 times the largest known computation of this kind. This is a long-term challenge, useful as a milestone: "does a 160-bit BN curve fall, and by which route?"

## References

- P. Barreto, M. Naehrig, *Pairing-Friendly Elliptic Curves of Prime Order*, SAC 2005, [eprint 2005/133](https://eprint.iacr.org/2005/133) (Algorithm 1, Appendix A).
- R. Barbulescu, S. Duquesne, *Updating key size estimations for pairings*, J. Cryptology 32 (2019), [eprint 2017/334](https://eprint.iacr.org/2017/334).
- D. Aranha, Y. El Housni, A. Guillevic, *A survey of elliptic curves for proof systems*, [eprint 2022/586](https://eprint.iacr.org/2022/586).
- T. Kusaka et al., *Solving 114-bit ECDLP for a Barreto-Naehrig Curve*, ICISC 2017, [doi:10.1007/978-3-319-78556-1_13](https://doi.org/10.1007/978-3-319-78556-1_13).
- Y. Sakemi et al., *Solving a Discrete Logarithm Problem with Auxiliary Input on a 160-bit Elliptic Curve*, [PKC 2012](https://www.iacr.org/archive/pkc2012/72930594/72930594.pdf).
- [Discrete logarithm records](https://en.wikipedia.org/wiki/Discrete_logarithm_records) (Wikipedia).
- RetiredCoder, *Solving ECDLP with Kangaroos: Part 1 + 2 + RCKangaroo*, [bitcointalk topic 5517607](https://bitcointalk.org/index.php?topic=5517607) (announcement of puzzle #135, 28 July 2026).
- PBC, "type f" parameters: [blynn/pbc param/f.param](https://github.com/blynn/pbc/blob/master/param/f.param) (158-bit BN, u = 0x4000000031).
