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
            self._image,
            (255, 255, 255),
            (c.DRONE_RADIUS, c.DRONE_RADIUS),
            c.DRONE_RADIUS
        )
        pygame.draw.circle(
            self._image,
            c.BACKGROUND,
            (c.DRONE_RADIUS, c.DRONE_RADIUS),
            6
        )
        pygame.draw.circle(
            self._image,
            color,
            (c.DRONE_RADIUS, c.DRONE_RADIUS),
            5
        )
        self._elapsed = 0.
        self._prev_pos = (-1, -1)

    def increment_action(self) -> None:
        if self._action_index < self._drone.action_count - 1:
            self._action_index += 1
            self._elapsed = 0.

    def decrement_action(self) -> None:
        if 0 < self._action_index:
            self._action_index -= 1
            self._elapsed = 0.

    @property
    def current_action(self) -> Drone.Action:
        return self._drone.get_action(self._action_index)

    @property
    def previous_action(self) -> Drone.Action:
        return self._drone.get_action(self._action_index - 1)

    @property
    def image(self) -> pygame.Surface:
        return self._image

    def reset(self) -> None:
        self._action_index = 0

    def update(
            self,
            time_delta: float,
            hub_pos: dict[int, tuple[int, int]],
            no_progress: bool = False
            ) -> tuple[int, int]:
        self._elapsed += time_delta
        drone_id = self._drone.id
        prev_hub_id = self.previous_action.position.hub_id
        next_hub_id = self.current_action.position.hub_id
        prev_pos = self.get_pos_in_hub(drone_id, hub_pos[prev_hub_id])
        next_pos = self.get_pos_in_hub(drone_id, hub_pos[next_hub_id])
        ratio = self._elapsed / .25
        if no_progress:
            ratio = 0
        if ratio >= 1.:
            self.increment_action()
            self._prev_pos = next_pos
        else:
            self._prev_pos = (
                round((next_pos[0] - prev_pos[0]) * ratio + prev_pos[0]),
                round((next_pos[1] - prev_pos[1]) * ratio + prev_pos[1])
            )
        return self._prev_pos

    @staticmethod
    def get_pos_in_hub(
            drone_id: int,
            hub_pos: tuple[int, int]
            ) -> tuple[int, int]:
        hub_pos = (hub_pos[0] - c.DRONE_RADIUS, hub_pos[1] - c.DRONE_RADIUS)
        position_index = drone_id % len(DroneView.DRONE_POSITION)
        pos_coeff = DroneView.DRONE_POSITION[position_index]
        return (
            pos_coeff[0] * c.DRONE_RADIUS // 4 + hub_pos[0],
            pos_coeff[1] * c.DRONE_RADIUS // 4 + hub_pos[1]
        )
