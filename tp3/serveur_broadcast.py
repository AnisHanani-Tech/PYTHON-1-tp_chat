import select
import socket

HOST = "127.0.0.1"
PORT = 7777


def deconnecter_client(socket_client, liste_sockets, noms_clients, buffers_reception):
    """Déconnecte proprement un client et nettoie toutes les structures.

    Args:
      socket_client: La socket à déconnecter
      liste_sockets: Liste des sockets actives
      noms_clients: Dictionnaire {socket: nom}
      buffers_reception: Dictionnaire {socket: buffer}

    Returns:
      str: Le nom du client déconnecté (ou "Inconnu")
    """
    # Récupérer le nom avant suppression
    nom = noms_clients.get(socket_client, "Inconnu")

    try:
        adresse = socket_client.getpeername()
        print(f"[INFO] '{nom}' ({adresse}) déconnecté")
    except:
        print(f"[INFO] '{nom}' déconnecté")

    # Nettoyer toutes les structures
    if socket_client in liste_sockets:
        liste_sockets.remove(socket_client)

    if socket_client in noms_clients:
        del noms_clients[socket_client]

    if socket_client in buffers_reception:
        del buffers_reception[socket_client]

    # Fermer la socket
    try:
        socket_client.close()
    except:
        pass

    print(f"[INFO] Clients connectés : {len(liste_sockets) - 1}\n")

    return nom


def broadcast_robuste(
    message, socket_emetteur, liste_sockets, socket_serveur, noms_clients
):
    """Diffuse un message à tous les clients avec gestion d'erreurs.

    Retourne la liste des sockets qui ont échoué (à nettoyer).

    Args:
      message (str): Le message à diffuser.
      socket_emetteur (socket): La socket qui a envoyé le message (à exclure).
      liste_sockets (list): Liste de toutes les sockets actives.
      socket_serveur (socket): La socket serveur (à exclure).
      noms_clients (dict): Dictionnaire {socket: nom} pour les logs.

    Returns:
      list: Liste des sockets clientes qui ont échoué à la réception.
    """
    message_bytes = message.encode()
    sockets_mortes = []

    for socket_client in liste_sockets:
        # Ne pas envoyer à la socket serveur
        if socket_client == socket_serveur:
            continue

        # Ne pas renvoyer à l'émetteur
        if socket_client == socket_emetteur:
            continue

        # Envoyer aux autres clients
        try:
            socket_client.send(message_bytes)
            print(
                f"[INFO] Message envoyé à {noms_clients.get(socket_client, 'Inconnu')}"
            )
        except Exception as e:
            print(
                f"[ERROR] Impossible d'envoyer à {noms_clients.get(socket_client, 'Inconnu')}: {e}"
            )
            # Marquer la socket comme morte
            sockets_mortes.append(socket_client)  # On la nettoiera plus tard

    return sockets_mortes


# Création socket serveur
socket_serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
socket_serveur.bind((HOST, PORT))
socket_serveur.listen(5)

print(f"=== SERVEUR BROADCAST ROBUSTE ===")
print(f"Écoute sur {HOST}:{PORT}\n")

# Structures de données
liste_sockets = [socket_serveur]
noms_clients = {}
buffers_reception = {}

# Boucle principale
while True:
    sockets_pretes, _, _ = select.select(liste_sockets, [], [])

    for socket_prete in sockets_pretes:
        # Nouvelle connexion
        if socket_prete == socket_serveur:
            socket_client, adresse = socket_serveur.accept()
            liste_sockets.append(socket_client)
            buffers_reception[socket_client] = ""
            print(f"[INFO] Connexion depuis {adresse}")
            print(f"[INFO] Clients connectés : {len(liste_sockets) - 1}\n")

        # Message client
        else:
            try:
                donnees = socket_prete.recv(1024)

                if not donnees:
                    # Déconnexion propre
                    deconnecter_client(
                        socket_prete, liste_sockets, noms_clients, buffers_reception
                    )
                else:
                    message = donnees.decode().strip()

                    # Premier message = nom
                    if socket_prete not in noms_clients:
                        noms_clients[socket_prete] = message
                        print(f"[CLIENT] '{message}' identifié")
                        print(f"[INFO] Identifiés : {len(noms_clients)}\n")
                    # Messages suivants = broadcast
                    else:
                        nom = noms_clients[socket_prete]
                        print(f"[{nom}] {message}")
                        message_formate = (
                            f"[{nom}] {message}\n"  # Ajouter \n pour le formatage
                        )
                        print(
                            f'[INFO] Broadcast "{message_formate.strip()}" à'
                            f" {len(liste_sockets) - 2} clients"
                        )  # -1 serveur, -1 expéditeur
                        sockets_en_erreur = broadcast_robuste(
                            message_formate,
                            socket_prete,
                            liste_sockets,
                            socket_serveur,
                            noms_clients,
                        )

                        # Nettoyer les sockets mortes détectées pendant l'envoi
                        for socket_morte in sockets_en_erreur:
                            if (
                                socket_morte in liste_sockets
                            ):  # Vérifier qu'elle est encore là
                                deconnecter_client(
                                    socket_morte,
                                    liste_sockets,
                                    noms_clients,
                                    buffers_reception,
                                )

            except Exception as e:
                print(
                    f"[ERROR] Erreur de réception de {noms_clients.get(socket_prete, 'Inconnu')}: {e}"
                )
                # Traiter la socket comme déconnectée
                deconnecter_client(
                    socket_prete, liste_sockets, noms_clients, buffers_reception
                )
