"""
TP4 - Partie 1 - B.6.3 : Tolérance aux pannes (heartbeat)
IFAG - Licence Informatique LMI3 - Module Systèmes Distribués

Fichier : heartbeat_demo.py
Exécution : python3 heartbeat_demo.py      (durée : environ 16 secondes)

Ce fichier contient :
    - la classe HeartbeatMonitor            : moniteur de battements de cœur
          (thread de surveillance, timeout configurable)
    - simulate_client_with_heartbeat()      : simule un client qui envoie des
                                              heartbeats (et peut tomber en panne)
    - demo_heartbeat()                      : trois clients, dont l'un (Client_B)
                                              tombe en panne après 8 secondes

Principe : chaque client envoie un signal régulier ("je suis vivant"). Si le
moniteur n'a rien reçu d'un client depuis plus de `timeout` secondes, il le
considère comme mort.
"""

import time
import threading


class HeartbeatMonitor:
    """Moniteur de battements de cœur pour détecter les pannes"""

    def __init__(self, timeout=5.0):
        self.timeout = timeout
        self.clients = {}  # {client_id: last_heartbeat_time}
        self.lock = threading.Lock()
        self.running = True

        # Lancer le thread de surveillance
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()

    def register_client(self, client_id):
        """Enregistre un nouveau client"""
        with self.lock:
            self.clients[client_id] = time.time()
            print(f"[HEARTBEAT] Client {client_id} enregistré")

    def receive_heartbeat(self, client_id):
        """Reçoit un heartbeat d'un client"""
        with self.lock:
            if client_id in self.clients:
                self.clients[client_id] = time.time()
                print(f"[HEARTBEAT] ❤️ Reçu de {client_id}")
            else:
                print(f"[HEARTBEAT] ⚠️ Heartbeat de client inconnu: {client_id}")

    def _monitor_loop(self):
        """Boucle de surveillance (thread séparé)"""
        while self.running:
            time.sleep(1)  # Vérifier toutes les secondes

            with self.lock:
                current_time = time.time()
                dead_clients = []

                for client_id, last_beat in self.clients.items():
                    if current_time - last_beat > self.timeout:
                        dead_clients.append(client_id)

                # Retirer les clients morts
                for client_id in dead_clients:
                    print(f"[HEARTBEAT] ❌ Client {client_id} considéré MORT (timeout)")
                    del self.clients[client_id]

    def stop(self):
        """Arrête le moniteur"""
        self.running = False

    def get_alive_clients(self):
        """Retourne la liste des clients vivants"""
        with self.lock:
            return list(self.clients.keys())


def simulate_client_with_heartbeat(client_id, monitor, duration, fail_after=None):
    """Simule un client qui envoie des heartbeats"""
    start_time = time.time()

    while time.time() - start_time < duration:
        # Envoyer un heartbeat
        monitor.receive_heartbeat(client_id)

        # Simuler une panne après un certain temps
        if fail_after and time.time() - start_time > fail_after:
            print(f"[CLIENT {client_id}] 💥 Simulation d'un crash!")
            return

        # Attendre avant le prochain heartbeat
        time.sleep(2)  # Heartbeat toutes les 2 secondes


def demo_heartbeat():
    """Démonstration du mécanisme de heartbeat"""

    print("=" * 70)
    print("DÉMONSTRATION : Heartbeat pour Détection de Pannes")
    print("=" * 70)
    print()

    # Créer le moniteur avec timeout de 5 secondes
    monitor = HeartbeatMonitor(timeout=5.0)

    print("Moniteur démarré (timeout = 5 secondes)")
    print()

    # Enregistrer 3 clients
    monitor.register_client("Client_A")
    monitor.register_client("Client_B")
    monitor.register_client("Client_C")
    print()

    # Lancer des threads simulant les clients
    print("Démarrage des clients...")
    print()

    # Client A : fonctionne normalement pendant 15s
    thread_A = threading.Thread(
        target=simulate_client_with_heartbeat,
        args=("Client_A", monitor, 15)
    )

    # Client B : crash après 8 secondes
    thread_B = threading.Thread(
        target=simulate_client_with_heartbeat,
        args=("Client_B", monitor, 15, 8)
    )

    # Client C : fonctionne normalement pendant 15s
    thread_C = threading.Thread(
        target=simulate_client_with_heartbeat,
        args=("Client_C", monitor, 15)
    )

    thread_A.start()
    thread_B.start()
    thread_C.start()

    # Attendre que tout se termine
    thread_A.join()
    thread_B.join()
    thread_C.join()

    print()
    print("=" * 70)
    print("Simulation terminée")
    print()
    print(f"Clients encore en vie : {monitor.get_alive_clients()}")
    print()

    monitor.stop()

    print("=" * 70)
    print("CONCEPTS CLÉS")
    print("=" * 70)
    print()
    print("1. Heartbeat = Signal régulier prouvant qu'un système est vivant")
    print("2. Timeout = Durée après laquelle on considère un système mort")
    print("3. Permet de détecter rapidement les pannes")
    print("4. Essentiel pour les systèmes à haute disponibilité")
    print("5. Compromis : fréquence vs charge réseau")
    print()


if __name__ == "__main__":
    demo_heartbeat()
