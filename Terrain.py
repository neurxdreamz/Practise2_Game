from abc import ABC, abstractmethod
from Units import BaseUnit, Robot


class BaseTerrain(ABC):
    def __init__(self, name: str, symbol: str, is_walkable: bool):
        self.name = name
        self.symbol = symbol
        self.is_walkable = is_walkable

    @abstractmethod
    def affect_unit(self, unit: BaseUnit):
        """Влияние ландшафта на юнита при попадании на клетку"""
        pass


class ScorchedAsphalt(BaseTerrain):
    def __init__(self):
        super().__init__(name="Прожженный асфальт", symbol=".", is_walkable=True)

    def affect_unit(self, unit: BaseUnit):
        pass


class ConcreteRuins(BaseTerrain):
    def __init__(self):
        super().__init__(name="Бетонные руины", symbol="^", is_walkable=False)

    def affect_unit(self, unit: BaseUnit):
        print(f"{unit.name} уперся в непроходимые бетонные завалы!")


class RadioactivePuddle(BaseTerrain):
    def __init__(self):
        super().__init__(name="Радиоактивная лужа", symbol="~", is_walkable=True)

    def affect_unit(self, unit: BaseUnit):
        if isinstance(unit, Robot):
            print(f"[Ландшафт] {unit.name} — робот, ему не страшна радиация!")
        else:
            damage = 10
            unit.health -= damage
            print(f"[Ландшафт] Радиация обжигает! {unit.name} теряет {damage} HP (Осталось: {unit.health} HP).")
        