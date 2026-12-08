from math import isfinite

import pygame
import pygame_gui

from py_model import (
    ConnectionList,
    Drone,
    HubList
)

from py_gui_view import DroneView
import py_gui_constant as c


class GUI:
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

        self.running = True
        self._animating = False
        self._window_size = window_size
        self.screen = pygame.display.set_mode(
            window_size, pygame.RESIZABLE
        )
        self.clock = pygame.time.Clock()
        self._drone_view = [DroneView(drone) for drone in self._drone_list]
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
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    for drone in self._drone_view:
                        drone.reset()
                elif event.key == pygame.K_SPACE:
                    self._animating = not self._animating
                elif event.key == pygame.K_LEFT:
                    self._animating = False
                    for drone in self._drone_view:
                        drone.decrement_action()
                elif event.key == pygame.K_RIGHT:
                    self._animating = False
                    for drone in self._drone_view:
                        drone.increment_action()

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
        self, positions: dict[int, tuple[int, int]],
        time_delta: float
    ) -> None:
        for drone in self._drone_view:
            pos = drone.update(time_delta, positions, not self._animating)
            self.screen.blit(drone.image, pos)

    def _draw_graph(self, time_delta: float) -> None:
        positions = self._screen_positions()
        if not positions:
            empty_text = self.label_font.render(
                "No hubs received", True, c.TEXT_COLOR
            )
            self.screen.blit(
                empty_text,
                empty_text.get_rect(center=self.screen.get_rect().center),
            )
            return

        for connection in self._conn_list.data:
            first = positions.get(connection.first.hub_id)
            second = positions.get(connection.second.hub_id)
            if connection.first.hub_id > connection.second.hub_id:
                first, second = second, first
            if first is None or second is None:
                continue
            pygame.draw.line(self.screen, c.EDGE_COLOR, first, second, 3)
            if connection.max_link_capacity > 1:
                midpoint = (
                    ((second[0] - first[0]) // 2) + first[0],
                    ((second[1] - first[1]) // 2) + first[1]
                )
                capacity = self.detail_font.render(
                    f"{connection.max_link_capacity}",
                    True,
                    c.TEXT_COLOR,
                )
                pygame.draw.circle(self.screen, c.EDGE_COLOR, midpoint, 10)
                pygame.draw.circle(self.screen, c.BACKGROUND, midpoint, 8)
                self.screen.blit(capacity, capacity.get_rect(center=midpoint))

        for hub in self._hub_list.data:
            position = positions[hub.hub_id]
            if hub == self._hub_list.start_hub:
                color = c.START_COLOR
            elif hub == self._hub_list.end_hub:
                color = c.END_COLOR
            else:
                if hub.color is not None and hub.color != "rainbow":
                    color = pygame.Color(hub.color)
                else:
                    color = c.HUB_COLOR

            bottom_rect = pygame.Rect(
                position[0] - 10, position[1] + 10, 20, 10
            )
            bottom_outer_rect = pygame.Rect(
                position[0] - 12, position[1] + 8, 24, 14
            )
            pygame.draw.circle(self.screen, color, position, 20)
            pygame.draw.circle(
                self.screen, c.TEXT_COLOR, position, 20, 2
            )
            hub_id = self.detail_font.render(
                str(hub.hub_id), True, c.TEXT_COLOR
            )
            self.screen.blit(hub_id, hub_id.get_rect(center=position))
            if isfinite(hub.max_drone) and hub.max_drone > 1:
                pygame.draw.ellipse(
                    self.screen, c.TEXT_COLOR, bottom_outer_rect
                )
                pygame.draw.ellipse(self.screen, c.BACKGROUND, bottom_rect)
                if isfinite(hub.max_drone):
                    cpt = self.small_font.render(
                        str(int(hub.max_drone)), True, c.TEXT_COLOR
                    )
                    self.screen.blit(
                        cpt, (bottom_rect.left + 8, bottom_rect.top + 2)
                    )

        self._draw_drone_markers(positions, time_delta)

    def run(self) -> None:
        while self.running:
            time_delta = self.clock.tick(60) / 1000.0

            self.handle_events()
            self.ui_manager.update(time_delta)

            self.screen.fill(c.BACKGROUND)
            if self._animating:
                self._draw_graph(time_delta)
            else:
                self._draw_graph(0)
            self.ui_manager.draw_ui(self.screen)
            pygame.display.update()

        pygame.quit()
