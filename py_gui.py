import pygame
import pygame_gui


class GUI:
    def __init__(
        self,
        window_size: tuple[int, int] = (1280, 960),
        title: str = "Fly-In",
    ) -> None:
        pygame.init()
        pygame.display.set_caption(title)

        self.running = True
        self.window_size = window_size
        self.screen = pygame.display.set_mode(window_size)
        self.clock = pygame.time.Clock()
        self.ui_manager = pygame_gui.UIManager(window_size)
        self._create_gui_objects()

    def _create_gui_objects(self) -> None:
        panel_rect = pygame.Rect((20, 20), (320, 160))
        pygame_gui.elements.UIPanel(
            relative_rect=panel_rect,
            manager=self.ui_manager,
        )

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame_gui.UI_BUTTON_PRESSED:
                pass

            self.ui_manager.process_events(event)

    def run(self) -> None:
        while self.running:
            time_delta = self.clock.tick(60) / 1000.0

            self.handle_events()
            self.ui_manager.update(time_delta)

            self.screen.fill((25, 25, 35))
            self.ui_manager.draw_ui(self.screen)
            pygame.display.update()

        pygame.quit()


def main() -> None:
    GUI().run()


if __name__ == "__main__":
    main()
