from py_utils import Parser, ArgParser, Graph
from py_utils import ParseError
from py_checker import MapChecker
from py_model import Path, Waiting
from py_algo import Algo
from py_algo import Simulation
from py_logger import Logger
from py_gui import GUI

from collections.abc import Generator


class Main:
    def __init__(self) -> None:
        self.logger = Logger()
        arg_parser = ArgParser()
        self.map_path = arg_parser.path
        self.is_gui = arg_parser.gui
        parser = Parser(self.map_path)
        try:
            (
                self._drone_list,
                self._hub_list,
                self._conn_list
            ) = parser.parse()
            if not self.check_data():
                raise ValueError()
        except ParseError as err:
            self.logger.print_error(str(err))
            raise Exception(err)
        self._graph = Graph(
            self._drone_list,
            self._hub_list,
            self._conn_list
        )
        self._algo = Algo(
            self._graph.matrix,
            self._hub_list.start_hub.hub_id,
            self._hub_list.end_hub.hub_id
        )
        self._path = self.get_top_k_path(2)
        self._simulator = Simulation(
            self._drone_list,
            self._hub_list,
            self._conn_list,
            self._path
        )
        if self.is_gui:
            self.gui = GUI(
                self._drone_list,
                self._hub_list,
                self._conn_list,
                map_name=self.map_path.name,
            )

    def check_data(self) -> bool:
        try:
            _ = MapChecker(
                self._drone_list,
                self._hub_list,
                self._conn_list
            )
        except ValueError as err:
            self.logger.print_error(f"invalid map: {err}")
            return False
        return True

    def get_path(self) -> Generator[Path, None, None]:
        path_count = len(self._path)
        while True:
            for i in range(path_count):
                p1 = self._path[i]
                p2 = None
                diff = 0
                if i < path_count - 1:
                    p2 = self._path[i + 1]
                    diff = p2.cost - p1.cost
                yield p1
                for _ in range(diff - 1):
                    yield p1

    def simulate_all_drone(self) -> None:
        path_it = self.get_path()

        for drone in self._drone_list:
            tour = self._simulator.make_drone_follow_path(
                drone, next(path_it)
            )
            print(f" + drone #{drone.id} took {tour} tour(s)")
            # print(" + action:", '; '.join(
            #     [str(act) for act in drone._action_list]
            # ))

        last_drone = max(
            self._drone_list,
            key=lambda drone: drone.action_count
        )
        for drone in self._drone_list:
            last_hub = drone.get_action(drone.action_count - 1).target
            for _ in range(drone.action_count, last_drone.action_count + 1):
                drone.do(Waiting(last_hub))

    def run(self) -> None:
        if self.is_gui:
            self.gui.run()

    def get_top_k_path(self, k: int) -> list[Path]:
        shortest_path = self._algo.yen_algo(k)
        path: list[Path] = []
        for p, d in shortest_path:
            path.append(Path(p, int(d), self._hub_list, self._conn_list))
        return path

    def log_drone_list(self) -> None:
        self.logger.print_drone(self._drone_list)

    def log_hub_list(self) -> None:
        self.logger.print_hub(self._hub_list)

    def log_connection_list(self) -> None:
        self.logger.print_connection(self._conn_list)


def main():
    print("Hello from fly-in!")
    app = Main()
    app.log_drone_list()
    app.log_hub_list()
    app.log_connection_list()
    app.simulate_all_drone()
    app.run()


if __name__ == "__main__":
    try:
        main()
    except Exception as err:
        print(err)
        print("Stopped")
