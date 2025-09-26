import random
from typing import Dict, Any, Optional

class CombatSystem:
    def __init__(self):
        self.critical_chance = 0.1  # 10% crit chance
        self.variance_range = (0.9, 1.1)  # ±10% damage variance

    def calculate_damage(self, attacker, defender, multiplier=1.0, ability_data=None):
        """Calculate damage from attacker to defender"""
        # Base damage calculation
        base_damage = attacker.get_effective_attack()
        defense = defender.get_effective_defense()

        # Reduce damage by defense (defense reduces damage by half its value)
        damage = max(1, base_damage - defense // 2)

        # Apply ability multiplier
        damage = int(damage * multiplier)

        # Add variance
        variance = random.uniform(*self.variance_range)
        damage = int(damage * variance)

        # Check for critical hit
        is_critical = random.random() < self.critical_chance
        if is_critical:
            damage *= 2

        # Apply defender's defensive state
        if getattr(defender, 'defending', False):
            damage = damage // 2

        return {
            'damage': max(1, damage),
            'is_critical': is_critical,
            'was_defended': getattr(defender, 'defending', False)
        }

    def calculate_hit_chance(self, attacker, defender):
        """Calculate hit chance - could include accuracy/evasion stats later"""
        return 0.95  # 95% base hit chance

    def apply_status_effect(self, target, effect_type, duration, strength=1):
        """Apply status effects to entities"""
        # For future expansion - poison, paralysis, etc.
        pass

    def execute_ability(self, user, target, ability_data):
        """Execute a combat ability"""
        ability_type = ability_data.get('type', 'attack')

        if ability_type == 'attack':
            return self._execute_attack_ability(user, target, ability_data)
        elif ability_type == 'heal':
            return self._execute_heal_ability(user, target, ability_data)
        elif ability_type == 'buff':
            return self._execute_buff_ability(user, target, ability_data)
        elif ability_type == 'debuff':
            return self._execute_debuff_ability(user, target, ability_data)
        else:
            return {'success': False, 'message': 'Unknown ability type'}

    def _execute_attack_ability(self, user, target, ability_data):
        """Execute an attack ability"""
        multiplier = ability_data.get('power', 1.0)
        sp_cost = ability_data.get('sp_cost', 0)

        # Check SP cost
        if user.sp < sp_cost:
            return {'success': False, 'message': 'Not enough SP!'}

        # Calculate and apply damage
        damage_result = self.calculate_damage(user, target, multiplier, ability_data)
        target.take_damage(damage_result['damage'])
        user.sp = max(0, user.sp - sp_cost)

        return {
            'success': True,
            'damage': damage_result['damage'],
            'is_critical': damage_result['is_critical'],
            'was_defended': damage_result['was_defended'],
            'sp_used': sp_cost
        }

    def _execute_heal_ability(self, user, target, ability_data):
        """Execute a healing ability"""
        heal_amount = ability_data.get('heal_amount', 20)
        sp_cost = ability_data.get('sp_cost', 0)

        if user.sp < sp_cost:
            return {'success': False, 'message': 'Not enough SP!'}

        old_hp = target.hp
        target.heal(heal_amount)
        actual_heal = target.hp - old_hp
        user.sp = max(0, user.sp - sp_cost)

        return {
            'success': True,
            'heal_amount': actual_heal,
            'sp_used': sp_cost
        }

    def _execute_buff_ability(self, user, target, ability_data):
        """Execute a buff ability"""
        # Implementation for buffs
        pass

    def _execute_debuff_ability(self, user, target, ability_data):
        """Execute a debuff ability"""
        # Implementation for debuffs
        pass