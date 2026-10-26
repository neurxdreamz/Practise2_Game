from abc import ABC, abstractmethod
from Units import BaseUnit

class NeutralObject(ABC):
    def __init__(self, name: str, symbol: str):
        self.name = name
        self.symbol = symbol
        self.x = -1
        self.y = -1
        self.is_used = False

    @abstractmethod
    def apply_effect(self, unit: BaseUnit):
        pass

class WeaponUpgrade(NeutralObject):
    def __init__(self, bonus_attack: int = 15):
        super().__init__(name="Модуль улучшения оружия", symbol="+")
        self.bonus_attack = bonus_attack

    def apply_effect(self, unit: BaseUnit):
        unit.attack += self.bonus_attack
        self.is_used = True
        print(f"[Объект] {unit.name} установил {self.name}! Атака выросла на +{self.bonus_attack} (Теперь: {unit.attack}).")



class Medkit(NeutralObject):
    def __init__(self, heal_amount: int = 30):

        super().__init__(name="Армейская аптечка", symbol="♥")
        self.heal_amount = heal_amount

    def apply_effect(self, unit: BaseUnit):
        old_hp = unit.health

        unit.health = min(unit.max_health, unit.health + self.heal_amount)
        self.is_used = True

        print(f"[Объект] {unit.name} использовал аптечку: здоровье {old_hp} -> {unit.health} HP.")



class Landmine(NeutralObject):

    def __init__(self, damage: int = 25):

        super().__init__(name="Ржавая мина", symbol="*")
        self.damage = damage

    def apply_effect(self, unit: BaseUnit):

        unit.health -= self.damage
        self.is_used = True

        print(f"[Объект] БАБАХ! {unit.name} наступил на мину и потерял {self.damage} HP (Осталось: {unit.health} HP)!")



class ScrapCache(NeutralObject):

    def __init__(self, scrap_amount: int = 20):

        super().__init__(name="Тайник с ломом", symbol="$")
        self.scrap_amount = scrap_amount

    def apply_effect(self, unit: BaseUnit):
        
        self.is_used = True
        print(f"[Объект] {unit.name} вскрыл тайник и добыл {self.scrap_amount} ед. лома для Убежища!")