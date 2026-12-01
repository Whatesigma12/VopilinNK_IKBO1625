"""Tests for the CSV language and intermediate representation."""

import unittest
from pathlib import Path

from src.assembler import parse_program, parse_row, read_program
from src.isa import Instruction

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class AssemblerTests(unittest.TestCase):
    """Verify all four commands and invalid inputs."""

    def test_specification_fields(self):
        """Match all A and B fields from pages 36 and 37."""
        program = read_program(EXAMPLES / "specification.csv")
        expected = [(6, 237), (1, 845), (3, 957), (5, 880)]
        self.assertEqual(program, [Instruction(*pair) for pair in expected])
        self.assertEqual(program[0].fields(), "A=6, B=237")

    def test_whitespace(self):
        """Allow blank lines, whitespace and lowercase mnemonics."""
        self.assertEqual(parse_program(["", " load , 2 "]), [
            Instruction(6, 2),
        ])

    def test_bad_rows(self):
        """Reject wrong fields, commands and out-of-range operands."""
        for row in (["LOAD"], ["NOPE", "1"], ["READ", "32768"],
                    ["STORE", "2048"], ["SQRT", "-1"], ["LOAD", "x"]):
            with self.subTest(row=row), self.assertRaises(ValueError):
                parse_row(row)

    def test_max_operand(self):
        """Allow the largest 32-bit unsigned constant."""
        self.assertEqual(parse_row(["LOAD", "4294967295"]).operand,
                         4294967295)
