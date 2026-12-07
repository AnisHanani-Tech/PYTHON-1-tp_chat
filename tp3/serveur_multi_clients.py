import select
import socket

HOST = "127.0.0.1"
PORT = 7777

# Création socket serveur
socket_serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
socket_serveur.bind((HOST, PORT))
socket_serveur.listen(5)

print(f"=== SERVEUR MULTI-CLIENTS ===")
print(f"Écoute sur {HOST}:{PORT}\n")

# Structures de données
liste_sockets = [socket_serveur]
noms_clients = {}

# Boucle principale
while True:
    sockets_pretes, _, _ = select.select(liste_sockets, [], [])

    for socket_prete in sockets_pretes:
        # CAS 1 : Nouvelle connexion
        if socket_prete == socket_serveur:
            socket_client, adresse = socket_serveur.accept()
            liste_sockets.append(socket_client)
            print(f"[INFO] Connexion depuis {adresse}")
            print(f"[INFO] Clients : {len(liste_sockets) - 1}\n")

        # CAS 2 : Message client
        else:
            try:
                donnees = socket_prete.recv(1024)

                if not donnees:
                    # Déconnexion
                    nom = noms_clients.get(socket_prete, "inconnu")
                    print(f"[INFO] '{nom}' déconnecté")
                    liste_sockets.remove(socket_prete)
                    if socket_prete in noms_clients:
                        del noms_clients[socket_prete]
                    socket_prete.close()
                    print(f"[INFO] Clients : {len(liste_sockets) - 1}\n")

                else:
                    message = donnees.decode().strip()

                    # Premier message = nom
                    if socket_prete not in noms_clients:
                        noms_clients[socket_prete] = message
                        print(f"[CLIENT] '{message}' identifié")
                        print(f"[INFO] Identifiés : {len(noms_clients)}\n")
                    # Messages suivants
                    else:
                        nom = noms_clients[socket_prete]
                        print(f"[{nom}] {message}")

            except Exception as e:
                print(f"[ERROR] Erreur : {e}")
                if socket_prete in liste_sockets:
                    liste_sockets.remove(socket_prete)
                if socket_prete in noms_clients:
                    del noms_clients[socket_prete]
                socket_prete.close()
