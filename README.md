# Application de Chat Client-Serveur en Python (Sockets TCP)


- **Langage :** Python 3 (bibliothèque standard : `socket`, `select`, `threading`, `json`)

---

## Objectif du projet

Développer progressivement une application de chat client-serveur distribuée en Python reposant sur le protocole **TCP**, depuis la découverte des sockets jusqu'à la gestion simultanée de plusieurs clients, la diffusion de messages (broadcast), la gestion des utilisateurs et le protocole applicatif structuré en JSON.

---

## Progression des TPs et captures

### TP 0 : Environnement et prise en main des sockets
Mise en place de Python, découverte du module `socket` (IP locale, résolution DNS) et premiers scripts interactifs.
- **Fichiers principaux :** `tp0/hello.py`, `tp0/calculatrice.py`, `tp0/test_socket.py`
- **Capture (`tp0/captures/`) :**
  - [x] `01-test-socket-dns.png` — Exécution de `test_socket.py` affichant l'IP locale et la résolution DNS.

![Test du module socket et DNS](tp0/captures/01-test-socket-dns.png)

---

### TP 1 : Première communication Client-Serveur TCP
Création d'un serveur TCP minimal (`socket`, `bind`, `listen`, `accept`, `recv`, `send`) et d'un client TCP simple pour un échange unidirectionnel en local (`127.0.0.1:7777`).
- **Fichiers principaux :** `tp1/serveur_simple.py`, `tp1/client_simple.py`, `tp1/serveur_calculatrice.py`, `tp1/client_calculatrice.py`
- **Captures (`tp1/captures/`) :**
  - [x] `01-serveur-client-echange.png` — Terminaux serveur et client côte à côte montrant la connexion et l'échange de messages.
  - [x] `02-serveur-calculatrice.png` — Exécution d'un calcul envoyé par le client et évalué par le serveur.

![Échange TCP entre serveur et client](tp1/captures/01-serveur-client-echange.png)

![Test du serveur calculatrice TCP](tp1/captures/02-serveur-calculatrice.png)

---

### TP 2 : Écoute simultanée et communication bidirectionnelle
Résolution du blocage d'entrées/sorties (`input()` / `recv()`) grâce au multiplexage avec `select()` côté serveur et à l'écoute interactive pour discuter en temps réel.
- **Fichiers principaux :** `tp2/serveur_echo.py`, `tp2/client_bloquant.py`, `tp2/client_interactif.py`, `tp2/serveur_interactif.py`
- **Captures (`tp2/captures/`) :**
  - [x] `01-communication-bidirectionnelle.png` — Serveur interactif et client échangeant plusieurs messages en continu sans blocage.
  - [x] `02-serveur-deux-clients.png` — Serveur gérant simultanément deux clients identifiés et détectant la déconnexion de l'un d'eux.

![Communication bidirectionnelle en temps réel](tp2/captures/01-communication-bidirectionnelle.png)

![Serveur interactif avec deux clients](tp2/captures/02-serveur-deux-clients.png)

---

### TP 3 : Serveur multi-clients et diffusion de messages (Broadcast)
Gestion dynamique de plusieurs clients connectés simultanément, diffusion des messages à tous les participants sauf l'émetteur, gestion des buffers et des déconnexions propres ou brutales.
- **Fichiers principaux :** `tp3/client_interactif.py`, `tp3/serveur_multi_clients.py`, `tp3/serveur_broadcast.py`
- **Captures (`tp3/captures/`) :**
  - [x] `01-broadcast-trois-clients.png` — Serveur et clients montrant la diffusion des messages en broadcast.
  - [x] `02-notifications-et-deconnexion.png` — Logs du serveur et terminaux clients affichant les notifications et la gestion des déconnexions.

![Diffusion broadcast entre clients](tp3/captures/01-broadcast-trois-clients.png)

![Notifications et gestion des déconnexions](tp3/captures/02-notifications-et-deconnexion.png)

