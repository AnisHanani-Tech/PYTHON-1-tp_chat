#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
serveur_simple.py
Serveur TCP minimal qui accepte une connexion,
reçoit un message et répond.
"""

import socket

# Configuration
HOST = "127.0.0.1"  # Adresse locale (localhost)
PORT = 7777  # Port d'écoute

print("=== SERVEUR TCP SIMPLE ===\n")

# Étape 1 : Créer la socket serveur
print("1. Création de la socket serveur...")
socket_serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
print(" ✓ Socket créée\n")

# Étape 2 : Attacher la socket à l'adresse (IP:Port)
print(f"2. Attachement à l'adresse {HOST}:{PORT}...")
socket_serveur.bind((HOST, PORT))
print(" ✓ Socket attachée\n")

# Étape 3 : Mettre la socket en écoute
print("3. Mise en écoute...")
socket_serveur.listen(1)  # Maximum 1 client en attente
print(" ✓ Serveur en écoute\n")

print(f"→ Serveur prêt sur {HOST}:{PORT}")
print("→ En attente de connexion...\n")

# Étape 4 : Accepter une connexion
socket_client, adresse_client = socket_serveur.accept()
print(f"✓ Client connecté depuis {adresse_client}\n")

# Étape 5 : Recevoir un message
print("→ En attente du message du client...")
donnees = socket_client.recv(1024)
message_recu = donnees.decode()
print(f'→ Message reçu : "{message_recu}"\n')

# Étape 6 : Envoyer une réponse
reponse = f"Vous avez dit : {message_recu}"
print(f'→ Envoi de la réponse : "{reponse}"')
socket_client.send(reponse.encode())
print(" ✓ Réponse envoyée\n")

# Étape 7 : Fermer les connexions
print("→ Fermeture des connexions...")
socket_client.close()
socket_serveur.close()
print(" ✓ Connexions fermées\n")

print("=== SERVEUR TERMINÉ ===")
