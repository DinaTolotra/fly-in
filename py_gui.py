from math import cos, isfinite, pi, sin

import pygame
import pygame_gui

from py_model import (
    ConnectionList,
    Drone,
    DronePositionTracker,
    HubList,
)


class GUI:
    BACKGROUND = (25, 25, 35)
    EDGE_COLOR = (150, 160, 180)
    HUB_COLOR = (75, 145, 235)
    START_COLOR = (65, 190, 110)
    END_COLOR = (225, 85, 85)
    TEXT_COLOR = (240, 240, 245)
    DRONE_COLORS = (
        (255, 205, 86),
        (115, 220, 210),
        (245, 145, 190),
        (190, 160, 255),
        (255, 155, 95),
    )

    def __init__(
        self,
        drone_list: list[Drone],
        hub_list: HubList,
        conn_list: ConnectionList,
        window_size: tuple[int, int] = (1920, 1080),
        title: str = "Fly-In",
    ) -> None:
        pygame.init()
        pygame.display.set_caption(title)

        self._drone_list = drone_list
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._position_tracker = DronePositionTracker(
            self._drone_list, self._hub_list.start_hub
        )

        self.running = True
        self._window_size = window_size
        self.screen = pygame.display.set_mode(
            window_size, pygame.RESIZABLE
        )
        self.clock = pygame.time.Clock()
        self.ui_manager = pygame_gui.UIManager(window_size)
        self.title_font = pygame.font.SysFont(None, 34)
        self.label_font = pygame.font.SysFont(None, 22)
        self.detail_font = pygame.font.SysFont(None, 18)
        self.small_font = pygame.font.SysFont(None, 11)

    @property
    def window_size(self) -> tuple[int, int]:
        return pygame.display.get_window_size()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            self.ui_manager.process_events(event)

    def _screen_positions(self) -> dict[int, tuple[int, int]]:
        hubs = self._hub_list.data
        if not hubs:
            return {}

        left = 70
        top = min(50, self.window_size[1] - 100)
        width = max(1, self.window_size[0] - 140)
        height = max(1, self.window_size[1] - top - 50)
        min_x = min(hub.position[0] for hub in hubs)
        max_x = max(hub.position[0] for hub in hubs)
        min_y = min(hub.position[1] for hub in hubs)
        max_y = max(hub.position[1] for hub in hubs)
        span_x = max_x - min_x
        span_y = max_y - min_y
        scale_x = width / span_x if span_x else float("inf")
        scale_y = height / span_y if span_y else float("inf")
        scale = min(scale_x, scale_y)
        if not isfinite(scale):
            scale = 1.0
        scale = max(0.0, scale)

        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2
        viewport_center_x = left + width / 2
        viewport_center_y = top + height / 2
        return {
            hub.hub_id: (
                round(
                    viewport_center_x
                    + (hub.position[0] - center_x) * scale
                ),
                round(
                    viewport_center_y
                    + (hub.position[1] - center_y) * scale
                ),
            )
            for hub in hubs
        }

    def _draw_drone_markers(
        self, positions: dict[int, tuple[int, int]]
    ) -> None:
        drones_by_hub: dict[int, list[Drone]] = {}
        for drone in self._drone_list:
            drones_by_hub.setdefault(
                self._position_tracker.position_of(drone).hub_id, []
            ).append(drone)

        for hub_id, drones in drones_by_hub.items():
            hub_position = positions.get(hub_id)
            if hub_position is None:
                continue
            marker_radius = max(27, 8 + len(drones) * 2)
            for index, drone in enumerate(drones):
                angle = 2 * pi * index / len(drones)
                marker_position = (
                    round(hub_position[0] + marker_radius * cos(angle)),
                    round(hub_position[1] + marker_radius * sin(angle)),
                )
                color = self.DRONE_COLORS[drone.id % len(self.DRONE_COLORS)]
                pygame.draw.circle(
                    self.screen, self.BACKGROUND, marker_position, 7
                )
                pygame.draw.circle(self.screen, color, marker_position, 5)

    def _draw_graph(self) -> None:
        positions = self._screen_positions()
        if not positions:
            empty_text = self.label_font.render(
                "No hubs received", True, self.TEXT_COLOR
            )
            self.screen.blit(
                empty_text,
                empty_text.get_rect(center=self.screen.get_rect().center),
            )
            return

        for connection in self._conn_list.data:
            first = positions.get(connection.first.hub_id)
            second = positions.get(connection.second.hub_id)
            if first is None or second is None:
                continue
            pygame.draw.line(self.screen, self.EDGE_COLOR, first, second, 3)
            midpoint = (
                (first[0] + second[0]) // 2,
                (first[1] + second[1]) // 2,
            )
            capacity = self.detail_font.render(
                f"{connection.max_link_capacity}",
                True,
                self.TEXT_COLOR,
            )
            pygame.draw.circle(self.screen, self.EDGE_COLOR, midpoint, 10)
            pygame.draw.circle(self.screen, self.BACKGROUND, midpoint, 8)
            self.screen.blit(capacity, capacity.get_rect(center=midpoint))

        for hub in self._hub_list.data:
            position = positions[hub.hub_id]
            if hub == self._hub_list.start_hub:
                color = self.START_COLOR
            elif hub == self._hub_list.end_hub:
                color = self.END_COLOR
            else:
                if hub.color is not None and hub.color != "rainbow":
                    color = pygame.Color(hub.color)
                else:
                    color = self.HUB_COLOR

            bottom_rect = pygame.Rect(
                position[0] - 10, position[1] + 10, 20, 10
            )
            bottom_outer_rect = pygame.Rect(
                position[0] - 12, position[1] + 8, 24, 14
            )
            pygame.draw.circle(self.screen, color, position, 20)
            pygame.draw.circle(
                self.screen, self.TEXT_COLOR, position, 20, 2
            )
            pygame.draw.ellipse(
                self.screen, self.TEXT_COLOR, bottom_outer_rect
            )
            pygame.draw.ellipse(self.screen, self.BACKGROUND, bottom_rect)
            if isfinite(hub.max_drone):
                cpt = self.small_font.render(
                    str(int(hub.max_drone)), True, self.TEXT_COLOR
                )
                self.screen.blit(
                    cpt, (bottom_rect.left + 8, bottom_rect.top + 2)
                )

            hub_id = self.detail_font.render(
                str(hub.hub_id), True, self.TEXT_COLOR
            )
            self.screen.blit(hub_id, hub_id.get_rect(center=position))

        self._draw_drone_markers(positions)

    def run(self) -> None:
        while self.running:
            time_delta = self.clock.tick(60) / 1000.0

            self.handle_events()
            self.ui_manager.update(time_delta)

            self.screen.fill(self.BACKGROUND)
            self._draw_graph()
            self.ui_manager.draw_ui(self.screen)
            pygame.display.update()

        pygame.quit()
