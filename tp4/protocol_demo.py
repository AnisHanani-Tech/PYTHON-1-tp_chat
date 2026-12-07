import itertools
import json
import time
from enum import Enum
from typing import Dict, Any, Optional

# =============== ÉNUMÉRATIONS ===============


class MessageType(Enum):
    """Types de messages du protocole"""

    CONTROL = "control"
    MESSAGE = "message"
    NOTIFICATION = "notification"
    RESPONSE = "response"
    ERROR = "error"
    PRIVATE_MESSAGE = (
        "private_message"  # B.5-E1 : Nouveau type pour les messages privés
    )


class ControlAction(Enum):
    """Actions de contrôle possibles"""

    REGISTER = "register"
    UNREGISTER = "unregister"
    HEARTBEAT = "heartbeat"
    LIST_USERS = "list_users"


class NotificationEvent(Enum):
    """Événements de notification"""

    USER_JOIN = "user_join"
    USER_LEAVE = "user_leave"
    USER_TYPING = "user_typing"


# =============== MESSAGE DE BASE ===============


class ProtocolMessage:
    """Classe de base pour tous les messages du protocole"""

    _id_counter = itertools.count(1)

    def __init__(self, msg_type: MessageType):
        self.type = msg_type
        self.timestamp = time.time()
        self.message_id = self._generate_id()

    def _generate_id(self) -> str:
        return f"msg_{next(ProtocolMessage._id_counter):03d}"

    def _restore(self, data: Dict[str, Any]) -> None:
        self.timestamp = data.get("timestamp", self.timestamp)
        self.message_id = data.get("message_id", self.message_id)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.type.value,
            "timestamp": self.timestamp,
            "message_id": self.message_id,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    def to_bytes(self) -> bytes:
        return (self.to_json() + "\n").encode("utf-8")

    @staticmethod
    def from_json(json_str: str) -> "ProtocolMessage":
        data = json.loads(json_str)
        msg_type = MessageType(data["type"])

        if msg_type == MessageType.CONTROL:
            return ControlMessage.from_dict(data)
        elif msg_type == MessageType.MESSAGE:
            return ChatMessage.from_dict(data)
        elif msg_type == MessageType.PRIVATE_MESSAGE:  # B.5-E1
            return PrivateMessage.from_dict(data)
        elif msg_type == MessageType.NOTIFICATION:
            return NotificationMessage.from_dict(data)
        elif msg_type == MessageType.RESPONSE:
            return ResponseMessage.from_dict(data)
        elif msg_type == MessageType.ERROR:
            return ErrorMessage.from_dict(data)
        else:
            raise ValueError(f"Type de message inconnu: {msg_type}")


# =============== TYPES DE MESSAGES ===============


class ControlMessage(ProtocolMessage):
    """Message de contrôle"""

    def __init__(self, action: ControlAction, data: Optional[Dict[str, Any]] = None):
        super().__init__(MessageType.CONTROL)
        self.action = action
        self.data = data or {}

    def to_dict(self) -> Dict[str, Any]:
        result = super().to_dict()
        result["action"] = self.action.value
        result["data"] = self.data
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ControlMessage":
        msg = cls(ControlAction(data["action"]), data.get("data"))
        msg._restore(data)
        return msg

    def validate(self) -> None:  # B.5-E3
        if not self.action:
            raise ValueError("Action manquante dans ControlMessage")

    def __repr__(self):
        return f"ControlMessage(action={self.action.value}, data={self.data})"


