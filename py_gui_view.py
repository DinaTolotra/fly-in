from math import isfinite

import pygame

from py_model import (
    Connection,
    ConnectionList,
    Drone,
    Hub,
    HubList,
    HubRole,
)
import py_gui_constant as c


class ConnectionView:
    def __init__(self, model: Connection) -> None:
        self._model = model

    def draw(
        self,
        surface: pygame.Surface,
        positions: dict[int, tuple[int, int]],
        detail_font: pygame.font.Font,
    ) -> None:
        first = positions.get(self._model.first.hub_id)
        second = positions.get(self._model.second.hub_id)
        if first is None or second is None:
            return
        if self._model.first.hub_id > self._model.second.hub_id:
            first, second = second, first

        pygame.draw.line(surface, c.EDGE_COLOR, first, second, 3)
        if self._model.max_link_capacity <= 1:
            return

        midpoint = (
            (first[0] + second[0]) // 2,
            (first[1] + second[1]) // 2,
        )
        pygame.draw.circle(surface, c.EDGE_COLOR, midpoint, 10)
        pygame.draw.circle(surface, c.BACKGROUND, midpoint, 8)
        capacity = detail_font.render(
            str(self._model.max_link_capacity), True, c.TEXT_COLOR
        )
        surface.blit(capacity, capacity.get_rect(center=midpoint))


class HubView:
    def __init__(self, model: Hub) -> None:
        self._model = model

    @property
    def hub_id(self) -> int:
        return self._model.hub_id

    def draw(
        self,
        surface: pygame.Surface,
        position: tuple[int, int],
        detail_font: pygame.font.Font,
        small_font: pygame.font.Font,
    ) -> None:
        if self._model.hub_role is HubRole.START:
            color = pygame.Color(c.START_COLOR)
        elif self._model.hub_role is HubRole.END:
            color = pygame.Color(c.END_COLOR)
        elif self._model.color is not None and self._model.color != "rainbow":
            color = pygame.Color(self._model.color)
        else:
            color = pygame.Color(c.HUB_COLOR)

        pygame.draw.circle(surface, color, position, 20)
        pygame.draw.circle(surface, c.TEXT_COLOR, position, 20, 2)
        hub_id = detail_font.render(
            str(self._model.hub_id), True, c.TEXT_COLOR
        )
        surface.blit(hub_id, hub_id.get_rect(center=position))

        if not isfinite(self._model.max_drone) or self._model.max_drone <= 1:
            return

        outer_rect = pygame.Rect(position[0] - 12, position[1] + 8, 24, 14)
        inner_rect = pygame.Rect(position[0] - 10, position[1] + 10, 20, 10)
        pygame.draw.ellipse(surface, c.TEXT_COLOR, outer_rect)
        pygame.draw.ellipse(surface, c.BACKGROUND, inner_rect)
        capacity = small_font.render(
            str(int(self._model.max_drone)), True, c.TEXT_COLOR
        )
        surface.blit(capacity, (inner_rect.left + 8, inner_rect.top + 2))


