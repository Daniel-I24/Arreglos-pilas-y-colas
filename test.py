from transaction_queue import TransactionQueue
from compensation_stack import CompensationStack
from audit_array import AuditArray

# --- COLA ---
queue = TransactionQueue()
queue.enqueue({"id": "TX-01", "amount": 100})
print(queue.dequeue())

# --- PILA ---
stack = CompensationStack()
stack.push("debit $200", lambda: print("revirtiendo débito..."))
stack.rollback()

# --- ARRAY ---
audit = AuditArray(capacity=3)
audit.record("TX-01", "Fondos insuficientes")
audit.record("TX-02", "Cuenta inválida")
print(audit.get_all())