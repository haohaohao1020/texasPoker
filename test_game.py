import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from hand_evaluator import HandEvaluator
from card import Card
from constants import (
    ROYAL_FLUSH, STRAIGHT_FLUSH, FOUR_OF_A_KIND, FULL_HOUSE,
    FLUSH, STRAIGHT, THREE_OF_A_KIND, TWO_PAIR, ONE_PAIR, HIGH_CARD
)

def test_hand_evaluator():
    print("Testing hand evaluator...")
    
    royal = [Card('S', 'A'), Card('S', 'K'), Card('S', 'Q'), Card('S', 'J'), Card('S', '10')]
    rank, _, _ = HandEvaluator.evaluate_five(royal)
    assert rank == ROYAL_FLUSH
    print("[PASS] Royal Flush:", HandEvaluator.get_hand_name(rank))
    
    straight_flush = [Card('S', '9'), Card('S', '8'), Card('S', '7'), Card('S', '6'), Card('S', '5')]
    rank, _, _ = HandEvaluator.evaluate_five(straight_flush)
    assert rank == STRAIGHT_FLUSH
    print("[PASS] Straight Flush:", HandEvaluator.get_hand_name(rank))
    
    four_kind = [Card('S', 'K'), Card('H', 'K'), Card('D', 'K'), Card('C', 'K'), Card('S', '2')]
    rank, _, _ = HandEvaluator.evaluate_five(four_kind)
    assert rank == FOUR_OF_A_KIND
    print("[PASS] Four of a Kind:", HandEvaluator.get_hand_name(rank))
    
    full_house = [Card('S', 'A'), Card('H', 'A'), Card('D', 'A'), Card('C', 'K'), Card('S', 'K')]
    rank, _, _ = HandEvaluator.evaluate_five(full_house)
    assert rank == FULL_HOUSE
    print("[PASS] Full House:", HandEvaluator.get_hand_name(rank))
    
    flush = [Card('S', 'A'), Card('S', '2'), Card('S', '5'), Card('S', '7'), Card('S', 'J')]
    rank, _, _ = HandEvaluator.evaluate_five(flush)
    assert rank == FLUSH
    print("[PASS] Flush:", HandEvaluator.get_hand_name(rank))
    
    straight = [Card('S', '5'), Card('H', '6'), Card('D', '7'), Card('C', '8'), Card('S', '9')]
    rank, _, _ = HandEvaluator.evaluate_five(straight)
    assert rank == STRAIGHT
    print("[PASS] Straight:", HandEvaluator.get_hand_name(rank))
    
    three_kind = [Card('S', 'Q'), Card('H', 'Q'), Card('D', 'Q'), Card('C', '2'), Card('S', '3')]
    rank, _, _ = HandEvaluator.evaluate_five(three_kind)
    assert rank == THREE_OF_A_KIND
    print("[PASS] Three of a Kind:", HandEvaluator.get_hand_name(rank))
    
    two_pair = [Card('S', 'A'), Card('H', 'A'), Card('D', 'K'), Card('C', 'K'), Card('S', '2')]
    rank, _, _ = HandEvaluator.evaluate_five(two_pair)
    assert rank == TWO_PAIR
    print("[PASS] Two Pair:", HandEvaluator.get_hand_name(rank))
    
    one_pair = [Card('S', 'J'), Card('H', 'J'), Card('D', '2'), Card('C', '3'), Card('S', '5')]
    rank, _, _ = HandEvaluator.evaluate_five(one_pair)
    assert rank == ONE_PAIR
    print("[PASS] One Pair:", HandEvaluator.get_hand_name(rank))
    
    high_card = [Card('S', 'A'), Card('H', 'K'), Card('D', '2'), Card('C', '3'), Card('S', '5')]
    rank, _, _ = HandEvaluator.evaluate_five(high_card)
    assert rank == HIGH_CARD
    print("[PASS] High Card:", HandEvaluator.get_hand_name(rank))
    
    print("\nAll 5-card hand tests passed!")

def test_7card_evaluation():
    print("\nTesting 7-card best 5 selection...")
    
    cards = [
        Card('S', 'A'), Card('S', 'K'), Card('S', 'Q'), Card('S', 'J'), Card('S', '10'),
        Card('H', '2'), Card('D', '3')
    ]
    rank, _, _ = HandEvaluator.evaluate(cards)
    assert rank == ROYAL_FLUSH
    print("[PASS] Selected Royal Flush from 7 cards")
    
    cards2 = [
        Card('S', '9'), Card('S', '8'), Card('S', '7'), Card('S', '6'), Card('S', '5'),
        Card('H', 'K'), Card('D', 'A')
    ]
    rank, _, _ = HandEvaluator.evaluate(cards2)
    assert rank == STRAIGHT_FLUSH
    print("[PASS] Selected Straight Flush from 7 cards")
    
    print("\nAll 7-card selection tests passed!")

if __name__ == "__main__":
    test_hand_evaluator()
    test_7card_evaluation()
    print("\n=== ALL TESTS PASSED! ===")
