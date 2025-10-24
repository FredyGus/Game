# utils/loader.py
# Utilidades de carga (se irán ampliando)

import os
import pygame

def load_image(path, convert_alpha=True):
    """Carga una imagen y la convierte para Pygame."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Imagen no encontrada: {path}")
    img = pygame.image.load(path)
    return img.convert_alpha() if convert_alpha else img.convert()

def safe_font(path, size):
    """Carga una fuente TTF si existe; si no, usa la fuente por defecto."""
    try:
        return pygame.font.Font(path, size)
    except Exception:
        return pygame.font.SysFont(None, size)
