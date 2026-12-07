#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
client_simple.py
Client TCP minimal qui se connecte au serveur,
envoie un message personnalisé et reçoit une réponse.
"""

import socket

# Configuration (doit correspondre au serveur)
HOST = "127.0.0.1"  # Adresse du serveur
PORT = 7777  # Port du serveur

print("=== CLIENT TCP SIMPLE ===\n")

# Étape 1 : Créer la socket client
print("1. Création de la socket client...")
socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
print(" ✓ Socket créée\n")

# Étape 2 : Se connecter au serveur
print(f"2. Connexion au serveur {HOST}:{PORT}...")
socket_client.connect((HOST, PORT))
print(" ✓ Connecté au serveur\n")

# Étape 3 : Envoyer un message personnalisé
message = input("Entrez votre message : ")
print(f'3. Envoi du message : "{message}"')
socket_client.send(message.encode())
print(" ✓ Message envoyé\n")

# Étape 4 : Recevoir la réponse
print("4. En attente de la réponse...")
donnees = socket_client.recv(1024)
reponse = donnees.decode()
print(f' → Réponse du serveur : "{reponse}"\n')

# Étape 5 : Fermer la connexion
print("5. Fermeture de la connexion...")
socket_client.close()
print(" ✓ Connexion fermée\n")

print("=== CLIENT TERMINÉ ===")
