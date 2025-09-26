# combat.py
import random

class CombatSystem:
    def calculate_damage(self, attacker, defender, multiplier=1.0):
        # Base damage calculation
        base_damage = attacker.attack + attacker.attack_buff
        defense = defender.defense + defender.defense_buff
        
        # Add some randomness
        damage = max(1, base_damage - defense // 2)
        damage = int(damage * random.uniform(0.9, 1.1))  # ±10% variance
        damage = int(damage * multiplier)
        
        # Critical hit chance (10%)
        if random.random() < 0.1:
            damage *= 2
            
        return damage
    
    def calculate_hit_chance(self, attacker, defender):
        # Could add accuracy/evasion stats later
        return 0.95  # 95% base hit chance
    
    def apply_status_effect(self, target, effect, duration):
        # For future expansion
        pass