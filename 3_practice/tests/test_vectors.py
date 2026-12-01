"""End-to-end checks for the three stage 5 vector programs."""

import csv
import math
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from src.assembler import main as assemble_cli
from src.interpreter import main as interpret_cli
from test_assembler import EXAMPLES

VECTORS = ([1, 4, 9, 16, 25], [0, 36, 49, 64, 100], [2, 3, 5, 10, 50])


class VectorTests(unittest.TestCase):
    """Assemble, execute and verify CSV results through both CLIs."""

    def test_vectors(self):
        """Each original five-element vector is replaced by its roots."""
        for index, vector in enumerate(VECTORS, start=1):
            with self.subTest(vector=index):
                rows = self.run_vector(index)
                self.assertEqual([int(row["address"]) for row in rows],
                                 list(range(100, 105)))
                for row, value in zip(rows, vector):
                    self.assertAlmostEqual(float(row["value"]),
                                           math.sqrt(value))

    def run_vector(self, index):
        """Call both CLI entry points and read the generated CSV dump."""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "vector.bin"
            dump = Path(folder) / "dump.csv"
            source = EXAMPLES / f"vector{index}.csv"
            output = StringIO()
            with redirect_stdout(output):
                assemble_cli([str(source), str(binary), "--test-mode"])
                interpret_cli([str(binary), str(dump), "100", "104"])
            self.assertIn("Instructions: 25", output.getvalue())
            self.assertIn("Executed instructions: 25", output.getvalue())
            with dump.open(newline="", encoding="utf-8") as result:
                return list(csv.DictReader(result))
