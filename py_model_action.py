from py_model_base import Hub, Drone


class Moving(Drone.Action):
    def __init__(self, src: Hub, dst: Hub) -> None:
        super().__init__()
        self._src = src
        self._dst = dst

    @property
    def target(self) -> Hub | None:
        return self._dst

    def __str__(self) -> str:
        return f"moving from #{self._src.hub_id} to #{self._dst.hub_id}"


class Waiting(Drone.Action):
    def __init__(self, at: Hub) -> None:
        super().__init__()
        self._position = at

    @property
    def target(self) -> Hub | None:
        return self._position

    def __str__(self) -> str:
        return f"waiting at #{self._position.hub_id}"


class Stopping(Drone.Action):
    def __init__(self) -> None:
        super().__init__()

    @property
    def target(self) -> Hub | None:
        return None

    def __str__(self) -> str:
        return "stopping"
