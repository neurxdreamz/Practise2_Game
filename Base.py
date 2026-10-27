from Units import BaseUnit, Sniper, MachineGunner, Bruiser, Runner, AssaultDrone, RepairBot


class Base:
    def __init__(self, name: str, x: int, y: int, max_units: int = 5, symbol: str = "B", health: int = 500):
        self.name = name
        self.symbol = symbol
        self.x = x
        self.y = y
        self.health = health
        self.max_health = health
        self.max_units = max_units
        self.units = []

        # Ресурсы базы
        self.raider_scrap = 30
        self.mutant_biomass = 30
        self.robot_parts = 30

    def create_unit(self, unit_choice: int) -> BaseUnit | None:
        if len(self.units) >= self.max_units:
            print(f"[База] Достигнут лимит войск ({self.max_units})! Нельзя создать нового юнита.")
            return None

        catalog = {
            1: (Sniper, 10, "raider"),
            2: (MachineGunner, 15, "raider"),
            3: (Bruiser, 15, "mutant"),
            4: (Runner, 10, "mutant"),
            5: (AssaultDrone, 15, "robot"),
            6: (RepairBot, 10, "robot"),
        }

        if unit_choice not in catalog:
            print("[База] Неверный номер типа юнита!")
            return None

        unit_class, cost, res_type = catalog[unit_choice]

        if res_type == "raider" and self.raider_scrap >= cost:
            self.raider_scrap -= cost
        elif res_type == "mutant" and self.mutant_biomass >= cost:
            self.mutant_biomass -= cost
        elif res_type == "robot" and self.robot_parts >= cost:
            self.robot_parts -= cost
        else:
            print("[База] Недостаточно ресурсов для создания этого юнита!")
            return None

        new_unit = unit_class()
        self.units.append(new_unit)
        print(f"[База '{self.name}'] Создан новый юнит: {new_unit.name}! Всего войск: {len(self.units)}/{self.max_units}")
        return new_unit

    def on_unit_destroyed(self, unit: BaseUnit):
        if unit in self.units:
            self.units.remove(unit)
            print(f"[База '{self.name}' ОПОВЕЩЕНИЕ] Потерян боец {unit.name}! Осталось войск: {len(self.units)}/{self.max_units}")