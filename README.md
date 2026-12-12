*This project has been created as part of the 42 curriculum by todina-r.*

## Description

Fly-In is a Python drone-routing simulation. It reads a text map describing a
fleet of drones, zones (hubs), and bidirectional connections, then computes and
prints a turn-by-turn route from the start hub to the end hub. Zones can be
normal, priority, restricted, or blocked, and maps can specify zone and
connection capacities.

The project also provides a Tkinter visualization for stepping through the
simulation and watching drone positions on the map.

## Instructions

The project uses Python 3.13 or later and `uv` for its environment and
dependencies. From the repository root, install the project environment with:

```sh
make install
```

Run the default map or provide a map file:

```sh
make run
make run MAP=maps/medium/03_priority_puzzle.txt
uv run python main.py maps/medium/03_priority_puzzle.txt
```

Open the graphical simulation with:

```sh
make gui MAP=maps/easy/01_linear_path.txt
```

The GUI has play/pause, previous/next turn, reset, and playback-speed controls.
The command-line schedule is printed before the GUI opens. The default map is
`maps/easy/01_linear_path.txt`.

Other provided Make targets:

- `make debug MAP=<map-file>` starts the program under Python's debugger.
- `make lint` runs mypy and flake8 with the project checks.
- `make lint-strict` adds strict mypy checking.
- `make clean` removes Python and mypy cache files.

## Map Format

Each map starts with a drone count, followed by start/end hubs, optional hubs,
and connections. Names in the current parser may contain letters, numbers, and
underscores; connection endpoints are separated by a dash. Lines beginning
with `#` are comments. Zone metadata supports `zone`, `color`, and
`max_drones`; connection metadata supports `max_link_capacity`.

```text
nb_drones: 2

start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [zone=normal color=blue]
end_hub: goal 2 0 [color=red]

connection: start-waypoint1
connection: waypoint1-goal
```

Zone types are `normal`, `priority`, `restricted`, and `blocked`. The model
assigns a two-turn movement action when the destination is restricted, excludes
blocked zones from valid paths, and reads capacities from hub and connection
metadata.

## Algorithm and Implementation

The map is represented as a weighted adjacency matrix. The pathfinding module
uses Dijkstra's algorithm to find a shortest route and Yen's algorithm to
produce up to two (changable at py_config.py) candidate routes. 
The main program assigns drones to those routes, while the simulation 
schedules each drone in sequence, checking per-turn hub and connection 
capacity and adding waits when a capacity check fails.

This is a heuristic routing and scheduling strategy, not a proof of a globally
minimum-turn schedule. Its route weights combine a base value with the
destination zone's movement cost and priority value. The simulation output
uses `T<number>` turn labels; movements are printed as `D<number>-<hub>` or,
for restricted-zone travel, `D<number>-<connection>`.

## Visual Representation

The Tkinter view draws hubs at their map coordinates and connections between
them. Hub colors can be supplied in the map; the display also distinguishes
priority, restricted, and blocked zones. Connection capacity and finite hub
capacity are shown on the map, and drones are drawn at their current hubs.
Playback controls let the viewer move through the generated schedule one turn
at a time or play it automatically.

## Example

Run the included linear map:

```sh
uv run python main.py maps/easy/01_linear_path.txt
```

For the current implementation, its output is:

```text
T1 D1-waypoint1
T2 D1-waypoint2 D2-waypoint1
T3 D1-goal D2-waypoint2
T4 D2-goal
```

## Configuration

Global parameter are configurable at file `py_config.py`:

```python
map_path_str: str = "maps/easy/01_linear_path.txt"
drone_count_max_included: float = float("inf")
hub_count_max_included: float = float("inf")
yen_path_count_included: int = 2
gui_mode: bool = False
```

## Resources

- Assignment specification: `en.subject.pdf`.
- Python documentation: <https://docs.python.org/3/>
- NumPy documentation: <https://numpy.org/doc/>
- Pydantic documentation: <https://docs.pydantic.dev/>
- Tkinter documentation: <https://docs.python.org/3/library/tkinter.html>
- Dijkstra's algorithm: <https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm>
- Yen's k-shortest-path algorithm: <https://en.wikipedia.org/wiki/Yen%27s_algorithm>

AI assistance was used to review the project against the assignment
requirements and help draft this README. The implementation and generated
outputs should still be checked by the project authors and peers.





