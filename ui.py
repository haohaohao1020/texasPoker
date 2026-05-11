import pygame
import math
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, SMALL_BLIND, BIG_BLIND, MIN_RAISE,
    TABLE_GREEN, TABLE_BORDER, BLACK, WHITE, GRAY, LIGHT_GRAY, DARK_GRAY,
    GOLD, RED, BLUE, STAGE_SHOWDOWN, CARD_WIDTH, CARD_HEIGHT,
    AVAILABLE_PLAYER_COUNTS, PLAYER_COLORS, HUMAN_PLAYER_INDEX
)
from font_helper import get_chinese_font
from save_manager import has_saved_game

class Button:
    def __init__(self, x, y, w, h, text, color=(60, 140, 220), hover_color=(80, 180, 240), disabled_color=(100, 100, 100)):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.disabled_color = disabled_color
        self.enabled = True
        self.hovered = False

    def draw(self, surface):
        current_color = self.disabled_color if not self.enabled else (self.hover_color if self.hovered else self.color)
        pygame.draw.rect(surface, current_color, self.rect, border_radius=10)
        pygame.draw.rect(surface, DARK_GRAY, self.rect, 2, border_radius=10)
        
        font = get_chinese_font(22)
        text_surf = font.render(self.text, True, WHITE if self.enabled else GRAY)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def update_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        return self.hovered

    def is_clicked(self, pos):
        return self.enabled and self.rect.collidepoint(pos)

class RaiseSlider:
    def __init__(self, x, y, width, height, min_val, max_val, current_val, steps):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.current_val = current_val
        self.steps = steps
        self.dragging = False
        
        self.buttons = []
        btn_w = 95
        btn_h = 36
        btn_y = y + height + 10
        
        for i, (label, val) in enumerate(steps):
            btn_x = x + i * (btn_w + 8)
            self.buttons.append((Button(btn_x, btn_y, btn_w, btn_h, label, color=(80, 120, 180), hover_color=(100, 150, 220)), val))
        
        allin_x = x + len(steps) * (btn_w + 8)
        self.allin_btn = Button(allin_x, btn_y, btn_w, btn_h, "ALL IN", color=(180, 80, 80), hover_color=(220, 100, 100))

    def draw(self, surface):
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=6)
        pygame.draw.rect(surface, GRAY, self.rect, 2, border_radius=6)
        
        ratio = (self.current_val - self.min_val) / max(1, self.max_val - self.min_val)
        ratio = max(0, min(1, ratio))
        
        handle_x = int(self.rect.x + 10 + ratio * (self.rect.width - 30))
        handle_rect = pygame.Rect(handle_x - 10, self.rect.y + 5, 20, self.rect.height - 10)
        pygame.draw.rect(surface, GOLD, handle_rect, border_radius=4)
        
        font = get_chinese_font(20)
        val_text = font.render(f"{self.current_val}", True, GOLD)
        val_rect = val_text.get_rect(center=(self.rect.centerx, self.rect.y - 20))
        surface.blit(val_text, val_rect)
        
        for btn, val in self.buttons:
            btn.draw(surface)
        self.allin_btn.draw(surface)

    def update_hover(self, mouse_pos):
        for btn, val in self.buttons:
            btn.update_hover(mouse_pos)
        self.allin_btn.update_hover(mouse_pos)

    def handle_click(self, pos):
        for btn, val in self.buttons:
            if btn.is_clicked(pos):
                self.current_val = min(self.max_val, max(self.min_val, val))
                return True
        
        if self.allin_btn.is_clicked(pos):
            self.current_val = self.max_val
            return True
        
        if self.rect.collidepoint(pos):
            self.dragging = True
            self._update_from_pos(pos)
            return True
        return False

    def handle_motion(self, pos):
        if self.dragging:
            self._update_from_pos(pos)
            return True
        return False

    def handle_release(self):
        self.dragging = False

    def _update_from_pos(self, pos):
        ratio = (pos[0] - self.rect.x - 10) / max(1, self.rect.width - 30)
        ratio = max(0, min(1, ratio))
        value = int(self.min_val + ratio * (self.max_val - self.min_val))
        self.current_val = max(self.min_val, min(self.max_val, value))
        if self.current_val < MIN_RAISE:
            self.current_val = MIN_RAISE

