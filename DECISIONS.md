# DECISIONS

## ADR-0001 : courbe de l'annexe A à la place de la sortie de l'Algorithme 1 (2026-12-06)

Contexte. La version 1 affirmait qu'aucune courbe BN de 160 bits n'était publiée et en générait une avec l'Algorithme 1 de l'article BN (u = −377456321146, b = 2). L'annexe A du même article contient une courbe de 160 bits : y² = x³ + 3, G = (1, 2), p = 1461501624496790265145448589920785493717258890819.

Décision. Le challenge utilise la courbe de l'annexe A, sans modification.

Raisons.
- Elle est publiée depuis 2005 : l'organisateur n'a aucun choix.
- Son ordre vaut 2^159,99999999. La courbe de l'Algorithme 1 a pour ordre 2^159,000000004, le plus petit possible sur 160 bits, soit un demi-bit de travail en moins pour rho.
- C'est la courbe qu'un lecteur de l'article désigne comme la BN de 160 bits.
- La règle fixée pour G (abscisse minimale, ordonnée paire) y donne (1, 2), le générateur de l'article.

Conséquences.
- Q change. Les solutions de la version 1 sont sans rapport avec la version 2.
- p ≡ 3 mod 4 (la version 1 avait p ≡ 1 mod 4).
- La courbe de l'annexe A n'est pas la sortie littérale de l'Algorithme 1 : son p est en haut de la plage des 160 bits, l'algorithme part du bas. Le README le dit.

## ADR-0002 : origine de la courbe selon la taille (2026-12-06)

Contexte. L'annexe A ne donne des courbes que pour 160, 192, 224 et 256 bits. Une échelle de challenges de 64 à 160 bits a besoin de tailles plus petites.

Décision. `--origine auto` (valeur par défaut) prend la courbe de l'annexe A quand la taille y figure et l'Algorithme 1 sinon. `--origine algo1` force l'Algorithme 1, `--origine annexe-a` échoue si la taille est absente de l'annexe. Le champ `origine_courbe` du JSON enregistre le choix, et `check` recalcule avec cette origine.

Conséquences.
- Une échelle de 64 à 160 bits mélange deux origines. Le README le signale.
- L'instance de la version 1 reste reproductible avec `--origine algo1`.
- Les quatre couples (p, n) de l'annexe A sont inscrits dans le script. `check` ne leur fait pas confiance : il vérifie p = P(u), la primalité, n·G = O et le degré de plongement.

## ADR-0003 : `verify` recalcule l'instance avant de tester k (2026-12-06)

Contexte. `verify` lit p, G et Q dans le fichier JSON. Un fichier modifié ferait accepter un k qui ne résout pas le challenge.

Décision. `verify` refait le recalcul complet de `check` et s'arrête avec le code 2 si le fichier n'est pas conforme. Coût : moins d'une seconde.

Codes de sortie. 0 : solution valide ou instance conforme. 1 : solution invalide ou instance non conforme. 2 : erreur d'usage ou fichier d'instance refusé. 3 : autotest Keccak en échec.

## ADR-0004 : instance de 192 bits, même procédure, même message (2026-12-06)

Contexte. Un second challenge est demandé, à 192 bits. L'annexe A contient une courbe de 192 bits et l'outil la gère déjà (ADR-0002).

Décision.
- L'instance BN192 utilise la courbe de 192 bits de l'annexe A, sans modification, avec la règle de G et le hachage vers la courbe de BN160.
- Le message reste `thisistheend`.
- L'outil n'est pas modifié. Le JSON porte `version_outil` 2.0.0.

Raisons.
- L'organisateur n'a aucun choix nouveau : courbe publiée, même procédure, même chaîne.
- Les deux cibles sont dans des groupes d'ordres premiers différents, sur des corps différents (x₀ est h réduit modulo deux premiers différents). Une solution de l'une ne dit rien de l'autre.
- L'Algorithme 1 exécuté à la lettre pour 192 bits donne u = −96628818143676, b = 23 et un ordre au bas de la plage. Les raisons de l'ADR-0001 valent ici.

Conséquences.
- À 192 bits, les estimations placent TNFS dans F_{p¹²} (2^85 à 2^91) sous rho (2^94,5). BN192 est la première taille de l'annexe A où la voie du couplage est attendue comme la moins chère. `bn192/COST.md` le dit et rappelle que les unités diffèrent.

## ADR-0005 : un dossier par challenge, README court (2026-12-06)

Contexte. La version 2.1.0 ajoutait BN192 dans un `BN192.md` à la racine, à côté d'un README resté celui de BN160. Demande : les deux challenges décrits brièvement dans le README, la provenance des paramètres (nothing up my sleeve) dans des fichiers en lien, rangés dans des sous-répertoires et navigables depuis le README.

Décision.
- Un dossier par challenge : `bn160/` et `bn192/`. Chacun contient l'instance JSON, `NOTHING-UP-MY-SLEEVE.md` et `COST.md`.
- Le README ne garde par challenge que p, n, Q, le coût en une ligne et les liens. Il porte aussi les commandes `check` et `verify`.
- L'estimation de coût sort elle aussi du README, vers `COST.md` : elle est plus longue que la provenance, et le README doit rester court.
- Chaque fichier d'un dossier commence par une ligne de liens : README, instance, autre fichier du dossier, fichier homologue de l'autre challenge.
- Le dossier `instances/` est supprimé.

Conséquences.
- Le chemin de l'instance BN160 change. Les commandes `check` et `verify` prennent le nouveau chemin. Le contenu du JSON ne change pas.
- Ajouter une taille revient à ajouter un dossier.
- Le dépôt garde le nom ChallengeBN160 et contient deux challenges.
- La 2.1.0 est retirée (voir `VERSION.md`).