class DroneView(pygame.sprite.Sprite):
    DRONE_COLORS = (
        (255, 205, 86),
        (115, 220, 210),
        (245, 145, 190),
        (190, 160, 255),
        (255, 155, 95),
    )
    DRONE_POSITIONS = (
        (-2, -2), (0, -2), (2, -2),
        (-2, 0), (0, 0), (2, 0),
        (-2, 2), (0, 2), (2, 2),
    )

    def __init__(self, model: Drone) -> None:
        super().__init__()
        self._model = model
        self._action_index = 0
        self._image = self._create_image()
        self.image = self._image
        self._set_position((-1, -1))

    def _create_image(self) -> pygame.Surface:
        size = c.DRONE_RADIUS * 2
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        color = self.DRONE_COLORS[self._model.id % len(self.DRONE_COLORS)]
        center = (c.DRONE_RADIUS, c.DRONE_RADIUS)
        pygame.draw.circle(image, (255, 255, 255), center, c.DRONE_RADIUS)
        pygame.draw.circle(image, c.BACKGROUND, center, 6)
        pygame.draw.circle(image, color, center, 5)
        return image

    @property
    def position(self) -> tuple[int, int]:
        return self._position

    def _set_position(self, position: tuple[int, int]) -> None:
        self._position = position
        self.rect = self._image.get_rect(topleft=position)

    def increment_action(self) -> None:
        if self._action_index < self._model.action_count - 1:
            self._action_index += 1

    def decrement_action(self) -> None:
        if self._action_index > 0:
            self._action_index -= 1

    @property
    def current_action(self) -> Drone.Action:
        return self._model.get_action(self._action_index)

    @property
    def previous_action(self) -> Drone.Action:
        return self._model.get_action(self._action_index - 1)

    def reset(self) -> None:
        self._action_index = 0
        self._set_position((-1, -1))

    def update(
        self,
        ratio: float,
        hub_positions: dict[int, tuple[int, int]],
        no_progress: bool = False,
    ) -> None:
        previous_hub_id = self.previous_action.position.hub_id
        current_hub_id = self.current_action.position.hub_id
        previous_position = self._get_hub_position(
            self._model.id, hub_positions[previous_hub_id]
        )
        current_position = self._get_hub_position(
            self._model.id, hub_positions[current_hub_id]
        )

        if no_progress:
            ratio = 0
        if ratio >= 1.0:
            self.increment_action()
            position = current_position
        else:
            position = (
                round(
                    (current_position[0] - previous_position[0]) * ratio
                    + previous_position[0]
                ),
                round(
                    (current_position[1] - previous_position[1]) * ratio
                    + previous_position[1]
                ),
            )
        self._set_position(position)

    @staticmethod
    def _get_hub_position(
        drone_id: int,
        hub_position: tuple[int, int],
    ) -> tuple[int, int]:
        offset_x = hub_position[0] - c.DRONE_RADIUS
        offset_y = hub_position[1] - c.DRONE_RADIUS
        position_index = drone_id % len(DroneView.DRONE_POSITIONS)
        coefficient_x, coefficient_y = DroneView.DRONE_POSITIONS[
            position_index
        ]
        return (
            coefficient_x * c.DRONE_RADIUS // 4 + offset_x,
            coefficient_y * c.DRONE_RADIUS // 4 + offset_y,
        )


class MapView:
    def __init__(
        self,
        drone_list: list[Drone],
        hub_list: HubList,
        connection_list: ConnectionList,
    ) -> None:
        self._hub_list = hub_list
        self._hub_views = [HubView(hub) for hub in hub_list.data]
        self._connection_views = [
            ConnectionView(connection) for connection in connection_list.data
        ]
        self._drone_views = pygame.sprite.Group(
            *(DroneView(drone) for drone in drone_list)
        )

    def reset_drones(self) -> None:
        for drone_view in self._drone_views:
            drone_view.reset()

    def step_drones(self, forward: bool) -> None:
        for drone_view in self._drone_views:
            if forward:
                drone_view.increment_action()
            else:
                drone_view.decrement_action()

    @staticmethod
    def _screen_positions(
        hubs: list[Hub],
        viewport: pygame.Rect,
    ) -> dict[int, tuple[int, int]]:
        if not hubs:
            return {}

        min_x = min(hub.position[0] for hub in hubs)
        max_x = max(hub.position[0] for hub in hubs)
        min_y = min(hub.position[1] for hub in hubs)
        max_y = max(hub.position[1] for hub in hubs)
        span_x = max_x - min_x
        span_y = max_y - min_y
        scale_x = viewport.width / span_x if span_x else float("inf")
        scale_y = viewport.height / span_y if span_y else float("inf")
        scale = min(scale_x, scale_y)
        if not isfinite(scale):
            scale = 1.0
        scale = max(0.0, scale)

        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2
        viewport_center_x, viewport_center_y = viewport.center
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

    def draw(
        self,
        surface: pygame.Surface,
        viewport: pygame.Rect,
        ratio: float,
        paused: bool,
        label_font: pygame.font.Font,
        detail_font: pygame.font.Font,
        small_font: pygame.font.Font,
    ) -> None:
        hubs = self._hub_list.data
        if not hubs:
            empty_text = label_font.render(
                "No hubs received", True, c.TEXT_COLOR
            )
            surface.blit(
                empty_text, empty_text.get_rect(center=viewport.center)
            )
            return

        positions = self._screen_positions(hubs, viewport)
        for connection_view in self._connection_views:
            connection_view.draw(surface, positions, detail_font)
        for hub_view in self._hub_views:
            hub_view.draw(
                surface,
                positions[hub_view.hub_id],
                detail_font,
                small_font,
            )
        for drone_view in self._drone_views:
            drone_view.update(ratio, positions, paused)
        self._drone_views.draw(surface)
