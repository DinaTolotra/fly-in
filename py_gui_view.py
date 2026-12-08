from math import pi, cos, sin
import pygame

from py_model import Drone
import py_gui_constant as c


class DroneView:
    DRONE_COLORS = (
        (255, 205, 86),
        (115, 220, 210),
        (245, 145, 190),
        (190, 160, 255),
        (255, 155, 95),
    )
    DRONE_POSITION = [
        (-2, -2), (0, -2), (2, -2),
        (-2, 0), (0, 0), (2, 0),
        (-2, 2), (0, 2), (2, 2)
    ]

    def __init__(self, model: Drone) -> None:
        self._drone = model
        self._action_index = 0
        self._image = pygame.Surface((14, 14)).convert_alpha()
        color = self.DRONE_COLORS[self._drone.id % len(self.DRONE_COLORS)]
        self._image.fill(pygame.Color(0, 0, 0, 0))
        pygame.draw.circle(
            self._image, (255, 255, 255), (c.DRONE_RADIUS, c.DRONE_RADIUS), c.DRONE_RADIUS
        )
        pygame.draw.circle(
            self._image, c.BACKGROUND, (c.DRONE_RADIUS, c.DRONE_RADIUS), 6
        )
        pygame.draw.circle(self._image, color, (c.DRONE_RADIUS, c.DRONE_RADIUS), 5)

    @property
    def next_action(self) -> Drone.Action | None:
        self._action_index += 1 if self._action_index < len(self._drone._action_list) - 1 else 0
        return self._drone.get_action(self._action_index)

    @property
    def current_action(self) -> Drone.Action | None:
        return self._drone.get_action(self._action_index)

    @property
    def image(self) -> pygame.Surface:
        return self._image

    def reset(self) -> None:
        self._action_index = 0

    def update(self, time_delta: float, hub_pos: dict[int, tuple[int, int]]) -> tuple[int, int]:
        if self.current_action and self.current_action.target:
            drone_id = self._drone.id
            hub_id = self.current_action.target.hub_id
            pos = self.get_pos_in_hub(drone_id, hub_id, hub_pos[hub_id])
            self.next_action
            return pos
        return (0, 0)

    @staticmethod
    def get_pos_in_hub(drone_id: int, hub_id: int, hub_pos: tuple[int, int]) -> tuple[int, int]:
        hub_pos = (hub_pos[0] - c.DRONE_RADIUS, hub_pos[1] - c.DRONE_RADIUS)
        pos_coeff = DroneView.DRONE_POSITION[drone_id % len(DroneView.DRONE_POSITION)]
        return (pos_coeff[0] * 7 + hub_pos[0], pos_coeff[1] * 7 + hub_pos[1])
