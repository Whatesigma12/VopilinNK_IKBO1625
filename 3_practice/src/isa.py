"""Instruction set and intermediate representation for variant 8."""

from dataclasses import dataclass

LOAD = 6
READ = 1
STORE = 3
SQRT = 5
OPCODE_BITS = 3
WORD_BYTES = 5
ZERO = 0
MNEMONICS = {"LOAD": LOAD, "READ": READ, "STORE": STORE, "SQRT": SQRT}
OPERAND_BITS = {LOAD: 32, READ: 15, STORE: 11, SQRT: 11}


@dataclass(frozen=True)
class Instruction:
    """Two unsigned fields A (opcode) and B (operand)."""

    opcode: int
    operand: int

    def __post_init__(self):
        """Reject unknown opcodes and operands outside their bit field."""
        width = OPERAND_BITS.get(self.opcode)
        if width is None:
            raise ValueError(f"Unknown opcode: {self.opcode}")
        if not ZERO <= self.operand < (1 << width):
            raise ValueError(f"Operand {self.operand} exceeds {width} bits")

    def fields(self):
        """Return the field representation used in the specification."""
        return f"A={self.opcode}, B={self.operand}"
