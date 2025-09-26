from .base_entity import Entity

class Player(Entity):
    def __init__(self, name, hp, max_hp, attack, defense):
        super().__init__(name, hp, max_hp, attack, defense)
        self.level = 1
        self.exp = 0
        self.exp_to_next = 100

        # Overworld position
        self.world_x = 0
        self.world_y = 0

    def gain_exp(self, amount):
        self.exp += amount
        leveled_up = False
        while self.exp >= self.exp_to_next:
            leveled_up = True
            self.level_up()
        return leveled_up

    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_next
        self.exp_to_next = int(self.exp_to_next * 1.5)

        # Increase stats
        old_max_hp = self.max_hp
        self.max_hp += 10
        self.hp = self.max_hp  # Full heal on level up
        self.attack += 3
        self.defense += 2

        return {
            'new_level': self.level,
            'hp_gained': self.max_hp - old_max_hp,
            'attack_gained': 3,
            'defense_gained': 2
        }

    def set_world_position(self, x, y):
        """Set player position in overworld"""
        self.world_x = x
        self.world_y = y

    def get_world_position(self):
        """Get player position in overworld"""
        return (self.world_x, self.world_y)