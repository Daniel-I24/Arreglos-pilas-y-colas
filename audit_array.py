class AuditArray:
    def __init__(self, capacity: int = 10):
        self._capacity = capacity
        self._buffer = list = [None] * capacity # Array de tamaño fijo 
        self._head: int = 0 #Proxima posicion de escirtura 
        self._count: int = 0 # Registros almacenados actualmente 

    def record(self, tx_id: str, reason: str) -> None:
        self._buffer[self._head] = {"tx_id": tx_id, "reason": reason} # Almacena el registro en la posicion del head
        self._head = (self._head + 1) % self._capacity # Mueve el head a la siguiente posicion
        if self._count < self._capacity: # Si no se ha llenado el buffer, incrementa el contador
            self._count += 1

    def get_all(self) -> list[dict]:
        if self.count == 0:
            return []
        result = [] 
        start = (self._head - 1) % self._capacity # Empezar desde el último escrito y retroceder
        for i in range(self._count):
            index = (start - i) % self._capacity # Calcula la posicion del registro actual
            result.append(self._buffer[index]) # Agrega el registro al resultado
        return result
    
    def clear(self) -> None: # Limpia todos los registros
        self._buffer = [None] * self._capacity
        self._head = 0
        self._count = 0

    @property
    def count(self) -> int: # Retorna el numero de registros almacenados
        return self._count
    
    def __repr__(self):
        return f"AuditArray(capacity={self._capacity}, count={self._count})"