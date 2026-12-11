"""Build a weighted matrix representation of the map graph."""

import numpy as np

from py_model import Drone
from py_model import HubList, ConnectionList


class Graph:
    """Build a weighted adjacency matrix from hubs and connections."""

    def __init__(
            self,
            drone_list: list[Drone],
            hub_list: HubList,
            conn_list: ConnectionList
            ) -> None:
        """Build weighted edges from the supplied hubs and connections."""
        self._drone_list = drone_list
        self._hub_list = hub_list
        self._conn_list = conn_list
        hub_count = len(self._hub_list)
        self._matrix = np.full((hub_count, hub_count), np.inf)
        np.fill_diagonal(self._matrix, 0)
        for conn in self._conn_list.data:
            i1 = conn.first.hub_id
            c1 = conn.first.hub_type.cost
            p1 = conn.first.hub_type.priority
            i2 = conn.second.hub_id
            c2 = conn.second.hub_type.cost
            p2 = conn.second.hub_type.priority
            self._matrix[i1][i2] = 1 + c2 + p2
            self._matrix[i2][i1] = 1 + c1 + p1

    @property
    def matrix(self) -> np.ndarray:
        """Return the graph's weighted adjacency matrix."""
        return self._matrix
