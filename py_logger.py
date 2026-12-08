from py_model import Drone
from py_model import HubList, ConnectionList


class Logger:
    def __init__(self) -> None:
        pass

    def print_error(self, msg: str) -> None:
        print(f"\nERROR: {msg}")
