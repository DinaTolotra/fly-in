from py_utils import Parser, ArgParser
from py_utils import ParseError
from py_model import Drone, Hub, Connection
from py_model import HubList, HubType, HubRole
from py_checker import MapChecker

from py_logger import Logger


class Main:
    def __init__(self) -> None:
        self.logger = Logger()
        arg_parser = ArgParser()
        self.map_path = arg_parser.path
        parser = Parser(self.map_path)
        try:
            (
                self._drone_list,
                self._hub_list,
                self._conn_list
            ) = parser.parse()
        except ParseError as err:
            self.logger.print_error(str(err))
            raise Exception()

    def check_data(self) -> bool:
        try:
            _ = MapChecker(
                self.drone_list,
                self._hub_list,
                self._conn_list
            )
        except ValueError as err:
            self.logger.print_error(f"invalid map: {err}")
            return False
        return True

    def log_drone_list(self) -> None:
        self.logger.print_drone(self.drone_list)

    def log_hub_list(self) -> None:
        self.logger.print_hub(self._hub_list)

    def log_connection_list(self) -> None:
        self.logger.print_connection(self._conn_list)

    def log_map_validity(self) -> None:
        self.logger.print_map_validity(self.check_data())

    @property
    def drone_list(self) -> list[Drone]:
        return self._drone_list


def main():
    print("Hello from fly-in!")
    app = Main()
    app.log_drone_list()
    app.log_hub_list()
    app.log_connection_list()
    app.log_map_validity()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("Stopped")
