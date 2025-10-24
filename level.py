# ============================================
# Carga y renderizado del nivel con:
#  - Lectura del .tmx (mapa Tiled)
#  - Cámara con scroll
#  - Colisiones: 'ground' (sólido) + 'one_way' (semi-sólido)
#  - Spawn del jugador (objeto 'Player' en capa 'spawns')
# ============================================

import pygame
import pytmx
from pytmx.util_pygame import load_pygame
from settings import *
from utils.loader import load_image
from player import Player
from entities.enemy import Enemy
from entities.item import Item


# -----------------------------------------------------------
# Cámara que sigue al jugador sin salirse del mapa
# -----------------------------------------------------------
class Camera:
    def __init__(self, width, height):
        self.camera_rect = pygame.Rect(0, 0, width, height)

    def apply(self, rect):
        """Desplaza un rectángulo o superficie según la cámara."""
        return rect.move(-self.camera_rect.x, -self.camera_rect.y)

    def update(self, target, map_width, map_height):
        """Centra la cámara en el jugador sin salirse del mapa."""
        x = target.rect.centerx - WINDOW_WIDTH // 2
        y = target.rect.centery - WINDOW_HEIGHT // 2


        # Limita la cámara al tamaño del mapa
        x = max(0, min(x, map_width - WINDOW_WIDTH))
        y = max(0, min(y, map_height - WINDOW_HEIGHT))

        self.camera_rect.topleft = (x, y)


