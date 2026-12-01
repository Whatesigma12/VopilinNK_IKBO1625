"""Execute machine code and export a CSV dump of unified memory."""

import argparse
import csv
import math
from pathlib import Path

from .isa import LOAD, READ, SQRT, STORE, WORD_BYTES, ZERO
from .machine_code import decode

WORD_LIMIT = 1 << (WORD_BYTES * 8)


def address_of(value):
    """Validate a nonnegative integral memory address."""
    if value < ZERO or int(value) != value:
        raise ValueError(f"Invalid memory address: {value}")
    return int(value)


class VirtualMachine:
    """Accumulator CPU with one sparse word-addressed memory."""

    def __init__(self, program):
        """Load command words into the same memory used for data."""
        if len(program) % WORD_BYTES:
            raise ValueError("Truncated binary program")
        self.memory = {}
        self.accumulator = ZERO
        self.pc = ZERO
        self.program_size = len(program) // WORD_BYTES
        for address in range(self.program_size):
            start = address * WORD_BYTES
            data = program[start:start + WORD_BYTES]
            self.memory[address] = int.from_bytes(data, "little")

    def read(self, address):
        """Read a memory cell; uninitialized cells contain zero."""
        return self.memory.get(address_of(address), ZERO)

    def write(self, address, value):
        """Write a numeric value to the shared address space."""
        self.memory[address_of(address)] = value

    def fetch(self):
        """Fetch the current word from unified memory and decode it."""
        word = self.read(self.pc)
        if not isinstance(word, int) or not ZERO <= word < WORD_LIMIT:
            raise ValueError(f"Invalid instruction word at {self.pc}")
        return decode(word.to_bytes(WORD_BYTES, "little"))

    def execute(self, instruction):
        """Execute an instruction according to variant 8 semantics."""
        opcode = instruction.opcode
        operand = instruction.operand
        if opcode == LOAD:
            self.accumulator = operand
        elif opcode == READ:
            self.accumulator = self.read(self.accumulator + operand)
        elif opcode == STORE:
            self.write(operand, self.accumulator)
        elif opcode == SQRT:
            self.write(operand, math.sqrt(self.accumulator))
        else:
            raise ValueError(f"Unsupported opcode: {opcode}")

    def run(self):
        """Fetch, decode and execute all loaded command addresses."""
        while self.pc < self.program_size:
            self.execute(self.fetch())
            self.pc += 1

    def dump(self, path, start, end):
        """Save the inclusive range of memory addresses to a CSV file."""
        start, end = address_of(start), address_of(end)
        if start > end:
            raise ValueError("Invalid dump range: start > end")
        with path.open("w", encoding="utf-8", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(("address", "value"))
            for address in range(start, end + 1):
                writer.writerow((address, self.read(address)))


def main(argv=None):
    """Load a binary program, execute it and dump the requested range."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path)
    parser.add_argument("dump", type=Path)
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    args = parser.parse_args(argv)
    try:
        vm = VirtualMachine(args.program.read_bytes())
        vm.run()
        vm.dump(args.dump, args.start, args.end)
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
    print(f"Executed instructions: {vm.pc}")
    print(f"Memory dump: {args.dump}")


if __name__ == "__main__":
    main()
