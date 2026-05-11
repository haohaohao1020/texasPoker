from itertools import combinations
from constants import (
    ROYAL_FLUSH, STRAIGHT_FLUSH, FOUR_OF_A_KIND, FULL_HOUSE,
    FLUSH, STRAIGHT, THREE_OF_A_KIND, TWO_PAIR, ONE_PAIR, HIGH_CARD,
    HAND_NAMES
)

class HandEvaluator:
    @staticmethod
    def evaluate(cards):
        best_rank = HIGH_CARD
        best_highs = []
        best_kickers = []
        
        all_combinations = list(combinations(cards, 5))
        
        for combo in all_combinations:
            rank, highs, kickers = HandEvaluator.evaluate_five(combo)
            if (rank > best_rank or 
                (rank == best_rank and highs > best_highs) or
                (rank == best_rank and highs == best_highs and kickers > best_kickers)):
                best_rank = rank
                best_highs = highs
                best_kickers = kickers
        
        return best_rank, best_highs, best_kickers

    @staticmethod
    def evaluate_five(cards):
        sorted_cards = sorted(cards, key=lambda c: c.value, reverse=True)
        values = [c.value for c in sorted_cards]
        suits = [c.suit for c in sorted_cards]
        
        is_flush = len(set(suits)) == 1
        is_straight, straight_high = HandEvaluator.check_straight(values)
        
        if is_flush and is_straight:
            if straight_high == 14:
                return ROYAL_FLUSH, [14], []
            return STRAIGHT_FLUSH, [straight_high], []
        
        value_counts = {}
        for v in values:
            value_counts[v] = value_counts.get(v, 0) + 1
        
        counts = sorted(value_counts.items(), key=lambda x: (-x[1], -x[0]))
        
        if counts[0][1] == 4:
            four_value = counts[0][0]
            kicker = counts[1][0]
            return FOUR_OF_A_KIND, [four_value], [kicker]
        
        if counts[0][1] == 3 and counts[1][1] == 2:
            three_value = counts[0][0]
            pair_value = counts[1][0]
            return FULL_HOUSE, [three_value, pair_value], []
        
        if is_flush:
            return FLUSH, values[:5], []
        
        if is_straight:
            return STRAIGHT, [straight_high], []
        
        if counts[0][1] == 3:
            three_value = counts[0][0]
            kickers = [v for v, c in counts[1:] for _ in range(c)][:2]
            return THREE_OF_A_KIND, [three_value], kickers
        
        if counts[0][1] == 2 and counts[1][1] == 2:
            pair1 = max(counts[0][0], counts[1][0])
            pair2 = min(counts[0][0], counts[1][0])
            kicker = counts[2][0]
            return TWO_PAIR, [pair1, pair2], [kicker]
        
        if counts[0][1] == 2:
            pair_value = counts[0][0]
            kickers = [v for v, c in counts[1:] for _ in range(c)][:3]
            return ONE_PAIR, [pair_value], kickers
        
        return HIGH_CARD, values[:5], []

    @staticmethod
    def check_straight(values):
        unique_values = sorted(set(values), reverse=True)
        
        if len(unique_values) < 5:
            return False, 0
        
        for i in range(len(unique_values) - 4):
            if unique_values[i] - unique_values[i + 4] == 4:
                return True, unique_values[i]
        
        if {14, 2, 3, 4, 5}.issubset(set(unique_values)):
            return True, 5
        
        return False, 0

    @staticmethod
    def compare_hands(player_hand, ai_hand):
        p_rank, p_highs, p_kickers = player_hand
        a_rank, a_highs, a_kickers = ai_hand
        
        if p_rank != a_rank:
            return 1 if p_rank > a_rank else -1
        
        if p_highs != a_highs:
            return 1 if p_highs > a_highs else -1
        
        if p_kickers != a_kickers:
            return 1 if p_kickers > a_kickers else -1
        
        return 0

    @staticmethod
    def get_hand_name(rank):
        return HAND_NAMES.get(rank, "未知牌型")
