# ============================================
# item.py — Entidad base de ítem
# ============================================
import pygame

class Item(pygame.sprite.Sprite):
    def __init__(self, pos, kind="coin"):
        super().__init__()
        self.kind = kind
        self.image = pygame.Surface((32, 32))
        color = (255, 215, 0) if kind == "coin" else (0, 200, 255)
        self.image.fill(color)
        self.rect = self.image.get_rect(center=pos)

    def on_pickup(self, player):
        """Acción al recoger el ítem."""
        print(f"[ITEM] {player} recogió un {self.kind}")
        self.kill()
