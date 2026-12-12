"""Application entry point for the Fly-In drone routing simulation."""

from collections.abc import Generator

try:
    from py_utils import Parser, ArgParser, Graph
    from py_checker import MapChecker
    from py_model import Path
    from py_model import TurnTracker
    from py_model import Moving, Waiting
    from py_model import HubType, Drone
    from py_algo import Algo, Simulation
    from py_logger import Logger
    import py_config
except KeyboardInterrupt:
    print("Interruption encountered, stopping...")
    raise SystemExit(1) from None


class Main:
    """Build and run the command-line or graphical simulation."""

    def __init__(self) -> None:
        """Load, validate, and initialize the requested map simulation."""
        self.logger = Logger()
        arg_parser = ArgParser()
        self.map_path = arg_parser.path
        self.gui_mode = arg_parser.gui_mode
        try:
            parser = Parser(self.map_path)
        except Exception as err:
            self.logger.print_error(str(err))
            raise Exception(err)
        try:
            (
                self._drone_list,
                self._hub_list,
                self._conn_list
            ) = parser.parse()
        except Exception as err:
            self.logger.print_error(str(err))
            raise Exception(err)
        try:
            _ = MapChecker(
                self._drone_list,
                self._hub_list,
                self._conn_list
            )
        except Exception as err:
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
        self._path = self.get_top_k_path(
            py_config.config.yen_path_count_included
        )
        self._simulator = Simulation(
            self._drone_list,
            self._hub_list,
            self._conn_list,
            self._path
        )

    def get_path(self) -> Generator[Path, None, None]:
        """Yield candidate paths according to their relative costs."""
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
        """Assign paths and schedule every drone in the simulation."""
        path_it = self.get_path()

        for drone in self._drone_list:
            self._simulator.make_drone_follow_path(
                drone, next(path_it)
            )

    def _print_action(self, drone: Drone, action: Drone.Action) -> None:
        """Print a drone action using the required output notation."""
        if isinstance(action, Moving):
            if action.target.hub_type == HubType.RESTRICTED:
                print(f"D{drone.id + 1}-{action.connection}", end=" ")
            else:
                print(f"D{drone.id + 1}-{action.target}", end=" ")
        elif isinstance(action, Waiting):
            if action.is_restricted:
                print(f"D{drone.id + 1}-{action.target.hub_name}", end=" ")

    def run(self) -> None:
        """Print the schedule and optionally open the graphical view."""
        turn_tracker = TurnTracker(self._drone_list)

        for turn in range(turn_tracker.max_turn):
            turn_action = turn_tracker.get_action(turn)
            print(f"T{turn + 1}", end=" ")
            for drone in turn_action:
                action = turn_action[drone]
                self._print_action(drone, action)
            print()

        if self.gui_mode:
            from py_gui import TkinterGUI

            TkinterGUI(
                self._drone_list,
                self._hub_list,
                self._conn_list,
            ).run()

    def get_top_k_path(self, k: int) -> list[Path]:
        """Return up to k candidate paths from start to end."""
        shortest_path = self._algo.yen_algo(k)
        path: list[Path] = []
        for p, d in shortest_path:
            path.append(Path(p, int(d), self._hub_list, self._conn_list))
        return path


def main() -> None:
    """Run the application using the parsed command-line options."""
    app = Main()
    app.simulate_all_drone()
    app.run()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("Error encountered, stopping...")
        raise SystemExit(1) from None
    except KeyboardInterrupt:
        print("Interruption encountered, stopping...")
        raise SystemExit(1) from None
