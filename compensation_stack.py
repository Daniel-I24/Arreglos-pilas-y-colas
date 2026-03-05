class CompensationStack:
    def __init__(self):
        self._stack = []

    def push(self, step_name: str, undo_fn: callable) -> None:
        self._stack.append({"step": step_name, "undo": undo_fn})

    def rollback(self) -> list[str]: # Deshace los pasos en orden LIFO
        reverted = []
        while self._stack:
            step = self._stack.pop()
            step["undo"]()
            reverted.append(step["step"])
        return reverted
    
    def commit(self) -> None: # Vacia la pila sin revertir 
        self._stack.clear()

    def get_steps(self) -> list[str]: # Retorna los nombres de los pasos en la pila
        return [item["step"] for item in self._stack]
    
    def is_empty(self) -> bool: # Verifica si la pila esta vacia
        return len(self._stack) == 0
    
    def __repr__(self):
        return f"compensation_stack({self.get_steps()})"