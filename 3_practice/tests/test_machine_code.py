"""Byte-level tests based on the specification."""

import unittest

from src.assembler import assemble, read_program
from src.machine_code import decode, encode, format_bytes
from test_assembler import EXAMPLES

EXPECTED = ["6e07000000", "691a000000", "eb1d000000", "851b000000"]


class MachineCodeTests(unittest.TestCase):
    """Check packing, unpacking and malformed input."""

    def test_reference_bytes(self):
        """All four encodings must match the assignment byte for byte."""
        program = read_program(EXAMPLES / "specification.csv")
        self.assertEqual(assemble(program).hex(), "".join(EXPECTED))
        for instruction, expected in zip(program, EXPECTED):
            self.assertEqual(encode(instruction), bytes.fromhex(expected))
            self.assertEqual(decode(bytes.fromhex(expected)), instruction)

    def test_format(self):
        """Check the required hexadecimal diagnostic output."""
        result = format_bytes(bytes.fromhex(EXPECTED[0]))
        self.assertEqual(result, "0x6E, 0x07, 0x00, 0x00, 0x00")

    def test_invalid_words(self):
        """Reject truncated words, unknown opcodes and nonzero padding."""
        for data in (b"", b"\x00" * 5, bytes.fromhex("0300010000")):
            with self.subTest(data=data), self.assertRaises(ValueError):
                decode(data)
