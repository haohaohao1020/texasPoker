from card import Deck
from player import Player
from ai_player import AIPlayer
from hand_evaluator import HandEvaluator
from constants import (
    SMALL_BLIND, BIG_BLIND, INITIAL_CHIPS, MIN_RAISE,
    STAGE_PREFLOP, STAGE_FLOP, STAGE_TURN, STAGE_RIVER, STAGE_SHOWDOWN,
    STAGE_NAMES
)

class Game:
    def __init__(self):
        self.deck = None
        self.community_cards = []
        self.player = Player("玩家", is_ai=False, chips=INITIAL_CHIPS)
        self.ai_player = Player("AI机器人", is_ai=True, chips=INITIAL_CHIPS)
        self.ai = AIPlayer(self.ai_player)
        
        self.pot = 0
        self.current_bet = 0
        self.current_stage = STAGE_PREFLOP
        self.current_turn = 0
        self.players = [self.player, self.ai_player]
        self.small_blind_idx = 0
        self.big_blind_idx = 1
        
        self.game_state = 'waiting'
        self.message = "点击开始新对局"
        self.result_message = ""
        self.winner = None
        self.win_amount = 0
        self.showdown_results = None
        
        self.waiting_for_player = True
        self.ai_thinking_time = 0
        self.ai_action = None
        self.raise_input = 0
        self.show_raise_dialog = False
        self.game_over = False
        self.needs_reset = False

    def start_new_round(self):
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.current_bet = 0
        self.current_stage = STAGE_PREFLOP
        self.result_message = ""
        self.winner = None
        self.win_amount = 0
        self.showdown_results = None
        self.game_over = False
        self.needs_reset = False
        self.show_raise_dialog = False
        
        for p in self.players:
            p.clear_cards()
        
        self.small_blind_idx, self.big_blind_idx = self.big_blind_idx, self.small_blind_idx
        
        sb_player = self.players[self.small_blind_idx]
        bb_player = self.players[self.big_blind_idx]
        
        sb_amount = min(SMALL_BLIND, sb_player.chips)
        bb_amount = min(BIG_BLIND, bb_player.chips)
        
        sb_player.bet(sb_amount)
        bb_player.bet(bb_amount)
        
        self.pot = sb_amount + bb_amount
        self.current_bet = BIG_BLIND
        
        for _ in range(2):
            self.player.receive_card(self.deck.draw_card())
            self.ai_player.receive_card(self.deck.draw_card())
        
        self.current_turn = self.small_blind_idx
        
        if self.small_blind_idx == 1:
            self.current_turn = 0
        
        if self.players[self.current_turn].current_bet == self.current_bet:
            self.current_turn = 1 if self.current_turn == 0 else 0
        
        for p in self.players:
            if p.chips == 0:
                p.all_in = True
        
        self.game_state = 'playing'
        self.message = f"{STAGE_NAMES[self.current_stage]} - 等待{self.players[self.current_turn].name}行动"
        self.update_waiting_status()

    def advance_stage(self):
        for p in self.players:
            if p.is_active():
                p.current_bet = 0
                p.has_acted = False
        
        self.current_bet = 0
        
        if self.current_stage == STAGE_PREFLOP:
            self.current_stage = STAGE_FLOP
            self.deck.burn_card()
            for _ in range(3):
                self.community_cards.append(self.deck.draw_card())
        
        elif self.current_stage == STAGE_FLOP:
            self.current_stage = STAGE_TURN
            self.deck.burn_card()
            self.community_cards.append(self.deck.draw_card())
        
        elif self.current_stage == STAGE_TURN:
            self.current_stage = STAGE_RIVER
            self.deck.burn_card()
            self.community_cards.append(self.deck.draw_card())
        
        elif self.current_stage == STAGE_RIVER:
            self.showdown()
            return
        
        self.current_turn = self.small_blind_idx
        active = [i for i, p in enumerate(self.players) if p.is_active()]
        if active:
            self.current_turn = active[0]
        
        self.message = f"{STAGE_NAMES[self.current_stage]} - 等待{self.players[self.current_turn].name}行动"
        self.update_waiting_status()

    def can_end_betting_round(self):
        active_players = [p for p in self.players if p.is_active()]
        
        if len(active_players) <= 1:
            return True
        
        all_bets_equal = all(p.current_bet == self.current_bet for p in active_players)
        all_acted = all(p.has_acted for p in active_players)
        
        return all_bets_equal and all_acted

    def next_turn(self):
        if self.can_end_betting_round():
            active = [p for p in self.players if not p.folded]
            if len(active) == 1:
                self.fold_win(active[0])
            else:
                self.advance_stage()
            return
        
        self.current_turn = (self.current_turn + 1) % 2
        
        if self.players[self.current_turn].folded or self.players[self.current_turn].all_in:
            self.next_turn()
            return
        
        self.message = f"{STAGE_NAMES[self.current_stage]} - 等待{self.players[self.current_turn].name}行动"
        self.update_waiting_status()

    def update_waiting_status(self):
        current_p = self.players[self.current_turn]
        self.waiting_for_player = not current_p.is_ai

    def player_fold(self):
        if self.game_state != 'playing' or self.players[self.current_turn].is_ai:
            return
        
        self.players[self.current_turn].fold()
        self.message = "玩家弃牌"
        
        active = [p for p in self.players if not p.folded]
        if len(active) == 1:
            self.fold_win(active[0])
        else:
            self.next_turn()

    def player_check(self):
        if self.game_state != 'playing' or self.players[self.current_turn].is_ai:
            return
        
        current_p = self.players[self.current_turn]
        if current_p.current_bet != self.current_bet:
            return
        
        current_p.check()
        self.message = "玩家过牌"
        self.next_turn()

    def player_call(self):
        if self.game_state != 'playing' or self.players[self.current_turn].is_ai:
            return
        
        current_p = self.players[self.current_turn]
        call_amount = current_p.get_call_amount(self.current_bet)
        
        if call_amount <= 0:
            return
        
        actual = current_p.bet(call_amount)
        self.pot += actual
        self.message = f"玩家跟注 {actual}"
        self.next_turn()

    def player_raise(self, amount):
        if self.game_state != 'playing' or self.players[self.current_turn].is_ai:
            return
        
        current_p = self.players[self.current_turn]
        call_amount = current_p.get_call_amount(self.current_bet)
        
        total_needed = call_amount + amount
        
        if total_needed > current_p.chips:
            amount = current_p.chips - call_amount
            if amount < 0:
                return
            total_needed = current_p.chips
        
        actual = current_p.bet(total_needed)
        self.pot += actual
        self.current_bet = current_p.current_bet
        
        self.message = f"玩家加注 {amount}"
        
        for p in self.players:
            if p != current_p and not p.folded:
                p.has_acted = False
        
        self.next_turn()

    def execute_ai_action(self):
        if self.game_state != 'playing' or not self.players[self.current_turn].is_ai:
            return
        
        action, amount = self.ai.decide(
            self.community_cards, 
            self.current_bet, 
            self.pot,
            MIN_RAISE
        )
        
        if action == 'fold':
            self.ai_player.fold()
            self.message = "AI 弃牌"
            active = [p for p in self.players if not p.folded]
            if len(active) == 1:
                self.fold_win(active[0])
            else:
                self.next_turn()
        
        elif action == 'check':
            self.ai_player.check()
            self.message = "AI 过牌"
            self.next_turn()
        
        elif action == 'call':
            call_amount = self.ai_player.get_call_amount(self.current_bet)
            if call_amount > 0:
                actual = self.ai_player.bet(call_amount)
                self.pot += actual
                self.message = f"AI 跟注 {actual}"
            self.next_turn()
        
        elif action == 'raise':
            call_amount = self.ai_player.get_call_amount(self.current_bet)
            total_needed = call_amount + amount
            
            if total_needed > self.ai_player.chips:
                amount = self.ai_player.chips - call_amount
                if amount < 0:
                    amount = 0
                total_needed = self.ai_player.chips
            
            actual = self.ai_player.bet(total_needed)
            self.pot += actual
            self.current_bet = self.ai_player.current_bet
            
            self.message = f"AI 加注 {amount}"
            
            for p in self.players:
                if p != self.ai_player and not p.folded:
                    p.has_acted = False
            
            self.next_turn()

    def fold_win(self, winner):
        winner.chips += self.pot
        self.winner = winner
        self.win_amount = self.pot
        self.result_message = f"{winner.name} 赢走底池 {self.pot} 筹码"
        self.message = self.result_message
        self.game_state = 'showdown'
        self.game_over = True

    def showdown(self):
        self.current_stage = STAGE_SHOWDOWN
        
        player_all_cards = self.player.hole_cards + self.community_cards
        ai_all_cards = self.ai_player.hole_cards + self.community_cards
        
        player_hand = HandEvaluator.evaluate(player_all_cards)
        ai_hand = HandEvaluator.evaluate(ai_all_cards)
        
        self.player.hand_rank = player_hand[0]
        self.ai_player.hand_rank = ai_hand[0]
        self.player.hand_name = HandEvaluator.get_hand_name(player_hand[0])
        self.ai_player.hand_name = HandEvaluator.get_hand_name(ai_hand[0])
        
        comparison = HandEvaluator.compare_hands(player_hand, ai_hand)
        
        if comparison > 0:
            self.winner = self.player
            self.player.chips += self.pot
            self.win_amount = self.pot
            result = f"玩家获胜！牌型：{self.player.hand_name}"
        elif comparison < 0:
            self.winner = self.ai_player
            self.ai_player.chips += self.pot
            self.win_amount = self.pot
            result = f"AI 获胜！牌型：{self.ai_player.hand_name}"
        else:
            half_pot = self.pot // 2
            self.player.chips += half_pot
            self.ai_player.chips += self.pot - half_pot
            self.winner = None
            self.win_amount = half_pot
            result = f"平局！平分底池，各得 {half_pot} 筹码"
        
        self.showdown_results = {
            'player_hand': self.player.hand_name,
            'ai_hand': self.ai_player.hand_name,
            'result': result,
            'pot': self.pot
        }
        
        self.result_message = result
        self.message = result
        self.game_state = 'showdown'
        self.game_over = True

    def update(self):
        if self.game_state == 'playing' and not self.waiting_for_player:
            if self.ai_thinking_time <= 0:
                self.ai_thinking_time = 90
            else:
                self.ai_thinking_time -= 1
                if self.ai_thinking_time <= 0:
                    self.execute_ai_action()
                    self.ai_thinking_time = 0

    def reset_game(self):
        self.__init__()
