"""Pack and unpack the five-byte little-endian instruction words."""

from .isa import Instruction, OPCODE_BITS, WORD_BYTES

OPCODE_MASK = (1 << OPCODE_BITS) - 1


def encode(instruction):
    """Place A in bits 0..2 and B above it; fill unused bits with zero."""
    word = instruction.opcode | (instruction.operand << OPCODE_BITS)
    return word.to_bytes(WORD_BYTES, "little")


def decode(data):
    """Decode a complete word and validate its opcode and operand."""
    if len(data) != WORD_BYTES:
        raise ValueError("An instruction must contain five bytes")
    word = int.from_bytes(data, "little")
    return Instruction(word & OPCODE_MASK, word >> OPCODE_BITS)


def format_bytes(data):
    """Format bytes as hexadecimal values in the specification style."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
