import pygame
import random
from constants import (
    SUITS, RANKS, RANK_VALUES, CARD_WIDTH, CARD_HEIGHT,
    WHITE, BLACK, RED, GRAY, DARK_GRAY, DARK_GREEN
)

class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.value = RANK_VALUES[rank]
        self.face_up = False
        self.x = 0
        self.y = 0

    def get_suit_color(self):
        if self.suit in ['♥', '♦']:
            return RED
        return BLACK

    def draw(self, surface, x, y, face_up=True):
        self.x = x
        self.y = y
        
        if face_up:
            pygame.draw.rect(surface, WHITE, (x, y, CARD_WIDTH, CARD_HEIGHT), border_radius=8)
            pygame.draw.rect(surface, BLACK, (x, y, CARD_WIDTH, CARD_HEIGHT), 2, border_radius=8)
            
            color = self.get_suit_color()
            font_small = pygame.font.Font(None, 28)
            font_large = pygame.font.Font(None, 56)
            
            top_text = font_small.render(self.rank, True, color)
            top_suit = font_small.render(self.suit, True, color)
            center_suit = font_large.render(self.suit, True, color)
            
            surface.blit(top_text, (x + 6, y + 6))
            surface.blit(top_suit, (x + 6, y + 26))
            
            text_rect = center_suit.get_rect(center=(x + CARD_WIDTH // 2, y + CARD_HEIGHT // 2 + 8))
            surface.blit(center_suit, text_rect)
            
            bottom_text = font_small.render(self.rank, True, color)
            bottom_suit = font_small.render(self.suit, True, color)
            bottom_text = pygame.transform.rotate(bottom_text, 180)
            bottom_suit = pygame.transform.rotate(bottom_suit, 180)
            
            surface.blit(bottom_text, (x + CARD_WIDTH - 26, y + CARD_HEIGHT - 28))
            surface.blit(bottom_suit, (x + CARD_WIDTH - 26, y + CARD_HEIGHT - 48))
        else:
            pygame.draw.rect(surface, DARK_GREEN, (x, y, CARD_WIDTH, CARD_HEIGHT), border_radius=8)
            pygame.draw.rect(surface, GRAY, (x, y, CARD_WIDTH, CARD_HEIGHT), 2, border_radius=8)
            
            pygame.draw.rect(surface, DARK_GRAY, (x + 8, y + 8, CARD_WIDTH - 16, CARD_HEIGHT - 16), border_radius=4)
            pygame.draw.rect(surface, GRAY, (x + 8, y + 8, CARD_WIDTH - 16, CARD_HEIGHT - 16), 1, border_radius=4)
            
            for i in range(3):
                pygame.draw.line(surface, GRAY, (x + 15, y + 20 + i * 28), (x + CARD_WIDTH - 15, y + 20 + i * 28), 1)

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
