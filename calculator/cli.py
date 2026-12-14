"""Command-line interface: python -m calculator add 2 3 (or: serve)"""

import argparse
import sys

from calculator.core import OPERATIONS


def parse_number(value):
    """Parse '3' as int and '3.5' as float."""
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            raise argparse.ArgumentTypeError(f"not a number: {value!r}")


def build_parser():
    parser = argparse.ArgumentParser(prog="calculator", description="Simple calculator")
    parser.add_argument("operation", choices=sorted(OPERATIONS))
    parser.add_argument("a", type=parse_number)
    parser.add_argument("b", type=parse_number)
    return parser


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["serve"]:
        from calculator.web import serve

        serve()
        return 0
    args = build_parser().parse_args(argv)
    try:
        result = OPERATIONS[args.operation](args.a, args.b)
    except ZeroDivisionError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(result)
    return 0
