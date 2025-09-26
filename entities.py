# entities.py
class Entity:
    def __init__(self, name, hp, max_hp, attack, defense):
        self.name = name
        self.hp = hp
        self.max_hp = max_hp
        self.attack = attack
        self.defense = defense
        self.defending = False
        self.sp = 30  # Special points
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

class Player(Entity):
    def __init__(self, name, hp, max_hp, attack, defense):
        super().__init__(name, hp, max_hp, attack, defense)
        self.level = 1
        self.exp = 0
        self.exp_to_next = 100
        
    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_next:
            self.level_up()
    
    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_next
        self.exp_to_next = int(self.exp_to_next * 1.5)
        
        # Increase stats
        self.max_hp += 10
        self.hp = self.max_hp
        self.attack += 3
        self.defense += 2

class Enemy(Entity):
    def __init__(self, name, hp, max_hp, attack, defense):
        super().__init__(name, hp, max_hp, attack, defense)
        self.exp_value = 50  # EXP given when defeated