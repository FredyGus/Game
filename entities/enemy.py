# ============================================
# enemy.py — Entidad base de enemigo
# ============================================
import pygame
from settings import *

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, patrol_range=200, speed=100):
        super().__init__()
        self.image = pygame.Surface((48, 48))
        self.image.fill((200, 60, 60))
        self.rect = self.image.get_rect(topleft=pos)

        # Movimiento tipo "patrulla"
        self.start_x = pos[0]
        self.patrol_range = patrol_range
        self.speed = speed
        self.direction = 1  # 1=derecha, -1=izquierda

    def update(self, dt):
        self.rect.x += self.direction * self.speed * dt

        # Cambia de dirección al alcanzar límites de patrulla
        if self.rect.x > self.start_x + self.patrol_range:
            self.direction = -1
        elif self.rect.x < self.start_x - self.patrol_range:
            self.direction = 1
