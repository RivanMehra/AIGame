# main.py
import pygame
import sys
from combat import CombatSystem
from entities import Player, Enemy
from ui import CombatUI

class CombatGame:
    def __init__(self):
        pygame.init()
        
        # Display
        self.SCREEN_WIDTH = 800
        self.SCREEN_HEIGHT = 600
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("Combat Prototype")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Fonts
        pygame.font.init()
        self.font = pygame.font.Font(None, 24)
        self.big_font = pygame.font.Font(None, 36)
        
        # Game entities
        self.player = Player(name="Hero", hp=100, max_hp=100, attack=15, defense=5)
        self.enemy = Enemy(name="Goblin", hp=50, max_hp=50, attack=10, defense=3)
        
        # Systems
        self.combat_system = CombatSystem()
        self.ui = CombatUI(self.screen, self.font, self.big_font)
        
        # State
        self.selected_action = 0  # 0=Attack, 1=Defend, 2=Special
        self.actions = ["Attack", "Defend", "Special"]
        self.combat_log = []
        self.player_turn = True
        self.animating = False
        self.animation_timer = 0
        
        # Animation state
        self.shake_amount = 0
        self.flash_alpha = 0
        self.damage_numbers = []  # For floating damage text
        
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN and self.player_turn and not self.animating:
                if event.key == pygame.K_UP:
                    self.selected_action = (self.selected_action - 1) % len(self.actions)
                elif event.key == pygame.K_DOWN:
                    self.selected_action = (self.selected_action + 1) % len(self.actions)
                elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    self.execute_player_action()
    
    def execute_player_action(self):
        action = self.actions[self.selected_action]
        
        if action == "Attack":
            damage = self.combat_system.calculate_damage(self.player, self.enemy)
            self.enemy.take_damage(damage)
            self.add_combat_log(f"{self.player.name} deals {damage} damage!")
            self.create_damage_number(500, 200, damage, (255, 255, 0))  # Yellow for player damage
            self.trigger_hit_animation()
            
        elif action == "Defend":
            self.player.defending = True
            self.add_combat_log(f"{self.player.name} defends!")
            
        elif action == "Special":
            if self.player.sp >= 10:
                damage = self.combat_system.calculate_damage(self.player, self.enemy, multiplier=1.5)
                self.enemy.take_damage(damage)
                self.player.sp -= 10
                self.add_combat_log(f"{self.player.name} uses Power Strike for {damage} damage!")
                self.create_damage_number(500, 200, damage, (255, 100, 100))  # Red for special
                self.trigger_hit_animation(strong=True)
            else:
                self.add_combat_log("Not enough SP!")
                return  # Don't end turn
        
        self.player_turn = False
        self.animation_timer = 1.0  # 1 second before enemy turn
        
    def execute_enemy_action(self):
        # Simple AI - attacks 70% of the time, defends 30%
        import random
        if random.random() < 0.7:
            damage = self.combat_system.calculate_damage(self.enemy, self.player)
            if self.player.defending:
                damage = damage // 2
                self.player.defending = False
            self.player.take_damage(damage)
            self.add_combat_log(f"{self.enemy.name} deals {damage} damage!")
            self.create_damage_number(200, 200, damage, (255, 0, 0))  # Red for enemy damage
            self.trigger_hit_animation()
        else:
            self.enemy.defending = True
            self.add_combat_log(f"{self.enemy.name} defends!")
        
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
            'timer': 1.0,
            'velocity_y': -100  # Float upward
        })
    
    def add_combat_log(self, message):
        self.combat_log.append(message)
        if len(self.combat_log) > 5:  # Keep only last 5 messages
            self.combat_log.pop(0)
    
    def update(self, dt):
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
        
        # Check win/loss
        if self.enemy.hp <= 0:
            self.add_combat_log("Victory! You win!")
            # Reset for new battle
            self.enemy.hp = self.enemy.max_hp
            self.player.hp = min(self.player.max_hp, self.player.hp + 20)  # Heal on victory
            self.add_combat_log("You recover some health!")
            
        elif self.player.hp <= 0:
            self.add_combat_log("Defeat! Game Over!")
            # Reset
            self.player.hp = self.player.max_hp
            self.enemy.hp = self.enemy.max_hp
    
    def render(self):
        # Add screen shake
        shake_offset_x = 0
        shake_offset_y = 0
        if self.shake_amount > 0:
            import random
            shake_offset_x = random.randint(-int(self.shake_amount), int(self.shake_amount))
            shake_offset_y = random.randint(-int(self.shake_amount), int(self.shake_amount))
        
        # Clear screen
        self.screen.fill((30, 30, 40))
        
        # Apply shake to all rendering
        render_surface = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        render_surface.fill((30, 30, 40))
        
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
            flash_surface = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
            flash_surface.fill((255, 255, 255))
            flash_surface.set_alpha(int(self.flash_alpha))
            render_surface.blit(flash_surface, (0, 0))
        
        # Blit with shake
        self.screen.blit(render_surface, (shake_offset_x, shake_offset_y))
        pygame.display.flip()
    
    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0  # 60 FPS, dt in seconds
            self.handle_input()
            self.update(dt)
            self.render()
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = CombatGame()
    game.run()