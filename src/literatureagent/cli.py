"""Command-line entry point for LiteratureAgent."""

import logging
import os

from literatureagent.server import main as server_main

logger = logging.getLogger("LiteratureAgent")


def main() -> None:
    log_level = os.getenv("LITERATURE_LOG_LEVEL", "INFO")
    logging.basicConfig(level=getattr(logging, log_level.upper(), logging.INFO))
    logger.info("Starting LiteratureAgent")
    server_main(log_level=log_level)


if __name__ == "__main__":
    main()
