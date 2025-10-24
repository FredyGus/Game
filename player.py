# player.py
# ---------------------------------------------------
# Entidad del jugador: movimiento + gravedad + plataformas semisólidas
# ---------------------------------------------------

import pygame
from settings import *

DROP_GRACE = 20    # px de tolerancia para enganchar plataforma (desde abajo)
DROP_TIME  = 0.15    # s ignorando plataformas tras dejarse caer

class Player(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((48, 64))
        self.image.fill((255, 90, 90))  # marcador temporal
        self.rect = self.image.get_rect(topleft=pos)

        # Movimiento
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.speed = 300.0      # px/s
        self.gravity = 900.0   # px/s²
        self.jump_force = -750.0
        self.on_ground = False

        # Control "drop through"
        self.drop_timer = 0.0

    # -----------------------------
    # Entrada
    # -----------------------------
    def handle_input(self):
        keys = pygame.key.get_pressed()
        self.vel_x = 0.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vel_x = -self.speed
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vel_x = self.speed

        # Salto o caída a través
        if keys[pygame.K_SPACE] and self.on_ground:
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                # Drop-through: ignorar one-way un rato
                self.drop_timer = DROP_TIME
                self.on_ground = False
                self.rect.y += 2  # baja un poco para que no reenganche
            else:
                # Salto normal
                self.vel_y = self.jump_force
                self.on_ground = False
                self.rect.y -= 2  # levanta un poco para que no se pegue al suelo

    # -----------------------------
    # Gravedad con pasos "seguros"
    # -----------------------------
    def apply_gravity(self, dt, ground_rects):
        # Acelera por gravedad
        self.vel_y += self.gravity * dt
        if self.vel_y > 1200:
            self.vel_y = 1200

        # Si sube, mover directo; la colisión de cabeza la maneja check_collisions
        if self.vel_y < 0:
            self.rect.y += int(self.vel_y * dt)
            return

        # Si cae, mover en pequeños pasos para no atravesar
        total = int(self.vel_y * dt)
        if total == 0:
            return

        step = 4 if total > 0 else -4
        moved = 0
        while (total > 0 and moved < total) or (total < 0 and moved > total):
            self.rect.y += step
            moved += step
            # ¿Toca suelo sólido? (solo al caer)
            if any(self.rect.colliderect(r) for r in ground_rects):
                # colócate encima del suelo más cercano
                tops = [r.top for r in ground_rects if self.rect.colliderect(r)]
                self.rect.bottom = min(tops)
                self.vel_y = 0.0
                self.on_ground = True
                break

    # -----------------------------
    # Colisiones (sólido + semisólido) y “ground probe”
    # -----------------------------
    def check_collisions(self, ground_rects, one_way_rects, dt):
        """ Deteccion de colisiones con subdivision vertical (anti-tunneling) """
        prev_bottom = self.rect.bottom
        self.on_ground = False

        # Colisiones con suelo solido
        for rect in ground_rects:
            if self.rect.colliderect(rect):
                if self.vel_y > 0 and prev_bottom <= rect.top + DROP_GRACE:
                    self.rect.bottom = rect.top
                    self.vel_y = 0.0
                    self.on_ground = True
                elif self.vel_y < 0 and self.rect.top >= rect.top:
                    self.rect.top = rect.bottom
                    self.vel_y = 0.0

        # Colisiones con plataformas semisólidas
        if self.drop_timer > 0:
            self.drop_timer -= dt
        else:
            if self.vel_y >= 0:
                fall_distance = int(self.vel_y * dt)
                step = 4
                for step_y in range(0, fall_distance + 1, step):
                    test_rect = self.rect.move(0, step_y)
                    for rect in one_way_rects:
                        if prev_bottom <= rect.top + DROP_GRACE and test_rect.colliderect(rect):
                            # Posicionar exacto en la parte superior
                            self.rect.bottom = rect.top
                            self.vel_y = 0.0
                            self.on_ground = True
                            return  # evita seguir moviendo tras aterrizar
                        
        # ---------------------------
        # 3️⃣ Verificación de “ground probe”
        # ---------------------------
        if not self.on_ground:
            probe = self.rect.copy()
            probe.y += 1
            touching_solid = any(probe.colliderect(r) for r in ground_rects)
            touching_one_way = (
                self.drop_timer <= 0
                and any(
                    (self.rect.bottom <= r.top + DROP_GRACE)
                    and probe.colliderect(r)
                    for r in one_way_rects
                )
            )
            if touching_solid or touching_one_way:
                self.on_ground = True
                if touching_solid:
                    self.rect.bottom = min(r.top for r in ground_rects if probe.colliderect(r))
                elif touching_one_way:
                    self.rect.bottom = min(r.top for r in one_way_rects if probe.colliderect(r))
                self.vel_y = 0.0

    # -----------------------------
    # Update
    # -----------------------------
    def update(self, dt, ground_rects, one_way_rects, map_width):
        self.handle_input()
        # Movimiento horizontal simple
        self.rect.x += int(self.vel_x * dt)

        # Gravedad + colisiones
        self.apply_gravity(dt, ground_rects)
        self.check_collisions(ground_rects, one_way_rects, dt)

        # Limitar a los bordes del mapa
        if self.rect.left < 0:
            self.rect.left = 0
        elif self.rect.right > map_width:
            self.rect.right = map_width
