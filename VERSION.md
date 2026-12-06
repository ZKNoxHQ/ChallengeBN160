# VERSION

## 2.1.0 (2026-12-06)

Ajout d'une instance de 192 bits. L'instance BN160 (version 2.0.0) et l'outil ne changent pas.

Instance BN192
- Courbe : celle de 192 bits de l'annexe A de l'article BN (y² = x³ + 3, u = −114911677977917, G = (1, 2)). Voir `DECISIONS.md`, ADR-0004.
- Q par la même procédure et le même message : x₀ = Keccak-256("thisistheend") mod p, 0 incrément, ordonnée paire.
  Q = (0x48a155b3b102956115d46e13591860376276d2b8fa863e6c, 0x86bdeaa464be978fb65a96176b748a9515ca8fc420a24e64).
- Fichier `instances/bn192-ecdlp-thisistheend.json`, sortie de `generate --bits 192` avec l'outil 2.0.0.

Documentation
- `BN192.md` (anglais) : paramètres, provenance, coûts. Rho : 2^94,5 additions avec le groupe d'automorphismes d'ordre 6. TNFS dans F_{p¹²} (2304 bits) : 2^85 à 2^91 avec les trois points de calibration du README, donc sous rho.
- `README.md` : renvoi vers `BN192.md`, table des fichiers, paragraphe sur les autres tailles.
- `SHA256SUMS` : deux fichiers ajoutés.

Tests passés
- `generate --bits 192` redonne le fichier à l'identique ; `check` conforme.
- Contre-vérification par un code séparé de l'outil (Keccak-256 de pycryptodome, primalité par gmpy2 et sympy, arithmétique jacobienne) : (p, n, t) égaux aux valeurs de l'annexe A, n·G = O, n·Q = O, ordre de p modulo n égal à 12.
- `verify` rejette k = 1 et k = 12345 (code 1). Fichier modifié (ordonnée de Q opposée) : rejeté par `check` (code 1) et par `verify` (code 2).
- Instance BN160 : fichier inchangé, `check` conforme.

## 2.0.0 (2026-12-06)

Changement d'instance. Une solution de la version 1 ne vaut pas pour la version 2.

Instance
- Courbe : celle de l'annexe A de l'article BN (y² = x³ + 3, u = 448873741399, G = (1, 2)), à la place de la sortie de l'Algorithme 1 (u = −377456321146, b = 2). Voir `DECISIONS.md`, ADR-0001.
- Q recalculé par la même procédure : x₀ = Keccak-256("thisistheend") mod p, 0 incrément, ordonnée paire.
  Q = (0x6947cc72724f671c2fad911e383afc35dcace0e0, 0x41a5cb3756b22f3b9221d752deb64385b52ed726).

Outil (`tools/bn_ecdlp_challenge.py`)
- Réécrit à partir de la description du README : le script de la version 1 n'était pas disponible lors de cette révision. Mêmes commandes `generate`, `check`, `verify`.
- Nouvelle option `--origine {auto, annexe-a, algo1}` (ADR-0002). Le JSON porte le champ `origine_courbe`.
- `check` compare le fichier à un recalcul complet, puis teste chaque propriété séparément, dont Q ≠ ±(h mod n)·G.
- `verify` refuse un fichier d'instance modifié (ADR-0003).
- Algorithme 1 : un candidat n'est retenu que si n a lui aussi la taille demandée.
- Autotest Keccak à chaque lancement : vecteur de la chaîne vide, et permutation comparée à `hashlib.sha3_256`.

README.en.md
- Provenance corrigée : une courbe BN de 160 bits est publiée dans l'annexe A de l'article d'origine.
- Coût rho recalculé pour n ≈ 2^160 : 2^79,8, 2^79,3 avec la négation, 2^78,5 avec le groupe d'automorphismes d'ordre 6.
- Estimation TNFS donnée en fourchette (2^77 à 2^84) avec trois points de calibration.
- Ajout du record sur intervalle (puzzle Bitcoin #135, 28 juillet 2026) et de l'ordre de grandeur en GPU-années.
- Encodage du message précisé (12 octets ASCII).
- Phrase sur les normes ISO retirée (non vérifiable, devenue inutile).

Tests passés
- `generate --bits 160 --origine algo1` redonne à l'identique l'instance de la version 1 (u, p, n, b, G, h, Q).
- Courbes de l'annexe A en 160, 192, 224 et 256 bits : `check` conforme.
- Instance de 40 bits résolue par pas de bébé, pas de géant : `verify` accepte k, en décimal et en hexadécimal, et rejette k + 1.
- Fichier d'instance modifié (ordonnée de Q opposée) : `check` et `verify` le rejettent.

## Version 1

Instance d'origine sur la courbe de l'Algorithme 1 : p = 0x800000063624b2dbe01cb1b54ea6999848f40125, b = 2,
Q.x = 0x1dff98002c0c0e4059795aa144c3096dc9e37215. Retirée.
