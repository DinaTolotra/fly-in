"""Parse map files into the application's model objects."""

from pathlib import Path
from os import access, R_OK
import re

from py_model import Hub, Connection, Drone
from py_model import HubRole, HubType
from py_model import HubList, ConnectionList
import py_config


class ParseError(Exception):
    """Report a map parsing failure with its file and line number."""

    def __init__(
        self,
        file: str,
        line_nb: int,
        msg: str,
        *args: object
    ) -> None:
        """Format a parse error with its source file and line number."""
        message = f"failed to parse config file {file} lines {line_nb}: {msg}"
        super().__init__(message, *args)


class Parser():
    """Parse a map file into drones, hubs, and connections."""

    def __init__(self, path: Path) -> None:
        """Check, read, and prepare parsing patterns for a map file."""
        if not Parser._check_file_permission(path):
            raise ValueError(f"invalid path: {path.absolute()}")
        self.file = path
        self.data = Parser._read_file(path)
        self.drone_count_pattern = re.compile(
            r"^nb_drones: (?P<nb>[0-9]+)$"
        )
        self.hub_pattern = re.compile(
            r"^(?P<role>[a-zA-Z_]+):\s+(?P<name>[^- ]+)\s+"
            r"(?P<x>-?[0-9]+)\s+(?P<y>-?[0-9]+)"
            r"(?:\s+\[(?P<metadata>[^]]*)\])?$"
        )
        self.connection_pattern = re.compile(
            r"^connection:\s+(?P<first>[^- ]+)-"
            r"(?P<second>[^- ]+)"
            r"(?:\s+\[max_link_capacity=(?P<capacity>[0-9]+)\])?$"
        )
        self.connection_last_id = 0
        self.hub_last_id = 0
        self.start_hub: Hub | None = None
        self.end_hub: Hub | None = None

    def parse(
        self,
    ) -> tuple[list[Drone], HubList, ConnectionList]:
        """Parse the complete map and return its model objects."""
        drone_count: int | None = None
        hub_dict: dict[str, Hub] = {}
        conn_list: list[Connection] = []
        has_start_hub, has_end_hub = False, False

        for line_nb, raw_line in enumerate(self.data, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            if len(line) == 0:
                continue

            if drone_count is None:
                drone_count = self.get_drone_count(line_nb)
                if drone_count is not None:
                    continue

            if line.startswith("connection:"):
                conn_list.append(self.get_connection(line_nb, hub_dict))
                continue

            hub = self.get_hub(line_nb)
            if hub.hub_name in hub_dict:
                raise ParseError(
                    self.file.absolute().name,
                    line_nb,
                    f"duplicate hub name: {hub.hub_name}"
                )
            if hub.hub_role is HubRole.START:
                if has_start_hub:
                    raise ParseError(
                        self.file.absolute().name, line_nb,
                        "duplicate start hub"
                    )
                else:
                    has_start_hub = True
            elif hub.hub_role is HubRole.END:
                if has_end_hub:
                    raise ParseError(
                        self.file.absolute().name, line_nb,
                        "duplicate end hub"
                    )
                else:
                    has_end_hub = True
            hub_dict[hub.hub_name] = hub

        if drone_count is None:
            raise ParseError(
                self.file.absolute().name,
                1,
                "missing drone count"
            )
        if self.start_hub is None:
            raise ParseError(
                self.file.absolute().name,
                1,
                "missing start hub"
            )
        if self.end_hub is None:
            raise ParseError(
                self.file.absolute().name,
                1,
                "missing end hub"
            )

        hub_list = HubList(
            list(hub_dict.values()),
            self.start_hub,
            self.end_hub
        )

        drone_list = [
            Drone() for _ in range(drone_count)
        ]

        return (
            drone_list,
            hub_list,
            ConnectionList(conn_list)
        )

    def get_drone_count(self, line_nb: int) -> int:
        """Read and validate the drone count on the given line."""
        if line_nb > len(self.data):
            raise ValueError(f"invalid line number: {line_nb}")
        line = self.data[line_nb - 1]
        line = line.strip()
        drone_count = 0
        match = self.drone_count_pattern.fullmatch(line)
        if match is None:
            raise ParseError(
                self.file.absolute().name, line_nb,
                "first non-comment line must be drone count"
            )
        drone_count = int(match.group("nb"))
        if drone_count > py_config.config.drone_count_max_included:
            max_count = py_config.config.drone_count_max_included
            raise ParseError(
                self.file.absolute().name,
                line_nb,
                f"invalid drone count: at most {max_count} drone"
            )
        return drone_count

    def get_connection(
        self,
        line_nb: int,
        hubs: dict[str, Hub]
    ) -> Connection:
        """Parse a connection and resolve its endpoint hubs."""
        if line_nb > len(self.data):
            raise ValueError(f"invalid line number: {line_nb}")
        line = self.data[line_nb - 1]
        line = line.strip()
        match = self.connection_pattern.fullmatch(line)
        if match is None:
            raise ParseError(
                self.file.absolute().name, line_nb,
                "invalid connection declaration"
            )
        first = hubs.get(match.group("first"))
        second = hubs.get(match.group("second"))
        if first is None or second is None:
            raise ParseError(
                self.file.absolute().name, line_nb,
                "unknown hub refered in connection"
            )
        connection = Connection(
            connection_id=self.connection_last_id,
            first=first,
            second=second,
            max_link_capacity=1,
        )
        self.connection_last_id += 1
        capacity = match.group("capacity")
        if capacity is not None:
            link_capacity = int(capacity)
            if link_capacity < 1:
                raise ParseError(
                    self.file.absolute().name,
                    line_nb,
                    "max_link_capacity must be positive and non-null"
                )
            connection.max_link_capacity = link_capacity
        return connection

    def get_hub(self, line_nb: int) -> Hub:
        """Parse one hub declaration and its optional metadata."""
        if line_nb > len(self.data):
            raise ValueError(f"invalid line number: {line_nb}")
        line = self.data[line_nb - 1]
        line = line.strip()
        match = self.hub_pattern.fullmatch(line)
        if match is None:
            raise ParseError(
                self.file.absolute().name,
                line_nb,
                "invalid hub declaration"
            )

        name = match.group("name")
        metadata: dict[str, str] = {}
        metadata_text = match.group("metadata")
        if metadata_text:
            for item in metadata_text.split():
                key, separator, value = item.partition("=")
                if not separator or not value or key in metadata:
                    raise ParseError(
                        self.file.absolute().name, line_nb,
                        f"invalid hub metadata format: {item}"
                    )
                if key not in {"zone", "color", "max_drones"}:
                    raise ParseError(
                        self.file.absolute().name, line_nb,
                        f"unknown hub metadata: {key}"
                    )
                metadata[key] = value

        try:
            role = HubRole(match.group("role"))
        except ValueError as error:
            raise ParseError(
                self.file.absolute().name,
                line_nb,
                f"invalid hub role: {match.group('role')}"
            ) from error

        hub_type = HubType.NORMAL
        if "zone" in metadata:
            try:
                hub_type = HubType(metadata["zone"])
            except ValueError as error:
                raise ParseError(
                    self.file.absolute().name,
                    line_nb,
                    f"invalid hub type: {metadata['zone']}"
                ) from error

        color = metadata.get("color")
        if (
            color is not None
            and re.fullmatch(r"[a-z]+", color) is None
        ):
            raise ParseError(
                self.file.absolute().name,
                line_nb,
                f"invalid hub color: {color}"
            )

        try:
            max_drones = int(metadata.get("max_drones", "1"))
        except ValueError as error:
            raise ParseError(
                self.file.absolute().name,
                line_nb,
                "max_drones must be a positive integer"
            ) from error
        if max_drones < 1:
            raise ParseError(
                self.file.absolute().name,
                line_nb,
                "max_drones must be positive integer"
            )

        hub = Hub(
            hub_id=self.hub_last_id,
            hub_role=role,
            hub_name=name,
            position=(int(match.group("x")), int(match.group("y"))),
            hub_type=hub_type,
            color=color,
            max_drone=max_drones,
        )
        if hub.hub_role is HubRole.START:
            if self.start_hub is None:
                self.start_hub = hub
            else:
                raise ParseError(
                    self.file.absolute().name,
                    line_nb,
                    "redundant start_hub"
                )
        elif hub.hub_role is HubRole.END:
            if self.end_hub is None:
                self.end_hub = hub
            else:
                raise ParseError(
                    self.file.absolute().name,
                    line_nb,
                    "redundant end_hub"
                )
        self.hub_last_id += 1
        return hub

    @staticmethod
    def _read_file(file: Path) -> list[str]:
        """Read a map file as UTF-8 lines."""
        data: list[str]
        try:
            with open(file, "r", encoding="utf-8") as f:
                data = f.readlines()
            return data
        except UnicodeDecodeError as error:
            raise RuntimeError("unexpected file encoding") from error
        except KeyboardInterrupt as error:
            raise RuntimeError("operation interupted by user") from error
        except OSError as error:
            raise RuntimeError("system-level I/O error occured") from error

    @staticmethod
    def _check_file_permission(file: Path) -> bool:
        """Return whether the path is a readable regular file."""
        return file.exists() and file.is_file() and access(file, R_OK)
