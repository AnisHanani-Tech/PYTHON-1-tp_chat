import socket
import sys
import threading

HOST = "127.0.0.1"
PORT = 7777


def recevoir_messages(sock):
    """Thread pour recevoir les messages du serveur"""
    while True:
        try:
            donnees = sock.recv(1024)
            if not donnees:
                print("\n→ Serveur déconnecté")
                sock.close()
                sys.exit()
            print(f"\r[Serveur] {donnees.decode()}\nVous > ", end="", flush=True)
        except:
            print("\n→ Erreur de réception")
            sock.close()
            sys.exit()


print("=== CLIENT INTERACTIF (compatible Windows) ===\n")
socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_client.connect((HOST, PORT))
print(f"✓ Connecté au serveur {HOST}:{PORT}\n")
print("Tapez vos messages (tapez 'quit' pour quitter) :\n")
print("Vous > ", end="", flush=True)

# Lancement du thread d'écoute
thread_reception = threading.Thread(
    target=recevoir_messages, args=(socket_client,), daemon=True
)
thread_reception.start()

# Boucle d'envoi
while True:
    message = input("Vous > ").strip()
    if message.lower() == "quit":
        print("\n→ Déconnexion...")
        socket_client.close()
        sys.exit()
    if message:
        socket_client.send(message.encode())