---

### TP 4 : Gestion avancée des utilisateurs, protocole JSON et concepts distribués
Structuration des utilisateurs (`User`, `UserManager`), notifications, synchronisation par verrous (`threading.Lock` / `Condition`), gestion des erreurs, protocole applicatif **JSON** et démonstrations des concepts distribués (horloge logique de Lamport, élection de leader Bully, heartbeat, consensus par majorité).
- **Fichiers principaux :** `tp4/consensus_demo.py`, `tp4/error_handling_demo.py`, `tp4/heartbeat_demo.py`, `tp4/lamport_clock_demo.py`, `tp4/leader_election_demo.py`, `tp4/notification_system_demo.py`, `tp4/protocol_demo.py`, `tp4/synchronization_demo.py`, `tp4/user_management_demo.py`
- **Captures (`tp4/captures/`) :**
  - [x] `user-manager-et-protocole-json.png` — Exécution des tests de gestion d'utilisateurs et du protocole JSON.
  - [x] `concepts-distribues-demos.png` — Sorties des démonstrations avancées (horloge de Lamport, élection de leader, heartbeat, consensus).

![Gestion des utilisateurs et protocole JSON](tp4/captures/user-manager-et-protocole-json.png)

![Démonstrations des concepts distribués](tp4/captures/concepts-distribues-demos.png)

---

### Projet Final : Application de chat complète
Intégration finale regroupant le serveur multi-clients robuste, le client interactif, la validation des identifiants, les notifications d'événements et le protocole JSON.
- **Fichiers principaux :** `projet_final/server.py`, `projet_final/client.py`, `projet_final/protocol.py` (à venir)
- **Capture (`projet_final/captures/`) :**
  - [ ] `01-chat-final-demonstration.png` — Démonstration complète de l'application de chat finale avec plusieurs utilisateurs connectés en simultané.

---

## Arborescence du dépôt

```text
tp_chat/
├── .gitignore
├── README.md
├── tp0/
│   ├── captures/
│   │   └── 01-test-socket-dns.png
│   ├── calculatrice.py
│   ├── hello.py
│   └── test_socket.py
├── tp1/
│   ├── captures/
│   │   ├── 01-serveur-client-echange.png
│   │   └── 02-serveur-calculatrice.png
│   ├── client_calculatrice.py
│   ├── client_simple.py
│   ├── serveur_calculatrice.py
│   └── serveur_simple.py
├── tp2/
│   ├── captures/
│   │   ├── 01-communication-bidirectionnelle.png
│   │   └── 02-serveur-deux-clients.png
│   ├── client_bloquant.py
│   ├── client_interactif.py
│   ├── serveur_echo.py
│   └── serveur_interactif.py
├── tp3/
│   ├── captures/
│   │   ├── 01-broadcast-trois-clients.png
│   │   └── 02-notifications-et-deconnexion.png
│   ├── client_interactif.py
│   ├── serveur_broadcast.py
│   └── serveur_multi_clients.py
└── tp4/
    ├── captures/
    │   ├── concepts-distribues-demos.png
    │   └── user-manager-et-protocole-json.png
    ├── consensus_demo.py
    ├── error_handling_demo.py
    ├── heartbeat_demo.py
    ├── lamport_clock_demo.py
    ├── leader_election_demo.py
    ├── notification_system_demo.py
    ├── protocol_demo.py
    ├── synchronization_demo.py
    └── user_management_demo.py
```

---

## Lancement rapide

1. **Démarrer le serveur** (exemple pour le TP 3) :
   ```powershell
   python tp3\serveur_broadcast.py
   ```
2. **Démarrer un ou plusieurs clients** dans des terminaux séparés :
   ```powershell
   python tp3\client_interactif.py
   ```
3. **Saisir un nom d'utilisateur**, échanger des messages en temps réel, puis taper `quit` pour fermer proprement la connexion.