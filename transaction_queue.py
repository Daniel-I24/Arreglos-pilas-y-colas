from collections import deque
from typing import Optional

class TransactionQueue:

    def __init__(self):
        self.queue = deque()

    def enqueue(self, transaction: dict) -> None: # Agrega transaccion al final de la cola 
        self.queue.append(transaction)

    def dequeue(self) -> Optional[dict]: # Extrae la transaccion que esta al frente y retorna None si esta vacia 
        return self.queue.popleft() if self.queue else None
    
    def peek(self) -> Optional[dict]: # Consulta el frente sin extraerlo
        return self.queue[0] if self.queue else None
    
    def is_empty(self) -> bool: # Verifica si la cola esta vacia
        return len(self.queue) == 0
    
    def size(self) -> int: # Retorna el numero de transacciones en la cola
        return len(self.queue)
    
    def to_list(self) -> list: # Retorna una lista con las transacciones en la cola
        return list(self.queue)
    
    def __repr__(self):
        return f"TransactionQueue({self.to_list()})"
    