class ChatMessage(ProtocolMessage):
    """Message de chat envoyé par un utilisateur"""

    def __init__(self, sender: str, content: str, priority: str = "MEDIUM"):
        super().__init__(MessageType.MESSAGE)
        self.sender = sender
        self.content = content
        self.priority = priority  # B.5-E2 : Champ priority

    def to_dict(self) -> Dict[str, Any]:
        result = super().to_dict()
        result["sender"] = self.sender
        result["content"] = self.content
        result["priority"] = self.priority  # B.5-E2
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChatMessage":
        msg = cls(data["sender"], data["content"], data.get("priority", "MEDIUM"))
        msg._restore(data)
        return msg

    def validate(self) -> None:  # B.5-E3
        if not self.sender or not self.content:
            raise ValueError("Sender et content sont obligatoires pour ChatMessage")
        if self.priority not in ["LOW", "MEDIUM", "HIGH"]:
            raise ValueError("Priorité invalide (doit être LOW, MEDIUM ou HIGH)")

    def __repr__(self):
        return f"ChatMessage(sender={self.sender}, priority={self.priority}, content='{self.content}')"


class PrivateMessage(ProtocolMessage):
    """Message privé entre deux utilisateurs (B.5-E1)"""

    def __init__(self, sender: str, recipient: str, content: str):
        super().__init__(MessageType.PRIVATE_MESSAGE)
        self.sender = sender
        self.recipient = recipient
        self.content = content

    def to_dict(self) -> Dict[str, Any]:
        result = super().to_dict()
        result["sender"] = self.sender
        result["recipient"] = self.recipient
        result["content"] = self.content
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PrivateMessage":
        msg = cls(data["sender"], data["recipient"], data["content"])
        msg._restore(data)
        return msg

    def validate(self) -> None:  # B.5-E3
        if not self.sender or not self.recipient or not self.content:
            raise ValueError("Champs manquants dans PrivateMessage")

    def __repr__(self):
        return f"PrivateMessage({self.sender} -> {self.recipient}: '{self.content}')"


class NotificationMessage(ProtocolMessage):
    """Notification d'événement"""

    def __init__(self, event: NotificationEvent, data: Optional[Dict[str, Any]] = None):
        super().__init__(MessageType.NOTIFICATION)
        self.event = event
        self.data = data or {}

    def to_dict(self) -> Dict[str, Any]:
        result = super().to_dict()
        result["event"] = self.event.value
        result["data"] = self.data
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NotificationMessage":
        msg = cls(NotificationEvent(data["event"]), data.get("data"))
        msg._restore(data)
        return msg

    def validate(self) -> None:  # B.5-E3
        if not self.event:
            raise ValueError("Événement manquant dans NotificationMessage")

    def format_for_display(self) -> str:
        time_str = time.strftime("%H:%M:%S", time.localtime(self.timestamp))
        username = self.data.get("username", "?")

        if self.event == NotificationEvent.USER_JOIN:
            return f"[{time_str}] 🔔 {username} a rejoint le chat"
        elif self.event == NotificationEvent.USER_LEAVE:
            return f"[{time_str}] ❌ {username} a quitté le chat"
        elif self.event == NotificationEvent.USER_TYPING:
            return f"[{time_str}] ✏️ {username} est en train d'écrire..."
        return f"[{time_str}] {self.event.value}: {self.data}"

    def __repr__(self):
        return f"NotificationMessage(event={self.event.value}, data={self.data})"