class UI:
    def __init__(self, game):
        self.game = game
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("德州扑克 - Python + Pygame")
        
        self.buttons = self.create_buttons()
        self.player_count_buttons = self.create_player_count_buttons()
        self.raise_slider = None
        self.show_raise_dialog = False

    def create_buttons(self):
        btn_w, btn_h = 110, 48
        y = WINDOW_HEIGHT - 70
        spacing = 12
        total_w = btn_w * 4 + spacing * 3
        start_x = (WINDOW_WIDTH - total_w) // 2
        
        return {
            'check': Button(start_x, y, btn_w, btn_h, "过牌", color=(40, 150, 60), hover_color=(60, 180, 80)),
            'call': Button(start_x + btn_w + spacing, y, btn_w, btn_h, "跟注", color=(60, 120, 200), hover_color=(80, 160, 240)),
            'raise': Button(start_x + (btn_w + spacing) * 2, y, btn_w, btn_h, "加注", color=(180, 140, 40), hover_color=(220, 180, 60)),
            'fold': Button(start_x + (btn_w + spacing) * 3, y, btn_w, btn_h, "弃牌", color=(180, 60, 60), hover_color=(220, 90, 90)),
            'start': Button(WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2 + 50, 200, 55, "开始新对局", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'restart': Button(WINDOW_WIDTH // 2 + 20, WINDOW_HEIGHT // 2 + 200, 140, 45, "继续下一局", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'leave': Button(WINDOW_WIDTH // 2 - 160, WINDOW_HEIGHT // 2 + 200, 140, 45, "存档退出", color=(180, 80, 80), hover_color=(220, 100, 100)),
            'reset_all': Button(WINDOW_WIDTH // 2 - 70, WINDOW_HEIGHT // 2 + 255, 140, 45, "重置游戏", color=(120, 80, 180), hover_color=(160, 120, 220)),
            'confirm_raise': Button(WINDOW_WIDTH // 2 + 20, WINDOW_HEIGHT - 130, 110, 42, "确认加注", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'cancel_raise': Button(WINDOW_WIDTH // 2 - 130, WINDOW_HEIGHT - 130, 110, 42, "取消", color=(180, 80, 80), hover_color=(220, 100, 100)),
        }

    def create_player_count_buttons(self):
        buttons = {}
        btn_w, btn_h = 150, 65
        total_w = btn_w * 3 + 50 * 2
        start_x = (WINDOW_WIDTH - total_w) // 2
        y = WINDOW_HEIGHT // 2
        
        for i, count in enumerate(AVAILABLE_PLAYER_COUNTS):
            x = start_x + i * (btn_w + 50)
            buttons[count] = Button(
                x, y, btn_w, btn_h, 
                f"{count} 人游戏",
                color=(50, 130, 200),
                hover_color=(80, 170, 240)
            )
        return buttons

    def get_player_positions(self, num_players):
        positions = []
        table_center_x = WINDOW_WIDTH // 2
        table_center_y = WINDOW_HEIGHT // 2
        
        radius_x = 460
        radius_y = 220
        
        if num_players == 4:
            angles = [90, 0, 270, 180]
        elif num_players == 6:
            angles = [90, 45, 0, 270, 225, 180]
        else:
            angles = [90, 67, 45, 22, 0, 338, 315, 270, 225, 180]
            angles = angles[:num_players]
        
        for angle in angles:
            rad = math.radians(angle)
            x = table_center_x + radius_x * math.cos(rad)
            y = table_center_y - radius_y * math.sin(rad)
            positions.append((x, y))
        
        return positions

    def draw(self):
        self.screen.fill(BLACK)
        
        if self.game.game_state == 'select_players':
            self.draw_player_selection_screen()
            return
        
        self.draw_table()
        self.draw_community_cards()
        self.draw_all_players()
        self.draw_info_panel()
        self.draw_message()
        self.draw_action_buttons()
        
        if self.game.game_state == 'waiting':
            self.draw_start_screen()
        elif self.game.game_state == 'showdown' and self.game.game_over:
            self.draw_result_screen()
        
        if self.show_raise_dialog:
            self.draw_raise_dialog()

    def draw_player_selection_screen(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 40, 20, 255))
        self.screen.blit(overlay, (0, 0))
        
        title_font = get_chinese_font(68)
        title_text = title_font.render("德州扑克", True, GOLD)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 160))
        self.screen.blit(title_text, title_rect)
        
        sub_font = get_chinese_font(26)
        sub_text = sub_font.render("请选择游戏人数", True, LIGHT_GRAY)
        sub_rect = sub_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 70))
        self.screen.blit(sub_text, sub_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        for count, btn in self.player_count_buttons.items():
            btn.update_hover(mouse_pos)
            btn.draw(self.screen)

    def draw_table(self):
        table_center_x = WINDOW_WIDTH // 2
        table_center_y = WINDOW_HEIGHT // 2
        table_w = 840
        table_h = 370
        
        pygame.draw.ellipse(self.screen, TABLE_BORDER, (table_center_x - table_w//2 - 15, table_center_y - table_h//2 - 15, table_w + 30, table_h + 30))
        pygame.draw.ellipse(self.screen, TABLE_GREEN, (table_center_x - table_w//2, table_center_y - table_h//2, table_w, table_h))
        pygame.draw.ellipse(self.screen, (20, 80, 40), (table_center_x - table_w//2 + 50, table_center_y - table_h//2 + 30, table_w - 100, table_h - 60), 3)

    def draw_community_cards(self):
        if not self.game.community_cards:
            return
        
        spacing = 12
        total_w = len(self.game.community_cards) * CARD_WIDTH + (len(self.game.community_cards) - 1) * spacing
        start_x = WINDOW_WIDTH // 2 - total_w // 2
        y = WINDOW_HEIGHT // 2 - CARD_HEIGHT // 2 - 10
        
        for i, card in enumerate(self.game.community_cards):
            x = start_x + i * (CARD_WIDTH + spacing)
            card.draw(self.screen, x, y, face_up=True)

    def draw_all_players(self):
        positions = self.get_player_positions(self.game.num_players)
        
        for idx, (px, py) in enumerate(positions):
            if idx >= len(self.game.players):
                continue
            player = self.game.players[idx]
            is_current = (idx == self.game.current_turn and self.game.game_state == 'playing')
            is_human = (idx == HUMAN_PLAYER_INDEX)
            color = PLAYER_COLORS[idx % len(PLAYER_COLORS)]
            
            self.draw_player_card(player, px, py, color, is_current, is_human, idx)

    def draw_player_card(self, player, cx, cy, color, is_current, is_human, player_idx):
        panel_w = 145
        panel_h = 75
        x = int(cx - panel_w // 2)
        y = int(cy - panel_h // 2)
        
        if player.folded:
            alpha_surface = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
            pygame.draw.rect(alpha_surface, (60, 60, 60, 180), (0, 0, panel_w, panel_h), border_radius=10)
            self.screen.blit(alpha_surface, (x, y))
            border_color = GRAY
        else:
            pygame.draw.rect(self.screen, DARK_GRAY, (x, y, panel_w, panel_h), border_radius=10)
            border_color = color
        
        if is_current:
            border_color = GOLD
            pygame.draw.rect(self.screen, border_color, (x, y, panel_w, panel_h), 3, border_radius=10)
        else:
            pygame.draw.rect(self.screen, border_color, (x, y, panel_w, panel_h), 2, border_radius=10)
        
        if player_idx == self.game.dealer_idx:
            dealer_x = x + 10
            dealer_y = y + 10
            pygame.draw.circle(self.screen, WHITE, (dealer_x, dealer_y), 9)
            d_font = get_chinese_font(14)
            d_text = d_font.render("D", True, BLACK)
            d_rect = d_text.get_rect(center=(dealer_x, dealer_y))
            self.screen.blit(d_text, d_rect)
        
        name_color = WHITE if not player.folded else GRAY
        if is_human:
            name_text = "我"
        else:
            name_text = player.name
        name_font = get_chinese_font(18)
        name_surf = name_font.render(name_text, True, name_color)
        name_rect = name_surf.get_rect(center=(cx, y + 16))
        self.screen.blit(name_surf, name_rect)
        
        chips_font = get_chinese_font(16)
        chips_text = f"筹码: {player.chips}"
        chips_surf = chips_font.render(chips_text, True, GOLD)
        chips_rect = chips_surf.get_rect(center=(cx, y + 36))
        self.screen.blit(chips_surf, chips_rect)
        
        if player.current_bet > 0:
            bet_font = get_chinese_font(14)
            bet_text = f"下注: {player.current_bet}"
            bet_surf = bet_font.render(bet_text, True, LIGHT_GRAY)
            bet_rect = bet_surf.get_rect(center=(cx, y + 54))
            self.screen.blit(bet_surf, bet_rect)
        
        if len(player.hole_cards) == 2:
            small_card_w = 42
            small_card_h = 58
            card_total_w = small_card_w * 2 + 8
            card_x = int(cx - card_total_w // 2)
            card_y = y + panel_h + 4
            
            for i, card in enumerate(player.hole_cards):
                cx_card = card_x + i * (small_card_w + 8)
                
                show_face = False
                if is_human:
                    show_face = True
                elif self.game.current_stage == STAGE_SHOWDOWN or (self.game.game_over and not player.folded):
                    show_face = True
                
                self.draw_small_card(card, cx_card, card_y, small_card_w, small_card_h, show_face)
        
        if player.folded:
            fold_font = get_chinese_font(16)
            fold_surf = fold_font.render("已弃牌", True, RED)
            fold_rect = fold_surf.get_rect(center=(cx, y + panel_h // 2))
            self.screen.blit(fold_surf, fold_rect)
        
        if player.all_in and not player.folded:
            allin_font = get_chinese_font(14)
            allin_surf = allin_font.render("ALL IN", True, GOLD)
            allin_rect = allin_surf.get_rect(center=(cx, y - 12))
            self.screen.blit(allin_surf, allin_rect)

    def draw_small_card(self, card, x, y, w, h, face_up):
        if face_up:
            pygame.draw.rect(self.screen, WHITE, (x, y, w, h), border_radius=4)
            pygame.draw.rect(self.screen, BLACK, (x, y, w, h), 1, border_radius=4)
            
            color = card.get_suit_color()
            font = get_chinese_font(13)
            rank_text = font.render(card.rank, True, color)
            suit_text = font.render(card.suit, True, color)
            
            self.screen.blit(rank_text, (x + 2, y + 1))
            self.screen.blit(suit_text, (x + 2, y + 15))
            
            big_font = get_chinese_font(18)
            big_suit = big_font.render(card.suit, True, color)
            big_rect = big_suit.get_rect(center=(x + w//2, y + h//2 + 4))
            self.screen.blit(big_suit, big_rect)
        else:
            pygame.draw.rect(self.screen, (20, 80, 60), (x, y, w, h), border_radius=4)
            pygame.draw.rect(self.screen, GRAY, (x, y, w, h), 1, border_radius=4)

    def draw_info_panel(self):
        center_x = WINDOW_WIDTH // 2
        
        pot_font = get_chinese_font(30)
        pot_text = pot_font.render(f"底池: {self.game.pot} 筹码", True, GOLD)
        self.screen.blit(pot_text, (center_x - pot_text.get_width()//2, WINDOW_HEIGHT//2 - 95))
        
        small_font = get_chinese_font(18)
        blind_text = small_font.render(f"盲注: {SMALL_BLIND}/{BIG_BLIND}", True, LIGHT_GRAY)
        self.screen.blit(blind_text, (center_x - blind_text.get_width()//2, WINDOW_HEIGHT//2 - 60))
        
        if self.game.current_bet > 0:
            bet_text = small_font.render(f"当前下注: {self.game.current_bet}", True, LIGHT_GRAY)
            self.screen.blit(bet_text, (center_x - bet_text.get_width()//2, WINDOW_HEIGHT//2 - 35))

    def draw_message(self):
        font = get_chinese_font(22)
        msg_text = font.render(self.game.message, True, WHITE)
        text_rect = msg_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 + 85))
        
        bg_padding = 15
        bg_rect = pygame.Rect(
            text_rect.x - bg_padding, 
            text_rect.y - bg_padding // 2, 
            text_rect.width + bg_padding * 2, 
            text_rect.height + bg_padding
        )
        pygame.draw.rect(self.screen, DARK_GRAY, bg_rect, border_radius=8)
        self.screen.blit(msg_text, text_rect)

    def draw_action_buttons(self):
        if self.game.game_state != 'playing' or not self.game.waiting_for_player:
            return
        
        if self.show_raise_dialog:
            return
        
        current_idx = self.game.current_turn
        if current_idx != HUMAN_PLAYER_INDEX:
            return
        
        current_p = self.game.players[current_idx]
        
        can_check = current_p.can_check(self.game.current_bet)
        can_call = current_p.can_call(self.game.current_bet)
        call_amount = current_p.get_call_amount(self.game.current_bet)
        
        self.buttons['check'].enabled = can_check
        
        if can_call:
            self.buttons['call'].text = f"跟注({call_amount})"
            if call_amount >= current_p.chips:
                self.buttons['call'].text = f"ALL IN({current_p.chips})"
        else:
            self.buttons['call'].text = "跟注"
        self.buttons['call'].enabled = can_call
        
        can_raise = current_p.chips > call_amount + 0 if call_amount < current_p.chips else False
        self.buttons['raise'].enabled = current_p.chips > call_amount
        self.buttons['fold'].enabled = True
        
        mouse_pos = pygame.mouse.get_pos()
        for name in ['check', 'call', 'raise', 'fold']:
            self.buttons[name].update_hover(mouse_pos)
            self.buttons[name].draw(self.screen)

    def draw_start_screen(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))
        
        title_font = get_chinese_font(56)
        title_text = title_font.render("德州扑克", True, GOLD)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 100))
        self.screen.blit(title_text, title_rect)
        
        info_font = get_chinese_font(22)
        player_count_text = info_font.render(f"{self.game.num_players}人游戏", True, LIGHT_GRAY)
        player_count_rect = player_count_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 45))
        self.screen.blit(player_count_text, player_count_rect)
        
        human = self.game.players[HUMAN_PLAYER_INDEX]
        chips_text = info_font.render(f"我的筹码: {human.chips}", True, GOLD)
        chips_rect = chips_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 10))
        self.screen.blit(chips_text, chips_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        self.buttons['start'].update_hover(mouse_pos)
        self.buttons['start'].draw(self.screen)

    def draw_result_screen(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 230))
        self.screen.blit(overlay, (0, 0))
        
        title_font = get_chinese_font(44)
        info_font = get_chinese_font(22)
        
        title_text = title_font.render("对局结束", True, GOLD)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH//2, 60))
        self.screen.blit(title_text, title_rect)
        
        result_text = info_font.render(self.game.message, True, GOLD)
        self.screen.blit(result_text, (WINDOW_WIDTH//2 - result_text.get_width()//2, 110))
        
        if self.game.showdown_results:
            community = self.game.showdown_results.get('community_cards', [])
            showdown_cards = self.game.showdown_results.get('showdown_cards', {})
            
            if community:
                cc_title = info_font.render("公共牌:", True, LIGHT_GRAY)
                self.screen.blit(cc_title, (WINDOW_WIDTH//2 - cc_title.get_width()//2, 145))
                
                spacing = 10
                total_w = len(community) * 70 + (len(community) - 1) * spacing
                cc_x = WINDOW_WIDTH // 2 - total_w // 2
                cc_y = 175
                for i, card in enumerate(community):
                    self.draw_result_card(card, cc_x + i * (70 + spacing), cc_y, 70, 98)
            
            if showdown_cards:
                players_title = info_font.render("玩家底牌:", True, LIGHT_GRAY)
                self.screen.blit(players_title, (WINDOW_WIDTH//2 - players_title.get_width()//2, 290))
                
                sorted_players = list(showdown_cards.items())
                human_first = []
                others = []
                for name, data in sorted_players:
                    if name == "玩家":
                        human_first.append((name, data))
                    else:
                        others.append((name, data))
                sorted_players = human_first + others
                
                card_w, card_h = 60, 84
                spacing = 12
                total_items = len(sorted_players)
                total_width = total_items * (card_w * 2 + 80) + (total_items - 1) * spacing
                start_x = WINDOW_WIDTH // 2 - total_width // 2
                
                for i, (name, data) in enumerate(sorted_players):
                    hole_cards = data.get('hole_cards', [])
                    hand_name = data.get('hand_name', '')
                    
                    item_x = start_x + i * (card_w * 2 + 80 + spacing)
                    item_y = 320
                    
                    name_font = get_chinese_font(18)
                    name_text = name_font.render(name, True, GOLD)
                    self.screen.blit(name_text, (item_x, item_y))
                    
                    hand_font = get_chinese_font(16)
                    hand_text = hand_font.render(hand_name, True, WHITE)
                    self.screen.blit(hand_text, (item_x, item_y + 22))
                    
                    for j, card in enumerate(hole_cards):
                        card_x = item_x + j * (card_w + 4)
                        card_y = item_y + 45
                        self.draw_result_card(card, card_x, card_y, card_w, card_h)
        
        human = self.game.players[HUMAN_PLAYER_INDEX]
        my_chips_text = info_font.render(f"我的筹码: {human.chips}", True, GOLD)
        self.screen.blit(my_chips_text, (WINDOW_WIDTH//2 - my_chips_text.get_width()//2, WINDOW_HEIGHT//2 + 150))
        
        chips_text = info_font.render(f"底池: {self.game.pot} 筹码", True, LIGHT_GRAY)
        self.screen.blit(chips_text, (WINDOW_WIDTH//2 - chips_text.get_width()//2, WINDOW_HEIGHT//2 + 180))
        
        mouse_pos = pygame.mouse.get_pos()
        self.buttons['restart'].update_hover(mouse_pos)
        self.buttons['restart'].draw(self.screen)
        self.buttons['leave'].update_hover(mouse_pos)
        self.buttons['leave'].draw(self.screen)
        self.buttons['reset_all'].update_hover(mouse_pos)
        self.buttons['reset_all'].draw(self.screen)

    def draw_result_card(self, card, x, y, w, h):
        pygame.draw.rect(self.screen, WHITE, (x, y, w, h), border_radius=5)
        pygame.draw.rect(self.screen, BLACK, (x, y, w, h), 1, border_radius=5)
        
        color = card.get_suit_color()
        font = get_chinese_font(15)
        rank_text = font.render(card.rank, True, color)
        suit_text = font.render(card.suit, True, color)
        
        self.screen.blit(rank_text, (x + 3, y + 2))
        self.screen.blit(suit_text, (x + 3, y + 18))
        
        big_font = get_chinese_font(22)
        big_suit = big_font.render(card.suit, True, color)
        big_rect = big_suit.get_rect(center=(x + w//2, y + h//2 + 5))
        self.screen.blit(big_suit, big_rect)

    def init_raise_slider(self):
        current_p = self.game.players[HUMAN_PLAYER_INDEX]
        call_amount = current_p.get_call_amount(self.game.current_bet)
        
        max_raise = current_p.chips - call_amount
        if max_raise <= 0:
            max_raise = MIN_RAISE
        
        pot = self.game.pot
        steps = [
            ("1/2底池", max(MIN_RAISE, pot // 2)),
            ("3/4底池", max(MIN_RAISE, int(pot * 0.75))),
            ("满池", max(MIN_RAISE, pot)),
            ("2倍底池", max(MIN_RAISE, pot * 2)),
        ]
        
        initial_val = max(MIN_RAISE, min(max_raise, pot // 2))
        
        slider_x = WINDOW_WIDTH // 2 - 280
        slider_y = WINDOW_HEIGHT - 220
        slider_w = 560
        slider_h = 20
        
        self.raise_slider = RaiseSlider(
            slider_x, slider_y, slider_w, slider_h,
            MIN_RAISE, max_raise, initial_val, steps
        )

    def draw_raise_dialog(self):
        if not self.raise_slider:
            self.init_raise_slider()
        
        current_p = self.game.players[HUMAN_PLAYER_INDEX]
        call_amount = current_p.get_call_amount(self.game.current_bet)
        
        mouse_pos = pygame.mouse.get_pos()
        self.raise_slider.update_hover(mouse_pos)
        self.raise_slider.draw(self.screen)
        
        total = call_amount + self.raise_slider.current_val
        info_font = get_chinese_font(18)
        
        info_text = f"跟注: {call_amount} + 加注: {self.raise_slider.current_val} = 总计: {total}"
        info_surf = info_font.render(info_text, True, GOLD)
        info_rect = info_surf.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT - 165))
        self.screen.blit(info_surf, info_rect)
        
        if self.raise_slider.current_val >= current_p.chips - call_amount:
            allin_text = info_font.render("(将 ALL IN)", True, RED)
            allin_rect = allin_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT - 145))
            self.screen.blit(allin_text, allin_rect)
        
        self.buttons['confirm_raise'].update_hover(mouse_pos)
        self.buttons['confirm_raise'].draw(self.screen)
        self.buttons['cancel_raise'].update_hover(mouse_pos)
        self.buttons['cancel_raise'].draw(self.screen)

    def handle_event(self, event):
        if self.show_raise_dialog and self.raise_slider:
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                if self.raise_slider.handle_click(pos):
                    return
                if self.buttons['confirm_raise'].is_clicked(pos):
                    self.confirm_raise()
                    return
                if self.buttons['cancel_raise'].is_clicked(pos):
                    self.show_raise_dialog = False
                    self.raise_slider = None
                    return
            elif event.type == pygame.MOUSEMOTION:
                self.raise_slider.handle_motion(event.pos)
                return
            elif event.type == pygame.MOUSEBUTTONUP:
                self.raise_slider.handle_release()
                return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.confirm_raise()
                elif event.key == pygame.K_ESCAPE:
                    self.show_raise_dialog = False
                    self.raise_slider = None
                return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos
            
            if self.game.game_state == 'select_players':
                for count, btn in self.player_count_buttons.items():
                    if btn.is_clicked(pos):
                        self.game.set_player_count(count)
                return
            
            if self.game.game_state == 'waiting':
                if self.buttons['start'].is_clicked(pos):
                    self.game.start_new_round()
                return
            
            if self.game.game_state == 'showdown' and self.game.game_over:
                if self.buttons['restart'].is_clicked(pos):
                    self.game.start_new_round()
                elif self.buttons['leave'].is_clicked(pos):
                    self.game.leave_and_save()
                    from game import Game
                    new_game = Game(num_players=4)
                    self.game.__dict__.update(new_game.__dict__)
                    self.game.game_state = 'select_players'
                    return
                elif self.buttons['reset_all'].is_clicked(pos):
                    self.game.reset_game()
                return
            
            if self.game.game_state == 'playing' and self.game.waiting_for_player:
                if self.buttons['check'].is_clicked(pos):
                    self.game.player_check()
                elif self.buttons['call'].is_clicked(pos):
                    self.game.player_call()
                elif self.buttons['raise'].is_clicked(pos):
                    self.show_raise_dialog = True
                    self.raise_slider = None
                elif self.buttons['fold'].is_clicked(pos):
                    self.game.player_fold()
        
        elif event.type == pygame.KEYDOWN:
            if self.show_raise_dialog:
                pass

    def confirm_raise(self):
        if not self.raise_slider:
            return
        
        amount = self.raise_slider.current_val
        if amount >= MIN_RAISE:
            self.game.player_raise(amount)
            self.show_raise_dialog = False
            self.raise_slider = None
