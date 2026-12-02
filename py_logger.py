from py_model import Drone, Hub, Connection
from py_model import HubList, HubRole, HubType


class Logger:
    def __init__(self) -> None:
        pass

    def print_drone(self, drone_list: list[Drone]) -> None:
        print("\nDrone:")
        print(f" + count: \t{len(drone_list)}")

    def print_hub(self, hub_list: HubList) -> None:
        print("\nHub:")
        print(f" + count: \t{len(hub_list)}")
        print(f" + start hub: \t{hub_list.start_hub}")
        print(f" + end hub: \t{hub_list.end_hub}")
        for hub in hub_list.data:
            if hub == hub_list.start_hub:
                continue
            elif hub == hub_list.end_hub:
                continue
            print(f" + hub: \t{hub}")

    def print_connection(self, conn_list: list[Connection]) -> None:
        print("\nConnection:")
        print(f" + count: \t{len(conn_list)}")
        for conn in conn_list:
            print(f" + connection: \t{conn}")

    def print_map_validity(self, is_valide: bool) -> None:
        print("\nMap validity: ", end="")
        if is_valide:
            print("✓ Valide")
        else:
            print("✗ Invalide")

    def print_error(self, msg: str) -> None:
        print(f"\nERROR: {msg}")
