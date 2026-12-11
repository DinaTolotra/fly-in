"""Draw the map and drone positions on a Tkinter canvas."""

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
)


class SimulationMapCanvas(tk.Canvas):
    """Draw hubs, connections, and drone positions on a Tk canvas."""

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
        master: tk.Misc,
        drone_list: list[Drone],
        hub_list: HubList,
        conn_list: ConnectionList,
    ) -> None:
        """Initialize the canvas with map data and initial positions."""
        super().__init__(
            master,
            background="#f4f6f8",
            highlightthickness=0,
        )
        self._drone_list = drone_list
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._positions: dict[Drone, Hub] = {}
        self.bind("<Configure>", self._on_resize)

    def show_turn(self, positions: dict[Drone, Hub]) -> None:
        """Update the displayed positions and redraw the map."""
        self._positions = positions
        self._draw_map()

    def _on_resize(self, _event: tk.Event) -> None:
        """Redraw the map after the canvas changes size."""
        self._draw_map()

    def _draw_map(self) -> None:
        """Redraw connections, hubs, and current drone positions."""
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        if width < 100 or height < 100:
            return

        points = self._scaled_hub_positions(width, height)
        for connection in self._conn_list.data:
            x1, y1 = points[connection.first]
            x2, y2 = points[connection.second]
            self.create_line(x1, y1, x2, y2, fill="#9aa5b1", width=3)
            mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
            if connection.max_link_capacity > 1:
                self.create_text(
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
        """Scale map coordinates to fit inside the canvas dimensions."""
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
        """Return a valid configured color or the role's default color."""
        if hub.color is not None:
            try:
                self.winfo_rgb(hub.color)
                return hub.color
            except tk.TclError:
                pass
        return self._DEFAULT_HUB_COLORS[hub.hub_role]

    def _text_color(self, color: str) -> str:
        """Choose readable text color based on the background brightness."""
        red, green, blue = self.winfo_rgb(color)
        brightness = (red + green + blue) / (3 * 65535)
        return "#17202a" if brightness > 0.58 else "#ffffff"

    def _draw_hub(self, hub: Hub, center: tuple[float, float]) -> None:
        """Draw a hub and visual markers for its type and capacity."""
        x, y = center
        radius = 25
        fill = self._hub_color(hub)
        outline_width = 4 if hub.hub_type == HubType.PRIORITY else 2
        self.create_oval(
            x - radius, y - radius,
            x + radius, y + radius,
            fill=fill,
            outline="#263238",
            width=outline_width,
        )
        if hub.hub_type == HubType.RESTRICTED:
            self.create_oval(
                x - radius - 5, y - radius - 5,
                x + radius + 5, y + radius + 5,
                outline="#59636e", dash=(4, 3),
            )
        elif hub.hub_type == HubType.BLOCKED:
            self.create_line(
                x - 12, y - 12, x + 12, y + 12, fill="#ffffff", width=3
            )
            self.create_line(
                x - 12, y + 12, x + 12, y - 12, fill="#ffffff", width=3
            )
        self.create_text(
            x, y,
            text=hub.hub_name,
            fill=self._text_color(fill),
            font=("TkDefaultFont", 6),
            width=radius * 2 - 4,
        )
        if hub.max_drone < float("inf"):
            self.create_text(
                x, y + radius - 6,
                text=str(int(hub.max_drone)),
                fill=self._text_color(fill),
                font=("TkDefaultFont", 6),
                width=radius * 2 - 4,
            )

    def _draw_drones(
        self, points: dict[Hub, tuple[float, float]]
    ) -> None:
        """Draw each drone around its current hub position."""
        drones_by_hub: dict[Hub, list[Drone]] = defaultdict(list)
        for drone in self._drone_list:
            if drone in self._positions:
                drones_by_hub[self._positions[drone]].append(drone)

        for hub, drones in drones_by_hub.items():
            center_x, center_y = points[hub]
            per_ring = min(len(drones), 10)
            for index, drone in enumerate(drones):
                ring, slot = divmod(index, 10)
                radius = 30 + ring * 13
                angle = (2 * pi * slot / per_ring) + (pi * (ring % 2) / 10)
                x = center_x + cos(angle) * radius
                y = center_y + sin(angle) * radius
                color = self._DRONE_COLORS[drone.id % len(self._DRONE_COLORS)]
                self.create_oval(
                    x - 10, y - 10,
                    x + 10, y + 10,
                    fill=color,
                    outline="#FFFFFF",
                    width=2,
                )
                self.create_text(
                    x, y,
                    text=str(drone.id + 1),
                    fill="#ffffff",
                    font=("TkDefaultFont", 8, "bold"),
                )
