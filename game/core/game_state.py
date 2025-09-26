from enum import Enum
from typing import Optional, Dict, Any
import pygame

class GameMode(Enum):
    OVERWORLD = "overworld"
    COMBAT = "combat"
    MENU = "menu"
    DIALOGUE = "dialogue"
    TRANSITION = "transition"

class GameStateManager:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock
        self.running = True

        # Current state
        self.current_mode = GameMode.OVERWORLD
        self.previous_mode = None

        # Mode instances (will be populated by game initialization)
        self.modes = {}

        # Shared game data that persists across modes
        self.player_data = {}
        self.world_state = {}
        self.transition_data = {}

        # Event system for mode communication
        self.pending_events = []

    def register_mode(self, mode_type: GameMode, mode_instance):
        """Register a game mode with the state manager"""
        self.modes[mode_type] = mode_instance

    def transition_to(self, new_mode: GameMode, transition_data: Optional[Dict[str, Any]] = None):
        """Transition to a new game mode"""
        if new_mode not in self.modes:
            raise ValueError(f"Mode {new_mode} not registered")

        # Store transition data for the new mode
        if transition_data:
            self.transition_data = transition_data

        # Exit current mode
        if self.current_mode in self.modes:
            self.modes[self.current_mode].on_exit()

        # Update state
        self.previous_mode = self.current_mode
        self.current_mode = new_mode

        # Enter new mode
        self.modes[new_mode].on_enter(self.transition_data)

        # Clear transition data
        self.transition_data = {}

    def update(self, dt):
        """Update the current mode"""
        if self.current_mode in self.modes:
            self.modes[self.current_mode].update(dt)

        # Process any pending events
        self._process_events()

    def render(self):
        """Render the current mode"""
        if self.current_mode in self.modes:
            self.modes[self.current_mode].render(self.screen)

    def handle_event(self, event):
        """Handle pygame events - delegate to current mode"""
        if self.current_mode in self.modes:
            self.modes[self.current_mode].handle_event(event)

        # Global event handling
        if event.type == pygame.QUIT:
            self.running = False

    def queue_event(self, event_type: str, data: Optional[Dict[str, Any]] = None):
        """Queue an event to be processed at the end of the frame"""
        self.pending_events.append({
            'type': event_type,
            'data': data or {}
        })

    def _process_events(self):
        """Process queued events"""
        for event in self.pending_events:
            self._handle_game_event(event)
        self.pending_events.clear()

    def _handle_game_event(self, event):
        """Handle game-specific events (not pygame events)"""
        event_type = event['type']
        data = event['data']

        if event_type == 'start_combat':
            self.transition_to(GameMode.COMBAT, {
                'enemy_data': data.get('enemy'),
                'battle_context': data.get('context', {})
            })
        elif event_type == 'end_combat':
            self.transition_to(GameMode.OVERWORLD, {
                'battle_result': data.get('result'),
                'return_position': data.get('position')
            })
        elif event_type == 'start_dialogue':
            self.transition_to(GameMode.DIALOGUE, {
                'npc_data': data.get('npc'),
                'dialogue_tree': data.get('dialogue')
            })
        elif event_type == 'open_menu':
            self.transition_to(GameMode.MENU, {
                'menu_type': data.get('type', 'main')
            })

    def get_player_data(self, key: str, default=None):
        """Get persistent player data"""
        return self.player_data.get(key, default)

    def set_player_data(self, key: str, value):
        """Set persistent player data"""
        self.player_data[key] = value

    def get_world_state(self, key: str, default=None):
        """Get persistent world state"""
        return self.world_state.get(key, default)

    def set_world_state(self, key: str, value):
        """Set persistent world state"""
        self.world_state[key] = value