from dataclasses import dataclass


@dataclass
class Config:
    map_path_str: str


config = Config(
    map_path_str="maps/easy/01_linear_path.txt"
)
