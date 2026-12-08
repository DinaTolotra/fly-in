from __future__ import annotations

from collections import defaultdict
from math import cos, pi, sin
import tkinter as tk

from py_model import (
    ConnectionList,
    Drone,
    Hub,
    HubList,
    HubRole,
    HubType,
    Moving,
    Waiting,
)


class TkinterGUI:
    _DRONE_COLORS = (
        "#1f77b4",
        "#ff7f0e",
        "#2ca02c",
        "#d62728",
        "#9467bd",
        "#8c564b",
        "#e377c2",
        "#17becf",
        "#bcbd22",
        "#4c78a8",
    )
    _DEFAULT_HUB_COLORS = {
        HubRole.START: "#2ecc71",
        HubRole.END: "#e74c3c",
        HubRole.HUB: "#3498db",
    }

    def __init__(
        self,
        drone_list: list[Drone],
        hub_list: HubList,
        conn_list: ConnectionList,
    ) -> None:
        self._drone_list = drone_list
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._turn_positions = self._build_turn_positions()
        self._current_turn = 0
        self._play_job: str | None = None

        self._root = tk.Tk()
        self._root.title("Fly-In Drone Simulation")
        self._root.geometry("1000x720")

        self._turn_text = tk.StringVar()
        self._action_text = tk.StringVar()
        tk.Label(
            self._root,
            textvariable=self._turn_text,
            font=("TkDefaultFont", 15, "bold"),
            pady=8,
        ).pack()
        tk.Label(
            self._root,
            textvariable=self._action_text,
            wraplength=950,
            justify=tk.LEFT,
            pady=4,
        ).pack(fill=tk.X, padx=16)

        self._canvas = tk.Canvas(
            self._root,
            background="#f4f6f8",
            highlightthickness=0,
        )
        self._canvas.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)
        self._canvas.bind("<Configure>", self._on_canvas_resize)

        controls = tk.Frame(self._root, pady=10)
        controls.pack()
        self._previous_button = tk.Button(
            controls, text="Previous", command=self.previous_turn
        )
        self._previous_button.pack(side=tk.LEFT, padx=4)
        self._play_button = tk.Button(
            controls, text="Play", command=self.toggle_play
        )
        self._play_button.pack(side=tk.LEFT, padx=4)
        self._next_button = tk.Button(
            controls, text="Next", command=self.next_turn
        )
        self._next_button.pack(side=tk.LEFT, padx=4)
        tk.Button(
            controls, text="Reset", command=self.reset
        ).pack(side=tk.LEFT, padx=4)

        self._refresh()

    def run(self) -> None:
        self._root.mainloop()

    def previous_turn(self) -> None:
        self._set_turn(max(0, self._current_turn - 1))

    def next_turn(self) -> None:
        self._set_turn(
            min(len(self._turn_positions) - 1, self._current_turn + 1)
        )

    def reset(self) -> None:
        self._stop_playback()
        self._set_turn(0)

    def toggle_play(self) -> None:
        if self._play_job is not None:
            self._stop_playback()
            return
        if self._current_turn >= len(self._turn_positions) - 1:
            self._set_turn(0)
        self._play_button.configure(text="Pause")
        self._play_job = self._root.after(700, self._advance_playback)

    def _advance_playback(self) -> None:
        self._play_job = None
        if self._current_turn >= len(self._turn_positions) - 1:
            self._stop_playback()
            return
        self._set_turn(self._current_turn + 1)
        if self._current_turn < len(self._turn_positions) - 1:
            self._play_job = self._root.after(700, self._advance_playback)
        else:
            self._stop_playback()

    def _stop_playback(self) -> None:
        if self._play_job is not None:
            self._root.after_cancel(self._play_job)
            self._play_job = None
        self._play_button.configure(text="Play")

    def _set_turn(self, turn: int) -> None:
        if turn != self._current_turn:
            self._current_turn = turn
            self._refresh()

    def _refresh(self) -> None:
        turn_count = len(self._turn_positions) - 1
        self._turn_text.set(f"Turn {self._current_turn} / {turn_count}")
        if self._current_turn == 0:
            self._action_text.set("All drones at their starting hub.")
        else:
            self._action_text.set(
                self._describe_turn(self._current_turn - 1)
            )
        self._previous_button.configure(
            state=tk.NORMAL if self._current_turn > 0 else tk.DISABLED
        )
        self._next_button.configure(
            state=(
                tk.NORMAL
                if self._current_turn < turn_count
                else tk.DISABLED
            )
        )
        self._play_button.configure(
            state=tk.NORMAL if turn_count > 0 else tk.DISABLED
        )
        self._draw_map()

    def _describe_turn(self, action_turn: int) -> str:
        actions: list[str] = []
        for drone in self._drone_list:
            if action_turn >= drone.action_count:
                continue
            action = drone.get_action(action_turn)
            if isinstance(action, Moving):
                actions.append(
                    f"D{drone.id}: {action.position} -> {action.target}"
                )
            elif isinstance(action, Waiting):
                wait_type = (
                    "restricted delay" if action.is_restricted else "wait"
                )
                actions.append(
                    f"D{drone.id}: {wait_type} at {action.position}"
                )
        return (
            "  |  ".join(actions)
            if actions
            else "No drone actions this turn."
        )

    def _build_turn_positions(self) -> list[dict[Drone, Hub]]:
        positions = {
            drone: self._hub_list.start_hub for drone in self._drone_list
        }
        turns = [positions.copy()]
        turn_count = max(
            (drone.action_count for drone in self._drone_list),
            default=0,
        )
        for turn in range(turn_count):
            for drone in self._drone_list:
                if turn >= drone.action_count:
                    continue
                action = drone.get_action(turn)
                if isinstance(action, Moving):
                    positions[drone] = action.target
                elif isinstance(action, Waiting):
                    positions[drone] = action.position
            turns.append(positions.copy())
        return turns

    def _on_canvas_resize(self, _event: tk.Event) -> None:
        self._draw_map()

    def _draw_map(self) -> None:
        self._canvas.delete("all")
        width = self._canvas.winfo_width()
        height = self._canvas.winfo_height()
        if width < 100 or height < 100:
            return

        points = self._scaled_hub_positions(width, height)
        for connection in self._conn_list.data:
            x1, y1 = points[connection.first]
            x2, y2 = points[connection.second]
            self._canvas.create_line(
                x1, y1, x2, y2, fill="#9aa5b1", width=3
            )
            mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
            if connection.max_link_capacity > 1:
                self._canvas.create_text(
                    mid_x,
                    mid_y - 8,
                    text=f"x{connection.max_link_capacity}",
                    fill="#56616c",
                    font=("TkDefaultFont", 8),
                )

        for hub in self._hub_list.data:
            self._draw_hub(hub, points[hub])
        self._draw_drones(points)

    def _scaled_hub_positions(
        self, width: int, height: int
    ) -> dict[Hub, tuple[float, float]]:
        hubs = self._hub_list.data
        min_x = min(hub.position[0] for hub in hubs)
        max_x = max(hub.position[0] for hub in hubs)
        min_y = min(hub.position[1] for hub in hubs)
        max_y = max(hub.position[1] for hub in hubs)
        padding = 70
        scale_x = (width - 2 * padding) / max(max_x - min_x, 1)
        scale_y = (height - 2 * padding) / max(max_y - min_y, 1)
        scale = min(scale_x, scale_y)
        map_width = (max_x - min_x) * scale
        map_height = (max_y - min_y) * scale
        offset_x = (width - map_width) / 2
        offset_y = (height - map_height) / 2
        return {
            hub: (
                offset_x + (hub.position[0] - min_x) * scale,
                height - offset_y - (hub.position[1] - min_y) * scale,
            )
            for hub in hubs
        }

    def _hub_color(self, hub: Hub) -> str:
        if hub.color is not None:
            try:
                self._root.winfo_rgb(hub.color)
                return hub.color
            except tk.TclError:
                pass
        return self._DEFAULT_HUB_COLORS[hub.hub_role]

    def _text_color(self, color: str) -> str:
        red, green, blue = self._root.winfo_rgb(color)
        brightness = (red + green + blue) / (3 * 65535)
        return "#17202a" if brightness > 0.58 else "#ffffff"

    def _draw_hub(self, hub: Hub, center: tuple[float, float]) -> None:
        x, y = center
        radius = 25
        fill = self._hub_color(hub)
        outline_width = 4 if hub.hub_type == HubType.PRIORITY else 2
        self._canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=fill,
            outline="#263238",
            width=outline_width,
        )
        if hub.hub_type == HubType.RESTRICTED:
            self._canvas.create_oval(
                x - radius - 5,
                y - radius - 5,
                x + radius + 5,
                y + radius + 5,
                outline="#59636e",
                dash=(4, 3),
            )
        elif hub.hub_type == HubType.BLOCKED:
            self._canvas.create_line(
                x - 12, y - 12, x + 12, y + 12, fill="#ffffff", width=3
            )
            self._canvas.create_line(
                x - 12, y + 12, x + 12, y - 12, fill="#ffffff", width=3
            )
        self._canvas.create_text(
            x,
            y,
            text=hub.hub_name,
            fill=self._text_color(fill),
            font=("TkDefaultFont", 9, "bold"),
            width=radius * 2 - 4,
        )
        self._canvas.create_text(
            x,
            y + radius + 15,
            text=hub.hub_name,
            fill="#263238",
            font=("TkDefaultFont", 9),
        )

    def _draw_drones(
        self, points: dict[Hub, tuple[float, float]]
    ) -> None:
        drones_by_hub: dict[Hub, list[Drone]] = defaultdict(list)
        positions = self._turn_positions[self._current_turn]
        for drone in self._drone_list:
            drones_by_hub[positions[drone]].append(drone)

        for hub, drones in drones_by_hub.items():
            center_x, center_y = points[hub]
            per_ring = min(len(drones), 10)
            for index, drone in enumerate(drones):
                ring, slot = divmod(index, 10)
                radius = 22 + ring * 13
                angle = 2 * pi * slot / per_ring
                x = center_x + cos(angle) * radius
                y = center_y + sin(angle) * radius
                color = self._DRONE_COLORS[drone.id % len(self._DRONE_COLORS)]
                self._canvas.create_oval(
                    x - 10,
                    y - 10,
                    x + 10,
                    y + 10,
                    fill=color,
                    outline="#ffffff",
                    width=2,
                )
                self._canvas.create_text(
                    x,
                    y,
                    text=str(drone.id),
                    fill="#ffffff",
                    font=("TkDefaultFont", 8, "bold"),
                )
