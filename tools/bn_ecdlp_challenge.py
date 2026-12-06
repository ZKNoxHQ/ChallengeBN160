#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Challenge ECDLP sur courbe de Barreto-Naehrig (BN) : y^2 = x^3 + b sur F_p.

  generate   construit une instance (courbe, G, Q) et l'écrit en JSON
  check      recalcule toute l'instance à partir de (bits, message, origine) et compare
  verify     vérifie une solution k : k.G = Q

Bibliothèque standard uniquement. Keccak-256 est réimplémenté et testé à chaque lancement.

Origine de la courbe :
  annexe-a   courbe publiée dans l'annexe A de l'article BN (160, 192, 224, 256 bits),
             y^2 = x^3 + 3, G = (1, 2)
  algo1      sortie littérale de l'Algorithme 1 du même article, pour les autres tailles
  auto       annexe-a si la taille y figure, algo1 sinon (valeur par défaut)

Référence : P. Barreto, M. Naehrig, Pairing-Friendly Elliptic Curves of Prime Order, SAC 2005.
"""

import argparse
import hashlib
import json
import math
import sys

VERSION = "2.0.0"

# Annexe A de l'article BN : (p, n). Toutes ces courbes sont y^2 = x^3 + 3, G = (1, 2).
ANNEXE_A = {
    160: (1461501624496790265145448589920785493717258890819,
          1461501624496790265145447380994971188499300027613),
    192: (6277101719531269400517043710060892862318604713139674509723,
          6277101719531269400517043709981664699904401744160036556389),
    224: (26959946667149205758383469736921695435015736735261155141423417423923,
          26959946667149205758383469736921690242718878200571531029749235996909),
    256: (115792089237314936872688561244471742058375878355761205198700409522629664518163,
          115792089237314936872688561244471742058035595988840268584488757999429535617037),
}
ANNEXE_A_B = 3

PETITS_PREMIERS = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
                   73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
                   157, 163, 167, 173]

DESCRIPTIONS = {
    "bits": "taille en bits de p et de n",
    "message": "chaîne hachée vers la courbe (octets UTF-8, sans terminateur)",
    "origine_courbe": "annexe-a : courbe de l'annexe A de l'article BN ; algo1 : Algorithme 1 du même article",
    "u": "paramètre BN, p = 36u^4 + 36u^3 + 24u^2 + 6u + 1",
    "p": "caractéristique du corps de base F_p",
    "n": "ordre premier de E(F_p), n = p + 1 - t",
    "t": "trace de Frobenius, t = 6u^2 + 1",
    "b": "coefficient de la courbe E : y^2 = x^3 + b",
    "G": "générateur : point d'abscisse minimale x >= 0, ordonnée paire",
    "h": "Keccak-256(message), hexadécimal gros-boutiste",
    "x0": "h lu comme entier gros-boutiste, réduit modulo p",
    "increments": "nombre d'incréments de x0 avant de tomber sur une abscisse de la courbe",
    "Q": "cible : point d'abscisse x0 + increments, ordonnée paire ; trouver k tel que k.G = Q",
}


# --------------------------------------------------------------------------- arithmétique

def P(x):
    """Polynôme BN donnant p."""
    return 36 * x**4 + 36 * x**3 + 24 * x**2 + 6 * x + 1


def est_premier(n):
    """Miller-Rabin : 40 bases fixes puis 24 bases dérivées de SHA-256(n)."""
    if n < 2:
        return False
    for q in PETITS_PREMIERS:
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    bases = list(PETITS_PREMIERS)
    graine = hashlib.sha256(str(n).encode()).digest()
    for _ in range(24):
        graine = hashlib.sha256(graine).digest()
        bases.append(2 + int.from_bytes(graine, "big") % (n - 3))
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def racine(a, p):
    """Une racine carrée de a modulo p premier, ou None (Tonelli-Shanks)."""
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(a, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        e = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, e * e % p, t * e * e % p, r * e % p
    return r


def racine_paire(a, p):
    y = racine(a, p)
    if y is None:
        return None
    return y if y % 2 == 0 else p - y


def add(A, B, p):
    """Addition sur y^2 = x^3 + b (a = 0). None est le point à l'infini."""
    if A is None:
        return B
    if B is None:
        return A
    x1, y1 = A
    x2, y2 = B
    if x1 == x2:
        if (y1 + y2) % p == 0:
            return None
        l = 3 * x1 * x1 * pow(2 * y1, -1, p) % p
    else:
        l = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (l * l - x1 - x2) % p
    return (x3, (l * (x1 - x3) - y1) % p)


