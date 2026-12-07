# test_socket.py - Tester le module socket
import socket
import sys

print("=== TEST DU MODULE SOCKET ===\n")

# Informations système
print(f"Version Python : {sys.version}")
print(f"Nom de la machine : {socket.gethostname()}")

# Obtenir l'adresse IP locale
try:
    # Se connecter à un serveur externe pour connaître notre IP
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip_locale = s.getsockname()[0]
    s.close()
    print(f"Adresse IP locale : {ip_locale}")
except:
    print("Impossible de déterminer l'IP locale")

# Test de résolution de nom de domaine
print("\n=== TEST DE RÉSOLUTION DNS ===")
try:
    ip_google = socket.gethostbyname("www.google.com")
    print(f"Adresse IP de Google : {ip_google}")
    print("✅ Module socket fonctionne correctement!")
except:
    print("❌ Erreur de résolution DNS")

print("\n=== MODULE PRÊT POUR LES TPs ===")
