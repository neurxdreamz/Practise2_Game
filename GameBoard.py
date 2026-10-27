import copy
import random
from Units import BaseUnit
from Terrain import ScorchedAsphalt, ConcreteRuins, RadioactivePuddle
from NeutralObjects import NeutralObject, WeaponUpgrade, Medkit, Landmine, ScrapCache
from Base import Base


class GameBoard:
    def __init__(self, width: int, height: int, max_objects: int):
        self.width = width
        self.height = height
        self.max_objects = max_objects
        self.units = []
        self.neutral_objects = []
        self.bases = []

      
        self.terrain_grid = [[ScorchedAsphalt() for _ in range(width)] for _ in range(height)]
        self._generate_terrain()

    def _generate_terrain(self):
        """Заполняет карту случайным ландшафтом (руины и радиация)"""
        random.seed(42)  
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                chance = random.random()
                if chance < 0.12:
                    self.terrain_grid[y][x] = ConcreteRuins()
                elif chance < 0.25:
                    self.terrain_grid[y][x] = RadioactivePuddle()
                else:
                    self.terrain_grid[y][x] = ScorchedAsphalt()

    def _is_inside(self, x: int, y: int) -> bool:
        return 0 < x < self.width - 1 and 0 < y < self.height - 1

    def get_unit_at(self, x: int, y: int) -> BaseUnit | None:
        for u in self.units:
            if u.x == x and u.y == y:
                return u
        return None

    def get_neutral_at(self, x: int, y: int) -> NeutralObject | None:
        for obj in self.neutral_objects:
            if obj.x == x and obj.y == y and not obj.is_used:
                return obj
        return None

    def get_base_at(self, x: int, y: int) -> Base | None:
        for b in self.bases:
            if b.x == x and b.y == y:
                return b
        return None

    def add_base(self, base: Base) -> bool:
        if not self._is_inside(base.x, base.y):
            print("Ошибка: База должна быть внутри границ поля!")
            return False
        # Под базой всегда расчищаем асфальт
        self.terrain_grid[base.y][base.x] = ScorchedAsphalt()
        self.bases.append(base)
        return True

    def add_neutral_object(self, obj: NeutralObject, x: int, y: int) -> bool:
        if not self._is_inside(x, y):
            return False
        self.terrain_grid[y][x] = ScorchedAsphalt()
        obj.x, obj.y = x, y
        self.neutral_objects.append(obj)
        return True

    def add_object(self, unit: BaseUnit, x: int, y: int) -> bool:
        if len(self.units) >= self.max_objects:
            print("Ошибка: Превышен лимит объектов на поле!")
            return False

        if not self._is_inside(x, y):
            print("Ошибка: Нельзя ставить объекты на границу или за пределы поля!")
            return False

        if not self.terrain_grid[y][x].is_walkable:

            self.terrain_grid[y][x] = ScorchedAsphalt()

        if self.get_unit_at(x, y) is not None:
            print(f"Ошибка: Клетка ({x}, {y}) уже занята другим юнитом!")
            return False

        unit.x = x
        unit.y = y
        self.units.append(unit)
        return True

    def remove_object(self, unit: BaseUnit):
        if unit in self.units:
            self.units.remove(unit)
            unit.x, unit.y = -1, -1

            for base in self.bases:
                if unit in base.units:
                    base.on_unit_destroyed(unit)

    def move_unit(self, unit: BaseUnit, new_x: int, new_y: int) -> bool:
        if unit not in self.units:
            print("Этого юнита нет на поле!")
            return False

        if not self._is_inside(new_x, new_y):
            print("Нельзя выйти за границы карты!")
            return False

        target_terrain = self.terrain_grid[new_y][new_x]
        if not target_terrain.is_walkable:
            target_terrain.affect_unit(unit)
            return False

        if self.get_unit_at(new_x, new_y) is not None:
            print(f"Клетка ({new_x}, {new_y}) занята другим бойцом!")
            return False

        # 1. Перемещаем юнита
        unit.move(new_x, new_y)

        # 2. Эффект ландшафта на новой клетке
        target_terrain.affect_unit(unit)

        # 3. Взаимодействие с нейтральным объектом через ПЕРЕГРУЗКУ ОПЕРАЦИЙ
        neutral = self.get_neutral_at(new_x, new_y)
        if neutral is not None:
            if isinstance(neutral, (WeaponUpgrade, Medkit)):
                unit = unit + neutral  # Перегрузка +
            elif isinstance(neutral, Landmine):
                unit = unit - neutral  # Перегрузка -
            elif isinstance(neutral, ScrapCache):
                scrap_gained = unit * neutral  # Перегрузка *
                if self.bases:
                    self.bases[0].raider_scrap += scrap_gained

        if unit.health <= 0:
            print(f"[ГИБЕЛЬ] {unit.name} погиб на клетке ({new_x}, {new_y})!")
            self.remove_object(unit)

        return True

    def copy_board(self):
        return copy.deepcopy(self)

    def display(self):
        GREEN = "\033[92m"
        RED = "\033[91m"
        RESET = "\033[0m"

        for y in range(self.height):
            row_symbols = []
            for x in range(self.width):
                if x == 0 or x == self.width - 1 or y == 0 or y == self.height - 1:
                    row_symbols.append("X")
                    continue

                unit = self.get_unit_at(x, y)
                base = self.get_base_at(x, y)
                neutral = self.get_neutral_at(x, y)

                if unit is not None:
                    is_player_unit = False
                    if self.bases and len(self.bases) > 0 and unit in self.bases[0].units:
                        is_player_unit = True

                    if is_player_unit:
                        row_symbols.append(f"{GREEN}{unit.symbol}{RESET}")
                    else:
                        row_symbols.append(f"{RED}{unit.symbol}{RESET}")

                elif base is not None:
                    if self.bases and base == self.bases[0]:
                        row_symbols.append(f"{GREEN}{base.symbol}{RESET}")
                    else:
                        row_symbols.append(f"{RED}{base.symbol}{RESET}")

                elif neutral is not None:
                    row_symbols.append(neutral.symbol)
                else:
                    row_symbols.append(self.terrain_grid[y][x].symbol)

            print(" ".join(row_symbols))