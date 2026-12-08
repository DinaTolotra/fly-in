import pygame
import pygame_gui

from py_model import (
    ConnectionList,
    Drone,
    HubList
)

from py_gui_view import MapView
from py_gui_hud import HUD
import py_gui_constant as c


class GUI:
    def __init__(
        self,
        drone_list: list[Drone],
        hub_list: HubList,
        conn_list: ConnectionList,
        window_size: tuple[int, int] = (1920, 1080),
        title: str = "Fly-In",
        map_name: str = "Map",
    ) -> None:
        pygame.init()
        pygame.display.set_caption(title)

        self._drone_list = drone_list
        self._hub_list = hub_list
        self._conn_list = conn_list
        self._map_name = map_name
        self._elapsed = 0.
        self._turn = 0

        self.running = True
        self._animating = False
        self._window_size = window_size
        self.screen = pygame.display.set_mode(
            window_size, pygame.RESIZABLE
        )
        self.clock = pygame.time.Clock()
        self._map_view = MapView(
            self._drone_list,
            self._hub_list,
            self._conn_list,
        )
        self.ui_manager = pygame_gui.UIManager(window_size)
        self.hud = HUD(self.ui_manager)
        self.title_font = pygame.font.SysFont(None, 34)
        self.label_font = pygame.font.SysFont(None, 22)
        self.detail_font = pygame.font.SysFont(None, 18)
        self.small_font = pygame.font.SysFont(None, 11)

    @property
    def window_size(self) -> tuple[int, int]:
        return pygame.display.get_window_size()

    def _set_animating(self, animating: bool) -> None:
        self._animating = animating
        self.hud.play_btn_text = "Pause" if animating else "Play"
        self.hud.playback_label_text = "Playing" if animating else "Paused"

    def _increment_turn(self) -> None:
        self._turn += 1
        self.hud.turn = self._turn

    def _decrement_turn(self) -> None:
        if self._turn > 0:
            self._turn -= 1
        self.hud.turn = self._turn

    def _reset_drones(self) -> None:
        self._set_animating(False)
        self._map_view.reset_drones()

    def _step_drones(self, forward: bool) -> None:
        self._set_animating(False)
        self._map_view.step_drones(forward)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self._reset_drones()
                elif event.key == pygame.K_SPACE:
                    self._set_animating(not self._animating)
                elif event.key == pygame.K_LEFT:
                    self._step_drones(False)
                    self._decrement_turn()
                elif event.key == pygame.K_RIGHT:
                    self._step_drones(True)
                    self._increment_turn()
            elif event.type == pygame.VIDEORESIZE:
                width = max(event.w, 800)
                height = max(event.h, 600)
                self.screen = pygame.display.set_mode(
                    (width, height),
                    pygame.RESIZABLE
                )

            self.ui_manager.process_events(event)
            if event.type == pygame_gui.UI_BUTTON_PRESSED:
                if event.ui_element == self.hud.play_button:
                    self._set_animating(not self._animating)
                elif event.ui_element == self.hud.reset_button:
                    self._reset_drones()
                elif event.ui_element == self.hud.back_button:
                    self._step_drones(False)
                elif event.ui_element == self.hud.forward_button:
                    self._step_drones(True)

    def _draw_graph(self, time_delta: float) -> None:
        self._elapsed += time_delta
        ratio = self._elapsed / c.TURN_DURATION
        if ratio >= 1.:
            self._elapsed = 0.
            self._increment_turn()
        viewport_top = min(50, self.window_size[1] - 60)
        viewport = pygame.Rect(
            380,
            viewport_top,
            max(1, self.window_size[0] - 480),
            max(1, self.window_size[1] - viewport_top - 40),
        )
        self._map_view.draw(
            self.screen,
            viewport,
            ratio,
            not self._animating,
            self.label_font,
            self.detail_font,
            self.small_font,
        )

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