# -----------------------------------------------------------
# Nivel principal
# -----------------------------------------------------------
class Level:
    def __init__(self, screen, level_name="level_1.tmx"):
        self.debug_mode = False
        self.screen = screen
        self.tmx_data = load_pygame(f"{MAPS_DIR}/{level_name}")
        self.map_width = self.tmx_data.width * self.tmx_data.tilewidth
        self.map_height = self.tmx_data.height * self.tmx_data.tileheight

        # --- 1. Fondo parallax (opcional)
        self.background_layers = self.load_parallax_layers()

        # --- 2. Colisiones
        self.ground_rects, self.one_way_rects = self.load_collision_layers()

        # --- 3. Posición inicial del jugador
        spawn = self.find_player_spawn()
        self.player = Player(spawn)

        # --- 4. Cámara
        self.camera = Camera(WINDOW_WIDTH, WINDOW_HEIGHT)

        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group()

        self.enemies.add(Enemy((400, 300)))
        self.items.add(Item((500, 250), kind="coin"))

    # ----------------------------------------------------------------------
    def load_parallax_layers(self):
        """Carga las carpetas 'background 1..4' con efecto parallax."""
        import os
        layers = []
        base = BACKGROUNDS_DIR

        for i in range(1, 5):
            folder = os.path.join(base, f"background {i}")
            if not os.path.exists(folder):
                continue

            imgs = []
            for file in sorted(os.listdir(folder)):
                if not file.endswith(".png"):
                    continue

                # Cargar imagen original
                img = load_image(os.path.join(folder, file))

                # Escalar proporcionalmente al ancho de la ventana
                scale_factor = WINDOW_WIDTH / img.get_width()
                new_height = int(img.get_height() * scale_factor)
                img = pygame.transform.scale(img, (WINDOW_WIDTH, new_height))

                imgs.append(img)

            if imgs:
                layers.append({
                    "images": imgs,
                    "speed": 0.15 + 0.1 * (i - 1)  # menor velocidad = más lejano
                })

        return layers

    # ----------------------------------------------------------------------
    def load_collision_layers(self):
        """Obtiene rects para 'ground' (sólido) y 'one_way' (semi-sólido)."""
        ground = []
        one_way = []

        # capa ground (sólida)
        try:
            layer = self.tmx_data.get_layer_by_name("ground")
            for x, y, gid in layer:
                if self.tmx_data.get_tile_image_by_gid(gid):
                    rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    ground.append(rect)
        except KeyError:
            pass

        # capa one_way (semisólida)
        try:
            layer = self.tmx_data.get_layer_by_name("one_way")
            for x, y, gid in layer:
                if self.tmx_data.get_tile_image_by_gid(gid):
                    rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    one_way.append(rect)
        except KeyError:
            pass

        return ground, one_way

    # ----------------------------------------------------------------------
    def find_player_spawn(self):
        """Busca el objeto 'Player' en la capa 'spawns'."""
        for obj in self.tmx_data.objects:
            if obj.name.lower() == "player":
                return (obj.x, obj.y)
        return (200, 200)  # posición por defecto

    # ----------------------------------------------------------------------
    def draw_parallax(self):
        """Dibuja los fondos con desplazamiento parallax."""
        cam_progress_x = -self.camera.camera_rect.x / max(1, self.map_width - WINDOW_WIDTH)
        cam_progress_y = -self.camera.camera_rect.y / max(1, self.map_height - WINDOW_HEIGHT)

        for i, layer in enumerate(self.background_layers):
            for img in layer["images"]:
                move_range_x = img.get_width() - WINDOW_WIDTH
                move_range_y = img.get_height() - WINDOW_HEIGHT

                offset_x = -move_range_x * cam_progress_x * layer["speed"]
                offset_y = -move_range_y * cam_progress_y * layer["speed"] * 0.7

                offset_y += WINDOW_HEIGHT - img.get_height()
                self.screen.blit(img, (offset_x, offset_y))

    # ----------------------------------------------------------------------
    def draw_map(self):
        """Dibuja todas las capas visibles del mapa (tiles)."""
        for layer in self.tmx_data.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    tile = self.tmx_data.get_tile_image_by_gid(gid)
                    if tile:
                        pos = (x * TILE_SIZE, y * TILE_SIZE)
                        self.screen.blit(tile, self.camera.apply(pygame.Rect(pos, (TILE_SIZE, TILE_SIZE))))

    # ----------------------------------------------------------------------
    def update(self, dt):
        # Activa o desactiva el modo debug con F3
        # self.handle_debug_input()

        self.enemies.update(dt)
        self.items.update()

        # Deteccion de colisiones
        if pygame.sprite.spritecollide(self.player, self.enemies, False):
            print("Jugador dañado")

        for item in pygame.sprite.spritecollide(self.player, self.items, False):
            item.on_pickup(self.player)
        
        """Actualiza jugador y cámara."""
        self.player.update(dt, self.ground_rects, self.one_way_rects, self.map_width)
        self.camera.update(self.player, self.map_width, self.map_height)

    # ----------------------------------------------------------------------
    def draw(self):
        """Render completo del nivel."""
        # Fondo
        self.draw_parallax()

        # Mapa
        self.draw_map()

        # Debug: dibujar colisiones (opcional)
        if self.debug_mode:
        # Suelo sólido: rojo
            for r in self.ground_rects:
                pygame.draw.rect(self.screen, (255, 0, 0), self.camera.apply(r), 1)
            # Plataformas semisólidas: verde
            for r in self.one_way_rects:
                pygame.draw.rect(self.screen, (0, 255, 0), self.camera.apply(r), 1)
            # Jugador: azul
            pygame.draw.rect(self.screen, (0, 0, 255), self.camera.apply(self.player.rect), 1)

        for e in self.enemies:
            self.screen.blit(e.image, self.camera.apply(e.rect))

        for i in self.items:
            self.screen.blit(i.image, self.camera.apply(i.rect))

        # Jugador
        self.screen.blit(self.player.image, self.camera.apply(self.player.rect))
        
    # def handle_debug_input(self):
    #     """Activa o desactiva el modo debug con F3."""
    #     keys = pygame.key.get_pressed()
    #     if keys[pygame.K_F3]:
    #         # Para evitar que se active múltiples veces con una sola pulsación
    #         if not hasattr(self, "_f3_pressed") or not self._f3_pressed:
    #             self.debug_mode = not self.debug_mode
    #             print(f"[DEBUG] Modo debug {'activado' if self.debug_mode else 'desactivado'}")
    #             self._f3_pressed = True
    #     else:
    #         self._f3_pressed = False
