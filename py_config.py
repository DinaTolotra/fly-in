"""Store default paths and simulation limits."""

from dataclasses import dataclass


@dataclass
class Config:
    """Hold application defaults and map-size limits."""

    map_path_str: str
    drone_count_max_included: float
    hub_count_max_included: float
    yen_path_count_included: int
    gui_mode: bool


config = Config(
    map_path_str="maps/easy/01_linear_path.txt",
    drone_count_max_included=float("inf"),
    hub_count_max_included=float("inf"),
    yen_path_count_included=2,
    gui_mode=False
)
