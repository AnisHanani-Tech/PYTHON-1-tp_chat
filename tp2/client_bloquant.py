# client_bloquant.py
import socket

HOST = "127.0.0.1"
PORT = 7777

print("=== CLIENT BLOQUANT (Problématique) ===\n")

socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_client.connect((HOST, PORT))
print("✓ Connecté au serveur\n")

print("Tapez vos messages (Ctrl+C pour quitter) :\n")

while True:
    try:
        # POINT BLOQUANT 1 : Attend que l'utilisateur tape
        message = input("Vous > ")

        if not message:
            continue

        # Envoi
        socket_client.send(message.encode())

        # POINT BLOQUANT 2 : Attend la réponse du serveur
        reponse = socket_client.recv(1024).decode()
        print(f"Écho : {reponse}")

    except KeyboardInterrupt:
        print("\n→ Déconnexion...")
        break

socket_client.close()
print("=== CLIENT TERMINÉ ===")
