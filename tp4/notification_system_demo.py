import json
import time
from enum import Enum


class EventType(Enum):
    """Types d'événements du système"""

    USER_JOIN = "user_join"
    USER_LEAVE = "user_leave"
    MESSAGE = "message"
    SYSTEM = "system"
    ERROR = "error"
    PRIVATE_MESSAGE = "private_message"  # B.2-E1 : Nouveau type d'événement


class Notification:
    """Représente une notification structurée"""

    def __init__(
        self, event_type, data, sender=None, priority="MEDIUM"
    ):  # B.2-E3 : Paramètre priority
        self.event_type = event_type
        self.data = data
        self.sender = sender
        self.timestamp = time.time()
        self.priority = (
            priority  # B.2-E3 : Attribut de priorité ("HIGH", "MEDIUM", "LOW")
        )

    def to_json(self):
        """Convertit la notification en JSON"""
        return json.dumps(
            {
                "type": self.event_type.value,
                "data": self.data,
                "sender": self.sender,
                "timestamp": self.timestamp,
                "priority": self.priority,  # B.2-E3 : Ajout dans le JSON
            }
        )

    @staticmethod
    def from_json(json_str):
        """Crée une notification depuis JSON"""
        obj = json.loads(json_str)
        return Notification(
            EventType(obj["type"]),
            obj["data"],
            obj.get("sender"),
            obj.get("priority", "MEDIUM"),
        )

    def format_for_display(self):
        """Formate la notification pour l'affichage terminal avec gestion de la priorité (B.2-E3)"""
        time_str = time.strftime("%H:%M:%S", time.localtime(self.timestamp))

        # B.2-E3 : Préfixe d'affichage selon la priorité
        if self.priority == "HIGH":
            priority_icon = "🔥 [URGENT]"
        elif self.priority == "LOW":
            priority_icon = "☕ [INFO]"
        else:
            priority_icon = "📌 [NORMAL]"

        if self.event_type == EventType.USER_JOIN:
            base_msg = f"🔔 {self.data['username']} a rejoint le chat"
        elif self.event_type == EventType.USER_LEAVE:
            base_msg = f"❌ {self.data['username']} a quitté le chat"
        elif self.event_type == EventType.MESSAGE:
            base_msg = f"💬 {self.sender}: {self.data['content']}"
        elif (
            self.event_type == EventType.PRIVATE_MESSAGE
        ):  # B.2-E1 : Affichage du message privé
            base_msg = f"🔒 [MP] {self.sender} -> {self.data.get('recipient')}: {self.data['content']}"
        elif self.event_type == EventType.SYSTEM:
            base_msg = f"⚙️ SYSTÈME: {self.data['message']}"
        elif self.event_type == EventType.ERROR:
            base_msg = f"⚠️ ERREUR: {self.data['error']}"
        else:
            base_msg = f"{self.data}"

        return f"[{time_str}] {priority_icon} {base_msg}"


class NotificationManager:
    """Gestionnaire de notifications avec support publish-subscribe"""

    def __init__(self):
        # Subscriptions: {EventType: [sockets]}
        self.subscriptions = {event_type: [] for event_type in EventType}
        # Historique des notifications
        self.history = []
        self.max_history = 100

    def subscribe(self, socket_obj, event_types=None):
        """
        Abonne une socket à certains types d'événements.

        Args:
            socket_obj: La socket à abonner
            event_types: Liste de EventType, ou None pour tous
        """
        if event_types is None:
            event_types = list(EventType)

        for event_type in event_types:
            if socket_obj not in self.subscriptions[event_type]:
                self.subscriptions[event_type].append(socket_obj)

        print(f"[NOTIF] Socket abonnée à {len(event_types)} types d'événements")

    def unsubscribe(self, socket_obj, event_types=None):
        """Désabonne une socket de certains types d'événements"""
        if event_types is None:
            event_types = list(EventType)

        for event_type in event_types:
            if socket_obj in self.subscriptions[event_type]:
                self.subscriptions[event_type].remove(socket_obj)

    def get_active_subscribers(self):  # B.2-E2 : Méthode demandée
        """Retourne le nombre d'abonnés par type d'événement"""
        return {
            event_type.value: len(subscribers)
            for event_type, subscribers in self.subscriptions.items()
        }

    def publish(self, notification, exclude_sender=True):
        """
        Publie une notification à tous les abonnés.

        Args:
            notification: Objet Notification
            exclude_sender: Si True, n'envoie pas à l'émetteur
        """
        # Ajouter à l'historique
        self.history.append(notification)
        if len(self.history) > self.max_history:
            self.history.pop(0)

        # Récupérer les abonnés pour ce type d'événement
        subscribers = self.subscriptions[notification.event_type]

        # Envoyer à chaque abonné
        sent_count = 0
        for socket_obj in subscribers:
            # Exclure l'émetteur si demandé
            if exclude_sender and hasattr(socket_obj, "username"):
                if socket_obj.username == notification.sender:
                    continue

            try:
                print(f"  → Envoi à {getattr(socket_obj, 'username', 'unknown')}")
                sent_count += 1
            except Exception as e:
                print(f"  ✗ Erreur d'envoi à {socket_obj}: {e}")

        print(
            f"[NOTIF] {notification.event_type.value} envoyée à {sent_count} destinataires"
        )
        return sent_count

    def get_history(self, count=10, event_type=None):
        """Récupère les dernières notifications de l'historique"""
        history = self.history

        # Filtrer par type si demandé
        if event_type:
            history = [n for n in history if n.event_type == event_type]

        # Retourner les N dernières
        return history[-count:]


