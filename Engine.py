from Models             import Transaction, BankAccount, TransactionType, TransactionStatus
from transaction_queue  import TransactionQueue
from compensation_stack import CompensationStack
from audit_array        import AuditArray

class BankingEngine:
    def __init__(self):
        self.queue   = TransactionQueue()
        self.audit   = AuditArray(capacity=10)
        self._accounts: dict[str, BankAccount] = {}
        self._history: list[dict] = []

    def create_account(self, owner: str, initial_balance: float = 0.0) -> dict: # Crea una nueva cuenta bancaria y la registra en el sistema.
        import uuid
        account_id = "ACC-" + str(uuid.uuid4())[:4].upper()
        account = BankAccount(account_id, owner, initial_balance)
        self._accounts[account_id] = account
        return account.to_dict()
    
    def get_accounts(self) -> list[dict]:
        return [acc.to_dict() for acc in self._accounts.values()]
    
    def get_account(self, account_id: str) -> BankAccount | None:
        return self._accounts.get(account_id)
    
    def submit(self, tx_type: str, amount: float,
               source: str, destination: str = None, description: str = "") -> dict: # Crea una transacción y la agrega a la cola de entrada.
        try:
            tx_type_enum = TransactionType(tx_type)
        except ValueError:
            return {"success": False, "error": f"Tipo desconocido: {tx_type}"}

        tx = Transaction(tx_type_enum, amount, source, destination, description)
        self.queue.enqueue(tx)
        return {"success": True, "transaction": tx.to_dict()}
    
    def process_next(self) -> dict:
        tx = self.queue.dequeue()
        if tx is None:
            return {"success": False, "error": "La cola está vacía"}

        tx.status = TransactionStatus.PROCESSING
        stack = CompensationStack()

        try:
            if tx.tx_type == TransactionType.DEPOSIT:
                self._process_deposit(tx, stack)

            elif tx.tx_type == TransactionType.WITHDRAWAL:
                self._process_withdrawal(tx, stack)

            elif tx.tx_type == TransactionType.TRANSFER:
                self._process_transfer(tx, stack)
                tx.status = TransactionStatus.COMPLETED
            stack.commit()

        except ValueError as e:
            reverted = stack.rollback()
            tx.status = TransactionStatus.FAILED
            tx.steps.append(f"ROLLBACK: {', '.join(reverted)}")
            self.audit.record(tx.id, str(e))

        self._history.append(tx.to_dict())
        return {"success": tx.status == TransactionStatus.COMPLETED,
                "transaction": tx.to_dict()}
    
    def process_all(self) -> list[dict]: # Procesa todas las transacciones en cola.
        results = []
        while not self.queue.is_empty():
            results.append(self.process_next())
        return results
    
    def _process_deposit(self, tx: Transaction, stack: CompensationStack):
        account = self._get_or_raise(tx.source)

        account.deposit(tx.amount)
        tx.steps.append(f"Depósito de ${tx.amount} en {tx.source}") # Deshacer: retirar el monto depositado
        stack.push("deposit", lambda: account.withdraw(tx.amount))

    def _process_withdrawal(self, tx: Transaction, stack: CompensationStack):
        account = self._get_or_raise(tx.source)

        if not account.withdraw(tx.amount):
            raise ValueError("Fondos insuficientes")

        tx.steps.append(f"Retiro de ${tx.amount} de {tx.source}")
        # Deshacer: devolver el monto retirado
        stack.push("withdrawal", lambda: account.deposit(tx.amount))

    def _process_transfer(self, tx: Transaction, stack: CompensationStack):
        origin = self._get_or_raise(tx.source)
        target = self._get_or_raise(tx.destination)

        # Paso 1 — Débito en cuenta origen
        if not origin.withdraw(tx.amount):
            raise ValueError("Fondos insuficientes en cuenta origen")
        tx.steps.append(f"Débito ${tx.amount} en {tx.source}")
        stack.push("debit_origin", lambda: origin.deposit(tx.amount))

        # Paso 2 — Crédito en cuenta destino
        target.deposit(tx.amount)
        tx.steps.append(f"Crédito ${tx.amount} en {tx.destination}")
        stack.push("credit_target", lambda: target.withdraw(tx.amount))

    def _get_or_raise(self, account_id: str) -> BankAccount: # Retorna la cuenta o lanza excepción si no existe.
        account = self._accounts.get(account_id)
        if account is None:
            raise ValueError(f"Cuenta no encontrada: {account_id}")
        return account
    
    def get_history(self) -> list[dict]:
        return self._history

    def get_queue(self) -> list[dict]:
        return [tx.to_dict() for tx in self.queue.to_list()]

    def get_audit(self) -> list[dict]:
        return self.audit.get_all()