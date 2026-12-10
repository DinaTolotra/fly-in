from dataclasses import dataclass


@dataclass
class Config:
    map_path_str: str
    drone_count_max_included: int
    hub_count_max_included: int
    gui_mode: bool


config = Config(
    map_path_str="maps/easy/01_linear_path.txt",
    drone_count_max_included=250,
    hub_count_max_included=250,
    gui_mode=False
)
