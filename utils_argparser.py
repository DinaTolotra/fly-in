import argparse

from pathlib import Path
import config


class ArgParser:
    def __init__(self) -> None:
        self.parser = argparse.ArgumentParser(
            prog="fly-in",
            description="A parallel path-finding simulation."
        )
        self.parser.add_argument(
            "map_file",
            nargs="?",
            type=Path,
            default=config.config.map_path_str,
            help="map file to inspect (default: %(default)s)",
        )
        self.arg = self.parser.parse_args()

    @property
    def path(self) -> Path:
        try:
            return self.arg.map_file
        except Exception:
            raise RuntimeError("path not found in arg")
