"""Tests of the unary square root instruction."""

import math
import unittest

from src.interpreter import VirtualMachine
from src.isa import Instruction, SQRT
from test_interpreter import execute_example


class SquareRootTests(unittest.TestCase):
    """Verify integer and fractional square roots and the operand."""

    def test_example(self):
        """SQRT saves a result in memory without modifying the accumulator."""
        vm = execute_example("sqrt.csv")
        self.assertEqual(vm.read(300), 9)
        self.assertAlmostEqual(vm.read(301), math.sqrt(2))
        self.assertEqual(vm.read(302), 2)

    def test_zero(self):
        """The square root of zero is zero."""
        vm = VirtualMachine(b"")
        vm.execute(Instruction(SQRT, 50))
        self.assertEqual(vm.read(50), 0)

    def test_negative(self):
        """A negative square root raises an error instead of writing data."""
        vm = VirtualMachine(b"")
        vm.accumulator = -1
        with self.assertRaises(ValueError):
            vm.execute(Instruction(SQRT, 50))
        self.assertEqual(vm.read(50), 0)
