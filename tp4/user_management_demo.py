import socket
import time
import json


class User:
    """Représente un utilisateur connecté au système"""

    def __init__(self, socket_obj, username, address, role="user"):
        self.socket = socket_obj
        self.username = username
        self.address = address
        self.connected_at = time.time()
        self.last_activity = time.time()
        self.message_count = 0
        self.role = role  # B.1-E3

    def update_activity(self):
        """Met à jour le timestamp de dernière activité"""
        self.last_activity = time.time()

    def increment_messages(self):
        """Incrémente le compteur de messages"""
        self.message_count += 1

    def get_session_duration(self):
        """Retourne la durée de la session en secondes"""
        return time.time() - self.connected_at

    def is_active(self, timeout=300):  # B.1-E1
        """Retourne True si l'utilisateur a été actif dans les dernières minutes (défaut: 300s)"""
        return (time.time() - self.last_activity) <= timeout

    def to_dict(self):
        """Sérialise l'utilisateur en dictionnaire"""
        return {
            "username": self.username,
            "address": f"{self.address[0]}:{self.address[1]}",
            "connected_at": self.connected_at,
            "message_count": self.message_count,
            "session_duration": self.get_session_duration(),
            "role": self.role,
        }

    def __repr__(self):
        return f"User({self.username}, {self.address}, role={self.role}, messages={self.message_count})"


class UserManager:
    """Gestionnaire centralisé des utilisateurs"""

    def __init__(self):
        self.users_by_socket = {}  # {socket: User}
        self.users_by_name = {}  # {username: User}
        self.banned_users = set()  # B.1-E2 : Ensemble des noms d'utilisateurs bnis

    def ban_user(self, username):  # B.1-E2
        """Empêche un nom d'utilisateur de se reconnecter"""
        self.banned_users.add(username)
        # Si l'utilisateur est actuellement connecté, on peut optionnellement le déconnecter
        user = self.get_user_by_name(username)
        if user:
            self.unregister_user(user.socket)

    def register_user(self, socket_obj, username, address, role="user"):
        """
        Enregistre un nouvel utilisateur.

        Returns:
            tuple: (success: bool, message: str, user: User or None)
        """
        # B.1-E2 : Vérifier si l'utilisateur est banni
        if username in self.banned_users:
            return False, f"Le nom d'utilisateur '{username}' est banni", None

        # Validation du nom d'utilisateur
        if not username or len(username.strip()) == 0:
            return False, "Le nom d'utilisateur ne peut pas être vide", None

        username = username.strip()

        if len(username) < 3:
            return (
                False,
                "Le nom d'utilisateur doit contenir au moins 3 caractères",
                None,
            )

        if len(username) > 20:
            return (
                False,
                "Le nom d'utilisateur ne peut pas dépasser 20 caractères",
                None,
            )

        # Vérifier si le nom est déjà pris
        if username in self.users_by_name:
            return False, f"Le nom '{username}' est déjà utilisé", None

        # Vérifier si cette socket est déjà enregistrée
        if socket_obj in self.users_by_socket:
            return False, "Cette connexion est déjà enregistrée", None

        # Créer l'utilisateur (avec son rôle B.1-E3)
        user = User(socket_obj, username, address, role=role)

        # Enregistrer dans les deux dictionnaires
        self.users_by_socket[socket_obj] = user
        self.users_by_name[username] = user

        return True, f"Utilisateur '{username}' enregistré avec succès", user

    def unregister_user(self, socket_obj):
        """
        Désenregistre un utilisateur.

        Returns:
            User or None: L'utilisateur désenregistré, ou None si non trouvé
        """
        if socket_obj not in self.users_by_socket:
            return None

        user = self.users_by_socket[socket_obj]

        # Retirer des deux dictionnaires
        del self.users_by_socket[socket_obj]
        del self.users_by_name[user.username]

        return user

    def get_user_by_socket(self, socket_obj):
        """Récupère un utilisateur par sa socket"""
        return self.users_by_socket.get(socket_obj)

    def get_user_by_name(self, username):
        """Récupère un utilisateur par son nom"""
        return self.users_by_name.get(username)

    def get_all_users(self):
        """Retourne la liste de tous les utilisateurs"""
        return list(self.users_by_socket.values())

    def get_user_count(self):
        """Retourne le nombre d'utilisateurs connectés"""
        return len(self.users_by_socket)

    def get_users_summary(self):
        """Retourne un résumé de tous les utilisateurs"""
        return [user.to_dict() for user in self.users_by_socket.values()]


