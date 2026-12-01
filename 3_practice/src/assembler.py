"""Translate a CSV assembly program into intermediate representation."""

import argparse
import csv
from pathlib import Path

from .isa import Instruction, MNEMONICS

FIELD_COUNT = 2


def parse_row(row):
    """Parse one CSV record containing a mnemonic and an integer."""
    if len(row) != FIELD_COUNT:
        raise ValueError("Expected mnemonic,operand")
    mnemonic = row[0].strip().upper()
    if mnemonic not in MNEMONICS:
        raise ValueError(f"Unknown mnemonic: {mnemonic}")
    return Instruction(MNEMONICS[mnemonic], int(row[1]))


def parse_program(source):
    """Read nonempty CSV records and report errors with line numbers."""
    instructions = []
    for number, row in enumerate(csv.reader(source, strict=True), start=1):
        if not row or not any(field.strip() for field in row):
            continue
        try:
            instructions.append(parse_row(row))
        except ValueError as error:
            raise ValueError(f"Line {number}: {error}") from error
    return instructions


def read_program(path):
    """Load a UTF-8 CSV program, optionally containing a BOM."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        return parse_program(source)


def main(argv=None):
    """Parse the CLI arguments and display fields in test mode."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test-mode", action="store_true")
    args = parser.parse_args(argv)
    try:
        instructions = read_program(args.source)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    if args.test_mode:
        for instruction in instructions:
            print(instruction.fields())


if __name__ == "__main__":
    main()
