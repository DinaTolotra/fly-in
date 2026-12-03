from py_model_base import Hub, Connection


class HubList:
    def __init__(self, hubs: list[Hub], start_hub: Hub, end_hub: Hub) -> None:
        self._data = hubs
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


class Path:
    def __init__(
            self,
            path: list[int],
            cost: int,
            hub_list: HubList,
            conn_list: list[Connection]
            ) -> None:
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._path_raw = path
        self._cost = cost
        self._path: list[Hub | Connection] = []
        conn_dict = {
            (conn.first, conn.second)
            if conn.first.hub_id < conn.second.hub_id
            else (conn.second, conn.first): conn
            for conn in conn_list
        }
        for i in range(len(self._path_raw) - 1):
            i1 = self._path_raw[i]
            i2 = self._path_raw[i + 1]
            h1 = hub_list.by_id(i1)
            h2 = hub_list.by_id(i2)
            if h1 is None or h2 is None:
                raise RuntimeError("invalid hub id in raw path")
            if i1 < i2:
                conn = conn_dict.get((h1, h2), None)
            else:
                conn = conn_dict.get((h2, h1), None)
            if conn is None:
                raise RuntimeError("connection not found")
            self._path.append(h1)
            self._path.append(conn)
        self._path.append(hub_list.end_hub)

    @property
    def cost(self) -> int:
        return self._cost

    @property
    def path(self) -> list[Hub | Connection]:
        return self._path

    def __str__(self) -> str:
        return " ".join([
            f"#{elem.hub_id}"
            if isinstance(elem, Hub)
            else f"--[{int(elem.second.hub_type.cost)}]"
            f"[P{int(elem.second.hub_type.priority)}]-->"
            for elem in self._path
        ])
