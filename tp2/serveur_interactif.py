# serveur_interactif.py
import select
import socket
import sys

HOST = "127.0.0.1"
PORT = 7777

print("=== SERVEUR INTERACTIF (avec select) ===\n")

# Création de la socket serveur
socket_serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
socket_serveur.bind((HOST, PORT))
socket_serveur.listen(5)

print(f"✓ Serveur en écoute sur {HOST}:{PORT}\n")

# Liste de toutes les sockets à surveiller
liste_sockets = [socket_serveur]

# Dictionnaire pour stocker les noms d'utilisateurs
noms_clients = {}

print("→ En attente de connexions...\n")


def diffuser(message_texte, exclure_socket=None):
    """Envoie un message à tous les clients connectés (sauf le serveur et une socket exclue)."""
    for socket_client in liste_sockets:
        if socket_client == socket_serveur:
            continue
        if exclure_socket is not None and socket_client == exclure_socket:
            continue
        try:
            socket_client.send(message_texte.encode())
        except:
            # Erreur d'envoi -> Client probablement déconnecté
            pass


# Boucle principale
while True:
    # Appel à select() sur toutes les sockets
    sockets_pretes, _, _ = select.select(liste_sockets, [], [])

    for socket_prete in sockets_pretes:
        # CAS 1 : Nouvelle connexion sur le socket serveur
        if socket_prete == socket_serveur:
            socket_client, adresse = socket_serveur.accept()
            liste_sockets.append(socket_client)
            print(f"✓ Nouveau client connecté : {adresse}")
            print(f"→ Total de clients : {len(liste_sockets) - 1}\n")

            # Message de bienvenue
            socket_client.send("Bienvenue ! Quel est votre nom ?".encode())

        # CAS 2 : Message d'un client existant
        else:
            try:
                donnees = socket_prete.recv(1024)

                # Si données vides -> client déconnecté
                if not donnees:
                    print(f"✗ Client {socket_prete.getpeername()} déconnecté")
                    liste_sockets.remove(socket_prete)
                    if socket_prete in noms_clients:
                        nom = noms_clients[socket_prete]
                        del noms_clients[socket_prete]
                        print(f"→ {nom} a quitté")
                        diffuser(
                            f"→ {nom} s'est déconnecté", exclure_socket=socket_prete
                        )
                    socket_prete.close()
                    print(f"→ Total de clients : {len(liste_sockets) - 1}\n")
                    continue

                message = donnees.decode().strip()

                # Premier message = nom d'utilisateur
                if socket_prete not in noms_clients:
                    noms_clients[socket_prete] = message
                    print(f"→ Nouveau nom enregistré : {message}\n")
                    socket_prete.send(f"Bonjour {message} !".encode())
                    diffuser(
                        f"→ {message} a rejoint le chat", exclure_socket=socket_prete
                    )
                else:
                    # Messages suivants : diffusion à tous les autres clients
                    nom = noms_clients[socket_prete]
                    print(f"[{nom}] : {message}")
                    message_diffuse = f"[{nom}] : {message}"
                    diffuser(message_diffuse, exclure_socket=socket_prete)

            except Exception as e:
                print(f"✗ Erreur avec un client : {e}")
                if socket_prete in liste_sockets:
                    liste_sockets.remove(socket_prete)
                if socket_prete in noms_clients:
                    nom = noms_clients[socket_prete]
                    del noms_clients[socket_prete]
                    diffuser(f"→ {nom} s'est déconnecté", exclure_socket=socket_prete)
                socket_prete.close()
