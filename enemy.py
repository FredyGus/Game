# enemy.py
# En el paso 4 implementamos patrullaje y colisiones con el entorno.

import pygame

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill((220, 80, 80))
        self.rect = self.image.get_rect(midbottom=pos)

    def update(self, dt):
        pass
