"""Validate drone maps before route planning."""

from py_model import Drone, Hub
from py_model import HubList, ConnectionList
from py_model import HubType
import py_config


class DroneChecker:
    """Validate the number of drones in a map."""

    def __init__(self, drone_list: list[Drone]) -> None:
        """Raise ValueError when the drone count is outside its limits."""
        drone_count = len(drone_list)
        if drone_count <= 0:
            raise ValueError("invalid drone count: at least 1 drone")
        elif drone_count > py_config.config.drone_count_max_included:
            max_count = py_config.config.drone_count_max_included
            raise ValueError(f"invalid drone count: at most {max_count} drone")


class ConnectionChecker:
    """Reject missing, duplicate, or self-loop connections."""

    def __init__(self, conn_list: ConnectionList, hub_list: HubList) -> None:
        """Validate that connections are unique and have distinct endpoints."""
        conn_count = len(conn_list)
        hub_pair = {
            (h1, h2) if h1.hub_id < h2.hub_id else (h2, h1)
            for h1 in hub_list.data
            for h2 in hub_list.data
        }
        hub_pair = hub_pair.difference({
            (hub, hub) for hub in hub_list.data
        })
        if conn_count <= 0:
            raise ValueError("invalid connection count: at least 1 connection")
        for conn in conn_list.data:
            try:
                hub_pair.remove(
                    (conn.first, conn.second)
                    if conn.first.hub_id < conn.second.hub_id
                    else (conn.second, conn.first)
                )
            except KeyError:
                if conn.first == conn.second:
                    raise ValueError(
                        f"self-loop detected at #{conn.first.hub_id}"
                    )
                raise ValueError(
                    "duplicate connection between "
                    f"#{conn.first.hub_id} and #{conn.second.hub_id}"
                )


class HubChecker:
    """Validate hub count and ensure hub coordinates do not overlap."""

    def __init__(self, hub_list: HubList) -> None:
        """Validate hub count and coordinate uniqueness."""
        max_count = py_config.config.hub_count_max_included
        if len(hub_list) > max_count:
            raise ValueError(
                f"invalid drone count: at most {max_count} drone"
            )
        hub_pos = {hub.position for hub in hub_list.data}
        for hub in hub_list.data:
            try:
                hub_pos.remove(hub.position)
            except KeyError:
                raise ValueError(
                    "overlaping hub at "
                    f"({int(hub.position[0])}, {int(hub.position[1])})"
                )


class PathChecker:
    """Ensure a valid route connects the start and end hubs."""

    def __init__(self, hub_list: HubList, conn_list: ConnectionList) -> None:
        """Raise ValueError when no unblocked start-to-end path exists."""
        connected: set[Hub] = set()
        connected.add(hub_list.start_hub)
        while hub_list.end_hub not in connected:
            new_connected: set[Hub] = set()
            for conn in conn_list.data:
                if conn.first.hub_type == HubType.BLOCKED:
                    continue
                if conn.second.hub_type == HubType.BLOCKED:
                    continue
                if conn.first in connected:
                    new_connected.add(conn.second)
                elif conn.second in connected:
                    new_connected.add(conn.first)
            if not new_connected.difference(connected):
                raise ValueError("no valid path from start hub to end hub")
            connected.update(new_connected)


class MapChecker:
    """Run all map-level validation checks."""

    def __init__(
            self, drone_list: list[Drone],
            hub_list: HubList,
            conn_list: ConnectionList
            ) -> None:
        """Run drone, connection, hub, and reachability checks."""
        _ = DroneChecker(drone_list)
        _ = ConnectionChecker(conn_list, hub_list)
        _ = HubChecker(hub_list)
        _ = PathChecker(hub_list, conn_list)


__all__ = [
    "MapChecker"
]
