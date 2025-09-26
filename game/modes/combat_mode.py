import pygame
import random
from .base_mode import BaseMode
from ..core.config import GameConfig
from ..systems.combat_system import CombatSystem
from ..ui.combat_ui import CombatUI
from ..entities.enemies import Goblin, Orc, Skeleton

class CombatMode(BaseMode):
    def __init__(self, state_manager):
        super().__init__(state_manager)

        # Initialize fonts
        pygame.font.init()
        self.font = pygame.font.Font(None, GameConfig.FONT_SIZE_MEDIUM)
        self.big_font = pygame.font.Font(None, GameConfig.FONT_SIZE_LARGE)

        # Combat systems
        self.combat_system = CombatSystem()
        self.ui = CombatUI(state_manager.screen, self.font, self.big_font)

        # Combat state
        self.player = None
        self.enemy = None
        self.selected_action = 0
        self.actions = [
            {'name': 'Attack', 'type': 'attack', 'power': 1.0, 'sp_cost': 0},
            {'name': 'Defend', 'type': 'defend', 'sp_cost': 0},
            {'name': 'Power Strike', 'type': 'attack', 'power': 1.5, 'sp_cost': 10}
        ]
        self.combat_log = []
        self.player_turn = True
        self.battle_ended = False

        # Animation state
        self.animating = False
        self.animation_timer = 0
        self.shake_amount = 0
        self.flash_alpha = 0
        self.damage_numbers = []

    def on_enter(self, transition_data=None):
        super().on_enter(transition_data)

        # Get player from persistent data
        self.player = self.get_player_data('player_instance')
        if not self.player:
            # Create default player if none exists
            from ..entities.player import Player
            self.player = Player("Hero", GameConfig.DEFAULT_PLAYER_HP,
                               GameConfig.DEFAULT_PLAYER_HP,
                               GameConfig.DEFAULT_PLAYER_ATTACK,
                               GameConfig.DEFAULT_PLAYER_DEFENSE)
            self.set_player_data('player_instance', self.player)

        # Create enemy from transition data or default
        enemy_data = transition_data.get('enemy_data') if transition_data else None
        if enemy_data:
            self.enemy = enemy_data
        else:
            # Create a random enemy for testing
            enemy_types = [Goblin, Orc, Skeleton]
            self.enemy = random.choice(enemy_types)()

        # Reset combat state
        self.player_turn = True
        self.battle_ended = False
        self.selected_action = 0
        self.combat_log = []
        self.damage_numbers = []
        self.add_combat_log(f"Battle begins! {self.enemy.name} appears!")

    def on_exit(self):
        super().on_exit()
        # Save player state
        self.set_player_data('player_instance', self.player)

    def update(self, dt):
        if not self.is_active or self.battle_ended:
            return

        # Update animations
        if self.shake_amount > 0:
            self.shake_amount = max(0, self.shake_amount - 30 * dt)
        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - 500 * dt)

        # Update floating damage numbers
        for dmg in self.damage_numbers[:]:
            dmg['timer'] -= dt
            dmg['y'] += dmg['velocity_y'] * dt
            dmg['velocity_y'] += 200 * dt  # Gravity
            if dmg['timer'] <= 0:
                self.damage_numbers.remove(dmg)

        # Handle turn delay
        if not self.player_turn and self.animation_timer > 0:
            self.animation_timer -= dt
            if self.animation_timer <= 0:
                self.execute_enemy_action()

        # Update animation flag
        if self.shake_amount == 0 and self.flash_alpha == 0:
            self.animating = False

        # Check win/loss conditions
        self.check_battle_end()

    def render(self, screen):
        # Add screen shake
        shake_offset_x = 0
        shake_offset_y = 0
        if self.shake_amount > 0:
            shake_offset_x = random.randint(-int(self.shake_amount), int(self.shake_amount))
            shake_offset_y = random.randint(-int(self.shake_amount), int(self.shake_amount))

        # Clear screen
        screen.fill(GameConfig.COLOR_BACKGROUND)

        # Apply shake to all rendering
        render_surface = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        render_surface.fill(GameConfig.COLOR_BACKGROUND)

        # Render everything to the surface
        self.ui.render(
            render_surface,
            self.player,
            self.enemy,
            self.actions,
            self.selected_action,
            self.player_turn,
            self.combat_log,
            self.damage_numbers
        )

        # Apply flash effect
        if self.flash_alpha > 0:
            flash_surface = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
            flash_surface.fill(GameConfig.COLOR_WHITE)
            flash_surface.set_alpha(int(self.flash_alpha))
            render_surface.blit(flash_surface, (0, 0))

        # Blit with shake
        screen.blit(render_surface, (shake_offset_x, shake_offset_y))

    def handle_event(self, event):
        # Handle battle end events
        if event.type == pygame.USEREVENT + 1:  # Victory
            pygame.time.set_timer(pygame.USEREVENT + 1, 0)  # Cancel timer
            self.queue_event('end_combat', {'result': 'victory', 'exp_gained': self.enemy.exp_value})
        elif event.type == pygame.USEREVENT + 2:  # Defeat
            pygame.time.set_timer(pygame.USEREVENT + 2, 0)  # Cancel timer
            self.queue_event('end_combat', {'result': 'defeat'})

        if event.type == pygame.KEYDOWN and self.player_turn and not self.animating and not self.battle_ended:
            if event.key == pygame.K_UP:
                self.selected_action = (self.selected_action - 1) % len(self.actions)
            elif event.key == pygame.K_DOWN:
                self.selected_action = (self.selected_action + 1) % len(self.actions)
            elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                self.execute_player_action()

    def execute_player_action(self):
        action = self.actions[self.selected_action]

        if action['type'] == 'attack':
            result = self.combat_system.execute_ability(self.player, self.enemy, action)
            if result['success']:
                damage = result['damage']
                crit_text = " Critical!" if result['is_critical'] else ""
                self.add_combat_log(f"{self.player.name} deals {damage} damage!{crit_text}")
                self.create_damage_number(500, 200, damage, GameConfig.COLOR_YELLOW)
                self.trigger_hit_animation(strong=result['is_critical'])
            else:
                self.add_combat_log(result['message'])
                return

        elif action['type'] == 'defend':
            self.player.defending = True
            self.add_combat_log(f"{self.player.name} defends!")

        self.player_turn = False
        self.animation_timer = 1.0

    def execute_enemy_action(self):
        enemy_action = self.enemy.choose_action(self.player)

        if enemy_action['action'] == 'attack':
            attack_ability = {'type': 'attack', 'power': 1.0, 'sp_cost': 0}
            result = self.combat_system.execute_ability(self.enemy, self.player, attack_ability)
            if result['success']:
                damage = result['damage']
                defend_text = " (defended)" if result['was_defended'] else ""
                self.add_combat_log(f"{self.enemy.name} deals {damage} damage!{defend_text}")
                self.create_damage_number(200, 200, damage, GameConfig.COLOR_RED)
                self.trigger_hit_animation()
        else:
            self.enemy.defending = True
            self.add_combat_log(f"{self.enemy.name} defends!")

        # Reset defending states
        self.player.reset_turn_state()
        self.enemy.reset_turn_state()

        self.player_turn = True

    def trigger_hit_animation(self, strong=False):
        self.shake_amount = 20 if strong else 10
        self.flash_alpha = 255
        self.animating = True

    def create_damage_number(self, x, y, damage, color):
        self.damage_numbers.append({
            'x': x,
            'y': y,
            'damage': damage,
            'color': color,
            'timer': GameConfig.DAMAGE_NUMBER_DURATION,
            'velocity_y': -100
        })

    def add_combat_log(self, message):
        self.combat_log.append(message)
        if len(self.combat_log) > GameConfig.COMBAT_LOG_MAX_LINES:
            self.combat_log.pop(0)

    def check_battle_end(self):
        if self.enemy.hp <= 0 and not self.battle_ended:
            self.battle_ended = True
            exp_gained = self.enemy.exp_value
            leveled_up = self.player.gain_exp(exp_gained)

            self.add_combat_log(f"Victory! Gained {exp_gained} EXP!")
            if leveled_up:
                self.add_combat_log(f"Level up! Now level {self.player.level}!")

            # End battle after short delay
            pygame.time.set_timer(pygame.USEREVENT + 1, 2000)  # 2 second delay

        elif self.player.hp <= 0 and not self.battle_ended:
            self.battle_ended = True
            self.add_combat_log("Defeat! You have fallen...")
            pygame.time.set_timer(pygame.USEREVENT + 2, 2000)  # 2 second delay