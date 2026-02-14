from stack import Stack
import opcodes

class ScriptInterpreter:
    def __init__(self):
        self.stack = Stack()

    def execute(self, script):
        for element in script:
            if isinstance(element, str) and element.startswith("OP_"):
                if hasattr(opcodes, element):
                    func = getattr(opcodes, element)
                    if callable(func):
                        func(self.stack)
                    else:
                        raise ValueError(f"Opcode implementation not callable: {element}")
                else:
                    raise ValueError(f"Unknown opcode: {element}")
            else:
                self.stack.push(element)
        
        if self.stack.is_empty():
            return False

        return bool(self.stack.peek())
