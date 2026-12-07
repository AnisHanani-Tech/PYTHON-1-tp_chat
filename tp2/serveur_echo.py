# serveur_echo.py
import socket

HOST = "127.0.0.1"
PORT = 7777

print("=== SERVEUR ÉCHO ===")
print("Renvoie tout ce qu'il reçoit\n")

# Création et configuration
socket_serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
socket_serveur.bind((HOST, PORT))
socket_serveur.listen(1)

print(f"→ Serveur en écoute sur {HOST}:{PORT}")
print("→ En attente de connexion...\n")

socket_client, adresse = socket_serveur.accept()
print(f"✓ Client connecté : {adresse}\n")

# Boucle d'écho
while True:
    try:
        donnees = socket_client.recv(1024)
        if not donnees:
            print("→ Client déconnecté")
            break

        message = donnees.decode()
        print(f"Reçu : {message.strip()}")

        # Renvoyer le même message
        socket_client.send(donnees)

    except:
        break

socket_client.close()
socket_serveur.close()
print("\n=== SERVEUR TERMINÉ ===")
