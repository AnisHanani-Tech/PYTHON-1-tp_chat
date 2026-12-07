"""
TP4 - Partie 1 - B.6.4 : Consensus distribué (vote majoritaire)
IFAG - Licence Informatique LMI3 - Module Systèmes Distribués

Fichier : consensus_demo.py
Exécution : python3 consensus_demo.py

Ce fichier contient :
    - l'énumération Vote            : YES / NO / ABSTAIN
    - la classe Node                : un nœud du système (peut tomber en panne)
    - la classe ConsensusManager    : collecte les votes et décide à la majorité
    - demo_consensus()              : cinq nœuds et trois scénarios
          1. tous les nœuds sont opérationnels
          2. un nœud tombe en panne
          3. la majorité des nœuds est en panne (aucun consensus possible)

Règle de décision (quorum) :
    Une décision n'est prise que si plus de 50 % de TOUS les nœuds du système
    (vivants ou non) votent dans le même sens. Avec 5 nœuds, il faut donc au
    moins 3 voix identiques. Si trop de nœuds sont en panne, ce quorum ne peut
    plus être atteint : le système préfère ne pas décider plutôt que de décider
    à une minorité (cohérence avant disponibilité).

Les votes sont tirés au hasard : les résultats varient d'une exécution à l'autre.
"""

from enum import Enum
import random


class Vote(Enum):
    """Vote pour une proposition"""
    YES = "yes"
    NO = "no"
    ABSTAIN = "abstain"


class Node:
    """Représente un nœud dans le système de consensus"""

    def __init__(self, node_id: int):
        self.id = node_id
        self.is_alive = True

    def vote(self, proposal) -> Vote:
        """Vote sur une proposition"""
        if not self.is_alive:
            return Vote.ABSTAIN

        # Simulation : vote aléatoire (dans un vrai système, logique métier)
        choice = random.choice([Vote.YES, Vote.NO])
        print(f"[Node {self.id}] Vote: {choice.value}")
        return choice

    def crash(self):
        """Simuler un crash"""
        print(f"[Node {self.id}] ❌ CRASH")
        self.is_alive = False


class ConsensusManager:
    """Gestionnaire de consensus par vote majoritaire"""

    def __init__(self, nodes):
        self.nodes = nodes

    def propose(self, proposal):
        """
        Propose une décision et collecte les votes.

        Returns:
            tuple: (decision, votes)
                decision : True (acceptée), False (rejetée) ou None (pas de consensus)
                votes    : dict {Vote: nombre de voix}
        """
        print(f"\n📋 Proposition : {proposal}")
        print(f"Nombre de nœuds : {len(self.nodes)}")
        print(f"Nœuds vivants : {sum(1 for n in self.nodes if n.is_alive)}")
        print()

        votes = {
            Vote.YES: 0,
            Vote.NO: 0,
            Vote.ABSTAIN: 0
        }

        # Collecter les votes
        for node in self.nodes:
            vote = node.vote(proposal)
            votes[vote] += 1

        print()
        print("Résultats des votes:")
        print(f"  YES: {votes[Vote.YES]}")
        print(f"  NO: {votes[Vote.NO]}")
        print(f"  ABSTAIN: {votes[Vote.ABSTAIN]}")
        print()

        # Décision : majorité stricte (> 50 %) de TOUS les nœuds du système
        total_nodes = len(self.nodes)
        majority_needed = (total_nodes // 2) + 1

        print(f"Majorité requise : {majority_needed}/{total_nodes} nœuds")

        if votes[Vote.YES] >= majority_needed:
            print("✅ Proposition ACCEPTÉE")
            return True, votes
        elif votes[Vote.NO] >= majority_needed:
            print("❌ Proposition REJETÉE")
            return False, votes
        else:
            print("⚠️ PAS DE CONSENSUS (majorité non atteinte : égalité ou trop de pannes)")
            return None, votes


def demo_consensus():
    """Démonstration du consensus distribué"""

    print("=" * 70)
    print("DÉMONSTRATION : Consensus Distribué (Vote Majoritaire)")
    print("=" * 70)
    print()

    # Créer 5 nœuds
    nodes = [Node(i) for i in range(1, 6)]
    manager = ConsensusManager(nodes)

    # Scénario 1 : Tous les nœuds fonctionnent
    print("=" * 70)
    print("SCÉNARIO 1 : Tous les nœuds sont opérationnels")
    print("=" * 70)

    decision, votes = manager.propose("Ajouter un nouvel utilisateur")
    print()

    # Scénario 2 : Un nœud tombe en panne
    print("=" * 70)
    print("SCÉNARIO 2 : Un nœud tombe en panne")
    print("=" * 70)
    print()

    nodes[2].crash()
    print()

    decision, votes = manager.propose("Supprimer un fichier")
    print()

    # Scénario 3 : Majorité de nœuds tombent
    print("=" * 70)
    print("SCÉNARIO 3 : Majorité de nœuds en panne (pas de consensus possible)")
    print("=" * 70)
    print()

    nodes[0].crash()
    nodes[1].crash()
    print()

    decision, votes = manager.propose("Mise à jour critique")
    print()

    print("=" * 70)
    print("CONCEPTS CLÉS")
    print("=" * 70)
    print()
    print("1. Consensus = Accord entre plusieurs parties")
    print("2. Majorité simple : > 50% des nœuds du système")
    print("3. Tolérance aux pannes : fonctionne si < 50% de pannes")
    print("4. Raft et Paxos sont des algorithmes plus sophistiqués")
    print("5. Essentiel pour bases de données distribuées (MongoDB, etc.)")
    print("6. Trade-off : cohérence vs disponibilité vs tolérance aux pannes (CAP)")
    print()


if __name__ == "__main__":
    demo_consensus()
