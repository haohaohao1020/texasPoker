import pygame
import os
import sys

def get_chinese_font(size):
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/kaiu.ttf",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/usr/share/fonts/truetype/arphic/ukai.ttc",
    ]
    
    for path in font_paths:
        if os.path.exists(path):
            try:
                return pygame.font.Font(path, size)
            except Exception:
                continue
    
    return pygame.font.SysFont("arial,microsoftyahei,simsun", size)

def render_text(surface, text, pos, size, color):
    font = get_chinese_font(size)
    text_surf = font.render(text, True, color)
    surface.blit(text_surf, pos)
    return text_surf.get_rect(topleft=pos)

def render_text_centered(surface, text, center_pos, size, color):
    font = get_chinese_font(size)
    text_surf = font.render(text, True, color)
    text_rect = text_surf.get_rect(center=center_pos)
    surface.blit(text_surf, text_rect)
    return text_rect
