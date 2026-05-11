import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, SMALL_BLIND, BIG_BLIND, MIN_RAISE,
    TABLE_GREEN, TABLE_BORDER, BLACK, WHITE, GRAY, LIGHT_GRAY, DARK_GRAY,
    GOLD, RED, BLUE, STAGE_SHOWDOWN, CARD_WIDTH, CARD_HEIGHT
)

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
        
        font = pygame.font.Font(None, 26)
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
        self.raise_input_value = ""
        self.show_raise_dialog = False
        self.show_result_dialog = False

    def create_buttons(self):
        btn_w, btn_h = 140, 50
        y = WINDOW_HEIGHT - 100
        return {
            'check': Button(150, y, btn_w, btn_h, "过牌 (Check)", color=(40, 150, 60), hover_color=(60, 180, 80)),
            'call': Button(310, y, btn_w, btn_h, "跟注 (Call)", color=(60, 120, 200), hover_color=(80, 160, 240)),
            'raise': Button(470, y, btn_w, btn_h, "加注 (Raise)", color=(180, 140, 40), hover_color=(220, 180, 60)),
            'fold': Button(630, y, btn_w, btn_h, "弃牌 (Fold)", color=(180, 60, 60), hover_color=(220, 90, 90)),
            'start': Button(WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2 + 40, 200, 60, "开始新对局", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'restart': Button(WINDOW_WIDTH // 2 + 20, WINDOW_HEIGHT // 2 + 80, 160, 50, "继续下一局", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'reset_all': Button(WINDOW_WIDTH // 2 - 180, WINDOW_HEIGHT // 2 + 80, 160, 50, "重置游戏", color=(180, 80, 80), hover_color=(220, 100, 100)),
            'confirm_raise': Button(WINDOW_WIDTH // 2 + 20, WINDOW_HEIGHT // 2 + 30, 120, 45, "确认", color=(40, 160, 60), hover_color=(60, 200, 80)),
            'cancel_raise': Button(WINDOW_WIDTH // 2 - 140, WINDOW_HEIGHT // 2 + 30, 120, 45, "取消", color=(180, 80, 80), hover_color=(220, 100, 100)),
        }

    def draw(self):
        self.screen.fill(BLACK)
        self.draw_table()
        self.draw_community_cards()
        self.draw_ai_area()
        self.draw_player_area()
        self.draw_info_panel()
        self.draw_message()
        self.draw_buttons()
        
        if self.game.game_state == 'waiting':
            self.draw_start_screen()
        elif self.game.game_state == 'showdown' and self.game.game_over:
            self.draw_result_screen()
        
        if self.show_raise_dialog:
            self.draw_raise_dialog()

    def draw_table(self):
        table_center_x = WINDOW_WIDTH // 2
        table_center_y = WINDOW_HEIGHT // 2
        table_w = 800
        table_h = 380
        
        pygame.draw.ellipse(self.screen, TABLE_BORDER, (table_center_x - table_w//2 - 15, table_center_y - table_h//2 - 15, table_w + 30, table_h + 30))
        pygame.draw.ellipse(self.screen, TABLE_GREEN, (table_center_x - table_w//2, table_center_y - table_h//2, table_w, table_h))
        pygame.draw.ellipse(self.screen, (20, 80, 40), (table_center_x - table_w//2 + 50, table_center_y - table_h//2 + 30, table_w - 100, table_h - 60), 3)

    def draw_community_cards(self):
        if not self.game.community_cards:
            return
        
        start_x = WINDOW_WIDTH // 2 - (len(self.game.community_cards) * (CARD_WIDTH + 15)) // 2
        y = WINDOW_HEIGHT // 2 - CARD_HEIGHT // 2 - 20
        
        for i, card in enumerate(self.game.community_cards):
            x = start_x + i * (CARD_WIDTH + 15)
            card.draw(self.screen, x, y, face_up=True)

    def draw_ai_area(self):
        ai = self.game.ai_player
        center_x = WINDOW_WIDTH // 2
        
        pygame.draw.rect(self.screen, DARK_GRAY, (center_x - 140, 40, 280, 160), border_radius=15)
        pygame.draw.rect(self.screen, GRAY, (center_x - 140, 40, 280, 160), 2, border_radius=15)
        
        font = pygame.font.Font(None, 28)
        name_text = font.render(f"AI 机器人 - 筹码: {ai.chips}", True, GOLD if not ai.folded else GRAY)
        self.screen.blit(name_text, (center_x - name_text.get_width()//2, 50))
        
        if ai.current_bet > 0:
            bet_text = font.render(f"本轮下注: {ai.current_bet}", True, LIGHT_GRAY)
            self.screen.blit(bet_text, (center_x - bet_text.get_width()//2, 78))
        
        card_start_x = center_x - CARD_WIDTH - 10
        card_y = 105
        
        for i, card in enumerate(ai.hole_cards):
            x = card_start_x + i * (CARD_WIDTH + 20)
            if self.game.current_stage == STAGE_SHOWDOWN or (self.game.game_over and not ai.folded):
                card.draw(self.screen, x, card_y, face_up=True)
            else:
                card.draw(self.screen, x, card_y, face_up=False)
        
        if ai.folded:
            fold_text = font.render("已弃牌", True, RED)
            self.screen.blit(fold_text, (center_x - fold_text.get_width()//2, 205))

    def draw_player_area(self):
        player = self.game.player
        center_x = WINDOW_WIDTH // 2
        
        pygame.draw.rect(self.screen, DARK_GRAY, (center_x - 140, WINDOW_HEIGHT - 210, 280, 160), border_radius=15)
        pygame.draw.rect(self.screen, BLUE, (center_x - 140, WINDOW_HEIGHT - 210, 280, 160), 2, border_radius=15)
        
        font = pygame.font.Font(None, 28)
        name_text = font.render(f"玩家 - 筹码: {player.chips}", True, GOLD if not player.folded else GRAY)
        self.screen.blit(name_text, (center_x - name_text.get_width()//2, WINDOW_HEIGHT - 200))
        
        if player.current_bet > 0:
            bet_text = font.render(f"本轮下注: {player.current_bet}", True, LIGHT_GRAY)
            self.screen.blit(bet_text, (center_x - bet_text.get_width()//2, WINDOW_HEIGHT - 172))
        
        card_start_x = center_x - CARD_WIDTH - 10
        card_y = WINDOW_HEIGHT - 145
        
        for i, card in enumerate(player.hole_cards):
            x = card_start_x + i * (CARD_WIDTH + 20)
            card.draw(self.screen, x, card_y, face_up=True)
        
        if player.folded:
            fold_text = font.render("已弃牌", True, RED)
            self.screen.blit(fold_text, (center_x - fold_text.get_width()//2, WINDOW_HEIGHT - 45))

    def draw_info_panel(self):
        center_x = WINDOW_WIDTH // 2
        
        font = pygame.font.Font(None, 36)
        pot_text = font.render(f"底池: {self.game.pot} 筹码", True, GOLD)
        self.screen.blit(pot_text, (center_x - pot_text.get_width()//2, WINDOW_HEIGHT//2 - 95))
        
        font_small = pygame.font.Font(None, 24)
        blind_text = font_small.render(f"盲注: {SMALL_BLIND}/{BIG_BLIND}", True, LIGHT_GRAY)
        self.screen.blit(blind_text, (center_x - blind_text.get_width()//2, WINDOW_HEIGHT//2 - 65))
        
        if self.game.current_bet > 0:
            bet_text = font_small.render(f"当前下注: {self.game.current_bet}", True, LIGHT_GRAY)
            self.screen.blit(bet_text, (center_x - bet_text.get_width()//2, WINDOW_HEIGHT//2 - 40))

    def draw_message(self):
        font = pygame.font.Font(None, 28)
        msg_text = font.render(self.game.message, True, WHITE)
        text_rect = msg_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 + 90))
        pygame.draw.rect(self.screen, DARK_GRAY, (text_rect.x - 20, text_rect.y - 10, text_rect.width + 40, text_rect.height + 20), border_radius=8)
        self.screen.blit(msg_text, text_rect)

    def draw_buttons(self):
        if self.game.game_state != 'playing' or not self.game.waiting_for_player:
            return
        
        if self.show_raise_dialog:
            return
        
        current_p = self.game.players[self.game.current_turn]
        if current_p.is_ai:
            return
        
        can_check = current_p.can_check(self.game.current_bet)
        can_call = current_p.can_call(self.game.current_bet)
        call_amount = current_p.get_call_amount(self.game.current_bet)
        can_raise = current_p.can_raise(self.game.current_bet, MIN_RAISE)
        
        self.buttons['check'].enabled = can_check
        if can_call:
            self.buttons['call'].text = f"跟注 ({call_amount})"
        else:
            self.buttons['call'].text = "跟注 (Call)"
        self.buttons['call'].enabled = can_call
        self.buttons['raise'].enabled = can_raise
        self.buttons['fold'].enabled = True
        
        mouse_pos = pygame.mouse.get_pos()
        for name in ['check', 'call', 'raise', 'fold']:
            self.buttons[name].update_hover(mouse_pos)
            self.buttons[name].draw(self.screen)

    def draw_start_screen(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        title_font = pygame.font.Font(None, 72)
        title_text = title_font.render("德州扑克", True, GOLD)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 80))
        self.screen.blit(title_text, title_rect)
        
        sub_font = pygame.font.Font(None, 28)
        sub_text = sub_font.render("Python + Pygame 单机版", True, LIGHT_GRAY)
        sub_rect = sub_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 20))
        self.screen.blit(sub_text, sub_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        self.buttons['start'].update_hover(mouse_pos)
        self.buttons['start'].draw(self.screen)

    def draw_result_screen(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        title_font = pygame.font.Font(None, 56)
        info_font = pygame.font.Font(None, 32)
        
        title = "对局结束"
        title_text = title_font.render(title, True, GOLD)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 120))
        self.screen.blit(title_text, title_rect)
        
        if self.game.showdown_results:
            player_hand = self.game.showdown_results['player_hand']
            ai_hand = self.game.showdown_results['ai_hand']
            
            p_text = info_font.render(f"玩家牌型: {player_hand}", True, WHITE)
            a_text = info_font.render(f"AI 牌型: {ai_hand}", True, WHITE)
            self.screen.blit(p_text, (WINDOW_WIDTH//2 - p_text.get_width()//2, WINDOW_HEIGHT//2 - 70))
            self.screen.blit(a_text, (WINDOW_WIDTH//2 - a_text.get_width()//2, WINDOW_HEIGHT//2 - 35))
        
        result_text = info_font.render(self.game.message, True, GOLD)
        self.screen.blit(result_text, (WINDOW_WIDTH//2 - result_text.get_width()//2, WINDOW_HEIGHT//2 + 10))
        
        chips_text = info_font.render(f"底池: {self.game.pot} 筹码", True, LIGHT_GRAY)
        self.screen.blit(chips_text, (WINDOW_WIDTH//2 - chips_text.get_width()//2, WINDOW_HEIGHT//2 + 50))
        
        mouse_pos = pygame.mouse.get_pos()
        self.buttons['restart'].update_hover(mouse_pos)
        self.buttons['restart'].draw(self.screen)
        self.buttons['reset_all'].update_hover(mouse_pos)
        self.buttons['reset_all'].draw(self.screen)

    def draw_raise_dialog(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        dialog_w, dialog_h = 380, 220
        x = WINDOW_WIDTH//2 - dialog_w//2
        y = WINDOW_HEIGHT//2 - dialog_h//2
        
        pygame.draw.rect(self.screen, DARK_GRAY, (x, y, dialog_w, dialog_h), border_radius=15)
        pygame.draw.rect(self.screen, GRAY, (x, y, dialog_w, dialog_h), 2, border_radius=15)
        
        title_font = pygame.font.Font(None, 32)
        title = title_font.render("输入加注金额", True, WHITE)
        self.screen.blit(title, (WINDOW_WIDTH//2 - title.get_width()//2, y + 25))
        
        input_rect = pygame.Rect(WINDOW_WIDTH//2 - 100, y + 70, 200, 50)
        pygame.draw.rect(self.screen, BLACK, input_rect, border_radius=8)
        pygame.draw.rect(self.screen, GOLD, input_rect, 2, border_radius=8)
        
        input_font = pygame.font.Font(None, 40)
        display_text = self.raise_input_value if self.raise_input_value else "0"
        text_surf = input_font.render(display_text, True, WHITE)
        self.screen.blit(text_surf, (WINDOW_WIDTH//2 - text_surf.get_width()//2, y + 82))
        
        info_font = pygame.font.Font(None, 22)
        min_text = info_font.render(f"最小加注: {MIN_RAISE}", True, LIGHT_GRAY)
        self.screen.blit(min_text, (WINDOW_WIDTH//2 - min_text.get_width()//2, y + 130))
        
        mouse_pos = pygame.mouse.get_pos()
        self.buttons['confirm_raise'].update_hover(mouse_pos)
        self.buttons['confirm_raise'].draw(self.screen)
        self.buttons['cancel_raise'].update_hover(mouse_pos)
        self.buttons['cancel_raise'].draw(self.screen)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos
            
            if self.game.game_state == 'waiting':
                if self.buttons['start'].is_clicked(pos):
                    self.game.start_new_round()
                return
            
            if self.game.game_state == 'showdown' and self.game.game_over:
                if self.buttons['restart'].is_clicked(pos):
                    self.game.start_new_round()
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
