import pygame
import random
from constants import (
    SUITS, RANKS, RANK_VALUES, CARD_WIDTH, CARD_HEIGHT,
    WHITE, BLACK, RED, GRAY, DARK_GRAY, DARK_GREEN
)
from font_helper import get_chinese_font

class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.value = RANK_VALUES[rank]
        self.face_up = False
        self.x = 0
        self.y = 0

    def get_suit_color(self):
        if self.suit in ['红桃', '方块']:
            return RED
        return BLACK

    def draw(self, surface, x, y, face_up=True):
        self.x = x
        self.y = y
        
        if face_up:
            pygame.draw.rect(surface, WHITE, (x, y, CARD_WIDTH, CARD_HEIGHT), border_radius=8)
            pygame.draw.rect(surface, BLACK, (x, y, CARD_WIDTH, CARD_HEIGHT), 2, border_radius=8)
            
            color = self.get_suit_color()
            font_small = get_chinese_font(24)
            font_rank = get_chinese_font(30)
            font_center = get_chinese_font(44)
            
            top_rank = font_rank.render(self.rank, True, color)
            top_suit = font_small.render(self.suit, True, color)
            center_suit = font_center.render(self.suit, True, color)
            
            surface.blit(top_rank, (x + 5, y + 5))
            surface.blit(top_suit, (x + 5, y + 38))
            
            center_rect = center_suit.get_rect(center=(x + CARD_WIDTH // 2, y + CARD_HEIGHT // 2 + 5))
            surface.blit(center_suit, center_rect)
            
            bottom_rank = font_rank.render(self.rank, True, color)
            bottom_suit_text = font_small.render(self.suit, True, color)
            bottom_rank = pygame.transform.rotate(bottom_rank, 180)
            bottom_suit_text = pygame.transform.rotate(bottom_suit_text, 180)
            
            surface.blit(bottom_rank, (x + CARD_WIDTH - 32, y + CARD_HEIGHT - 35))
            surface.blit(bottom_suit_text, (x + CARD_WIDTH - 32, y + CARD_HEIGHT - 65))
        else:
            pygame.draw.rect(surface, DARK_GREEN, (x, y, CARD_WIDTH, CARD_HEIGHT), border_radius=8)
            pygame.draw.rect(surface, GRAY, (x, y, CARD_WIDTH, CARD_HEIGHT), 2, border_radius=8)
            
            pygame.draw.rect(surface, DARK_GRAY, (x + 8, y + 8, CARD_WIDTH - 16, CARD_HEIGHT - 16), border_radius=4)
            pygame.draw.rect(surface, GRAY, (x + 8, y + 8, CARD_WIDTH - 16, CARD_HEIGHT - 16), 1, border_radius=4)
            
            for i in range(3):
                pygame.draw.line(surface, GRAY, (x + 15, y + 20 + i * 30), (x + CARD_WIDTH - 15, y + 20 + i * 30), 1)

class Deck:
    def __init__(self):
        self.cards = []
        self.build()
        self.shuffle()

    def build(self):
        self.cards = []
        for suit in SUITS:
            for rank in RANKS:
                self.cards.append(Card(suit, rank))

    def shuffle(self):
        random.shuffle(self.cards)

    def draw_card(self):
        if self.cards:
            return self.cards.pop()
        return None

    def burn_card(self):
        if self.cards:
            self.cards.pop()
