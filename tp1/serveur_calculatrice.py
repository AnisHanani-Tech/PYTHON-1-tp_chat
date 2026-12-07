#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
serveur_calculatrice.py
Serveur qui effectue des calculs simples.
"""

import socket

HOST = "127.0.0.1"
PORT = 7777

print("=== SERVEUR CALCULATRICE ===\n")

socket_serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_serveur.bind((HOST, PORT))
socket_serveur.listen(1)

print(f"→ Serveur prêt sur {HOST}:{PORT}")
print("→ En attente de connexion...\n")

socket_client, adresse_client = socket_serveur.accept()
print(f"✓ Client connecté depuis {adresse_client}\n")

# Recevoir l'opération
donnees = socket_client.recv(1024)
operation = donnees.decode()
print(f"→ Opération reçue : {operation}")

try:
    # ⚙️ Calculer le résultat (attention à eval)
    resultat = eval(operation)
    reponse = f"Résultat : {resultat}"
except:
    reponse = "Erreur : opération invalide"

print(f"→ Réponse : {reponse}\n")
socket_client.send(reponse.encode())

socket_client.close()
socket_serveur.close()
print("=== SERVEUR TERMINÉ ===")
