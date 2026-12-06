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
