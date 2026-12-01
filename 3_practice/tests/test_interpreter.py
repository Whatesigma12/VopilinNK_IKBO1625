"""Tests of unified memory, execution and CSV output."""

import csv
import tempfile
import unittest
from pathlib import Path

from src.assembler import assemble, read_program
from src.interpreter import VirtualMachine
from src.isa import Instruction, LOAD, STORE
from src.machine_code import encode
from test_assembler import EXAMPLES


def execute_example(name):
    """Assemble and run an example file; return the final machine."""
    vm = VirtualMachine(assemble(read_program(EXAMPLES / name)))
    vm.run()
    return vm


class InterpreterTests(unittest.TestCase):
    """Check basic memory operations and invalid inputs."""

    def test_copy(self):
        """Copy three initialized cells into another memory region."""
        vm = execute_example("copy.csv")
        self.assertEqual([vm.read(i) for i in range(100, 103)], [11, 22, 33])
        self.assertEqual([vm.read(i) for i in range(200, 203)], [11, 22, 33])

    def test_unified_memory(self):
        """Overwrite a future instruction and execute the modified word."""
        word = int.from_bytes(encode(Instruction(LOAD, 42)), "little")
        program = [Instruction(LOAD, word), Instruction(STORE, 2),
                   Instruction(LOAD, 99)]
        vm = VirtualMachine(assemble(program))
        vm.run()
        self.assertEqual(vm.accumulator, 42)
        self.assertEqual(vm.read(2), word)

    def test_dump(self):
        """Verify inclusive CSV address range and zero-filled cells."""
        vm = execute_example("copy.csv")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dump.csv"
            vm.dump(path, 199, 202)
            with path.open(newline="", encoding="utf-8") as source:
                rows = list(csv.reader(source))
        self.assertEqual(rows, [["address", "value"], ["199", "0"],
                               ["200", "11"], ["201", "22"], ["202", "33"]])

    def test_errors(self):
        """Reject malformed code, negative addresses and reversed ranges."""
        with self.assertRaises(ValueError):
            VirtualMachine(b"\x06")
        vm = VirtualMachine(b"")
        with self.assertRaises(ValueError):
            vm.read(-1)
        with self.assertRaises(ValueError):
            vm.dump(Path("unused.csv"), 2, 1)
