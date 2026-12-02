from py_model import Drone
import py_config


class DroneChecker:
    def __init__(self, drone_list: list[Drone]) -> None:
        drone_count = len(drone_list)
        if drone_count <= 0:
            raise ValueError("invalid drone count: at least 1 drone")
        elif drone_count > py_config.config.drone_count_max_included:
            max_count = py_config.config.drone_count_max_included
            raise ValueError(f"invalid drone count: at most {max_count} drone")


class MapChecker:
    def __init__(self, drone_list: list[Drone]) -> None:
        _ = DroneChecker(drone_list)
