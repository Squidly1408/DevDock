"""Entry point for the CLI application."""

import argparse
import logging
import sys

from cli import run

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="My CLI App",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose output")
    parser.add_argument("--output", "-o", default="-", help="Output file (default: stdout)")
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    # Example sub-command
    greet = subparsers.add_parser("greet", help="Print a greeting")
    greet.add_argument("name", nargs="?", default="World")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    if not args.command:
        parser.print_help()
        sys.exit(0)

    run(args)


if __name__ == "__main__":
    main()
