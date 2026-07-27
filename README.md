# Sémantiques d'argumentation de Dung

Implémentation en Python des sémantiques d'argumentation abstraite de Dung (1995) : conflict-free, admissibilité, extensions **grounded**, **complete**, **preferred** et **stable**, avec un parser pour un format de graphe simple (`arg(x).` / `att(x,y).`).

Projet réalisé dans le cadre de la L3 Informatique (parcours Intelligence Artificielle) — Université Côte d'Azur, cours de Serena Villata.

## Ce que ça fait

Un *argumentation framework* (AF) est un graphe orienté : les nœuds sont des arguments, les arêtes sont des relations d'attaque. À partir de ce graphe, plusieurs "sémantiques" définissent quels sous-ensembles d'arguments peuvent être collectivement acceptés :

- **Conflict-free** : aucun argument de l'ensemble n'en attaque un autre
- **Admissible** : conflict-free + défend chacun de ses membres contre toute attaque
- **Grounded (GR)** : la plus petite extension complète, calculée par point fixe
- **Complete (CO)** : admissible et contient tout ce qu'elle défend
- **Preferred (PR)** : extensions complètes maximales (au sens de l'inclusion)
- **Stable (ST)** : conflict-free et attaque tout argument qui n'en fait pas partie

## Un vrai bug trouvé et corrigé : l'argument auto-attaquant

En testant le code avec un argument qui s'attaque lui-même (`att(a,a).`), les sémantiques GR/CO/PR donnent le résultat correct (`∅`), mais **la sémantique stable n'était pas implémentée du tout**. C'est précisément le cas d'école utilisé pour illustrer qu'une extension stable n'existe pas toujours : un argument seul et auto-attaquant ne peut appartenir à aucun ensemble conflict-free, donc `∅` reste le seul candidat — mais `∅` n'attaque pas cet argument resté "dehors", donc `∅` n'est pas stable non plus. **Aucune extension stable n'existe** pour ce framework, contrairement à GR/CO/PR qui existent toujours.

```
$ arg(a). att(a,a).
Extension GR semantics : {}
Extension CO semantics : {}
Extension PR semantics : {}
Extension ST semantics : aucune (pas d'extension stable pour ce framework)
```

Une implémentation naïve de la sémantique stable renvoie souvent `∅` par erreur dans ce cas précis (en oubliant de vérifier que `∅` doit aussi *attaquer* les arguments restés hors de l'ensemble) — d'où l'intérêt de ce cas de test classique.

Vérifié aussi sur les cas de référence (Nixon Diamond, chaîne simple) pour confirmer que l'ajout n'a rien cassé : la sémantique stable coïncide bien avec preferred sur ces exemples symétriques.

## Utilisation

**Mode interactif**
```bash
python code.py
```
Puis entrer le graphe ligne par ligne :
```
arg(a).
arg(b).
att(a,b).
fin
```

**Exemples pré-définis** (chaîne, Nixon Diamond, cycle impair, floating argument...)
```bash
python code.py --exemples
```

## Structure

```
code.py         implémentation complète (AF, sémantiques, parser, exemples, mode interactif)
docs/
  Slides.pptx   support de présentation du projet
```
