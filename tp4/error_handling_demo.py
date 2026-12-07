"""
TP4 - Partie 1 - B.4 : Robustesse et gestion des erreurs
IFAG - Licence Informatique LMI3 - Module Systèmes Distribués

Fichier : error_handling_demo.py
Exécution : python3 error_handling_demo.py

Ce fichier contient :
    - l'énumération ErrorType      : types d'erreurs possibles
    - l'exception ChatError        : erreur structurée (type, message, détails)
    - la classe InputValidator     : validation du nom, des messages et du JSON
    - la classe ConnectionManager  : gestion des connexions (timeouts, retry,
                                     bannissement temporaire)
    - demo_error_handling()        : démonstration en cinq tests
"""

import socket
import time
import json
from enum import Enum


class ErrorType(Enum):
    """Types d'erreurs possibles"""
    NETWORK = "network_error"
    VALIDATION = "validation_error"
    TIMEOUT = "timeout_error"
    PROTOCOL = "protocol_error"
    SYSTEM = "system_error"


class ChatError(Exception):
    """Exception de base pour les erreurs du chat"""

    def __init__(self, error_type, message, details=None):
        self.error_type = error_type
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self):
        return {
            'error_type': self.error_type.value,
            'message': self.message,
            'details': self.details,
            'timestamp': time.time()
        }


class InputValidator:
    """Validateur d'entrées utilisateur"""

    @staticmethod
    def validate_username(username):
        """
        Valide un nom d'utilisateur.

        Raises:
            ChatError: Si le nom est invalide
        """
        if not username or not isinstance(username, str):
            raise ChatError(
                ErrorType.VALIDATION,
                "Le nom d'utilisateur est requis"
            )

        username = username.strip()

        if len(username) == 0:
            raise ChatError(
                ErrorType.VALIDATION,
                "Le nom d'utilisateur ne peut pas être vide"
            )

        if len(username) < 3:
            raise ChatError(
                ErrorType.VALIDATION,
                f"Le nom doit contenir au moins 3 caractères (reçu: {len(username)})",
                {'received_length': len(username)}
            )

        if len(username) > 20:
            raise ChatError(
                ErrorType.VALIDATION,
                f"Le nom ne peut pas dépasser 20 caractères (reçu: {len(username)})",
                {'received_length': len(username)}
            )

        if not username.replace('_', '').replace('-', '').isalnum():
            raise ChatError(
                ErrorType.VALIDATION,
                "Le nom ne peut contenir que des lettres, chiffres, _ et -",
                {'invalid_chars': [c for c in username
                                   if not c.isalnum() and c not in '_-']}
            )

        return username

    @staticmethod
    def validate_message(message):
        """
        Valide un message.

        Raises:
            ChatError: Si le message est invalide
        """
        if not message or not isinstance(message, str):
            raise ChatError(
                ErrorType.VALIDATION,
                "Le message est requis"
            )

        message = message.strip()

        if len(message) == 0:
            raise ChatError(
                ErrorType.VALIDATION,
                "Le message ne peut pas être vide"
            )

        if len(message) > 1000:
            raise ChatError(
                ErrorType.VALIDATION,
                f"Le message ne peut pas dépasser 1000 caractères (reçu: {len(message)})",
                {'received_length': len(message)}
            )

        return message

    @staticmethod
    def validate_json_message(json_str):
        """
        Valide et parse un message JSON.

        Raises:
            ChatError: Si le JSON est invalide
        """
        try:
            data = json.loads(json_str)
            return data
        except json.JSONDecodeError as e:
            raise ChatError(
                ErrorType.PROTOCOL,
                "Message JSON mal formé",
                {'json_error': str(e)}
            )


