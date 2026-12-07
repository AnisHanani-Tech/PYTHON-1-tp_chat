"""
TP4 - Partie 1 - B.6.2 : Élection de leader (algorithme du Bully)
IFAG - Licence Informatique LMI3 - Module Systèmes Distribués

Fichier : leader_election_demo.py
Exécution : python3 leader_election_demo.py

Ce fichier contient :
    - la classe Process             : un processus du système distribué
    - demo_leader_election()        : trois scénarios
          1. première élection
          2. panne du leader
          3. cascade de pannes (deux pannes aléatoires)

Principe de l'algorithme du Bully :
    1. Chaque processus a un identifiant unique.
    2. Le processus avec le plus grand ID devient leader.
    3. Si un processus détecte que le leader est mort, il lance une élection.
    4. Les processus avec un ID plus grand répondent "Je suis là, tais-toi !"
    5. Si personne ne répond, il devient leader.

Attention : cette version est SIMPLIFIÉE. Les échanges de messages (élection,
réponse, annonce) et les timeouts ne sont pas simulés : le processus initiateur
désigne directement le plus grand ID vivant. Dans un vrai système, la panne
est détectée grâce à des timeouts (voir B.6.3 : heartbeat).
"""

import random
import time


class Process:
    """Représente un processus dans un système distribué"""

    def __init__(self, process_id: int):
        self.id = process_id
        self.is_leader = False
        self.is_alive = True
        self.known_leader = None

    def start_election(self, all_processes):
        """
        Lance une élection (algorithme du Bully simplifié).

        Returns:
            Process: Le nouveau leader
        """
        print(f"[Process {self.id}] Lance une élection")

        # Trouver tous les processus vivants avec ID plus grand
        higher_processes = [
            p for p in all_processes
            if p.id > self.id and p.is_alive
        ]

        if not higher_processes:
            # Aucun processus avec ID plus grand → Je deviens leader
            self.become_leader(all_processes)
            return self
        else:
            # Il y a des processus avec ID plus grand
            print(f"[Process {self.id}] Il y a {len(higher_processes)} "
                  f"processus avec ID plus grand")

            # Le processus avec le plus grand ID devient leader
            new_leader = max(higher_processes, key=lambda p: p.id)
            new_leader.become_leader(all_processes)
            return new_leader

    def become_leader(self, all_processes):
        """Devenir le leader"""
        print(f"[Process {self.id}] Je deviens LEADER!")
        self.is_leader = True

        # Informer tous les autres processus
        for p in all_processes:
            if p.id != self.id and p.is_alive:
                p.acknowledge_leader(self.id)

    def acknowledge_leader(self, leader_id):
        """Reconnaître un nouveau leader"""
        print(f"[Process {self.id}] J'accepte {leader_id} comme leader")
        self.known_leader = leader_id
        self.is_leader = False

    def crash(self):
        """Simuler un crash du processus"""
        print(f"[Process {self.id}] ❌ CRASH!")
        self.is_alive = False
        self.is_leader = False

    def __repr__(self):
        status = "LEADER" if self.is_leader else "follower"
        alive = "alive" if self.is_alive else "DEAD"
        return f"Process({self.id}, {status}, {alive})"


def demo_leader_election():
    """Démonstration de l'élection de leader"""

    print("=" * 70)
    print("DÉMONSTRATION : Élection de Leader (Algorithme du Bully)")
    print("=" * 70)
    print()

    # Créer 5 processus avec des identifiants uniques (volontairement non triés)
    processes = [Process(i) for i in [10, 25, 30, 15, 40]]

    print("Processus initiaux:")
    for p in processes:
        print(f"  {p}")
    print()

    # Scénario 1 : Élection initiale
    print("=" * 70)
    print("SCÉNARIO 1 : Première élection")
    print("=" * 70)
    print()

    initiator = processes[0]  # Process 10 lance l'élection
    leader = initiator.start_election(processes)

    print()
    print(f"✓ Leader élu : Process {leader.id}")
    print()

    # Scénario 2 : Le leader tombe en panne
    print("=" * 70)
    print("SCÉNARIO 2 : Le leader tombe en panne")
    print("=" * 70)
    print()

    print(f"Le leader actuel (Process {leader.id}) tombe en panne...")
    leader.crash()
    print()

    # Un autre processus détecte la panne et lance une élection
    detector = [p for p in processes if p.is_alive][0]
    print(f"Process {detector.id} détecte la panne et lance une élection")
    print()

    new_leader = detector.start_election(processes)

    print()
    print(f"✓ Nouveau leader élu : Process {new_leader.id}")
    print()

    # Scénario 3 : Plusieurs processus tombent
    print("=" * 70)
    print("SCÉNARIO 3 : Cascade de pannes")
    print("=" * 70)
    print()

    # Faire tomber 2 processus aléatoires
    alive_processes = [p for p in processes if p.is_alive]
    for _ in range(2):
        if alive_processes:
            victim = random.choice(alive_processes)
            victim.crash()
            alive_processes.remove(victim)

    print()
    print("État après les pannes:")
    for p in processes:
        print(f"  {p}")
    print()

    # Nouvelle élection
    survivors = [p for p in processes if p.is_alive]
    if survivors:
        initiator = survivors[0]
        final_leader = initiator.start_election(processes)
        print()
        print(f"✓ Leader final : Process {final_leader.id}")
    else:
        print("❌ Tous les processus sont morts!")

    print()
    print("=" * 70)
    print("CONCEPTS CLÉS")
    print("=" * 70)
    print()
    print("1. Un leader est nécessaire pour coordonner les actions")
    print("2. L'algorithme du Bully choisit toujours le plus grand ID")
    print("3. Si le leader tombe, une nouvelle élection est lancée")
    print("4. Tous les processus doivent accepter le résultat")
    print("5. Dans un vrai système : timeout pour détecter les pannes")
    print()


if __name__ == "__main__":
    demo_leader_election()
