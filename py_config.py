from dataclasses import dataclass


@dataclass
class Config:
    map_path_str: str
    drone_count_max_included: int


config = Config(
    map_path_str="maps/easy/01_linear_path.txt",
    drone_count_max_included=50
)
