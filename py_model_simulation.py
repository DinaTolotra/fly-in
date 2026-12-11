"""Track drone positions and per-turn capacity reservations."""

from py_model import HubList, ConnectionList
from py_model import Connection
from py_model_base import Drone, Hub

import numpy as np


class DronePositionTracker:
    """Track each drone's current hub."""

    def __init__(
        self, drone_list: list[Drone], initial_hub: Hub
    ) -> None:
        """Initialize every drone at the supplied hub."""
        self._initial_hub = initial_hub
        self._positions = {
            drone: self._initial_hub for drone in drone_list
        }

    def reset(self) -> None:
        """Place every tracked drone back at the initial hub."""
        for drone in self._positions:
            self._positions[drone] = self._initial_hub

    def position_of(self, drone: Drone) -> Hub:
        """Return the current hub of a tracked drone."""
        return self._positions[drone]

    def move(self, drone: Drone, hub: Hub) -> None:
        """Update a tracked drone's current hub."""
        if drone not in self._positions:
            raise ValueError(f"unknown drone: {drone.id}")
        self._positions[drone] = hub


class SimulationModel:
    """Track remaining hub and connection capacity for each turn."""

    def __init__(
            self,
            tour_count: int,
            hub_list: HubList,
            conn_list: ConnectionList
            ) -> None:
        """Initialize per-turn hub and connection capacity arrays."""
        hub_count = len(hub_list)
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._tour_count = tour_count + 2
        self._hub_per_tour = np.zeros((hub_count, self._tour_count), float)
        self._conn_per_tour = np.zeros(
            (hub_count, hub_count, self._tour_count), int
        )
        for hub in self._hub_list.data:
            self._hub_per_tour[hub.hub_id][:] = hub.max_drone
        for conn in self._conn_list.data:
            i1 = conn.first.hub_id
            i2 = conn.second.hub_id
            self._conn_per_tour[i1][i2][:] = conn.max_link_capacity
            self._conn_per_tour[i2][i1][:] = conn.max_link_capacity

    def get_hub_cpt(self, hub_id: int, tour: int) -> float:
        """Return the remaining capacity of a hub for a turn."""
        if not (0 <= tour < self._tour_count):
            raise ValueError("tour out of range")
        if not (0 <= hub_id < len(self._hub_list)):
            raise ValueError("invalid hub id")
        cpt = self._hub_per_tour[hub_id][tour]
        if isinstance(float(cpt), float):
            return float(cpt)
        raise RuntimeError("invalid data type")

    def get_conn_cpt(self, conn: Connection, tour: int) -> int:
        """Return the remaining connection capacity for a turn."""
        if not (0 <= tour < self._tour_count):
            raise ValueError("tour out of range")
        i1 = conn.first.hub_id
        i2 = conn.second.hub_id
        cpt = self._conn_per_tour[i1][i2][tour]
        if isinstance(float(cpt), float):
            return int(cpt)
        raise RuntimeError("invalid data type")

    def decrement_hub_cpt(self, hub_id: int, tour: int) -> None:
        """Reserve one unit of hub capacity for a turn."""
        if not (0 <= tour < self._tour_count):
            raise ValueError("tour out of range")
        if not (0 <= hub_id < len(self._hub_list)):
            raise ValueError("invalid hub id")
        self._hub_per_tour[hub_id][tour] -= 1

    def decrement_conn_cpt(self, conn: Connection, tour: int) -> None:
        """Reserve one unit of connection capacity for a turn."""
        if not (0 <= tour < self._tour_count):
            raise ValueError("tour out of range")
        i1 = conn.first.hub_id
        i2 = conn.second.hub_id
        self._conn_per_tour[i1][i2][tour] -= 1
