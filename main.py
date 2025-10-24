# ============================================
#  main.py
#  Punto de entrada principal del juego Gotoku
#  Controla el flujo entre Menú y Nivel
# ============================================

import sys
import pygame
from settings import (
    WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE, FPS,
    STATE_MENU, STATE_LEVEL
)
from ui.menu import Menu
from level import Level
from debug_overlay import DebugOverlay  # 🟡 NUEVO


class Game:
    """Clase principal que gestiona el estado del juego."""
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        # Estado actual
        self.state = STATE_MENU
        self.menu = Menu(self.screen)
        self.level = None

        # 🟡 NUEVO — Inicializar overlay de depuración
        self.debug = DebugOverlay()

    def run(self):
        """Bucle principal del juego."""
        while True:
            dt = self.clock.tick(FPS) / 1000
            events = pygame.event.get()

            # Eventos globales
            for e in events:
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        if self.state == STATE_MENU:
                            pygame.quit()
                            sys.exit()
                        else:
                            # Regresar al menú desde el nivel
                            self.state = STATE_MENU
                            self.screen.fill((0, 0, 0))
                            pygame.display.flip()
                            pygame.time.delay(300)
                            self.menu = Menu(self.screen)
                            self.level = None

                    # 🟡 NUEVO — Activar/desactivar overlay con F3
                    elif e.key == pygame.K_F3:
                        self.debug.toggle()
                        if self.level:
                            self.level.debug_mode = self.debug.visible

            # --- Lógica de estado ---
            if self.state == STATE_MENU:
                action = self.menu.update(events)
                self.menu.draw()

                if action == "Start":
                    self.level = Level(self.screen, level_name="level_1.tmx")
                    self.state = STATE_LEVEL
                elif action == "Exit":
                    pygame.quit()
                    sys.exit()

            elif self.state == STATE_LEVEL:
                if self.level is not None:
                    self.level.update(dt)
                    self.level.draw()

                    # 🟡 NUEVO — Dibujar overlay (FPS, pos, estado del jugador)
                    self.debug.draw(self.screen, self.clock, self.level.player)

            # Actualizar pantalla
            pygame.display.flip()


# Punto de entrada
if __name__ == "__main__":
    Game().run()
