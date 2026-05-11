from card import Deck
from player import Player
from ai_player import AIPlayer
from hand_evaluator import HandEvaluator
from save_manager import save_game, load_game, delete_save
from constants import (
    SMALL_BLIND, BIG_BLIND, INITIAL_CHIPS, MIN_RAISE,
    STAGE_PREFLOP, STAGE_FLOP, STAGE_TURN, STAGE_RIVER, STAGE_SHOWDOWN,
    STAGE_NAMES, HUMAN_PLAYER_INDEX
)

class Game:
    def __init__(self, num_players=4, load_from_save=False):
        self.num_players = num_players
        self.deck = None
        self.community_cards = []
        
        self.players = []
        self.ai_controllers = {}
        
        saved_data = None
        if load_from_save:
            saved_data = load_game()
        
        human_chips = INITIAL_CHIPS
        ai_chips_dict = {}
        
        if saved_data and saved_data.get('num_players') == num_players:
            human_chips = saved_data.get('human_player_chips', INITIAL_CHIPS)
            ai_chips_dict = saved_data.get('ai_players', {})
        
        for i in range(num_players):
            if i == HUMAN_PLAYER_INDEX:
                player = Player("玩家", is_ai=False, chips=human_chips)
            else:
                chips = ai_chips_dict.get(str(i), INITIAL_CHIPS)
                player = Player(f"AI-{i}", is_ai=True, chips=chips)
                self.ai_controllers[i] = AIPlayer(player)
            self.players.append(player)
        
        self.pot = 0
        self.side_pots = []
        self.current_bet = 0
        self.current_stage = STAGE_PREFLOP
        self.current_turn = 0
        
        self.small_blind_idx = 0
        self.big_blind_idx = 1
        self.dealer_idx = num_players - 1
        
        self.game_state = 'select_players'
        self.message = "请选择游戏人数"
        self.result_message = ""
        self.winners = []
        self.win_amount = 0
        self.showdown_results = None
        self.pot_details = ""
        
        self.waiting_for_player = True
        self.ai_thinking_time = 0
        self.game_over = False

    def set_player_count(self, count):
        self.__init__(num_players=count, load_from_save=True)
        self.game_state = 'waiting'
        self.message = "点击开始新对局"

    def save_current_state(self):
        ai_chips = {}
        for i, p in enumerate(self.players):
            if p.is_ai:
                ai_chips[str(i)] = p.chips
        
        human_chips = self.players[HUMAN_PLAYER_INDEX].chips
        save_game(self.num_players, human_chips, ai_chips)

    def start_new_round(self):
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.side_pots = []
        self.current_bet = 0
        self.current_stage = STAGE_PREFLOP
        self.result_message = ""
        self.winners = []
        self.win_amount = 0
        self.showdown_results = None
        self.pot_details = ""
        self.game_over = False
        
        for p in self.players:
            p.clear_cards()
        
        active_indices = [i for i, p in enumerate(self.players) if p.chips > 0]
        if len(active_indices) <= 1:
            self.message = "筹码不足的玩家已淘汰，请重置游戏"
            self.game_over = True
            return
        
        self._rotate_dealer()
        
        self.small_blind_idx = (self.dealer_idx + 1) % self.num_players
        while self.players[self.small_blind_idx].chips == 0:
            self.small_blind_idx = (self.small_blind_idx + 1) % self.num_players
        
        self.big_blind_idx = (self.small_blind_idx + 1) % self.num_players
        while self.players[self.big_blind_idx].chips == 0:
            self.big_blind_idx = (self.big_blind_idx + 1) % self.num_players
        
        sb_player = self.players[self.small_blind_idx]
        bb_player = self.players[self.big_blind_idx]
        
        sb_amount = min(SMALL_BLIND, sb_player.chips)
        bb_amount = min(BIG_BLIND, bb_player.chips)
        
        sb_player.bet(sb_amount)
        bb_player.bet(bb_amount)
        
        self.pot = sb_amount + bb_amount
        self.current_bet = BIG_BLIND
        
        for _ in range(2):
            for p in self.players:
                if p.chips > 0 or p.all_in:
                    p.receive_card(self.deck.draw_card())
        
        self.current_turn = (self.big_blind_idx + 1) % self.num_players
        turns_checked = 0
        while turns_checked < self.num_players:
            p = self.players[self.current_turn]
            if p.chips > 0:
                break
            self.current_turn = (self.current_turn + 1) % self.num_players
            turns_checked += 1
        
        self.game_state = 'playing'
        self.message = f"{STAGE_NAMES[self.current_stage]} - 等待{self.players[self.current_turn].name}行动"
        self.update_waiting_status()

    def _rotate_dealer(self):
        self.dealer_idx = (self.dealer_idx + 1) % self.num_players
        attempts = 0
        while self.players[self.dealer_idx].chips == 0 and attempts < self.num_players:
            self.dealer_idx = (self.dealer_idx + 1) % self.num_players
            attempts += 1

    def _count_active(self):
        return sum(1 for p in self.players if p.chips > 0)

    def _count_not_folded(self):
        return sum(1 for p in self.players if not p.folded and (p.chips > 0 or p.all_in))

    def advance_stage(self):
        for p in self.players:
            if p.chips > 0 and not p.folded:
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
        
        self.current_turn = (self.dealer_idx + 1) % self.num_players
        turns_checked = 0
        while turns_checked < self.num_players:
            p = self.players[self.current_turn]
            if p.chips > 0 and not p.folded:
                break
            self.current_turn = (self.current_turn + 1) % self.num_players
            turns_checked += 1
        
        self.message = f"{STAGE_NAMES[self.current_stage]} - 等待{self.players[self.current_turn].name}行动"
        self.update_waiting_status()

    def can_end_betting_round(self):
        active_with_chips = [p for p in self.players if p.chips > 0 and not p.folded]
        
        if len(active_with_chips) <= 0:
            return True
        
        all_bets_equal = all(p.current_bet == self.current_bet for p in active_with_chips)
        all_acted = all(p.has_acted for p in active_with_chips)
        
        return all_bets_equal and all_acted

    def next_turn(self):
        if self.can_end_betting_round():
            active = [p for p in self.players if not p.folded and (p.chips > 0 or p.all_in)]
            if len(active) == 1:
                self.fold_win(active[0])
            else:
                self.advance_stage()
            return
        
        self.current_turn = (self.current_turn + 1) % self.num_players
        
        turns_checked = 0
        while turns_checked < self.num_players:
            p = self.players[self.current_turn]
            if not p.folded and p.chips > 0:
                break
            self.current_turn = (self.current_turn + 1) % self.num_players
            turns_checked += 1
        
        if turns_checked >= self.num_players:
            active = [p for p in self.players if not p.folded and (p.chips > 0 or p.all_in)]
            if len(active) == 1:
                self.fold_win(active[0])
            else:
                self.advance_stage()
            return
        
        self.message = f"{STAGE_NAMES[self.current_stage]} - 等待{self.players[self.current_turn].name}行动"
        self.update_waiting_status()

    def update_waiting_status(self):
        current_p = self.players[self.current_turn]
        self.waiting_for_player = not current_p.is_ai

    def player_fold(self):
        if self.game_state != 'playing' or self.players[self.current_turn].is_ai:
            return
        
        p = self.players[self.current_turn]
        p.fold()
        self.message = f"{p.name} 弃牌"
        
        active = [pl for pl in self.players if not pl.folded and (pl.chips > 0 or pl.all_in)]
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
        self.message = f"{current_p.name} 过牌"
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
        
        if current_p.all_in:
            self.message = f"{current_p.name} ALL IN ({actual})"
        else:
            self.message = f"{current_p.name} 跟注 {actual}"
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
        
        if current_p.all_in:
            self.message = f"{current_p.name} ALL IN ({actual})"
        else:
            self.message = f"{current_p.name} 加注 {amount}"
        
        for p in self.players:
            if p != current_p and not p.folded:
                p.has_acted = False
        
        self.next_turn()

    def execute_ai_action(self):
        if self.game_state != 'playing' or not self.players[self.current_turn].is_ai:
            return
        
        ai_idx = self.current_turn
        ai = self.ai_controllers[ai_idx]
        ai_p = self.players[ai_idx]
        
        action, amount = ai.decide(
            self.community_cards, 
            self.current_bet, 
            self.pot,
            MIN_RAISE,
            num_players=self.num_players
        )
        
        if action == 'fold':
            ai_p.fold()
            self.message = f"{ai_p.name} 弃牌"
            active = [pl for pl in self.players if not pl.folded and (pl.chips > 0 or pl.all_in)]
            if len(active) == 1:
                self.fold_win(active[0])
            else:
                self.next_turn()
        
        elif action == 'check':
            ai_p.check()
            self.message = f"{ai_p.name} 过牌"
            self.next_turn()
        
        elif action == 'call':
            call_amount = ai_p.get_call_amount(self.current_bet)
            if call_amount > 0:
                actual = ai_p.bet(call_amount)
                self.pot += actual
                if ai_p.all_in:
                    self.message = f"{ai_p.name} ALL IN ({actual})"
                else:
                    self.message = f"{ai_p.name} 跟注 {actual}"
            else:
                ai_p.check()
                self.message = f"{ai_p.name} 过牌"
            self.next_turn()
        
        elif action == 'raise':
            call_amount = ai_p.get_call_amount(self.current_bet)
            total_needed = call_amount + amount
            
            if total_needed > ai_p.chips:
                amount = ai_p.chips - call_amount
                if amount < 0:
                    amount = 0
                total_needed = ai_p.chips
            
            if amount >= MIN_RAISE or total_needed == ai_p.chips:
                actual = ai_p.bet(total_needed)
                self.pot += actual
                self.current_bet = ai_p.current_bet
                
                if ai_p.all_in:
                    self.message = f"{ai_p.name} ALL IN ({actual})"
                else:
                    self.message = f"{ai_p.name} 加注 {amount}"
                
                for p in self.players:
                    if p != ai_p and not p.folded:
                        p.has_acted = False
            else:
                if call_amount > 0:
                    actual = ai_p.bet(call_amount)
                    self.pot += actual
                    self.message = f"{ai_p.name} 跟注 {actual}"
                else:
                    ai_p.check()
                    self.message = f"{ai_p.name} 过牌"
            
            self.next_turn()

    def fold_win(self, winner):
        winner.chips += self.pot
        self.winners = [winner]
        self.win_amount = self.pot
        self.result_message = f"{winner.name} 赢走底池 {self.pot} 筹码"
        self.message = self.result_message
        self.pot_details = f"总底池: {self.pot}"
        self.game_state = 'showdown'
        self.game_over = True
        self.save_current_state()

    def _calculate_side_pots(self):
        showdown_players = []
        for idx, p in enumerate(self.players):
            if not p.folded and (p.chips > 0 or p.all_in):
                showdown_players.append(p)
        
        if len(showdown_players) <= 1:
            return []
        
        sorted_players = sorted(showdown_players, key=lambda p: p.current_bet)
        
        side_pots = []
        prev_limit = 0
        total_pot_from_pots = 0
        
        for i, player in enumerate(sorted_players):
            bet = player.current_bet
            if bet <= prev_limit:
                continue
            
            eligible_from_here = sorted_players[i:]
            
            contribution = bet - prev_limit
            num_eligible = len(eligible_from_here)
            
            if contribution > 0 and num_eligible > 0:
                pot_amount = contribution * num_eligible
                total_pot_from_pots += pot_amount
                
                side_pots.append({
                    'amount': pot_amount,
                    'limit': bet,
                    'eligible': eligible_from_here[:]
                })
            
            prev_limit = bet
        
        if total_pot_from_pots < self.pot:
            remaining = self.pot - total_pot_from_pots
            side_pots.append({
                'amount': remaining,
                'limit': float('inf'),
                'eligible': showdown_players[:]
            })
        
        return side_pots

    def showdown(self):
        self.current_stage = STAGE_SHOWDOWN
        
        showdown_players = []
        player_hands = {}
        
        for idx, p in enumerate(self.players):
            if not p.folded and (p.chips > 0 or p.all_in):
                all_cards = p.hole_cards + self.community_cards
                hand = HandEvaluator.evaluate(all_cards)
                p.hand_rank = hand[0]
                p.hand_name = HandEvaluator.get_hand_name(hand[0])
                player_hands[p] = hand
                showdown_players.append(p)
        
        side_pots = self._calculate_side_pots()
        total_won = {}
        pot_details_list = []
        
        if not side_pots:
            side_pots = [{
                'amount': self.pot,
                'limit': float('inf'),
                'eligible': showdown_players
            }]
        
        for sp in reversed(side_pots):
            eligible = sp['eligible']
            if not eligible:
                continue
            
            eligible_hands = [(player_hands[p], p) for p in eligible if p in player_hands]
            if not eligible_hands:
                continue
            
            eligible_hands.sort(key=lambda x: (x[0][0], x[0][1], x[0][2]), reverse=True)
            best_hand = eligible_hands[0][0]
            
            pot_winners = []
            for hand, p in eligible_hands:
                if HandEvaluator.compare_hands(hand, best_hand) == 0:
                    pot_winners.append(p)
            
            if pot_winners:
                share = sp['amount'] // len(pot_winners)
                remainder = sp['amount'] - share * len(pot_winners)
                for i, w in enumerate(pot_winners):
                    win_amt = share + (1 if i < remainder else 0)
                    w.chips += win_amt
                    total_won[w] = total_won.get(w, 0) + win_amt
                
                winner_names = "、".join([w.name for w in pot_winners])
                if len(side_pots) > 1:
                    pot_details_list.append(f"边池({sp['amount']}): {winner_names}")
        
        self.winners = list(total_won.keys())
        
        hand_details = []
        for p in showdown_players:
            hand_details.append(f"{p.name}: {p.hand_name}")
        
        if self.winners:
            if len(self.winners) == 1:
                winner = self.winners[0]
                self.win_amount = total_won.get(winner, 0)
                result = f"{winner.name} 获胜！牌型：{winner.hand_name}，赢得 {self.win_amount} 筹码"
            else:
                winner_names = "、".join([w.name for w in self.winners])
                win_amounts = [f"{w.name}={total_won.get(w, 0)}" for w in self.winners]
                result = f"{winner_names} 平分底池。"
        else:
            result = "无人获胜"
        
        self.pot_details = f"总底池: {self.pot}"
        if pot_details_list:
            self.pot_details += " | " + " | ".join(pot_details_list)
        
        showdown_cards = {}
        for p in showdown_players:
            showdown_cards[p.name] = {
                'hole_cards': p.hole_cards,
                'hand_name': p.hand_name,
                'player_ref': p
            }
        
        self.showdown_results = {
            'hands': hand_details,
            'result': result,
            'pot': self.pot,
            'pot_details': self.pot_details,
            'showdown_cards': showdown_cards,
            'community_cards': self.community_cards,
            'showdown_players': showdown_players
        }
        
        self.result_message = result
        self.message = result
        self.game_state = 'showdown'
        self.game_over = True
        self.save_current_state()

    def update(self):
        if self.game_state == 'playing' and not self.waiting_for_player:
            if self.ai_thinking_time <= 0:
                self.ai_thinking_time = 60
            else:
                self.ai_thinking_time -= 1
                if self.ai_thinking_time <= 0:
                    self.execute_ai_action()
                    self.ai_thinking_time = 0

    def leave_and_save(self):
        self.save_current_state()
        return True

    def reset_game(self):
        delete_save()
        self.__init__(num_players=self.num_players, load_from_save=False)
        self.game_state = 'waiting'
        self.message = "游戏已重置，所有玩家筹码恢复为初始值"
