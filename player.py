from constants import INITIAL_CHIPS

class Player:
    def __init__(self, name, is_ai=False, chips=INITIAL_CHIPS):
        self.name = name
        self.chips = chips
        self.is_ai = is_ai
        self.hole_cards = []
        self.current_bet = 0
        self.folded = False
        self.all_in = False
        self.has_acted = False
        self.hand_rank = 0
        self.hand_name = ""
        self.best_hand = []

    def receive_card(self, card):
        self.hole_cards.append(card)

    def clear_cards(self):
        self.hole_cards = []
        self.current_bet = 0
        self.folded = False
        self.all_in = False
        self.has_acted = False
        self.hand_rank = 0
        self.hand_name = ""
        self.best_hand = []

    def can_check(self, current_bet):
        return self.current_bet == current_bet

    def bet(self, amount):
        if amount > self.chips:
            amount = self.chips
            self.all_in = True
        self.chips -= amount
        self.current_bet += amount
        self.has_acted = True
        return amount

    def fold(self):
        self.folded = True
        self.has_acted = True

    def check(self):
        self.has_acted = True

    def can_call(self, current_bet):
        return self.current_bet < current_bet

    def get_call_amount(self, current_bet):
        return current_bet - self.current_bet

    def can_raise(self, current_bet, min_raise):
        call_amount = self.get_call_amount(current_bet)
        return self.chips > call_amount

    def is_active(self):
        return not self.folded and self.chips > 0
