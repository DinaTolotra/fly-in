"""Parse command-line options for map selection and GUI mode."""

import argparse

from pathlib import Path
import py_config


class ArgParser:
    """Parse the map path and optional GUI command-line flag."""

    def __init__(self) -> None:
        """Configure and parse the application command-line arguments."""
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
            help="show the simulation in a Tkinter window",
        )
        self.arg = self.parser.parse_args()

    @property
    def path(self) -> Path:
        """Return the selected map file path."""
        try:
            map_file = self.arg.map_file
        except Exception:
            raise RuntimeError("path not found in arg")
        if isinstance(map_file, Path):
            return map_file
        raise RuntimeError("invalid path type in arg")

    @property
    def gui_mode(self) -> bool:
        """Return whether graphical mode was requested."""
        gui = self.arg.gui
        if isinstance(gui, bool):
            return gui
        raise RuntimeError("invalid gui type in arg")
