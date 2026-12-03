"""Application entry point for initializing Pygame and running the main loop."""

import pygame

from config.settings import WIDTH, HEIGHT, TITLE, FPS
from ui.app import PathfindingApp

def main() -> None:

    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT),
        pygame.RESIZABLE,
    )
    pygame.display.set_caption(TITLE)

    clock = pygame.time.Clock()

    app = PathfindingApp(screen)

    running = True
    while running:

        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode(
                    (event.w, event.h),
                    pygame.RESIZABLE,
                )
                app.resize(event.w, event.h)
            else:
                app.handle_event(event)

        app.update(dt)
        app.draw()
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
