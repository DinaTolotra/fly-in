import pygame_gui
import pygame


class HUD:
    def __init__(self, manager: pygame_gui.UIManager) -> None:
        self.ui_manager = manager
        self._turn = 0
        self._map_name = ""
        self._create_sidebar()

    @property
    def turn(self) -> int:
        return self._turn

    @turn.setter
    def turn(self, value: int) -> None:
        self._turn = value
        self._turn_label.set_text(f"{self._turn}")

    @property
    def map_name(self) -> str:
        return self._map_name

    @map_name.setter
    def map_name(self, value: str) -> None:
        self._map_name = value

    @property
    def play_btn_text(self) -> str:
        return self._play_button.text

    @play_btn_text.setter
    def play_btn_text(self, value: str) -> None:
        self._play_button.set_text(value)


    @property
    def playback_label(self) -> str:
        return self._playback_label.text

    @playback_label.setter
    def playback_label(self, value: str) -> None:
        self._playback_label.set_text(value)

    # def handle_event(self, event: pygame.Event) -> None:
    #     if event.type == pygame_gui.UI_BUTTON_PRESSED:
    #         if event.ui_element == self._play_button:
    #             self._set_animating(not self._animating)
    #         elif event.ui_element == self._reset_button:
    #             self._reset_drones()
    #         elif event.ui_element == self._back_button:
    #             self._step_drones(False)
    #         elif event.ui_element == self._forward_button:
    #             self._step_drones(True)

    def _create_sidebar(self) -> None:
        panel_width = 300
        self._sidebar = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(
                -1920, 0, panel_width, 420
            ),
            manager=self.ui_manager,
            anchors={
                "left": "right",
                "right": "right",
                "top": "top",
                "bottom": "bottom",
            },
        )
        self._sidebar_title = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(16, 16, 268, 32),
            text="FLY-IN",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        self._map_label = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(16, 52, 268, 44),
            text=self.map_name,
            manager=self.ui_manager,
            container=self._sidebar,
        )
        self._play_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(16, 124, 268, 36),
            text="Play",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        self._reset_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(16, 168, 268, 36),
            text="Reset",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        self._back_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(16, 212, 120, 36),
            text="Previous",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        self._turn_label = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(144, 212, 20, 36),
            text=f"{self.turn}",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        self._forward_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(164, 212, 120, 36),
            text="Next",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        self._playback_label = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(16, 260, 268, 28),
            text="Paused",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(16, 308, 268, 28),
            text="KEYBOARD SHORTCUTS",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(16, 340, 268, 28),
            text="SPACE  Play / pause",
            manager=self.ui_manager,
            container=self._sidebar,
        )
        pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(16, 370, 268, 28),
            text="R  Reset    LEFT / RIGHT  Step",
            manager=self.ui_manager,
            container=self._sidebar,
        )

