# settings.py
# Configuración global del juego

# Ventana
WINDOW_WIDTH  = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE  = "Gotoku Adventure"

FPS = 60

# Tiles
TILE_SIZE = 128  # tus tiles y sprites están en 128x128, perfecto

# Rutas (puedes ajustar si cambias la estructura)
ASSETS_DIR       = "assets"
SPRITES_DIR      = f"{ASSETS_DIR}/sprites"
TILES_DIR        = f"{ASSETS_DIR}/tiles"
MAPS_DIR         = f"{ASSETS_DIR}/maps"
BACKGROUNDS_DIR  = f"{ASSETS_DIR}/backgrounds"
UI_DIR           = f"{ASSETS_DIR}/ui"

# Colores útiles
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY  = (30, 30, 30)

# Estados del juego
STATE_MENU  = "menu"
STATE_LEVEL = "level"
