# BN192: estimated cost

[Main README](../README.md) · [Instance file](bn192-ecdlp-thisistheend.json) · [Origin of the parameters](NOTHING-UP-MY-SLEEVE.md) · [BN160](../bn160/COST.md)

## Pollard rho on E(F_p)

n ≈ 2¹⁹² is prime, so Pohlig-Hellman does not apply. Rho needs √(πn/4) ≈ **2^95.8** point additions, or 2^95.3 with the negation map. The full automorphism group of order 6 (j = 0) brings this to about **2^94.5** in theory. For comparison:

- BN160: 2^78.5, so BN192 costs 2^16 (65,536) times more;
- BN114 record (Kusaka et al., 2017): 2^39 times more;
- Bitcoin puzzle #135 (expected cost 2^67.2 group operations, see [BN160](../bn160/COST.md)): about 2^27 times more (roughly 170 million times).

At 8·10⁹ additions per second and per GPU (the figure published for RCKangaroo on an RTX 4090, for secp256k1), 2^94.5 additions amount to about 1.1·10¹¹ GPU-years.

## Discrete logarithm in F_{p¹²} (via the pairing)

e(Q, H) = e(G, H)^k moves the problem into the order-n subgroup of F_{p¹²}*, a 2304-bit field. The special variant of the TNFS sieve (SexTNFS) applies, with complexity L_Q[1/3, (32/9)^{1/3}]. The raw formula gives 2^97.5 for this field. As for BN160, it is calibrated on published estimates for other BN fields, by subtracting the same number of bits:

| Calibration point | Raw formula | Published estimate | Result for BN192 |
|---|---|---|---|
| 5534-bit BN field (Barbulescu and Duquesne, 128-bit security) | 2^140.8 | 2^128 | 2^84.8 |
| BN with a 256-bit p, 3072-bit field (Barbulescu and Duquesne) | 2^110.1 | 2^99.7 | 2^87.1 |
| BN254, 3048-bit field (Aranha, El Housni and Guillevic) | 2^109.8 | 2^103 | 2^90.8 |

The estimate lies between 2^85 and 2^91.

Two results of 2026 concern this field shape. Al Aswad, Pierrot and Thomé (eprint 2026/560) use a Galois automorphism of order 12 in F_{p¹²} and report a speed-up of about 144 on the linear algebra step. Botrel (eprint 2026/2831, revision of 2 December 2026) costs a complete special TNFS run on BN254 at about 2^95.4 scalar instructions, memory not charged. Subtracting the same number of bits gives about 2^83 instructions for BN192. This second paper is a preprint, not yet reviewed, and its figures changed between revisions.

## Which route

For BN160 the two estimates overlap (rho 2^78.5, TNFS 2^77 to 2^84). For BN192 every calibration point puts TNFS below rho, by 4 to 10 bits. The units differ. A rho step is a point addition, on the order of 2^9 to 2^10 scalar instructions on a 192-bit field, which puts rho near 2^104 instructions, against about 2^83 for TNFS with the instruction count of the 2026 preprint. In the other direction, the published TNFS figures leave memory out, and the linear algebra works modulo the 192-bit n on a matrix that has to be stored and distributed.

With those reservations, BN192 is the first size of Appendix A where the pairing route is expected to be the cheaper one. A solution would most likely be a TNFS computation in F_{p¹²}. No discrete logarithm computation in a field of this shape and size has been published. The largest published TNFS computations are in a 521-bit F_{p⁶} (De Micheli, Gaudry and Pierrot, 2021) and a 512-bit F_{p⁴} (Robinson, 2022). The largest NFS discrete logarithm in a prime field has 795 bits (Boudot et al., 2019, about 3100 core-years, about 2^67.5 CPU cycles at 2.1 GHz).

## Attacks that do not apply

n ≠ p, so the curve is not anomalous. Only G and Q are published, so Cheon's algorithm for the discrete logarithm with auxiliary input has nothing to work with.

## Conclusion

Out of reach today by both routes. Rho is about 170 million times the largest known computation of this kind. For TNFS, if one operation of the estimate is counted as one CPU cycle, 2^85 to 2^91 is between 2^17 and 2^24 times the 795-bit prime-field record, in a field shape where no large computation exists. Useful as the second milestone of a BN series: "at which size does the pairing route take over from rho?"

## References

Those of [BN160](../bn160/COST.md), and:

- G. De Micheli, P. Gaudry, C. Pierrot, *Lattice Enumeration for Tower NFS: a 521-bit Discrete Logarithm Computation*, Asiacrypt 2021, [eprint 2021/707](https://eprint.iacr.org/2021/707).
- O. Robinson, *An Implementation of the Extended Tower Number Field Sieve using 4d Sieving in a Box and a Record Computation in F_{p⁴}*, [arXiv 2212.04999](https://arxiv.org/abs/2212.04999).
- F. Boudot, P. Gaudry, A. Guillevic, N. Heninger, E. Thomé, P. Zimmermann, 795-bit discrete logarithm modulo a safe prime (2 December 2019), see [Discrete logarithm records](https://en.wikipedia.org/wiki/Discrete_logarithm_records).
- H. Al Aswad, C. Pierrot, E. Thomé, *High-Order Galois Automorphisms for TNFS Linear Algebra*, [eprint 2026/560](https://eprint.iacr.org/2026/560).
- G. Botrel, *Twisted Towers: Fully Costed Special Tower NFS Attacks on BLS12-381 and BN254*, [eprint 2026/2831](https://eprint.iacr.org/2026/2831) (preprint).