# =============== DÉMONSTRATION ===============


def demo_notification_system():
    """Démonstration du système de notifications"""

    print("=" * 70)
    print("DÉMONSTRATION : Système de Notifications (Exercices B.2)")
    print("=" * 70)
    print()

    # Créer le gestionnaire
    manager = NotificationManager()

    # Simuler des clients
    class FakeClient:
        def __init__(self, username):
            self.username = username

        def __repr__(self):
            return f"Client({self.username})"

    client_amine = FakeClient("Amine")
    client_samy = FakeClient("Samy")
    client_rym = FakeClient("Rym")

    # Test 1 : Abonnements
    print("Test 1 : Abonnement aux événements")
    print("-" * 70)

    manager.subscribe(client_amine)
    manager.subscribe(
        client_samy, [EventType.MESSAGE, EventType.USER_JOIN, EventType.PRIVATE_MESSAGE]
    )
    manager.subscribe(client_rym, [EventType.MESSAGE, EventType.PRIVATE_MESSAGE])
    print()

    # Test 1.bis : Test de get_active_subscribers (B.2-E2)
    print("Test 1.bis : Nombre d'abonnés par type d'événement (B.2-E2)")
    print("-" * 70)
    sub_counts = manager.get_active_subscribers()
    for ev, count in sub_counts.items():
        print(f"  - {ev} : {count} abonné(s)")
    print()

    # Test 2 : Notification d'arrivée (Priorité MEDIUM)
    print("Test 2 : Notification d'arrivée d'utilisateur")
    print("-" * 70)
    notif = Notification(
        EventType.USER_JOIN,
        {"username": "Amine", "address": "192.168.1.10"},
        sender="SYSTEM",
        priority="MEDIUM",
    )
    print(f"📢 Notification: {notif.format_for_display()}")
    manager.publish(notif, exclude_sender=False)
    print()

    # Test 3 : Message privé (B.2-E1 & Priorité HIGH)
    print("Test 3 : Envoi d'un message privé (B.2-E1) avec priorité HIGH (B.2-E3)")
    print("-" * 70)
    notif_priv = Notification(
        EventType.PRIVATE_MESSAGE,
        {"recipient": "Samy", "content": "Salut Samy, c’est secret !"},
        sender="Amine",
        priority="HIGH",
    )
    print(f"📢 Notification: {notif_priv.format_for_display()}")
    manager.publish(notif_priv, exclude_sender=True)
    print()

    # Test 4 : Notification de départ
    print("Test 4 : Notification de départ")
    print("-" * 70)
    notif = Notification(
        EventType.USER_LEAVE,
        {"username": "Samy", "reason": "Déconnexion volontaire"},
        sender="SYSTEM",
        priority="LOW",
    )
    print(f"📢 Notification: {notif.format_for_display()}")
    manager.publish(notif, exclude_sender=False)
    print()

    # Test 5 : Historique
    print("Test 5 : Consultation de l'historique")
    print("-" * 70)
    history = manager.get_history(count=5)
    print(f"📜 Dernières {len(history)} notifications:")
    for n in history:
        print(f"  {n.format_for_display()}")
    print()

    print("=" * 70)
    print("FIN DE LA DÉMONSTRATION")
    print("=" * 70)


if __name__ == "__main__":
    demo_notification_system()
