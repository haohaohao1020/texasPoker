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

class UI:
    def __init__(self, game):
        self.game = game
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("德州扑克 - Python + Pygame")
        
        self.buttons = self.create_buttons()
        self.player_count_buttons = self.create_player_count_buttons()
        self.raise_input_value = ""
        self.show_raise_dialog = False
        self.show_leave_confirm = False

    def create_buttons(self):
        btn_w, btn_h = 115, 45
        y = WINDOW_HEIGHT - 70
        spacing = 10
        total_w = btn_w * 4 + spacing * 3
        start_x = (WINDOW_WIDTH - total_w) // 2
        
        return {
            'check': Button(start_x, y, btn_w, btn_h, "过牌", color=(40, 150, 60), hover_color=(60, 180, 80)),
            'call': Button(start_x + btn_w + spacing, y, btn_w, btn_h, "跟注", color=(60, 120, 200), hover_color=(80, 160, 240)),
            'raise': Button(start_x + (btn_w + spacing) * 2, y, btn_w, btn_h, "加注", color=(180, 140, 40), hover_color=(220, 180, 60)),
            'fold': Button(start_x + (btn_w + spacing) * 3, y, btn_w, btn_h, "弃牌", color=(180, 60, 60), hover_color=(220, 90, 90)),
            'start': Button(WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2 + 50, 200, 55, "开始新对局", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'restart': Button(WINDOW_WIDTH // 2 + 20, WINDOW_HEIGHT // 2 + 130, 140, 45, "继续下一局", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'leave': Button(WINDOW_WIDTH // 2 - 160, WINDOW_HEIGHT // 2 + 130, 140, 45, "存档退出", color=(180, 80, 80), hover_color=(220, 100, 100)),
            'reset_all': Button(WINDOW_WIDTH // 2 - 70, WINDOW_HEIGHT // 2 + 185, 140, 45, "重置游戏", color=(120, 80, 180), hover_color=(160, 120, 220)),
            'confirm_raise': Button(WINDOW_WIDTH // 2 + 20, WINDOW_HEIGHT // 2 + 30, 110, 42, "确认", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'cancel_raise': Button(WINDOW_WIDTH // 2 - 130, WINDOW_HEIGHT // 2 + 30, 110, 42, "取消", color=(180, 80, 80), hover_color=(220, 100, 100)),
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
        
        radius_x = 450
        radius_y = 210
        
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
        table_w = 820
        table_h = 360
        
        pygame.draw.ellipse(self.screen, TABLE_BORDER, (table_center_x - table_w//2 - 15, table_center_y - table_h//2 - 15, table_w + 30, table_h + 30))
        pygame.draw.ellipse(self.screen, TABLE_GREEN, (table_center_x - table_w//2, table_center_y - table_h//2, table_w, table_h))
        pygame.draw.ellipse(self.screen, (20, 80, 40), (table_center_x - table_w//2 + 50, table_center_y - table_h//2 + 30, table_w - 100, table_h - 60), 3)

    def draw_community_cards(self):
        if not self.game.community_cards:
            return
        
        start_x = WINDOW_WIDTH // 2 - (len(self.game.community_cards) * (CARD_WIDTH + 12)) // 2
        y = WINDOW_HEIGHT // 2 - CARD_HEIGHT // 2 - 10
        
        for i, card in enumerate(self.game.community_cards):
            x = start_x + i * (CARD_WIDTH + 12)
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
        panel_w = 140
        panel_h = 72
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
            dealer_x = x + 8
            dealer_y = y + 8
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
        name_rect = name_surf.get_rect(center=(cx, y + 14))
        self.screen.blit(name_surf, name_rect)
        
        chips_font = get_chinese_font(16)
        chips_text = f"筹码: {player.chips}"
        chips_surf = chips_font.render(chips_text, True, GOLD)
        chips_rect = chips_surf.get_rect(center=(cx, y + 34))
        self.screen.blit(chips_surf, chips_rect)
        
        if player.current_bet > 0:
            bet_font = get_chinese_font(14)
            bet_text = f"下注: {player.current_bet}"
            bet_surf = bet_font.render(bet_text, True, LIGHT_GRAY)
            bet_rect = bet_surf.get_rect(center=(cx, y + 52))
            self.screen.blit(bet_surf, bet_rect)
        
        if len(player.hole_cards) == 2:
            small_card_w = 36
            small_card_h = 50
            card_total_w = small_card_w * 2 + 6
            card_x = int(cx - card_total_w // 2)
            card_y = y + panel_h + 3
            
            for i, card in enumerate(player.hole_cards):
                cx_card = card_x + i * (small_card_w + 6)
                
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
            font = get_chinese_font(14)
            rank_text = font.render(card.rank, True, color)
            suit_text = font.render(card.suit, True, color)
            
            self.screen.blit(rank_text, (x + 2, y + 1))
            self.screen.blit(suit_text, (x + 2, y + 14))
            
            big_font = get_chinese_font(20)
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
        can_raise = current_p.can_raise(self.game.current_bet, MIN_RAISE)
        
        self.buttons['check'].enabled = can_check
        if can_call:
            self.buttons['call'].text = f"跟注({call_amount})"
        else:
            self.buttons['call'].text = "跟注"
        self.buttons['call'].enabled = can_call
        self.buttons['raise'].enabled = can_raise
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
        overlay.fill((0, 0, 0, 210))
        self.screen.blit(overlay, (0, 0))
        
        title_font = get_chinese_font(44)
        info_font = get_chinese_font(22)
        
        title_text = title_font.render("对局结束", True, GOLD)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 160))
        self.screen.blit(title_text, title_rect)
        
        if self.game.showdown_results:
            hands = self.game.showdown_results.get('hands', [])
            y_pos = WINDOW_HEIGHT // 2 - 110
            for hand_str in hands:
                hand_text = info_font.render(hand_str, True, WHITE)
                self.screen.blit(hand_text, (WINDOW_WIDTH//2 - hand_text.get_width()//2, y_pos))
                y_pos += 28
        
        result_text = info_font.render(self.game.message, True, GOLD)
        self.screen.blit(result_text, (WINDOW_WIDTH//2 - result_text.get_width()//2, WINDOW_HEIGHT//2 + 10))
        
        chips_text = info_font.render(f"底池: {self.game.pot} 筹码", True, LIGHT_GRAY)
        self.screen.blit(chips_text, (WINDOW_WIDTH//2 - chips_text.get_width()//2, WINDOW_HEIGHT//2 + 45))
        
        human = self.game.players[HUMAN_PLAYER_INDEX]
        my_chips_text = info_font.render(f"我的筹码: {human.chips}", True, GOLD)
        self.screen.blit(my_chips_text, (WINDOW_WIDTH//2 - my_chips_text.get_width()//2, WINDOW_HEIGHT//2 + 75))
        
        mouse_pos = pygame.mouse.get_pos()
        self.buttons['restart'].update_hover(mouse_pos)
        self.buttons['restart'].draw(self.screen)
        self.buttons['leave'].update_hover(mouse_pos)
        self.buttons['leave'].draw(self.screen)
        self.buttons['reset_all'].update_hover(mouse_pos)
        self.buttons['reset_all'].draw(self.screen)

    def draw_raise_dialog(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        dialog_w, dialog_h = 360, 200
        x = WINDOW_WIDTH//2 - dialog_w//2
        y = WINDOW_HEIGHT//2 - dialog_h//2
        
        pygame.draw.rect(self.screen, DARK_GRAY, (x, y, dialog_w, dialog_h), border_radius=15)
        pygame.draw.rect(self.screen, GRAY, (x, y, dialog_w, dialog_h), 2, border_radius=15)
        
        title_font = get_chinese_font(26)
        title = title_font.render("输入加注金额", True, WHITE)
        self.screen.blit(title, (WINDOW_WIDTH//2 - title.get_width()//2, y + 22))
        
        input_rect = pygame.Rect(WINDOW_WIDTH//2 - 90, y + 60, 180, 46)
        pygame.draw.rect(self.screen, BLACK, input_rect, border_radius=8)
        pygame.draw.rect(self.screen, GOLD, input_rect, 2, border_radius=8)
        
        input_font = get_chinese_font(34)
        display_text = self.raise_input_value if self.raise_input_value else "0"
        text_surf = input_font.render(display_text, True, WHITE)
        self.screen.blit(text_surf, (WINDOW_WIDTH//2 - text_surf.get_width()//2, y + 68))
        
        info_font = get_chinese_font(18)
        min_text = info_font.render(f"最小加注: {MIN_RAISE}", True, LIGHT_GRAY)
        self.screen.blit(min_text, (WINDOW_WIDTH//2 - min_text.get_width()//2, y + 115))
        
        mouse_pos = pygame.mouse.get_pos()
        self.buttons['confirm_raise'].update_hover(mouse_pos)
        self.buttons['confirm_raise'].draw(self.screen)
        self.buttons['cancel_raise'].update_hover(mouse_pos)
        self.buttons['cancel_raise'].draw(self.screen)

    def handle_event(self, event):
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
            
            if self.show_raise_dialog:
                if self.buttons['confirm_raise'].is_clicked(pos):
                    self.confirm_raise()
                elif self.buttons['cancel_raise'].is_clicked(pos):
                    self.show_raise_dialog = False
                    self.raise_input_value = ""
                return
            
            if self.game.game_state == 'playing' and self.game.waiting_for_player:
                if self.buttons['check'].is_clicked(pos):
                    self.game.player_check()
                elif self.buttons['call'].is_clicked(pos):
                    self.game.player_call()
                elif self.buttons['raise'].is_clicked(pos):
                    self.show_raise_dialog = True
                    self.raise_input_value = ""
                elif self.buttons['fold'].is_clicked(pos):
                    self.game.player_fold()
        
        elif event.type == pygame.KEYDOWN:
            if self.show_raise_dialog:
                if event.key == pygame.K_RETURN:
                    self.confirm_raise()
                elif event.key == pygame.K_ESCAPE:
                    self.show_raise_dialog = False
                    self.raise_input_value = ""
                elif event.key == pygame.K_BACKSPACE:
                    self.raise_input_value = self.raise_input_value[:-1]
                elif event.unicode.isdigit():
                    self.raise_input_value += event.unicode

    def confirm_raise(self):
        if not self.raise_input_value:
            return
        
        try:
            amount = int(self.raise_input_value)
            if amount >= MIN_RAISE:
                self.game.player_raise(amount)
                self.show_raise_dialog = False
                self.raise_input_value = ""
        except ValueError:
            pass
