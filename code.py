from itertools import combinations


class ArgumentationFramework:

    def __init__(self):
        # ensemble des arguments du graphe
        self.arguments = set()
        # ensemble des attaques, chaque attaque est un tuple (attaquant, cible)
        self.attacks = set()

    def add_argument(self, a):
        self.arguments.add(a)

    def add_attack(self, attacker, target):
        self.attacks.add((attacker, target))

    def attackers_of(self, arg):
        # retourne tous les arguments qui attaquent arg
        return {a for (a, b) in self.attacks if b == arg}

    def attacked_by(self, arg):
        # retourne tous les arguments que arg attaque
        return {b for (a, b) in self.attacks if a == arg}

    def is_conflict_free(self, S):
        # un ensemble est conflict-free si aucun de ses membres n'attaque un autre membre
        for (a, b) in self.attacks:
            if a in S and b in S:
                return False
        return True

    def defends(self, S, arg):
        # S défend arg si pour chaque attaquant de arg, S contre-attaque cet attaquant
        for attacker in self.attackers_of(arg):
            if not any((s, attacker) in self.attacks for s in S):
                return False
        return True

    def is_admissible(self, S):
        # S est admissible si conflict-free et défend chacun de ses membres
        if not self.is_conflict_free(S):
            return False
        for arg in S:
            if not self.defends(S, arg):
                return False
        return True

    def is_complete(self, S):
        # S est complet si admissible et contient tous les arguments qu'il défend
        if not self.is_admissible(S):
            return False
        for arg in self.arguments:
            if arg not in S and self.defends(S, arg):
                return False
        return True

    def all_subsets(self):
        # génère tous les sous-ensembles possibles de l'ensemble des arguments
        args = list(self.arguments)
        for r in range(len(args) + 1):
            for subset in combinations(args, r):
                yield frozenset(subset)

    def grounded_extension(self):
        # calcul par point fixe : on part de l'ensemble vide
        # et on ajoute à chaque tour les arguments défendus par S
        # on s'arrete quand S ne change plus
        S = frozenset()
        while True:
            new_S = S | frozenset(a for a in self.arguments if self.defends(S, a))
            if new_S == S:
                break
            S = new_S
        return S

    def complete_extensions(self):
        # on teste chaque sous-ensemble et on garde ceux qui sont complets
        result = []
        for S in self.all_subsets():
            if self.is_complete(S):
                result.append(S)
        return result

    def preferred_extensions(self):
        # les extensions préférées sont les extensions complètes maximales
        # c'est à dire celles qu'aucune autre extension complète ne contient strictement
        complete = self.complete_extensions()
        preferred = []
        for ext in complete:
            if not any(ext < other for other in complete):
                preferred.append(ext)
        return preferred

    def is_stable(self, S):
        # S est stable si conflict-free et attaque tout argument qui n'est pas dans S
        if not self.is_conflict_free(S):
            return False
        for arg in self.arguments - S:
            if not any((s, arg) in self.attacks for s in S):
                return False
        return True

    def stable_extensions(self):
        # contrairement a GR/CO/PR, une extension stable n'existe pas
        # toujours : un argument qui s'attaque lui-meme et que rien
        # d'autre n'attaque ne peut jamais etre "attaque par S" ni
        # inclus dans un ensemble conflict-free, donc aucun ensemble
        # ne peut satisfaire la condition stable.
        result = []
        for S in self.all_subsets():
            if self.is_stable(S):
                result.append(S)
        return result

    def display_results(self):
        print("\n Résultats ")

        ge = self.grounded_extension()
        print(f"Extension GR semantics : {{{', '.join(sorted(ge)) if ge else ''}}}")

        co = self.complete_extensions()
        for ext in sorted(co, key=lambda s: (len(s), sorted(s))):
            print(f"Extension CO semantics : {{{', '.join(sorted(ext)) if ext else ''}}}")

        pr = self.preferred_extensions()
        for ext in sorted(pr, key=lambda s: (len(s), sorted(s))):
            print(f"Extension PR semantics : {{{', '.join(sorted(ext)) if ext else ''}}}")

        st = self.stable_extensions()
        if not st:
            print("Extension ST semantics : aucune (pas d'extension stable pour ce framework)")
        else:
            for ext in sorted(st, key=lambda s: (len(s), sorted(s))):
                print(f"Extension ST semantics : {{{', '.join(sorted(ext)) if ext else ''}}}")


def parse_input(text):
    # lit une description du graphe ligne par ligne
    # reconnait arg(x). pour les arguments et att(x,y). pour les attaques
    af = ArgumentationFramework()
    for line in text.strip().splitlines():
        line = line.strip().rstrip(".")
        if line.startswith("arg(") and line.endswith(")"):
            arg = line[4:-1].strip()
            af.add_argument(arg)
        elif line.startswith("att(") and line.endswith(")"):
            inside = line[4:-1]
            parts = inside.split(",")
            if len(parts) == 2:
                af.add_attack(parts[0].strip(), parts[1].strip())
    return af


def exemple_chaine():
    print("\n Exemple : Chaine (a → b → c) ")
    af = ArgumentationFramework()
    for x in ["a", "b", "c"]:
        af.add_argument(x)
    af.add_attack("a", "b")
    af.add_attack("b", "c")
    af.display_results()


def exemple_nixon_diamond():
    print("\n Exemple : Nixon Diamond (alpha ↔ beta) ")
    af = ArgumentationFramework()
    for x in ["alpha", "beta"]:
        af.add_argument(x)
    af.add_attack("alpha", "beta")
    af.add_attack("beta", "alpha")
    af.display_results()


def exemple_nixon_diamond_plus():
    print("\n Exemple : Nixon Diamond + noeud (alpha ↔ beta, beta → gamma)")
    af = ArgumentationFramework()
    for x in ["alpha", "beta", "gamma"]:
        af.add_argument(x)
    af.add_attack("alpha", "beta")
    af.add_attack("beta", "alpha")
    af.add_attack("beta", "gamma")
    af.display_results()


def exemple_cycle_impair():
    print("\n Exemple : Cycle impair (alpha → beta → gamma → alpha)")
    af = ArgumentationFramework()
    for x in ["alpha", "beta", "gamma"]:
        af.add_argument(x)
    af.add_attack("alpha", "beta")
    af.add_attack("beta", "gamma")
    af.add_attack("gamma", "alpha")
    af.display_results()


def exemple_floating_argument():
    print("\n Exemple : Floating argument ")
    af = ArgumentationFramework()
    for x in ["alpha", "beta", "gamma", "delta"]:
        af.add_argument(x)
    af.add_attack("alpha", "beta")
    af.add_attack("beta", "alpha")
    af.add_attack("alpha", "gamma")
    af.add_attack("beta", "gamma")
    af.add_attack("gamma", "delta")
    af.display_results()


def mode_interactif():
    print(" Mode interactif ")
    print("Entrez votre graphe (arg(x). / att(x,y).)")
    print("Tapez 'fin' pour terminer.\n")

    lines = []
    while True:
        line = input("> ")
        if line.strip().lower() == "fin":
            break
        lines.append(line)

    af = parse_input("\n".join(lines))

    if not af.arguments:
        print("Aucun argument trouvé.")
        return

    print(f"\n Arguments : {sorted(af.arguments)}")
    print(f"Attaques  : {sorted(af.attacks)}")
    af.display_results()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--exemples":
        exemple_chaine()
        exemple_nixon_diamond()
        exemple_nixon_diamond_plus()
        exemple_cycle_impair()
        exemple_floating_argument()
    else:
        mode_interactif()
