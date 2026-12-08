from py_model_base import Hub, Drone, Connection


class Moving(Drone.Action):
    def __init__(self, src: Hub, dst: Hub, conn: Connection) -> None:
        super().__init__()
        self._src = src
        self._dst = dst
        self._conn = conn

    @property
    def position(self) -> Hub:
        return self._src

    @property
    def target(self) -> Hub:
        return self._dst

    @property
    def connection(self) -> Connection:
        return self._conn


class Waiting(Drone.Action):
    def __init__(self, at: Hub, restricted: bool = False) -> None:
        super().__init__()
        self._position = at
        self._restricted = restricted

    @property
    def position(self) -> Hub:
        return self._position

    @property
    def target(self) -> Hub:
        return self._position

    @property
    def is_restricted(self) -> bool:
        return self._restricted
