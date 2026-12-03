from py_model_base import Hub, Drone


class Moving(Drone.Action):
    def __init__(self, src: Hub, dst: Hub) -> None:
        super().__init__()
        self._src = src
        self._dst = dst


class Waiting(Drone.Action):
    def __init__(self, at: Hub) -> None:
        super().__init__()
        self._position = at


class Stopping(Drone.Action):
    def __init__(self) -> None:
        super().__init__()
