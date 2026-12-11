"""Define core hub, connection, and drone model types."""

from pydantic import BaseModel, Field
from typing import Annotated, Optional
from enum import Enum
from math import inf
from abc import ABC, abstractmethod


class HubRole(Enum):
    """Identify a hub as regular, start, or destination."""

    HUB = "hub"
    START = "start_hub"
    END = "end_hub"


class HubType(Enum):
    """Identify a hub's movement behavior and routing preference."""

    PRIORITY = "priority"
    NORMAL = "normal"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"

    @property
    def priority(self) -> float:
        """Return this zone type's pathfinding preference weight."""
        if self == HubType.PRIORITY:
            return 0.
        elif self == HubType.NORMAL:
            return 1.
        elif self == HubType.RESTRICTED:
            return 1.
        elif self == HubType.BLOCKED:
            return inf
        else:
            raise ValueError(f"Unknown hub type: {self}")

    @property
    def cost(self) -> float:
        """Return the movement cost associated with this zone type."""
        if self == HubType.PRIORITY:
            return 1.
        elif self == HubType.NORMAL:
            return 1.
        elif self == HubType.RESTRICTED:
            return 2.
        elif self == HubType.BLOCKED:
            return inf
        else:
            raise ValueError(f"Unknown hub type: {self}")


class Hub(BaseModel):
    """Store a zone's identity, position, type, color, and capacity."""

    hub_id: Annotated[int, Field(ge=0, default=0)]
    hub_role: Annotated[HubRole, Field(default=HubRole.HUB)]
    hub_name: Annotated[str, Field(pattern="^[^- ]+$")]
    position: Annotated[tuple[float, float], Field()]
    hub_type: Annotated[HubType, Field(default=HubType.NORMAL)]
    color: Annotated[
        Optional[str],
        Field(default=None, pattern="^[a-zA-Z0-9]+$")
    ]
    max_drone: Annotated[float, Field(default=1, ge=1)]

    def __str__(self) -> str:
        """Return the hub's name."""
        return self.hub_name

    def __eq__(self, other: object) -> bool:
        """Compare hubs by name."""
        if not isinstance(other, Hub):
            return NotImplemented
        return self.hub_name == other.hub_name

    def __hash__(self) -> int:
        """Hash the hub by name for use in sets and dictionaries."""
        return hash(self.hub_name)


class Connection(BaseModel):
    """Store a bidirectional link between two hubs and its capacity."""

    connection_id: Annotated[int, Field(ge=0, default=0)]
    first: Annotated[Hub, Field()]
    second: Annotated[Hub, Field()]
    max_link_capacity: Annotated[int, Field(default=1, ge=1)]

    def __str__(self) -> str:
        """Format the connection using its endpoint names."""
        return (
            f"{self.first}-"
            f"{self.second}"
        )

    def __hash__(self) -> int:
        """Hash the connection by its endpoints."""
        return hash((self.first, self.second))


class Drone:
    """Store a drone's identifier and its scheduled actions."""

    last_id = 0

    class Action(ABC):
        """Define the interface shared by drone movement actions."""

        def __init__(self) -> None:
            """Initialize the abstract action base."""
            super().__init__()

        @property
        @abstractmethod
        def position(self) -> Hub:
            """Return the hub from which this action is evaluated."""
            ...

        @property
        @abstractmethod
        def target(self) -> Hub:
            """Return the hub targeted by this action."""
            ...

        def __str__(self) -> str:
            """Return a generic action label."""
            return "action"

    def __init__(self) -> None:
        """Assign a unique ID and initialize an empty action schedule."""
        self._id = Drone.last_id
        Drone.last_id += 1
        self._action_list: list[Drone.Action] = []

    @property
    def id(self) -> int:
        """Return this drone's zero-based identifier."""
        return self._id

    @property
    def action_count(self) -> int:
        """Return the number of scheduled actions."""
        return len(self._action_list)

    def get_action(self, index: int) -> Action:
        """Return the scheduled action at the requested index."""
        if index < 0:
            index = 0
        elif index > self.action_count:
            index = self.action_count - 1
        return self._action_list[index]

    def do(self, action: Action) -> None:
        """Append an action to this drone's schedule."""
        self._action_list.append(action)
