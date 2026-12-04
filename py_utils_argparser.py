import argparse

from pathlib import Path
import py_config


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
            default=py_config.config.map_path_str,
            help="map file to inspect (default: %(default)s)",
        )
        self.parser.add_argument(
            "--gui",
            action="store_true",
            default=py_config.config.gui_mode,
            help="enable GUI (default: %(default)s)"
        )
        self.arg = self.parser.parse_args()

    @property
    def path(self) -> Path:
        try:
            return self.arg.map_file
        except Exception:
            raise RuntimeError("path not found in arg")

    @property
    def gui(self) -> Path:
        try:
            return self.arg.gui
        except Exception:
            raise RuntimeError("gui flag not found in arg")