class ConnectionManager:
    """Gestionnaire de connexions avec gestion d'erreurs robuste"""

    def __init__(self):
        self.connections = {}        # {socket: info}
        self.failed_attempts = {}    # {adresse IP: nombre de tentatives échouées}
        self.banned_until = {}       # {adresse IP: instant de fin du bannissement}
        self.max_failed_attempts = 5
        self.ban_duration = 300.0    # durée du bannissement (secondes)
        self.timeout = 30.0

    def accept_connection(self, server_socket):
        """
        Accepte une nouvelle connexion avec gestion d'erreurs.

        Returns:
            tuple: (socket, address) or (None, None) si erreur
        """
        try:
            client_socket, address = server_socket.accept()

            # Configurer timeout
            client_socket.settimeout(self.timeout)

            # Vérifier si l'adresse est bannie
            if self._is_banned(address):
                print(f"[SECURITY] Connexion refusée depuis {address} "
                      f"(trop de tentatives échouées)")
                client_socket.close()
                return None, None

            print(f"[INFO] Nouvelle connexion acceptée depuis {address}")

            # Enregistrer la connexion
            self.connections[client_socket] = {
                'address': address,
                'connected_at': time.time(),
                'last_activity': time.time()
            }

            return client_socket, address

        except socket.timeout:
            raise ChatError(
                ErrorType.TIMEOUT,
                "Timeout lors de l'acceptation de connexion"
            )
        except OSError as e:
            raise ChatError(
                ErrorType.NETWORK,
                f"Erreur réseau lors de l'acceptation: {e}"
            )

    def receive_message(self, client_socket, buffer_size=1024):
        """
        Reçoit un message avec gestion d'erreurs complète.

        Returns:
            bytes: Données reçues, ou None si déconnexion

        Raises:
            ChatError: En cas d'erreur
        """
        try:
            data = client_socket.recv(buffer_size)

            if not data:
                # Déconnexion propre
                return None

            # Mettre à jour l'activité
            if client_socket in self.connections:
                self.connections[client_socket]['last_activity'] = time.time()

            return data

        except socket.timeout:
            raise ChatError(
                ErrorType.TIMEOUT,
                f"Timeout lors de la réception (pas d'activité depuis {self.timeout}s)"
            )
        except ConnectionResetError:
            raise ChatError(
                ErrorType.NETWORK,
                "Connexion réinitialisée par le client (déconnexion brutale)"
            )
        except BrokenPipeError:
            raise ChatError(
                ErrorType.NETWORK,
                "Connexion interrompue (broken pipe)"
            )
        except OSError as e:
            raise ChatError(
                ErrorType.NETWORK,
                f"Erreur réseau lors de la réception: {e}"
            )

    def send_message(self, client_socket, data, max_retries=3):
        """
        Envoie un message avec retry automatique.

        Returns:
            bool: True si envoyé, False sinon
        """
        if isinstance(data, str):
            data = data.encode()

        for attempt in range(max_retries):
            try:
                client_socket.send(data)
                return True

            except socket.timeout:
                if attempt < max_retries - 1:
                    print(f"[RETRY] Timeout envoi, tentative {attempt + 2}/{max_retries}")
                    time.sleep(0.5 * (2 ** attempt))  # Backoff exponentiel
                else:
                    raise ChatError(
                        ErrorType.TIMEOUT,
                        f"Impossible d'envoyer après {max_retries} tentatives"
                    )

            except (ConnectionResetError, BrokenPipeError):
                raise ChatError(
                    ErrorType.NETWORK,
                    "Connexion perdue pendant l'envoi"
                )
            except OSError as e:
                raise ChatError(
                    ErrorType.NETWORK,
                    f"Erreur d'envoi: {e}"
                )

        return False

    def close_connection(self, client_socket):
        """Ferme proprement une connexion"""
        try:
            if client_socket in self.connections:
                info = self.connections[client_socket]
                session_duration = time.time() - info['connected_at']
                print(f"[INFO] Fermeture connexion {info['address']} "
                      f"(durée: {session_duration:.1f}s)")
                del self.connections[client_socket]

            client_socket.close()

        except Exception as e:
            print(f"[WARNING] Erreur lors de la fermeture: {e}")

    def record_failed_attempt(self, address):
        """
        Enregistre une tentative de connexion échouée.
        Au bout de max_failed_attempts tentatives, l'adresse IP est bannie
        pendant ban_duration secondes.

        Returns:
            int: Nombre de tentatives échouées pour cette adresse
        """
        ip = address[0]
        self.failed_attempts[ip] = self.failed_attempts.get(ip, 0) + 1

        if (self.failed_attempts[ip] >= self.max_failed_attempts
                and ip not in self.banned_until):
            self.banned_until[ip] = time.time() + self.ban_duration

        return self.failed_attempts[ip]

    def _is_banned(self, address):
        """Vérifie si une adresse est temporairement bannie"""
        ip = address[0]

        if ip not in self.banned_until:
            return False

        # Bannissement expiré : on remet les compteurs à zéro
        if time.time() >= self.banned_until[ip]:
            del self.banned_until[ip]
            self.failed_attempts.pop(ip, None)
            return False

        return True


# =============== DÉMONSTRATION ===============