class ResponseMessage(ProtocolMessage):
    """Réponse du serveur"""

    def __init__(
        self, status: str, message: str, data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(MessageType.RESPONSE)
        self.status = status
        self.message = message
        self.data = data or {}

    def is_success(self) -> bool:
        return self.status == "success"

    def to_dict(self) -> Dict[str, Any]:
        result = super().to_dict()
        result["status"] = self.status
        result["message"] = self.message
        result["data"] = self.data
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ResponseMessage":
        msg = cls(data["status"], data["message"], data.get("data"))
        msg._restore(data)
        return msg

    def validate(self) -> None:  # B.5-E3
        if not self.status:
            raise ValueError("Status manquant dans ResponseMessage")

    def __repr__(self):
        return f"ResponseMessage(status={self.status}, message='{self.message}')"


class ErrorMessage(ProtocolMessage):
    """Message d'erreur"""

    def __init__(
        self, error_code: str, message: str, details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(MessageType.ERROR)
        self.error_code = error_code
        self.message = message
        self.details = details or {}

    def to_dict(self) -> Dict[str, Any]:
        result = super().to_dict()
        result["error_code"] = self.error_code
        result["message"] = self.message
        result["details"] = self.details
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ErrorMessage":
        msg = cls(data["error_code"], data["message"], data.get("details"))
        msg._restore(data)
        return msg

    def validate(self) -> None:  # B.5-E3
        if not self.error_code:
            raise ValueError("Code d'erreur manquant dans ErrorMessage")

    def __repr__(self):
        return f"ErrorMessage(code={self.error_code}, message='{self.message}')"


# =============== GESTIONNAIRE DU PROTOCOLE ===============


class ProtocolHandler:
    """Fabrique de messages et encodage/décodage"""

    def create_register_message(self, username: str) -> ControlMessage:
        return ControlMessage(ControlAction.REGISTER, {"username": username})

    def create_chat_message(
        self, sender: str, content: str, priority: str = "MEDIUM"
    ) -> ChatMessage:
        return ChatMessage(sender, content, priority)

    def create_private_message(
        self, sender: str, recipient: str, content: str
    ) -> PrivateMessage:
        return PrivateMessage(sender, recipient, content)

    def create_join_notification(self, username: str) -> NotificationMessage:
        return NotificationMessage(NotificationEvent.USER_JOIN, {"username": username})

    def create_leave_notification(self, username: str) -> NotificationMessage:
        return NotificationMessage(NotificationEvent.USER_LEAVE, {"username": username})

    def create_success_response(
        self, message: str, data: Optional[Dict[str, Any]] = None
    ) -> ResponseMessage:
        return ResponseMessage("success", message, data)

    def create_error_response(
        self, error_code: str, message: str, details: Optional[Dict[str, Any]] = None
    ) -> ErrorMessage:
        return ErrorMessage(error_code, message, details)

    def encode_message(self, message: ProtocolMessage) -> bytes:
        return message.to_bytes()

    def decode_message(self, data: bytes) -> ProtocolMessage:
        return ProtocolMessage.from_json(data.decode("utf-8").strip())


def pretty(data: Dict[str, Any]) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False)


# =============== DÉMONSTRATION ===============


def demo_protocol():
    print("=" * 70)
    print("DÉMONSTRATION : Protocole de Communication (Exercices B.5)")
    print("=" * 70)
    print()

    handler = ProtocolHandler()

    # Test 1 : Chat Message avec Priorité (B.5-E2) et Validation (B.5-E3)
    print("Test 1 : ChatMessage avec priorité (HIGH) et validation")
    print("-" * 70)
    chat_msg = handler.create_chat_message(
        "Amine", "Alerte importante !", priority="HIGH"
    )
    chat_msg.validate()  # Validation OK
    print(f"✓ Objet créé: {chat_msg}")
    print(pretty(chat_msg.to_dict()))
    print()

    # Test 2 : Message Privé (B.5-E1)
    print("Test 2 : Message privé (PRIVATE_MESSAGE)")
    print("-" * 70)
    priv_msg = handler.create_private_message("Amine", "Samy", "Ceci est confidentiel.")
    priv_msg.validate()
    print(f"✓ Objet créé: {priv_msg}")
    print(pretty(priv_msg.to_dict()))
    print()

    # Test 3 : Test de validation en erreur (B.5-E3)
    print("Test 3 : Test de la méthode validate() en cas d'échec")
    print("-" * 70)
    try:
        bad_msg = ChatMessage("", "Contenu sans expéditeur")
        bad_msg.validate()
    except ValueError as e:
        print(f"✓ Erreur capturée avec succès par validate() : {e}")
    print()

    print("=" * 70)
    print("FIN DE LA DÉMONSTRATION")
    print("=" * 70)


if __name__ == "__main__":
    demo_protocol()
