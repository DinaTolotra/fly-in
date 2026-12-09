from py_model_base import Hub, Connection, Drone


class HubList:
    def __init__(
            self,
            hub_list: list[Hub],
            start_hub: Hub,
            end_hub: Hub
            ) -> None:
        self._data = hub_list
        self._start_hub = start_hub
        self._end_hub = end_hub
        self._start_hub.max_drone = float("inf")
        self._end_hub.max_drone = float("inf")

    def by_id(self, id: int) -> Hub | None:
        if 0 <= id < len(self):
            return self.data[id]
        return None

    def __len__(self) -> int:
        return len(self.data)

    @property
    def data(self) -> list[Hub]:
        return self._data

    @property
    def start_hub(self) -> Hub:
        return self._start_hub

    @property
    def end_hub(self) -> Hub:
        return self._end_hub


class ConnectionList:
    def __init__(
            self,
            conn_list: list[Connection]
            ) -> None:
        self._data = conn_list
        self._conn_dict = {
            (conn.first.hub_id, conn.second.hub_id)
            if conn.first.hub_id < conn.second.hub_id
            else (conn.second.hub_id, conn.first.hub_id): conn
            for conn in self._data
        }

    def by_id(self, id: int) -> Connection | None:
        if 0 <= id < len(self):
            return self.data[id]
        return None

    def by_hub(self, h1: Hub, h2: Hub) -> Connection | None:
        if h1.hub_id < h2.hub_id:
            return self._conn_dict.get((h1.hub_id, h2.hub_id), None)
        else:
            return self._conn_dict.get((h2.hub_id, h1.hub_id), None)

    def __len__(self) -> int:
        return len(self.data)

    @property
    def data(self) -> list[Connection]:
        return self._data


class Path:
    def __init__(
            self, path: list[int],
            cost: int, hub_list: HubList,
            conn_list: ConnectionList
            ) -> None:
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._path_raw = path
        self._cost = cost
        self._path: list[Hub] = []
        for hub_id in self._path_raw:
            self._path.append(self._hub_list.data[hub_id])

    @property
    def cost(self) -> int:
        return self._cost

    @property
    def data(self) -> list[Hub]:
        return self._path

    def get_hub(self, index: int) -> Hub:
        if not (0 <= index < len(self._path)):
            raise ValueError("index out of range")
        return self._path[index]

    def get_connection(self, index: int) -> Connection:
        if not (0 <= index < len(self._path) - 1):
            raise ValueError("index out of range")
        conn = self._conn_list.by_hub(self._path[index], self._path[index + 1])
        if conn is None:
            raise RuntimeError("invalid connection found in path")
        return conn

    def __str__(self) -> str:
        return " ".join([
            f"#{self._path[i].hub_id}"
            f"--[{int(self._path[i + 1].hub_type.cost)}]"
            f"[P{int(self._path[i + 1].hub_type.priority)}]-->"
            for i in range(len(self._path) - 1)
        ]) + f" #{self._hub_list.end_hub.hub_id}"


class DroneActionTracker:
    def __init__(self, drone_list: list[Drone]) -> None:
        self._action_index = {
            drone: 0 for drone in drone_list
        }

    def reset(self) -> None:
        for drone in self._action_index:
            self._action_index[drone] = -1

    def next_action(self, drone: Drone) -> Drone.Action | None:
        action_index = self._action_index[drone] + 1
        if action_index < drone.action_count:
            self._action_index[drone] = action_index
            return drone.get_action(action_index)
        return None

    def current_action(self, drone: Drone) -> Drone.Action | None:
        action_index = self._action_index[drone]
        if 0 <= action_index < drone.action_count:
            return drone.get_action(action_index)
        return None


class TurnTracker:
    def __init__(
        self, drone_list: list[Drone], initial_hub: Hub | None = None
    ) -> None:
        self._turn = 0
        self._drone_list = drone_list
        self._initial_hub = initial_hub
        self._max_turn = max(
            self._drone_list,
            key=lambda drone: drone.action_count
        ).action_count

    @property
    def max_turn(self) -> int:
        return self._max_turn

    def get_action(self, turn: int) -> dict[Drone, Drone.Action]:
        return {
            drone: drone.get_action(turn)
            for drone in self._drone_list
            if turn < drone.action_count
        }

    def get_position(self, turn: int) -> dict[Drone, Hub]:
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
