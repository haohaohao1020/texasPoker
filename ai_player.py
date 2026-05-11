import random
from hand_evaluator import HandEvaluator
from constants import (
    ROYAL_FLUSH, STRAIGHT_FLUSH, FOUR_OF_A_KIND, FULL_HOUSE,
    FLUSH, STRAIGHT, THREE_OF_A_KIND, TWO_PAIR, ONE_PAIR,
    BIG_BLIND, MIN_RAISE
)

class AIPlayer:
    def __init__(self, player):
        self.player = player
        self.aggressiveness = random.uniform(0.3, 0.7)

    def decide(self, community_cards, current_bet, pot, min_raise, num_players=2):
        hand_strength = self.evaluate_hand_strength(community_cards)
        stage = len(community_cards)
        call_amount = current_bet - self.player.current_bet
        pot_odds = self.calculate_pot_odds(call_amount, pot)
        
        if call_amount == 0:
            return self.decide_when_check_allowed(hand_strength, stage, pot, min_raise)
        else:
            return self.decide_when_call_needed(hand_strength, stage, pot, call_amount, pot_odds, min_raise)

    def evaluate_hand_strength(self, community_cards):
        all_cards = self.player.hole_cards + community_cards
        
        if len(all_cards) >= 5:
            rank, highs, kickers = HandEvaluator.evaluate(all_cards)
            
            if rank >= STRAIGHT_FLUSH:
                return 1.0
            elif rank >= FOUR_OF_A_KIND:
                return 0.95
            elif rank >= FULL_HOUSE:
                return 0.85
            elif rank >= FLUSH:
                return 0.75
            elif rank >= STRAIGHT:
                return 0.7
            elif rank >= THREE_OF_A_KIND:
                return 0.6
            elif rank >= TWO_PAIR:
                return 0.5
            elif rank >= ONE_PAIR:
                return 0.35 + (highs[0] - 2) * 0.02
            else:
                return max(0.15, 0.1 + (highs[0] - 2) * 0.01)
        else:
            return self.evaluate_preflop()

    def evaluate_preflop(self):
        cards = self.player.hole_cards
        if len(cards) != 2:
            return 0.3
        
        c1, c2 = cards
        v1, v2 = c1.value, c2.value
        high, low = max(v1, v2), min(v1, v2)
        suited = c1.suit == c2.suit
        
        if high == 14 and low == 14:
            return 0.9
        if high == low and high >= 10:
            return 0.8
        if high == 14 and low >= 10:
            return 0.7 if suited else 0.5
        if high == low and high >= 7:
            return 0.65
        if high - low == 1 and suited and low >= 5:
            return 0.55
        if high == low:
            return 0.45 + (high - 2) * 0.02
        if suited:
            return 0.25 + (high + low) * 0.01
        else:
            return 0.15 + (high + low) * 0.005

    def calculate_pot_odds(self, call_amount, pot):
        if call_amount <= 0:
            return 1.0
        return call_amount / (pot + call_amount)

    def decide_when_check_allowed(self, strength, stage, pot, min_raise):
        rand = random.random()
        
        if strength >= 0.8:
            if rand < 0.7 + self.aggressiveness * 0.2:
                raise_amount = self.calculate_raise_amount(pot, min_raise, strength)
                return ('raise', raise_amount)
            return ('check', 0)
        
        elif strength >= 0.5:
            if rand < 0.3 + self.aggressiveness * 0.3:
                raise_amount = self.calculate_raise_amount(pot, min_raise, strength)
                return ('raise', raise_amount)
            return ('check', 0)
        
        elif strength >= 0.3:
            if rand < self.aggressiveness * 0.3:
                return ('raise', min_raise)
            return ('check', 0)
        
        else:
            return ('check', 0)

    def decide_when_call_needed(self, strength, stage, pot, call_amount, pot_odds, min_raise):
        rand = random.random()
        
        if call_amount >= self.player.chips:
            if strength >= 0.5 and rand < 0.8:
                return ('call', 0)
            return ('fold', 0)
        
        call_ratio = call_amount / max(BIG_BLIND, 1)
        
        if strength >= 0.8:
            if rand < 0.6 + self.aggressiveness * 0.3:
                raise_amount = self.calculate_raise_amount(pot, min_raise, strength)
                return ('raise', raise_amount)
            return ('call', 0)
        
        elif strength >= 0.55:
            if call_ratio <= 3 or pot_odds < 0.4:
                if rand < 0.4 + self.aggressiveness * 0.2:
                    raise_amount = self.calculate_raise_amount(pot, min_raise, strength)
                    return ('raise', raise_amount)
                return ('call', 0)
            elif rand < 0.7:
                return ('call', 0)
            return ('fold', 0)
        
        elif strength >= 0.35:
            if call_ratio <= 1.5 or pot_odds < 0.25:
                return ('call', 0)
            elif rand < 0.4:
                return ('call', 0)
            return ('fold', 0)
        
        elif strength >= 0.2:
            if call_ratio <= 1 or pot_odds < 0.2:
                return ('call', 0)
            return ('fold', 0)
        
        else:
            if rand < 0.15:
                return ('call', 0)
            return ('fold', 0)

    def calculate_raise_amount(self, pot, min_raise, strength):
        max_possible = self.player.chips
        
        if strength >= 0.8:
            base = min(pot * 0.75, max_possible)
        elif strength >= 0.6:
            base = min(pot * 0.5, max_possible)
        else:
            base = min(pot * 0.3, max_possible)
        
        base = max(min_raise, base)
        base = min(base, max_possible)
        
        variance = random.uniform(0.8, 1.2)
        amount = int(base * variance)
        
        return max(min_raise, amount)
