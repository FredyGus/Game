# ============================================
#  debug_overlay.py — Versión optimizada
#  Muestra FPS, posición y estado del jugador
#  Actualiza solo cada 0.5 segundos para mejorar rendimiento
# ============================================

import pygame
from settings import WINDOW_WIDTH

class DebugOverlay:
    def __init__(self):
        self.visible = False
        self.font = pygame.font.SysFont("consolas", 18)
        self.bg_color = (0, 0, 0, 180)
        self.text_color = (255, 255, 255)
        self.cached_surface = None
        self.update_timer = 0.0
        self.update_interval = 0.5  # Actualizar texto cada 0.5 segundos

        # Variables cacheadas (para no recalcular cada frame)
        self.last_fps = 0
        self.last_pos = (0, 0)
        self.last_vy = 0
        self.last_ground = False
        self.last_drop = 0.0

    def toggle(self):
        self.visible = not self.visible
        if not self.visible:
            self.cached_surface = None  # limpia el buffer

    def draw(self, screen, clock, player):
        if not self.visible:
            return

        # Acumular tiempo transcurrido
        dt = clock.get_time() / 1000.0
        self.update_timer += dt

        # Solo actualizar los textos cuando pase el intervalo
        if self.update_timer >= self.update_interval:
            self.update_timer = 0.0

            self.last_fps = round(clock.get_fps(), 1)
            self.last_pos = (int(player.rect.x), int(player.rect.y))
            self.last_vy = round(player.vel_y, 2)
            self.last_ground = player.on_ground
            self.last_drop = round(player.drop_timer, 2)

            lines = [
                f"FPS: {self.last_fps}",
                f"Pos: {self.last_pos}",
                f"Velocidad: vy={self.last_vy}",
                f"On ground: {'Yes' if self.last_ground else 'No'}",
                f"Drop timer: {self.last_drop:.2f}",
            ]

            rendered = [self.font.render(line, True, self.text_color) for line in lines]

            width = max(t.get_width() for t in rendered) + 20
            height = sum(t.get_height() for t in rendered) + 20

            self.cached_surface = pygame.Surface((width, height), pygame.SRCALPHA)
            self.cached_surface.fill(self.bg_color)

            y = 10
            for t in rendered:
                self.cached_surface.blit(t, (10, y))
                y += t.get_height() + 2

        # Dibujar overlay ya cacheado
        if self.cached_surface:
            screen.blit(self.cached_surface, (10, 10))