def demo_error_handling():
    """Démonstration de la gestion d'erreurs"""

    print("=" * 70)
    print("DÉMONSTRATION : Gestion Robuste des Erreurs")
    print("=" * 70)
    print()

    # Test 1 : Validation des noms d'utilisateur
    print("Test 1 : Validation des noms d'utilisateur")
    print("-" * 70)

    test_usernames = [
        ("Amine", True),
        ("A", False),
        ("", False),
        ("NomTropLongQuiDepasse20Caracteres", False),
        ("User@123", False),
        ("User_123", True),
        (" Samy ", True)
    ]

    for username, should_pass in test_usernames:
        try:
            validated = InputValidator.validate_username(username)
            if should_pass:
                print(f"  ✓ '{username}' → '{validated}' (valide)")
            else:
                print(f"  ✗ '{username}' validé alors qu'il devrait échouer")
        except ChatError as e:
            if not should_pass:
                print(f"  ✓ '{username}' → Rejeté: {e.message}")
            else:
                print(f"  ✗ '{username}' rejeté alors qu'il devrait passer: {e.message}")
    print()

    # Test 2 : Validation des messages
    print("Test 2 : Validation des messages")
    print("-" * 70)

    test_messages = [
        ("Bonjour", True),
        ("", False),
        (" ", False),
        ("A" * 1001, False),
        ("Message valide avec émojis 🎉", True)
    ]

    for message, should_pass in test_messages:
        display_msg = message[:30] + "..." if len(message) > 30 else message
        try:
            validated = InputValidator.validate_message(message)
            if should_pass:
                print(f"  ✓ '{display_msg}' (valide)")
            else:
                print(f"  ✗ '{display_msg}' validé alors qu'il devrait échouer")
        except ChatError as e:
            if not should_pass:
                print(f"  ✓ '{display_msg}' → Rejeté: {e.message}")
            else:
                print(f"  ✗ '{display_msg}' rejeté: {e.message}")
    print()

    # Test 3 : Validation JSON
    print("Test 3 : Validation des messages JSON")
    print("-" * 70)

    test_json = [
        ('{"type": "message", "content": "Hello"}', True),
        ('{"type": "message"', False),
        ('not json at all', False),
        ('{"valid": true}', True)
    ]

    for json_str, should_pass in test_json:
        try:
            data = InputValidator.validate_json_message(json_str)
            if should_pass:
                print(f"  ✓ JSON valide: {json_str[:40]}")
            else:
                print(f"  ✗ JSON invalide accepté: {json_str[:40]}")
        except ChatError as e:
            if not should_pass:
                print(f"  ✓ JSON invalide rejeté: {json_str[:40]}")
            else:
                print(f"  ✗ JSON valide rejeté: {e.message}")
    print()

    # Test 4 : Gestionnaire de connexions
    print("Test 4 : Gestionnaire de connexions (bannissement)")
    print("-" * 70)

    manager = ConnectionManager()

    # Simuler des tentatives échouées
    fake_address = ("192.168.1.100", 12345)

    for i in range(6):
        manager.record_failed_attempt(fake_address)
        is_banned = manager._is_banned(fake_address)
        status = "BANNI" if is_banned else f"Tentative {i + 1}/5"
        print(f"  Tentative échouée #{i + 1} depuis {fake_address[0]}: {status}")

    print()

    # Test 5 : Structure d'un objet ChatError
    print("Test 5 : Structure d'un objet ChatError")
    print("-" * 70)

    try:
        InputValidator.validate_username("User@123")
    except ChatError as e:
        print(f"  Type de l'erreur : {e.error_type}")
        print(f"  Message          : {e.message}")
        print(f"  Détails          : {e.details}")
        print("  Version sérialisée (to_dict) :")
        print(json.dumps(e.to_dict(), indent=4, ensure_ascii=False))
    print()

    print("=" * 70)
    print("CONCEPTS CLÉS")
    print("=" * 70)
    print()
    print("1. Toujours valider les entrées utilisateur")
    print("2. Utiliser des exceptions spécifiques (ChatError)")
    print("3. Implémenter des timeouts pour éviter les blocages")
    print("4. Retry avec backoff exponentiel pour les erreurs temporaires")
    print("5. Bannir temporairement après trop de tentatives échouées")
    print("6. Logger toutes les erreurs pour le débogage")
    print("7. Fermer proprement les connexions en cas d'erreur")
    print()


if __name__ == "__main__":
    demo_error_handling()
