from py_model import Drone
from py_model import HubList, ConnectionList
import py_config


class DroneChecker:
    """Check drone count
    """

    def __init__(self, drone_list: list[Drone]) -> None:
        drone_count = len(drone_list)
        if drone_count <= 0:
            raise ValueError("invalid drone count: at least 1 drone")
        elif drone_count > py_config.config.drone_count_max_included:
            max_count = py_config.config.drone_count_max_included
            raise ValueError(f"invalid drone count: at most {max_count} drone")


class ConnectionChecker:
    """Check connection duplicate and self-loop
    """

    def __init__(self, conn_list: ConnectionList, hub_list: HubList) -> None:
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
    """Check Hub position overlap
    """

    def __init__(self, hub_list: HubList) -> None:
        hub_pos = {hub.position for hub in hub_list.data}
        for hub in hub_list.data:
            try:
                hub_pos.remove(hub.position)
            except KeyError:
                raise ValueError(
                    "overlaping hub at "
                    f"({int(hub.position[0])}, {int(hub.position[1])})"
                )


class MapChecker:
    """Run specialized data checker
    """

    def __init__(
            self, drone_list: list[Drone],
            hub_list: HubList,
            conn_list: ConnectionList
            ) -> None:
        _ = DroneChecker(drone_list)
        _ = ConnectionChecker(conn_list, hub_list)
        _ = HubChecker(hub_list)


__all__ = [
    "MapChecker"
]
