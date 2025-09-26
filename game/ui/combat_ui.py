import pygame
from ..core.config import GameConfig

class CombatUI:
    def __init__(self, screen, font, big_font):
        self.screen = screen
        self.font = font
        self.big_font = big_font
        self.screen_width = screen.get_width()
        self.screen_height = screen.get_height()

    def render(self, surface, player, enemy, actions, selected_action, player_turn, combat_log, damage_numbers):
        # Draw player sprite (colored rectangle for now)
        player_rect = pygame.Rect(150, 200, 80, 100)
        pygame.draw.rect(surface, GameConfig.COLOR_BLUE, player_rect)
        pygame.draw.rect(surface, GameConfig.COLOR_WHITE, player_rect, 2)

        # Draw enemy sprite
        enemy_rect = pygame.Rect(500, 200, 80, 100)
        enemy_color = GameConfig.COLOR_RED if enemy.hp > 0 else (100, 100, 100)
        pygame.draw.rect(surface, enemy_color, enemy_rect)
        pygame.draw.rect(surface, GameConfig.COLOR_WHITE, enemy_rect, 2)

        # Draw HP bars
        self.draw_hp_bar(surface, 150, 160, player.hp, player.max_hp, GameConfig.COLOR_GREEN)
        self.draw_hp_bar(surface, 500, 160, enemy.hp, enemy.max_hp, GameConfig.COLOR_RED)

        # Draw SP bar for player
        self.draw_hp_bar(surface, 150, 180, player.sp, player.max_sp, GameConfig.COLOR_BLUE, height=10)

        # Draw names
        player_name = self.font.render(player.name, True, GameConfig.COLOR_WHITE)
        enemy_name = self.font.render(enemy.name, True, GameConfig.COLOR_WHITE)
        surface.blit(player_name, (150, 130))
        surface.blit(enemy_name, (500, 130))

        # Draw HP text
        player_hp_text = self.font.render(f"{player.hp}/{player.max_hp}", True, GameConfig.COLOR_WHITE)
        enemy_hp_text = self.font.render(f"{enemy.hp}/{enemy.max_hp}", True, GameConfig.COLOR_WHITE)
        surface.blit(player_hp_text, (150, 310))
        surface.blit(enemy_hp_text, (500, 310))

        # Draw action menu
        if player_turn:
            self.draw_action_menu(surface, actions, selected_action, player)

        # Draw combat log
        self.draw_combat_log(surface, combat_log)

        # Draw turn indicator
        turn_text = "Your Turn" if player_turn else "Enemy Turn"
        turn_color = GameConfig.COLOR_GREEN if player_turn else GameConfig.COLOR_RED
        turn_surface = self.big_font.render(turn_text, True, turn_color)
        surface.blit(turn_surface, (self.screen_width // 2 - turn_surface.get_width() // 2, 30))

        # Draw damage numbers
        for dmg in damage_numbers:
            dmg_text = self.big_font.render(str(dmg['damage']), True, dmg['color'])
            # Add outline for better visibility
            outline_text = self.big_font.render(str(dmg['damage']), True, GameConfig.COLOR_BLACK)
            for dx, dy in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
                surface.blit(outline_text, (dmg['x'] + dx, dmg['y'] + dy))
            surface.blit(dmg_text, (dmg['x'], dmg['y']))

    def draw_hp_bar(self, surface, x, y, hp, max_hp, color, width=100, height=15):
        # Background
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (50, 50, 50), bg_rect)

        # HP fill
        fill_width = int((hp / max_hp) * width) if max_hp > 0 else 0
        fill_rect = pygame.Rect(x, y, fill_width, height)
        pygame.draw.rect(surface, color, fill_rect)

        # Border
        pygame.draw.rect(surface, GameConfig.COLOR_WHITE, bg_rect, 1)

    def draw_action_menu(self, surface, actions, selected_action, player):
        menu_x = 100
        menu_y = 400

        # Menu background
        menu_bg = pygame.Rect(menu_x - 10, menu_y - 10, 200, len(actions) * 35 + 20)
        pygame.draw.rect(surface, (40, 40, 50), menu_bg)
        pygame.draw.rect(surface, GameConfig.COLOR_WHITE, menu_bg, 2)

        for i, action in enumerate(actions):
            color = GameConfig.COLOR_YELLOW if i == selected_action else GameConfig.COLOR_WHITE

            # Add cost indicator for special
            text = action['name']
            if action.get('sp_cost', 0) > 0:
                text += f" ({action['sp_cost']} SP)"
                if player.sp < action['sp_cost']:
                    color = (100, 100, 100)  # Gray out if can't use

            action_text = self.font.render(text, True, color)

            # Draw selection arrow
            if i == selected_action:
                arrow = self.font.render(">", True, GameConfig.COLOR_YELLOW)
                surface.blit(arrow, (menu_x - 20, menu_y + i * 35))

            surface.blit(action_text, (menu_x, menu_y + i * 35))

    def draw_combat_log(self, surface, combat_log):
        log_y = 450
        for i, message in enumerate(combat_log):
            # Fade older messages
            alpha = 255 - (len(combat_log) - i - 1) * 40
            color = (alpha, alpha, alpha)
            text = self.font.render(message, True, color)
            surface.blit(text, (400, log_y + i * 25))