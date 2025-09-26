from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import pygame

class BaseMode(ABC):
    """Base class for all game modes"""

    def __init__(self, state_manager):
        self.state_manager = state_manager
        self.is_active = False

    @abstractmethod
    def on_enter(self, transition_data: Optional[Dict[str, Any]] = None):
        """Called when this mode becomes active"""
        self.is_active = True

    @abstractmethod
    def on_exit(self):
        """Called when leaving this mode"""
        self.is_active = False

    @abstractmethod
    def update(self, dt: float):
        """Update game logic for this mode"""
        pass

    @abstractmethod
    def render(self, screen: pygame.Surface):
        """Render this mode to the screen"""
        pass

    @abstractmethod
    def handle_event(self, event: pygame.event.Event):
        """Handle pygame events in this mode"""
        pass

    def queue_event(self, event_type: str, data: Optional[Dict[str, Any]] = None):
        """Convenience method to queue events through state manager"""
        self.state_manager.queue_event(event_type, data)

    def get_player_data(self, key: str, default=None):
        """Get persistent player data"""
        return self.state_manager.get_player_data(key, default)

    def set_player_data(self, key: str, value):
        """Set persistent player data"""
        self.state_manager.set_player_data(key, value)

    def get_world_state(self, key: str, default=None):
        """Get persistent world state"""
        return self.state_manager.get_world_state(key, default)

    def set_world_state(self, key: str, value):
        """Set persistent world state"""
        self.state_manager.set_world_state(key, value)