def mul(k, A, p):
    R = None
    while k:
        if k & 1:
            R = add(R, A, p)
        A = add(A, A, p)
        k >>= 1
    return R


def sur_la_courbe(A, p, b):
    return (A[1] * A[1] - A[0] ** 3 - b) % p == 0


def degre_plongement(p, n):
    for d in range(1, 13):
        if pow(p, d, n) == 1:
            return d
    return None


# --------------------------------------------------------------------------- Keccak-256

def _constantes_keccak():
    rc, r = [], 1
    for _ in range(24):
        c = 0
        for j in range(7):
            if r & 1:
                c ^= 1 << ((1 << j) - 1)
            r = ((r << 1) ^ (0x71 if r & 0x80 else 0)) & 0xFF
        rc.append(c)
    rot = [[0] * 5 for _ in range(5)]
    x, y = 1, 0
    for t in range(24):
        rot[x][y] = ((t + 1) * (t + 2) // 2) % 64
        x, y = y, (2 * x + 3 * y) % 5
    return rc, rot


_RC, _ROT = _constantes_keccak()
_M64 = (1 << 64) - 1


def _rol(v, n):
    return ((v << n) | (v >> (64 - n))) & _M64 if n else v


def _keccak_f(A):
    for rc in _RC:
        C = [A[x][0] ^ A[x][1] ^ A[x][2] ^ A[x][3] ^ A[x][4] for x in range(5)]
        D = [C[(x - 1) % 5] ^ _rol(C[(x + 1) % 5], 1) for x in range(5)]
        A = [[A[x][y] ^ D[x] for y in range(5)] for x in range(5)]
        B = [[0] * 5 for _ in range(5)]
        for x in range(5):
            for y in range(5):
                B[y][(2 * x + 3 * y) % 5] = _rol(A[x][y], _ROT[x][y])
        A = [[B[x][y] ^ (~B[(x + 1) % 5][y] & B[(x + 2) % 5][y] & _M64) for y in range(5)]
             for x in range(5)]
        A[0][0] ^= rc
    return A


def _eponge256(donnees, suffixe):
    debit = 136
    bloc = bytearray(donnees) + bytes([suffixe])
    bloc += b"\x00" * ((-len(bloc)) % debit)
    bloc[-1] |= 0x80
    A = [[0] * 5 for _ in range(5)]
    for off in range(0, len(bloc), debit):
        for i in range(debit // 8):
            A[i % 5][i // 5] ^= int.from_bytes(bloc[off + 8 * i:off + 8 * i + 8], "little")
        A = _keccak_f(A)
    return b"".join(A[i % 5][i // 5].to_bytes(8, "little") for i in range(4))


def keccak256(donnees):
    """Keccak d'origine (bourrage 0x01, celui d'Ethereum). SHA3-256 utilise 0x06."""
    return _eponge256(donnees, 0x01)


def autotest_keccak():
    vide = "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
    if keccak256(b"").hex() != vide:
        return False
    # même permutation, bourrage SHA3 : comparaison avec hashlib
    for m in (b"", b"abc", b"a" * 135, b"a" * 136, b"a" * 137, b"x" * 500):
        if _eponge256(m, 0x06) != hashlib.sha3_256(m).digest():
            return False
    return True


# --------------------------------------------------------------------------- construction

def plus_petit_x(m):
    """Plus petit x > 0 tel que P(-x) ait m bits (P(-x) est croissant pour x >= 1)."""
    lo, hi = 1, 1 << (m // 4 + 2)
    while lo < hi:
        mid = (lo + hi) // 2
        if P(-mid).bit_length() >= m:
            hi = mid
        else:
            lo = mid + 1
    return lo


def algorithme_1(m):
    """Algorithme 1 de l'article BN : premier x, puis P(-x) avant P(x)."""
    x = plus_petit_x(m)
    while P(-x).bit_length() == m:
        t = 6 * x * x + 1
        for u in (-x, x):
            p = P(u)
            n = p + 1 - t
            if p.bit_length() == m and n.bit_length() == m and est_premier(p) and est_premier(n):
                return u, p, n, t
        x += 1
    raise ValueError("aucune courbe BN de %d bits" % m)


def choisir_b(p, n):
    """Boucle sur b de l'Algorithme 1 : plus petit b >= 1 avec b + 1 carré et n.(1, y) = O."""
    b = 0
    while True:
        b += 1
        y = racine(b + 1, p)
        if y is not None and mul(n, (1, y), p) is None:
            return b


def generateur(p, b):
    """Point d'abscisse minimale x >= 0 (entier dans [0, p)), ordonnée paire."""
    x = 0
    while True:
        y = racine_paire(x ** 3 + b, p)
        if y is not None:
            return (x, y)
        x += 1


def hacher_vers_courbe(message, p, b):
    """x0 = Keccak-256(message) mod p, puis x0, x0 + 1, ... jusqu'à un carré ; ordonnée paire."""
    h = keccak256(message)
    x0 = int.from_bytes(h, "big") % p
    x, inc = x0, 0
    while True:
        y = racine_paire(x ** 3 + b, p)
        if y is not None:
            return h, x0, inc, (x, y)
        x = (x + 1) % p
        inc += 1


def resoudre_origine(bits, origine):
    if origine == "auto":
        return "annexe-a" if bits in ANNEXE_A else "algo1"
    return origine


def construire(bits, message, origine="auto"):
    """Recalcule toute l'instance à partir de (bits, message, origine)."""
    origine = resoudre_origine(bits, origine)
    if origine == "annexe-a":
        if bits not in ANNEXE_A:
            raise ValueError("l'annexe A ne contient pas de courbe de %d bits (tailles : %s)"
                             % (bits, ", ".join(str(k) for k in sorted(ANNEXE_A))))
        p, n = ANNEXE_A[bits]
        t = p + 1 - n
        carre, reste = divmod(t - 1, 6)
        x = math.isqrt(carre)
        if reste or x * x != carre:
            raise ValueError("annexe A %d bits : t - 1 n'est pas de la forme 6u^2" % bits)
        if P(x) == p:
            u = x
        elif P(-x) == p:
            u = -x
        else:
            raise ValueError("annexe A %d bits : p n'est pas une valeur du polynôme BN" % bits)
        b = ANNEXE_A_B
    elif origine == "algo1":
        if bits < 16:
            raise ValueError("taille minimale : 16 bits")
        u, p, n, t = algorithme_1(bits)
        b = choisir_b(p, n)
    else:
        raise ValueError("origine inconnue : %r" % origine)
    G = generateur(p, b)
    h, x0, inc, Q = hacher_vers_courbe(message.encode("utf-8"), p, b)
    return {"bits": bits, "message": message, "origine_courbe": origine,
            "u": u, "p": p, "n": n, "t": t, "b": b, "G": G,
            "h": h.hex(), "x0": x0, "increments": inc, "Q": Q}


def controles(inst):
    """Propriétés vérifiées indépendamment de la construction. Liste de (libellé, booléen)."""
    bits, u, p, n, t, b = inst["bits"], inst["u"], inst["p"], inst["n"], inst["t"], inst["b"]
    G, Q = inst["G"], inst["Q"]
    h = bytes.fromhex(inst["h"])
    hi = int.from_bytes(h, "big")
    res = [
        ("p = 36u^4 + 36u^3 + 24u^2 + 6u + 1", P(u) == p),
        ("t = 6u^2 + 1 et n = p + 1 - t", t == 6 * u * u + 1 and n == p + 1 - t),
        ("p et n ont %d bits" % bits, p.bit_length() == bits and n.bit_length() == bits),
        ("p premier", est_premier(p)),
        ("n premier", est_premier(n)),
        ("n différent de p (courbe non anomale)", n != p),
        ("degré de plongement 12", degre_plongement(p, n) == 12),
        ("G sur la courbe", sur_la_courbe(G, p, b)),
        ("G d'abscisse minimale, ordonnée paire", G == generateur(p, b)),
        ("n.G = O et n > 4.sqrt(p), donc #E(F_p) = n", mul(n, G, p) is None and n * n > 16 * p),
        ("b = sortie de la boucle sur b de l'Algorithme 1", b == choisir_b(p, n)),
        ("h = Keccak-256(message)", keccak256(inst["message"].encode("utf-8")) == h),
        ("x0 = h mod p", inst["x0"] == hi % p),
        ("Q.x = x0 + increments", Q[0] == (inst["x0"] + inst["increments"]) % p),
        ("aucune abscisse de x0 à Q.x - 1 n'est sur la courbe",
         all(racine((inst["x0"] + i) ** 3 + b, p) is None for i in range(inst["increments"]))),
        ("Q sur la courbe, ordonnée paire", sur_la_courbe(Q, p, b) and Q[1] % 2 == 0),
        ("n.Q = O", mul(n, Q, p) is None),
        ("Q différent de +-(h mod n).G (logarithme non connu par construction)",
         mul(hi % n, G, p) not in (Q, (Q[0], (-Q[1]) % p))),
    ]
    if inst["origine_courbe"] == "annexe-a":
        res.insert(0, ("(p, n) = valeurs de l'annexe A, b = 3, G = (1, 2)",
                       ANNEXE_A.get(bits) == (p, n) and b == ANNEXE_A_B and G == (1, 2)))
    return res


# --------------------------------------------------------------------------- JSON

def _enc(v):
    return {"hex": hex(v), "dec": str(v)}


def _dec(d, nom):
    a, b = int(d["hex"], 16), int(d["dec"])
    if a != b:
        raise ValueError("champ %s : hex et dec ne codent pas le même entier" % nom)
    return a


def vers_json(inst):
    msg = inst["message"]
    return {
        "nom": "bn%d-ecdlp-%s" % (inst["bits"], msg),
        "version_outil": VERSION,
        "bits": inst["bits"],
        "message": msg,
        "origine_courbe": inst["origine_courbe"],
        "u": _enc(inst["u"]), "p": _enc(inst["p"]), "n": _enc(inst["n"]), "t": _enc(inst["t"]),
        "b": inst["b"],
        "G": {"x": _enc(inst["G"][0]), "y": _enc(inst["G"][1])},
        "h": inst["h"],
        "x0": _enc(inst["x0"]),
        "increments": inst["increments"],
        "Q": {"x": _enc(inst["Q"][0]), "y": _enc(inst["Q"][1])},
        "descriptions": DESCRIPTIONS,
    }


def depuis_json(j):
    return {
        "bits": int(j["bits"]), "message": j["message"], "origine_courbe": j["origine_courbe"],
        "u": _dec(j["u"], "u"), "p": _dec(j["p"], "p"), "n": _dec(j["n"], "n"),
        "t": _dec(j["t"], "t"), "b": int(j["b"]),
        "G": (_dec(j["G"]["x"], "G.x"), _dec(j["G"]["y"], "G.y")),
        "h": j["h"].lower(), "x0": _dec(j["x0"], "x0"), "increments": int(j["increments"]),
        "Q": (_dec(j["Q"]["x"], "Q.x"), _dec(j["Q"]["y"], "Q.y")),
    }


def charger(chemin):
    with open(chemin, encoding="utf-8") as f:
        return depuis_json(json.load(f))


def comparer(fichier, ref):
    """Champs du fichier qui diffèrent du recalcul."""
    return [c for c in ("origine_courbe", "u", "p", "n", "t", "b", "G", "h", "x0", "increments", "Q")
            if fichier[c] != ref[c]]


# --------------------------------------------------------------------------- commandes

def cmd_generate(args):
    inst = construire(args.bits, args.message, args.origine)
    echecs = [lib for lib, ok in controles(inst) if not ok]
    if echecs:
        print("Instance incohérente : " + " ; ".join(echecs), file=sys.stderr)
        return 1
    texte = json.dumps(vers_json(inst), indent=2, ensure_ascii=False) + "\n"
    if args.sortie:
        with open(args.sortie, "w", encoding="utf-8") as f:
            f.write(texte)
        print("Instance écrite dans %s" % args.sortie)
    else:
        sys.stdout.write(texte)
    return 0


def cmd_check(args):
    fichier = charger(args.instance)
    print("Instance : %s (%d bits, message %r, origine %s)"
          % (args.instance, fichier["bits"], fichier["message"], fichier["origine_courbe"]))
    ref = construire(fichier["bits"], fichier["message"], fichier["origine_courbe"])
    ok = True
    ecarts = comparer(fichier, ref)
    etat = "OK" if not ecarts else "KO"
    print("[%s] le fichier est identique au recalcul complet%s"
          % (etat, "" if not ecarts else " (champs différents : %s)" % ", ".join(ecarts)))
    ok &= not ecarts
    for lib, res in controles(fichier):
        print("[%s] %s" % ("OK" if res else "KO", lib))
        ok &= res
    print("INSTANCE CONFORME" if ok else "INSTANCE NON CONFORME")
    return 0 if ok else 1


def cmd_verify(args):
    fichier = charger(args.instance)
    ref = construire(fichier["bits"], fichier["message"], fichier["origine_courbe"])
    if comparer(fichier, ref) or not all(res for _, res in controles(fichier)):
        print("Instance non conforme : lancer d'abord la commande check.", file=sys.stderr)
        return 2
    try:
        k = int(args.k, 0)
    except ValueError:
        print("k doit être un entier décimal ou hexadécimal (0x...).", file=sys.stderr)
        return 2
    if not 0 <= k < fichier["n"]:
        print("k doit être dans [0, n).", file=sys.stderr)
        return 2
    if mul(k, fichier["G"], fichier["p"]) == fichier["Q"]:
        print("k.G = Q : SOLUTION VALIDE")
        return 0
    print("k.G différent de Q : solution invalide")
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Challenge ECDLP sur courbe de Barreto-Naehrig.")
    ap.add_argument("--version", action="version", version=VERSION)
    sp = ap.add_subparsers(dest="commande", required=True)

    g = sp.add_parser("generate", help="construit une instance")
    g.add_argument("--bits", type=int, default=160, help="taille de p et n (défaut : 160)")
    g.add_argument("--message", default="thisistheend", help="chaîne hachée vers la courbe")
    g.add_argument("--origine", choices=("auto", "annexe-a", "algo1"), default="auto",
                   help="auto : annexe A si la taille y figure, Algorithme 1 sinon")
    g.add_argument("-o", "--sortie", help="fichier JSON de sortie (défaut : sortie standard)")
    g.set_defaults(fonction=cmd_generate)

    c = sp.add_parser("check", help="recalcule toute l'instance et compare")
    c.add_argument("instance")
    c.set_defaults(fonction=cmd_check)

    v = sp.add_parser("verify", help="vérifie une solution k")
    v.add_argument("instance")
    v.add_argument("k", help="décimal ou hexadécimal 0x...")
    v.set_defaults(fonction=cmd_verify)

    args = ap.parse_args(argv)
    if not autotest_keccak():
        print("Autotest Keccak-256 en échec.", file=sys.stderr)
        return 3
    try:
        return args.fonction(args)
    except (ValueError, KeyError, OSError) as e:
        print("Erreur : %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
