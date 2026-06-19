"""CLI command implementations."""

import logging
import sys

logger = logging.getLogger(__name__)


def run(args):
    """Dispatch to the correct command handler."""
    handlers = {
        "greet": _greet,
    }
    handler = handlers.get(args.command)
    if handler:
        handler(args)
    else:
        logger.error("Unknown command: %s", args.command)
        sys.exit(1)


def _greet(args):
    out = f"Hello, {args.name}!"
    logger.debug("Greeting: %s", out)
    _write(args, out)


def _write(args, text: str):
    if args.output == "-":
        print(text)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text + "\n")
