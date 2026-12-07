import threading
import time
import random
from collections import deque

# ============ B.3-E1 & B.3-E2 : File thread-safe avec statistiques ============


class ThreadSafeMessageQueue:
    """File de messages thread-safe (B.3-E1) avec statistiques (B.3-E2)"""

    def __init__(self):
        self.queue = deque()
        self.lock = threading.Lock()
        self.add_count = 0  # B.3-E2 : Compteur d'ajouts
        self.remove_count = 0  # B.3-E2 : Compteur de retraits

    def push(self, message):
        """Ajoute un message dans la file de manière thread-safe"""
        with self.lock:
            self.queue.append(message)
            self.add_count += 1

    def pop(self):
        """Retire un message de la file de manière thread-safe"""
        with self.lock:
            if self.queue:
                self.remove_count += 1
                return self.queue.popleft()
            return None

    def get_statistics(self):  # B.3-E2
        """Retourne le nombre d'ajouts et de retraits protégés par lock"""
        with self.lock:
            return {
                "add_count": self.add_count,
                "remove_count": self.remove_count,
                "current_size": len(self.queue),
            }


# ============ B.3-E3 : Système de Read-Write Lock ============


class ReadWriteLock:
    """Implémente un verrou lecteurs-écrivains (plusieurs lecteurs, un seul écrivain)"""

    def __init__(self):
        self.readers = 0
        self.mutex = threading.Lock()  # Protège le compteur de lecteurs
        self.write_lock = (
            threading.Lock()
        )  # Bloque l'accès aux écrivains (et lecteurs si écrivain actif)

    def acquire_read(self):
        with self.mutex:
            self.readers += 1
            if self.readers == 1:
                self.write_lock.acquire()  # Le premier lecteur bloque les écrivains

    def release_read(self):
        with self.mutex:
            self.readers -= 1
            if self.readers == 0:
                self.write_lock.release()  # Le dernier lecteur libère les écrivains

    def acquire_write(self):
        self.write_lock.acquire()

    def release_write(self):
        self.write_lock.release()


# ============ DÉMONSTRATION GLOBALE ============


def demo_synchronization_exercises():
    print("=" * 70)
    print("DÉMONSTRATION : Exercices B.3 (Queue, Stats, Read-Write Lock)")
    print("=" * 70)
    print()

    # Test B.3-E1 & B.3-E2 : File thread-safe et statistiques
    print("Test 1 : ThreadSafeMessageQueue et get_statistics()")
    print("-" * 70)

    msg_queue = ThreadSafeMessageQueue()

    def producer_worker():
        for i in range(50):
            msg_queue.push(f"Msg-{i}")

    def consumer_worker():
        for i in range(40):
            msg_queue.pop()

    t1 = threading.Thread(target=producer_worker)
    t2 = threading.Thread(target=consumer_worker)

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    stats = msg_queue.get_statistics()
    print(f"✓ Statistiques finales : {stats}")
    print()

    # Test B.3-E3 : Read-Write Lock
    print("Test 2 : Read-Write Lock (Lecteurs / Écrivains)")
    print("-" * 70)

    rw_lock = ReadWriteLock()
    shared_data = ["Donnée initiale"]

    def reader(id):
        rw_lock.acquire_read()
        print(f"  📖 Lecteur {id} lit : {shared_data}")
        time.sleep(0.05)
        rw_lock.release_read()

    def writer(id):
        rw_lock.acquire_write()
        print(f"  ✍️ Écrivain {id} modifie la donnée...")
        shared_data[0] = f"Mise à jour par Écrivain {id}"
        time.sleep(0.05)
        rw_lock.release_write()

    threads = []
    # Lancement de quelques lecteurs et écrivains en concurrence
    for i in range(3):
        threads.append(threading.Thread(target=reader, args=(i,)))
    threads.append(threading.Thread(target=writer, args=(1,)))
    for i in range(3, 6):
        threads.append(threading.Thread(target=reader, args=(i,)))

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print()
    print("=" * 70)
    print("FIN DE LA DÉMONSTRATION")
    print("=" * 70)


if __name__ == "__main__":
    demo_synchronization_exercises()
