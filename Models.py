import uuid
from datetime import datetime
from enum import Enum


class TransactionType(Enum):
    DEPOSIT    = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER   = "transfer"


class TransactionStatus(Enum):
    PENDING   = "pending"
    COMPLETED = "completed"
    FAILED    = "failed"


class Transaction: # Representa una transacción bancaria.

    def __init__(self, tx_type: TransactionType, amount: float,
                 source: str, destination: str = None, description: str = ""):
        self.id          = str(uuid.uuid4())[:8].upper()
        self.tx_type     = tx_type
        self.amount      = amount
        self.source      = source
        self.destination = destination
        self.description = description
        self.status      = TransactionStatus.PENDING
        self.created_at  = datetime.now().strftime("%H:%M:%S")
        self.steps       = []   # Pasos ejecutados (para mostrar en frontend)

    def to_dict(self) -> dict:
        return {
            "id":          self.id,
            "type":        self.tx_type.value,
            "amount":      self.amount,
            "source":      self.source,
            "destination": self.destination or "—",
            "description": self.description,
            "status":      self.status.value,
            "created_at":  self.created_at,
            "steps":       self.steps,
        }


class BankAccount: 
    # Cuenta bancaria con saldo y operaciones básicas.

    def __init__(self, account_id: str, owner: str, balance: float = 0.0):
        self.account_id = account_id
        self.owner      = owner
        self.balance    = balance

    def deposit(self, amount: float) -> bool:
        if amount <= 0:
            return False
        self.balance += amount
        return True

    def withdraw(self, amount: float) -> bool:
        if amount <= 0 or self.balance < amount:
            return False
        self.balance -= amount
        return True

    def to_dict(self) -> dict:
        return {
            "account_id": self.account_id,
            "owner":      self.owner,
            "balance":    round(self.balance, 2),
        }