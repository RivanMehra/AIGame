from .base_entity import Entity
import random

class Enemy(Entity):
    def __init__(self, name, hp, max_hp, attack, defense, ai_type="aggressive"):
        super().__init__(name, hp, max_hp, attack, defense)
        self.exp_value = 50
        self.ai_type = ai_type

        # AI behavior parameters
        self.aggression = 0.7  # Probability to attack vs defend
        self.special_chance = 0.1  # Probability to use special abilities

    def choose_action(self, player, battle_context=None):
        """AI decision making for enemy actions"""
        if self.ai_type == "aggressive":
            return self._aggressive_ai(player)
        elif self.ai_type == "defensive":
            return self._defensive_ai(player)
        elif self.ai_type == "smart":
            return self._smart_ai(player, battle_context)
        else:
            return self._simple_ai(player)

    def _simple_ai(self, player):
        """Simple random AI behavior"""
        if random.random() < self.aggression:
            return {"action": "attack"}
        else:
            return {"action": "defend"}

    def _aggressive_ai(self, player):
        """Always attacks unless very low health"""
        if self.hp < self.max_hp * 0.2:
            return {"action": "defend"}
        return {"action": "attack"}

    def _defensive_ai(self, player):
        """More likely to defend, especially when hurt"""
        defend_chance = 0.5 + (1 - self.hp / self.max_hp) * 0.3
        if random.random() < defend_chance:
            return {"action": "defend"}
        return {"action": "attack"}

    def _smart_ai(self, player, battle_context):
        """More complex AI that considers battle state"""
        # If player is defending, less likely to attack
        if getattr(player, 'defending', False):
            if random.random() < 0.6:
                return {"action": "defend"}

        # If low health, more likely to defend
        if self.hp < self.max_hp * 0.3:
            if random.random() < 0.8:
                return {"action": "defend"}

        # Normal aggressive behavior
        return {"action": "attack"}

# Predefined enemy types (these could be AI-generated later)
class Goblin(Enemy):
    def __init__(self):
        super().__init__("Goblin", 50, 50, 10, 3, "aggressive")
        self.exp_value = 25

class Orc(Enemy):
    def __init__(self):
        super().__init__("Orc", 80, 80, 15, 5, "aggressive")
        self.exp_value = 40

class Skeleton(Enemy):
    def __init__(self):
        super().__init__("Skeleton", 60, 60, 12, 8, "defensive")
        self.exp_value = 35