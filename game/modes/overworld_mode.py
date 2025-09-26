import pygame
from .base_mode import BaseMode
from ..core.config import GameConfig
from ..entities.enemies import Goblin, Orc, Skeleton
import random

class OverworldMode(BaseMode):
    def __init__(self, state_manager):
        super().__init__(state_manager)

        # Initialize fonts
        pygame.font.init()
        self.font = pygame.font.Font(None, GameConfig.FONT_SIZE_MEDIUM)

        # Player instance
        self.player = None

        # Player position (tile coordinates)
        self.player_x = 10
        self.player_y = 10

        # Camera for viewport
        self.camera_x = 0
        self.camera_y = 0

        # Simple tilemap (0 = walkable, 1 = wall, 2 = encounter zone)
        self.tilemap = self.generate_simple_map()

        # Encounter system
        self.encounter_chance = 0.05  # 5% chance per step in encounter zones

    def generate_simple_map(self):
        """Generate a simple test map"""
        map_data = []
        for y in range(GameConfig.MAP_HEIGHT):
            row = []
            for x in range(GameConfig.MAP_WIDTH):
                # Borders are walls
                if x == 0 or x == GameConfig.MAP_WIDTH - 1 or y == 0 or y == GameConfig.MAP_HEIGHT - 1:
                    row.append(1)
                # Some encounter zones in the middle
                elif 5 <= x <= 20 and 5 <= y <= 15:
                    row.append(2)  # Encounter zone
                else:
                    row.append(0)  # Walkable
            map_data.append(row)
        return map_data

    def on_enter(self, transition_data=None):
        super().on_enter(transition_data)

        # Get or create player
        self.player = self.get_player_data('player_instance')
        if not self.player:
            from ..entities.player import Player
            self.player = Player("Hero", GameConfig.DEFAULT_PLAYER_HP,
                               GameConfig.DEFAULT_PLAYER_HP,
                               GameConfig.DEFAULT_PLAYER_ATTACK,
                               GameConfig.DEFAULT_PLAYER_DEFENSE)
            self.set_player_data('player_instance', self.player)

        # Handle returning from combat
        if transition_data:
            battle_result = transition_data.get('battle_result')
            if battle_result:
                print(f"Returned from battle with result: {battle_result}")

        # Update camera to follow player
        self.update_camera()

    def on_exit(self):
        super().on_exit()
        # Save player position and data
        if self.player:
            self.player.set_world_position(self.player_x, self.player_y)
            self.set_player_data('player_instance', self.player)

    def update(self, dt):
        if not self.is_active:
            return
        # Update camera
        self.update_camera()

    def render(self, screen):
        screen.fill(GameConfig.COLOR_BACKGROUND)

        # Draw tilemap
        self.draw_tilemap(screen)

        # Draw player
        self.draw_player(screen)

        # Draw UI
        self.draw_ui(screen)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            new_x, new_y = self.player_x, self.player_y

            if event.key == pygame.K_UP or event.key == pygame.K_w:
                new_y -= 1
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                new_y += 1
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                new_x -= 1
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                new_x += 1
            elif event.key == pygame.K_SPACE:
                # Test combat trigger
                self.trigger_test_battle()
                return

            # Check if movement is valid
            if self.can_move_to(new_x, new_y):
                self.player_x = new_x
                self.player_y = new_y
                self.check_tile_events(new_x, new_y)

    def can_move_to(self, x, y):
        """Check if player can move to the given tile"""
        if x < 0 or x >= GameConfig.MAP_WIDTH or y < 0 or y >= GameConfig.MAP_HEIGHT:
            return False
        return self.tilemap[y][x] != 1  # Can't move to walls

    def check_tile_events(self, x, y):
        """Check for events when player moves to a tile"""
        tile_type = self.tilemap[y][x]

        if tile_type == 2:  # Encounter zone
            if random.random() < self.encounter_chance:
                self.trigger_random_encounter()

    def trigger_random_encounter(self):
        """Trigger a random battle encounter"""
        enemy_types = [Goblin, Orc, Skeleton]
        enemy = random.choice(enemy_types)()

        self.queue_event('start_combat', {
            'enemy': enemy,
            'context': {'encounter_type': 'random'}
        })

    def trigger_test_battle(self):
        """Trigger a test battle (for development)"""
        enemy = Goblin()
        self.queue_event('start_combat', {
            'enemy': enemy,
            'context': {'encounter_type': 'test'}
        })

    def update_camera(self):
        """Update camera to follow player"""
        # Center camera on player
        target_camera_x = (self.player_x * GameConfig.TILE_SIZE) - (GameConfig.SCREEN_WIDTH // 2)
        target_camera_y = (self.player_y * GameConfig.TILE_SIZE) - (GameConfig.SCREEN_HEIGHT // 2)

        # Clamp camera to map bounds
        max_camera_x = (GameConfig.MAP_WIDTH * GameConfig.TILE_SIZE) - GameConfig.SCREEN_WIDTH
        max_camera_y = (GameConfig.MAP_HEIGHT * GameConfig.TILE_SIZE) - GameConfig.SCREEN_HEIGHT

        self.camera_x = max(0, min(target_camera_x, max_camera_x))
        self.camera_y = max(0, min(target_camera_y, max_camera_y))

    def draw_tilemap(self, screen):
        """Draw the tilemap"""
        start_x = max(0, self.camera_x // GameConfig.TILE_SIZE)
        start_y = max(0, self.camera_y // GameConfig.TILE_SIZE)
        end_x = min(GameConfig.MAP_WIDTH, start_x + (GameConfig.SCREEN_WIDTH // GameConfig.TILE_SIZE) + 2)
        end_y = min(GameConfig.MAP_HEIGHT, start_y + (GameConfig.SCREEN_HEIGHT // GameConfig.TILE_SIZE) + 2)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                tile_type = self.tilemap[y][x]

                # Calculate screen position
                screen_x = (x * GameConfig.TILE_SIZE) - self.camera_x
                screen_y = (y * GameConfig.TILE_SIZE) - self.camera_y

                # Choose tile color based on type
                if tile_type == 0:  # Walkable
                    color = (50, 150, 50)  # Green
                elif tile_type == 1:  # Wall
                    color = (100, 100, 100)  # Gray
                elif tile_type == 2:  # Encounter zone
                    color = (150, 100, 50)  # Brown

                tile_rect = pygame.Rect(screen_x, screen_y, GameConfig.TILE_SIZE, GameConfig.TILE_SIZE)
                pygame.draw.rect(screen, color, tile_rect)
                pygame.draw.rect(screen, GameConfig.COLOR_BLACK, tile_rect, 1)

    def draw_player(self, screen):
        """Draw the player sprite"""
        screen_x = (self.player_x * GameConfig.TILE_SIZE) - self.camera_x
        screen_y = (self.player_y * GameConfig.TILE_SIZE) - self.camera_y

        player_rect = pygame.Rect(screen_x + 2, screen_y + 2,
                                GameConfig.TILE_SIZE - 4, GameConfig.TILE_SIZE - 4)
        pygame.draw.rect(screen, GameConfig.COLOR_BLUE, player_rect)
        pygame.draw.rect(screen, GameConfig.COLOR_WHITE, player_rect, 2)

    def draw_ui(self, screen):
        """Draw UI elements"""
        # Player stats
        hp_text = f"HP: {self.player.hp}/{self.player.max_hp}"
        level_text = f"Level: {self.player.level}"
        exp_text = f"EXP: {self.player.exp}/{self.player.exp_to_next}"
        pos_text = f"Position: ({self.player_x}, {self.player_y})"

        texts = [hp_text, level_text, exp_text, pos_text]

        for i, text in enumerate(texts):
            text_surface = self.font.render(text, True, GameConfig.COLOR_WHITE)
            screen.blit(text_surface, (10, 10 + i * 25))

        # Instructions
        instruction_text = "WASD/Arrows: Move, SPACE: Test Battle"
        instruction_surface = self.font.render(instruction_text, True, GameConfig.COLOR_WHITE)
        screen.blit(instruction_surface, (10, GameConfig.SCREEN_HEIGHT - 30))