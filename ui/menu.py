# ============================================
#  ui/menu.py
#  Autor: Fredy Pérez
#  Descripción: Menú principal del juego
# ============================================

import pygame
from settings import WINDOW_WIDTH, WINDOW_HEIGHT, UI_DIR, GRAY, WHITE
from utils.loader import safe_font, load_image

class Menu:
    """Menú principal minimalista con Start / Exit."""
    def __init__(self, screen):
        self.screen = screen
        self.title_font = safe_font(f"{UI_DIR}/font.ttf", 64)
        self.opt_font = safe_font(f"{UI_DIR}/font.ttf", 36)

        # Fondo opcional
        try:
            self.bg = load_image(f"{UI_DIR}/menu_bg.png")
        except Exception:
            self.bg = None

        self.options = ["Start", "Exit"]
        self.selected = 0

    def update(self, events):
        """Gestiona la navegación del menú."""
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_DOWN, pygame.K_s):
                    self.selected = (self.selected + 1) % len(self.options)
                elif e.key in (pygame.K_UP, pygame.K_w):
                    self.selected = (self.selected - 1) % len(self.options)
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return self.options[self.selected]
        return None

    def draw(self):
        """Dibuja completamente el menú principal."""
        # Limpieza completa de pantalla
        self.screen.fill((0, 0, 0))

        # Fondo opcional (escalado a toda la ventana)
        if self.bg:
            bg = pygame.transform.scale(self.bg, (self.screen.get_width(), self.screen.get_height()))
            self.screen.blit(bg, (0, 0))
        else:
            self.screen.fill(GRAY)

        # Título
        title_surf = self.title_font.render("GOTOKU", True, WHITE)
        self.screen.blit(
            title_surf,
            (WINDOW_WIDTH // 2 - title_surf.get_width() // 2, 120)
        )

        # Opciones
        base_y = 300
        for i, text in enumerate(self.options):
            color = (255, 230, 150) if i == self.selected else (200, 200, 200)
            surf = self.opt_font.render(text, True, color)
            self.screen.blit(
                surf,
                (WINDOW_WIDTH // 2 - surf.get_width() // 2, base_y + i * 60)
            )