# =============== DÉMONSTRATION ===============


def demo_user_management():
    """Démonstration du système de gestion des utilisateurs"""

    print("=" * 60)
    print("DÉMONSTRATION : Gestion des Utilisateurs")
    print("=" * 60)
    print()

    # Créer le gestionnaire
    manager = UserManager()

    # Simuler des sockets (en réalité ce seraient de vraies sockets)
    class FakeSocket:
        def __init__(self, id):
            self.id = id

        def __repr__(self):
            return f"Socket-{self.id}"

    socket1 = FakeSocket(1)
    socket2 = FakeSocket(2)
    socket3 = FakeSocket(3)
    socket4 = FakeSocket(4)

    # Test 1 : Enregistrement valide (avec rôle B.1-E3)
    print("Test 1 : Enregistrement d'utilisateurs valides")
    print("-" * 60)

    success, msg, user = manager.register_user(
        socket1, "Amine", ("192.168.1.10", 54321), role="admin"
    )
    print(f"✓ Enregistrement 'Amine' (admin) : {msg}")

    success, msg, user = manager.register_user(
        socket2, "Samy", ("192.168.1.11", 54322), role="moderator"
    )
    print(f"✓ Enregistrement 'Samy' (moderator) : {msg}")

    print(f"\n📊 Utilisateurs connectés : {manager.get_user_count()}")
    print()

    # Test 2 : Tentatives invalides
    print("Test 2 : Tentatives d'enregistrement invalides")
    print("-" * 60)

    success, msg, user = manager.register_user(
        socket3, "Amine", ("192.168.1.12", 54323)
    )
    print(f"✗ Nom dupliqué : {msg}")

    success, msg, user = manager.register_user(socket3, "A", ("192.168.1.12", 54323))
    print(f"✗ Nom trop court : {msg}")

    success, msg, user = manager.register_user(socket3, "", ("192.168.1.12", 54323))
    print(f"✗ Nom vide : {msg}")
    print()

    # Test 3 : Récupération d'utilisateurs
    print("Test 3 : Récupération d'utilisateurs")
    print("-" * 60)

    user = manager.get_user_by_socket(socket1)
    print(f"✓ Par socket : {user}")

    user = manager.get_user_by_name("Samy")
    print(f"✓ Par nom : {user}")
    print()

    # Test 4 : Activité utilisateur et is_active (B.1-E1)
    print("Test 4 : Suivi de l'activité et is_active")
    print("-" * 60)

    user_amine = manager.get_user_by_name("Amine")
    user_amine.increment_messages()
    user_amine.increment_messages()
    user_amine.increment_messages()

    print(f"✓ Messages de Amine : {user_amine.message_count}")
    print(f"✓ Durée de session : {user_amine.get_session_duration():.2f}s")
    print(f"✓ Est actif (timeout 300s) : {user_amine.is_active(300)}")
    print()

    # Test 5 : Résumé de tous les utilisateurs (incluant le rôle)
    print("Test 5 : Résumé de tous les utilisateurs (format JSON)")
    print("-" * 60)

    summary = manager.get_users_summary()
    print(json.dumps(summary, indent=2))
    print()

    # Test 6 : Test du bannissement (B.1-E2) et Désenregistrement
    print("Test 6 : Bannissement et Déconnexion d'un utilisateur")
    print("-" * 60)

    manager.ban_user("Samy")
    print("✓ Utilisateur 'Samy' banni.")

    # Tentative de reconnexion de Samy avec une nouvelle socket
    success, msg, user = manager.register_user(socket4, "Samy", ("192.168.1.13", 54324))
    print(f"✗ Tentative de reconnexion d'un banni : {msg}")

    removed_user = manager.unregister_user(socket1)
    if removed_user:
        print(f"✓ Utilisateur déconnecté : {removed_user.username}")
        print(f"  - Session duration: {removed_user.get_session_duration():.2f}s")
        print(f"  - Messages sent: {removed_user.message_count}")
        print(f"  - Role: {removed_user.role}")

    print(f"\n📊 Utilisateurs restants : {manager.get_user_count()}")
    print()

    print("=" * 60)
    print("FIN DE LA DÉMONSTRATION")
    print("=" * 60)


if __name__ == "__main__":
    demo_user_management()
