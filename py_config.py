from dataclasses import dataclass


@dataclass
class Config:
    map_path_str: str
    drone_count_max_included: float
    hub_count_max_included: float
    gui_mode: bool


config = Config(
    map_path_str="maps/easy/01_linear_path.txt",
    drone_count_max_included=float("inf"),
    hub_count_max_included=float("inf"),
    gui_mode=False
)
