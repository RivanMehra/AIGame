class Entity:
    def __init__(self, name, hp, max_hp, attack, defense):
        self.name = name
        self.hp = hp
        self.max_hp = max_hp
        self.attack = attack
        self.defense = defense
        self.defending = False
        self.sp = 30
        self.max_sp = 30

        # Buffs/Debuffs
        self.attack_buff = 0
        self.defense_buff = 0

    def take_damage(self, damage):
        self.hp = max(0, self.hp - damage)

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def is_alive(self):
        return self.hp > 0

    def get_effective_attack(self):
        return self.attack + self.attack_buff

    def get_effective_defense(self):
        return self.defense + self.defense_buff

    def reset_turn_state(self):
        """Reset per-turn state like defending"""
        self.defending = False