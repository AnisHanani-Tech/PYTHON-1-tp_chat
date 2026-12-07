"""
TP4 - Partie 1 - B.6.1 : Horloge logique de Lamport
IFAG - Licence Informatique LMI3 - Module Systèmes Distribués

Fichier : lamport_clock_demo.py
Exécution : python3 lamport_clock_demo.py

Ce fichier contient :
    - la classe LamportClock        : horloge logique d'un processus
    - la classe TimestampedMessage  : message portant un temps logique
    - demo_lamport_clock()          : scénario en sept étapes avec trois
                                      processus A, B et C

Règles de Lamport :
    1. Chaque processus maintient un compteur logique.
    2. Avant un événement local : incrémenter le compteur.
    3. Lors d'un envoi de message : inclure le compteur actuel.
    4. À la réception : compteur = max(compteur_local, compteur_reçu) + 1
"""

import time


class LamportClock:
    """Implémentation d'une horloge logique de Lamport"""

    def __init__(self):
        self.time = 0

    def increment(self) -> int:
        """Incrémente l'horloge pour un événement local"""
        self.time += 1
        return self.time

    def update(self, received_time: int) -> int:
        """
        Met à jour l'horloge lors de la réception d'un message.

        Args:
            received_time: Temps logique reçu dans le message

        Returns:
            Nouveau temps logique local
        """
        self.time = max(self.time, received_time) + 1
        return self.time

    def get_time(self) -> int:
        """Retourne le temps logique actuel"""
        return self.time

    def __repr__(self):
        return f"LamportClock(time={self.time})"


class TimestampedMessage:
    """Message avec timestamp logique"""

    def __init__(self, sender: str, content: str, logical_time: int):
        self.sender = sender
        self.content = content
        self.logical_time = logical_time
        self.physical_time = time.time()

    def __repr__(self):
        return f"[L:{self.logical_time}] {self.sender}: {self.content}"

    def __lt__(self, other):
        """Permet de trier les messages par temps logique"""
        return self.logical_time < other.logical_time


def demo_lamport_clock():
    """Démonstration de l'horloge de Lamport"""

    print("=" * 70)
    print("DÉMONSTRATION : Horloge Logique de Lamport")
    print("=" * 70)
    print()

    # Créer des horloges pour 3 processus
    clock_A = LamportClock()
    clock_B = LamportClock()
    clock_C = LamportClock()

    messages = []

    print("Simulation d'événements distribués:")
    print("-" * 70)
    print()

    # Événement 1 : A envoie un message
    print("1. Processus A : Événement local (envoi message)")
    time_A = clock_A.increment()
    print(f"   Clock A: {clock_A}")
    msg1 = TimestampedMessage("A", "Bonjour", time_A)
    messages.append(msg1)
    print(f"   → Message envoyé: {msg1}")
    print()

    # Événement 2 : B fait un événement local
    print("2. Processus B : Événement local")
    clock_B.increment()
    print(f"   Clock B: {clock_B}")
    print()

    # Événement 3 : B reçoit le message de A
    print(f"3. Processus B : Reçoit le message de A (time={time_A})")
    before = clock_B.get_time()
    time_B = clock_B.update(time_A)
    print(f"   Clock B avant: {before}")
    print(f"   Clock B après: {clock_B} = max({before}, {time_A}) + 1")
    print()

    # Événement 4 : B envoie un message
    print("4. Processus B : Envoie un message")
    time_B = clock_B.increment()
    print(f"   Clock B: {clock_B}")
    msg2 = TimestampedMessage("B", "Salut!", time_B)
    messages.append(msg2)
    print(f"   → Message envoyé: {msg2}")
    print()

    # Événement 5 : C fait deux événements locaux
    print("5. Processus C : Deux événements locaux")
    clock_C.increment()
    print(f"   Clock C: {clock_C}")
    clock_C.increment()
    print(f"   Clock C: {clock_C}")
    print()

    # Événement 6 : C reçoit le message de B
    print(f"6. Processus C : Reçoit le message de B (time={time_B})")
    before = clock_C.get_time()
    time_C = clock_C.update(time_B)
    print(f"   Clock C avant: {before}")
    print(f"   Clock C après: {clock_C} = max({before}, {time_B}) + 1")
    print()

    # Événement 7 : A et C envoient des messages simultanément
    print("7. A et C envoient des messages 'simultanément'")
    time_A = clock_A.increment()
    msg3 = TimestampedMessage("A", "Comment ça va?", time_A)
    messages.append(msg3)
    print(f"   A envoie: {msg3}, Clock A: {clock_A}")

    time_C = clock_C.increment()
    msg4 = TimestampedMessage("C", "Ça va bien!", time_C)
    messages.append(msg4)
    print(f"   C envoie: {msg4}, Clock C: {clock_C}")
    print()

    # Tri des messages par ordre logique
    print("=" * 70)
    print("ORDRE DES MESSAGES PAR HORLOGE LOGIQUE")
    print("=" * 70)
    print()

    messages_sorted = sorted(messages)
    for i, msg in enumerate(messages_sorted, 1):
        print(f"{i}. {msg}")

    print()
    print("=" * 70)
    print("CONCEPTS CLÉS")
    print("=" * 70)
    print()
    print("1. L'horloge logique établit un ordre causal partiel")
    print("2. Si A envoie à B, alors time(A) < time(B)")
    print("3. Deux événements concurrents peuvent avoir le même temps logique")
    print("4. Le temps logique n'est PAS le temps réel (physique)")
    print("5. Permet de détecter les causalités dans un système distribué")
    print()


if __name__ == "__main__":
    demo_lamport_clock()
