"""Schedule drone routes against per-turn capacities."""

from py_model import Drone
from py_model import HubType
from py_model import SimulationModel, DronePositionTracker
from py_model import HubList, ConnectionList
from py_model import Moving, Waiting
from py_model import Path


class Simulation:
    """Schedule drone paths while tracking turn-based capacities."""

    def __init__(
            self,
            drone_list: list[Drone],
            hub_list: HubList,
            conn_list: ConnectionList,
            path_list: list[Path]
            ) -> None:
        """Initialize route scheduling and capacity tracking."""
        self._drone_list = drone_list
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._path_list = path_list
        self._tour_count = max(
            self._path_list,
            key=lambda p: p.cost
        ).cost + len(self._drone_list)
        self._sim_data = SimulationModel(
            self._tour_count,
            self._hub_list,
            self._conn_list
        )
        self._position_tracker = DronePositionTracker(
            self._drone_list,
            self._hub_list.start_hub,
        )

    @property
    def position_tracker(self) -> DronePositionTracker:
        """Return the tracker holding each drone's current hub."""
        return self._position_tracker

    def make_drone_follow_path(self, drone: Drone, path: Path) -> int:
        """Schedule one drone along a path and return its finish turn."""
        tour = 0
        for index in range(1, len(path.data)):
            curr_hub = self._position_tracker.position_of(drone)
            next_hub = path.get_hub(index)
            curr_conn = self._conn_list.by_hub(curr_hub, next_hub)
            if curr_conn is None:
                raise RuntimeError("invalid hub pair at path")
            is_restricted = next_hub.hub_type == HubType.RESTRICTED
            hub_cpt = self._sim_data.get_hub_cpt(next_hub.hub_id, tour)
            conn_cpt = self._sim_data.get_conn_cpt(curr_conn, tour)
            while tour < self._tour_count and (
                hub_cpt <= 0
                or conn_cpt <= 0
                or (
                    is_restricted
                    and self._sim_data.get_hub_cpt(
                        next_hub.hub_id, tour + 1
                    ) <= 0
                )
            ):
                drone.do(Waiting(curr_hub))
                self._sim_data.decrement_hub_cpt(curr_hub.hub_id, tour)
                tour += 1
                hub_cpt = self._sim_data.get_hub_cpt(next_hub.hub_id, tour)
                conn_cpt = self._sim_data.get_conn_cpt(curr_conn, tour)
            if tour == self._tour_count:
                return -1
            self._sim_data.decrement_hub_cpt(next_hub.hub_id, tour)
            self._sim_data.decrement_conn_cpt(curr_conn, tour)
            if is_restricted:
                self._sim_data.decrement_hub_cpt(next_hub.hub_id, tour + 1)
            self._position_tracker.move(drone, next_hub)
            drone.do(Moving(curr_hub, next_hub, curr_conn))
            if is_restricted:
                drone.do(Waiting(next_hub, True))
                tour += 2
            else:
                tour += 1
        return tour
