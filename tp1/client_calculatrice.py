#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
client_calculatrice.py
Client qui envoie une opération au serveur.
"""

import socket

HOST = "127.0.0.1"
PORT = 7777

print("=== CLIENT CALCULATRICE ===\n")

socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_client.connect((HOST, PORT))
print("✓ Connecté au serveur\n")

# Saisie de l'opération
operation = input("Entrez une opération (ex: 5+3) : ")

# Envoi
socket_client.send(operation.encode())
print(f"→ Opération envoyée : {operation}\n")

# Réception du résultat
donnees = socket_client.recv(1024)
resultat = donnees.decode()
print(f"→ {resultat}\n")

socket_client.close()
print("=== CLIENT TERMINÉ ===")
