from pydantic import BaseModel, Field
from typing import Annotated, Optional
from enum import Enum
from math import inf
from abc import ABC


class HubRole(Enum):
    HUB = "hub"
    START = "start_hub"
    END = "end_hub"


class HubType(Enum):
    PRIORITY = "priority"
    NORMAL = "normal"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"

    @property
    def priority(self) -> float:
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
    hub_id: Annotated[int, Field(ge=0, default=0)]
    hub_role: Annotated[HubRole, Field(default=HubRole.HUB)]
    hub_name: Annotated[str, Field(pattern="^[a-zA-Z0-9_]+$")]
    position: Annotated[tuple[float, float], Field()]
    hub_type: Annotated[HubType, Field(default=HubType.NORMAL)]
    color: Annotated[
        Optional[str],
        Field(default=None, pattern="^[a-zA-Z0-9]+$")
    ]
    max_drone: Annotated[float, Field(default=1, ge=1)]

    def __str__(self) -> str:
        return (
            f"#{self.hub_id:02d} {self.hub_name} "
            f"({int(self.position[0])}, {int(self.position[1])})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Hub):
            return NotImplemented
        return self.hub_name == other.hub_name

    def __hash__(self) -> int:
        return hash(self.hub_name)


class Connection(BaseModel):
    connection_id: Annotated[int, Field(ge=0, default=0)]
    first: Annotated[Hub, Field()]
    second: Annotated[Hub, Field()]
    max_link_capacity: Annotated[int, Field(default=1, ge=1)]

    def __str__(self) -> str:
        if self.first.hub_id < self.second.hub_id:
            return (
                f"#{self.connection_id:02d}"
                f" hub#{self.first.hub_id:02d}"
                f" -{self.max_link_capacity}->"
                f" hub#{self.second.hub_id:02d}"
            )
        return (
            f"#{self.connection_id:02d}"
            f" hub#{self.second.hub_id:02d}"
            f" -{self.max_link_capacity}->"
            f" hub#{self.first.hub_id:02d}"
        )

    def __hash__(self) -> int:
        return hash((self.first, self.second))


class Drone:
    last_id = 0

    class Action(ABC):
        def __init__(self) -> None:
            super().__init__()

        @property
        def position(self) -> Hub:
            ...

        @property
        def target(self) -> Hub:
            ...

        def __str__(self) -> str:
            return "action"

    def __init__(self) -> None:
        self._id = Drone.last_id
        Drone.last_id += 1
        self._action_list: list[Drone.Action] = []

    @property
    def id(self) -> int:
        return self._id

    @property
    def action_count(self) -> int:
        return len(self._action_list)

    def get_action(self, index: int) -> Action:
        if index < 0:
            index = 0
        elif index > self.action_count:
            index = self.action_count - 1
        return self._action_list[index]

    def do(self, action: Action) -> None:
        self._action_list.append(action)
