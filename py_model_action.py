"""Define movement and waiting actions for drones."""

from py_model_base import Hub, Drone, Connection


class Moving(Drone.Action):
    """Represent a drone moving between adjacent hubs."""

    def __init__(self, src: Hub, dst: Hub, conn: Connection) -> None:
        """Store the source, destination, and traversed connection."""
        super().__init__()
        self._src = src
        self._dst = dst
        self._conn = conn

    @property
    def position(self) -> Hub:
        """Return the hub the drone leaves."""
        return self._src

    @property
    def target(self) -> Hub:
        """Return the hub the drone enters."""
        return self._dst

    @property
    def connection(self) -> Connection:
        """Return the connection used for movement."""
        return self._conn


class Waiting(Drone.Action):
    """Represent a drone waiting at its current hub."""

    def __init__(self, at: Hub, restricted: bool = False) -> None:
        """Store the waiting hub and restricted-transit state."""
        super().__init__()
        self._position = at
        self._restricted = restricted

    @property
    def position(self) -> Hub:
        """Return the hub where the drone waits."""
        return self._position

    @property
    def target(self) -> Hub:
        """Return the hub where the drone remains."""
        return self._position

    @property
    def is_restricted(self) -> bool:
        """Return whether the wait is transit through a restricted zone."""
        return self._restricted
