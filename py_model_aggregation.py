"""Provide collections, route objects, and action trackers."""

from py_model_base import Hub, Connection, Drone


class HubList:
    """Store hubs and expose their start, end, and ID lookups."""

    def __init__(
            self,
            hub_list: list[Hub],
            start_hub: Hub,
            end_hub: Hub
            ) -> None:
        """Store hubs and mark start and end hubs as unlimited."""
        self._data = hub_list
        self._start_hub = start_hub
        self._end_hub = end_hub
        self._start_hub.max_drone = float("inf")
        self._end_hub.max_drone = float("inf")

    def by_id(self, id: int) -> Hub | None:
        """Return a hub by ID, or None when the ID is out of range."""
        if 0 <= id < len(self):
            return self.data[id]
        return None

    def __len__(self) -> int:
        """Return the number of hubs."""
        return len(self.data)

    @property
    def data(self) -> list[Hub]:
        """Return hubs in ID order."""
        return self._data

    @property
    def start_hub(self) -> Hub:
        """Return the map's start hub."""
        return self._start_hub

    @property
    def end_hub(self) -> Hub:
        """Return the map's destination hub."""
        return self._end_hub


class ConnectionList:
    """Store connections and support endpoint and ID lookups."""

    def __init__(
            self,
            conn_list: list[Connection]
            ) -> None:
        """Store connections and index them by endpoint hub IDs."""
        self._data = conn_list
        self._conn_dict = {
            (conn.first.hub_id, conn.second.hub_id)
            if conn.first.hub_id < conn.second.hub_id
            else (conn.second.hub_id, conn.first.hub_id): conn
            for conn in self._data
        }

    def by_id(self, id: int) -> Connection | None:
        """Return a connection by ID, or None when out of range."""
        if 0 <= id < len(self):
            return self.data[id]
        return None

    def by_hub(self, h1: Hub, h2: Hub) -> Connection | None:
        """Return the connection between two hubs, if one exists."""
        if h1.hub_id < h2.hub_id:
            return self._conn_dict.get((h1.hub_id, h2.hub_id), None)
        else:
            return self._conn_dict.get((h2.hub_id, h1.hub_id), None)

    def __len__(self) -> int:
        """Return the number of connections."""
        return len(self.data)

    @property
    def data(self) -> list[Connection]:
        """Return the stored connections."""
        return self._data


class Path:
    """Represent an ordered route and its weighted cost."""

    def __init__(
            self, path: list[int],
            cost: int, hub_list: HubList,
            conn_list: ConnectionList
            ) -> None:
        """Resolve node IDs into hubs and store the route cost."""
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._path_raw = path
        self._cost = cost
        self._path: list[Hub] = []
        for hub_id in self._path_raw:
            self._path.append(self._hub_list.data[hub_id])

    @property
    def cost(self) -> int:
        """Return the route's total weight."""
        return self._cost

    @property
    def data(self) -> list[Hub]:
        """Return the route's hubs in travel order."""
        return self._path

    def get_hub(self, index: int) -> Hub:
        """Return the hub at the given route index."""
        if not (0 <= index < len(self._path)):
            raise ValueError("index out of range")
        return self._path[index]

    def get_connection(self, index: int) -> Connection:
        """Return the connection after the hub at the given index."""
        if not (0 <= index < len(self._path) - 1):
            raise ValueError("index out of range")
        conn = self._conn_list.by_hub(self._path[index], self._path[index + 1])
        if conn is None:
            raise RuntimeError("invalid connection found in path")
        return conn

    def __str__(self) -> str:
        """Format the route with hub IDs and destination weights."""
        return " ".join([
            f"#{self._path[i].hub_id}"
            f"--[{int(self._path[i + 1].hub_type.cost)}]"
            f"[P{int(self._path[i + 1].hub_type.priority)}]-->"
            for i in range(len(self._path) - 1)
        ]) + f" #{self._hub_list.end_hub.hub_id}"


class DroneActionTracker:
    """Track each drone's position in its action sequence."""

    def __init__(self, drone_list: list[Drone]) -> None:
        """Initialize each drone's action index."""
        self._action_index = {
            drone: 0 for drone in drone_list
        }

    def reset(self) -> None:
        """Reset every drone to the state before its first action."""
        for drone in self._action_index:
            self._action_index[drone] = -1

    def next_action(self, drone: Drone) -> Drone.Action | None:
        """Advance and return the drone's next action, if available."""
        action_index = self._action_index[drone] + 1
        if action_index < drone.action_count:
            self._action_index[drone] = action_index
            return drone.get_action(action_index)
        return None

    def current_action(self, drone: Drone) -> Drone.Action | None:
        """Return the drone's current action, if one is selected."""
        action_index = self._action_index[drone]
        if 0 <= action_index < drone.action_count:
            return drone.get_action(action_index)
        return None


class TurnTracker:
    """Provide scheduled actions and positions for each simulation turn."""

    def __init__(
        self, drone_list: list[Drone], initial_hub: Hub | None = None
    ) -> None:
        """Store the drones and optional starting hub for position lookup."""
        self._turn = 0
        self._drone_list = drone_list
        self._initial_hub = initial_hub
        self._max_turn = max(
            self._drone_list,
            key=lambda drone: drone.action_count
        ).action_count

    @property
    def max_turn(self) -> int:
        """Return the number of turns in the longest drone schedule."""
        return self._max_turn

    def get_action(self, turn: int) -> dict[Drone, Drone.Action]:
        """Return actions scheduled for the given zero-based turn."""
        return {
            drone: drone.get_action(turn)
            for drone in self._drone_list
            if turn < drone.action_count
        }

    def get_position(self, turn: int) -> dict[Drone, Hub]:
        """Return each drone's hub after the requested number of turns."""
        if self._initial_hub is None:
            raise ValueError("initial hub is required to track positions")
        if not 0 <= turn <= self._max_turn:
            raise ValueError("turn out of range")

        positions = {
            drone: self._initial_hub for drone in self._drone_list
        }
        for action_turn in range(turn):
            for drone in self._drone_list:
                if action_turn < drone.action_count:
                    positions[drone] = drone.get_action(action_turn).target
        return positions
