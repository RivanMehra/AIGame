import pygame
import sys
from game.core.game_state import GameStateManager, GameMode
from game.core.config import GameConfig
from game.modes.combat_mode import CombatMode
from game.modes.overworld_mode import OverworldMode

class Game:
    def __init__(self):
        pygame.init()

        # Display setup
        self.screen = pygame.display.set_mode((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        pygame.display.set_caption(GameConfig.WINDOW_TITLE)
        self.clock = pygame.time.Clock()

        # Game state management
        self.state_manager = GameStateManager(self.screen, self.clock)

        # Initialize game modes
        self.init_modes()

        # Start in overworld mode
        self.state_manager.transition_to(GameMode.OVERWORLD)

    def init_modes(self):
        """Initialize all game modes"""
        # Create mode instances
        combat_mode = CombatMode(self.state_manager)
        overworld_mode = OverworldMode(self.state_manager)

        # Register modes with state manager
        self.state_manager.register_mode(GameMode.COMBAT, combat_mode)
        self.state_manager.register_mode(GameMode.OVERWORLD, overworld_mode)

    def run(self):
        """Main game loop"""
        while self.state_manager.running:
            dt = self.clock.tick(GameConfig.FPS) / 1000.0

            # Handle events
            for event in pygame.event.get():
                self.state_manager.handle_event(event)

            # Update current mode
            self.state_manager.update(dt)

            # Render current mode
            self.state_manager.render()

            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()