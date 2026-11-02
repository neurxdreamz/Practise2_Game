import json
import os
from GameBoard import GameBoard
from Base import Base
from Units import Sniper, MachineGunner, Bruiser, Runner, AssaultDrone, RepairBot
from Terrain import ScorchedAsphalt, ConcreteRuins, RadioactivePuddle
from NeutralObjects import WeaponUpgrade, Medkit, Landmine, ScrapCache


UNIT_CLASSES = {
    "Sniper": Sniper,
    "MachineGunner": MachineGunner,
    "Bruiser": Bruiser,
    "Runner": Runner,
    "AssaultDrone": AssaultDrone,
    "RepairBot": RepairBot,
}

TERRAIN_CLASSES = {
    ".": ScorchedAsphalt,
    "^": ConcreteRuins,
    "~": RadioactivePuddle,
}


class SaveManager:
    DEFAULT_FILENAME = "savegame.json"

    @staticmethod
    def save_game(controller, filename: str = DEFAULT_FILENAME) -> bool:
        """Сериализует все объекты игры в словарь и сохраняет в JSON-файл"""
        try:
            data = {
                "turn": controller.turn,
                "board": {
                    "width": controller.board.width,
                    "height": controller.board.height,
                    "max_objects": controller.board.max_objects,
                    "terrain": [
                        [cell.symbol for cell in row]
                        for row in controller.board.terrain_grid
                    ],
                },
                "player_base": SaveManager._serialize_base(controller.base),
                "enemy_base": SaveManager._serialize_base(controller.enemy_base),
                "units": [
                    SaveManager._serialize_unit(u, controller.base)
                    for u in controller.board.units
                ],
                "neutral_objects": [
                    SaveManager._serialize_neutral(obj)
                    for obj in controller.board.neutral_objects
                ],
            }

            with open(filename, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)

            print(f"\n[JSON Сохранение] Игра успешно сохранена в файл '{filename}' (Ход {controller.turn})!")
            return True

        except Exception as e:
            print(f"\n[Ошибка сохранения JSON] Не удалось сохранить игру: {e}")
            return False

    @staticmethod
    def load_game(controller, filename: str = DEFAULT_FILENAME) -> bool:
        """Читает JSON-файл и восстанавливает все объекты на игровом поле"""
        if not os.path.exists(filename):
            print(f"\n[Ошибка загрузки] Файл сохранения '{filename}' не найден! Сначала сохраните игру (пункт 4).")
            return False

        try:
            with open(filename, "r", encoding="utf-8") as file:
                data = json.load(file)

            # 1. Восстанавливаем ход и размеры поля
            controller.turn = data["turn"]
            b_info = data["board"]
            new_board = GameBoard(
                width=b_info["width"],
                height=b_info["height"],
                max_objects=b_info["max_objects"],
            )

            # 2. Восстанавливаем сетку ландшафта
            for y in range(new_board.height):
                for x in range(new_board.width):
                    sym = b_info["terrain"][y][x]
                    terrain_cls = TERRAIN_CLASSES.get(sym, ScorchedAsphalt)
                    new_board.terrain_grid[y][x] = terrain_cls()

            # 3. Восстанавливаем обе базы
            controller.base = SaveManager._deserialize_base(data["player_base"])
            controller.enemy_base = SaveManager._deserialize_base(data["enemy_base"])
            new_board.add_base(controller.base)
            new_board.add_base(controller.enemy_base)

            # 4. Восстанавливаем нейтральные объекты
            for n_data in data["neutral_objects"]:
                obj = SaveManager._deserialize_neutral(n_data)
                if obj is not None:
                    obj.x = n_data["x"]
                    obj.y = n_data["y"]
                    obj.is_used = n_data["is_used"]
                    new_board.neutral_objects.append(obj)

            # 5. Восстанавливаем всех юнитов и привязываем их к своим базам
            for u_data in data["units"]:
                unit = SaveManager._deserialize_unit(u_data)
                if unit is not None:
                    new_board.units.append(unit)
                    if u_data["owner"] == "player":
                        controller.base.units.append(unit)
                    else:
                        controller.enemy_base.units.append(unit)

            controller.board = new_board
            print(f"\n[JSON Загрузка] Игра успешно загружена из файла '{filename}' (Восстановлен ход {controller.turn})!")
            return True

        except Exception as e:
            print(f"\n[Ошибка чтения JSON] Файл поврежден или имеет неверный формат: {e}")
            return False

    @staticmethod
    def _serialize_base(base: Base) -> dict:
        return {
            "name": base.name,
            "symbol": base.symbol,
            "x": base.x,
            "y": base.y,
            "health": base.health,
            "max_health": base.max_health,
            "max_units": base.max_units,
            "raider_scrap": base.raider_scrap,
            "mutant_biomass": base.mutant_biomass,
            "robot_parts": base.robot_parts,
        }

    @staticmethod
    def _deserialize_base(data: dict) -> Base:
        base = Base(
            name=data["name"],
            x=data["x"],
            y=data["y"],
            max_units=data["max_units"],
            symbol=data["symbol"],
            health=data["max_health"],
        )
        base.health = data["health"]
        base.raider_scrap = data["raider_scrap"]
        base.mutant_biomass = data["mutant_biomass"]
        base.robot_parts = data["robot_parts"]
        return base

    @staticmethod
    def _serialize_unit(unit, player_base: Base) -> dict:
        return {
            "class_name": unit.__class__.__name__,
            "name": unit.name,
            "symbol": unit.symbol,
            "health": unit.health,
            "max_health": unit.max_health,
            "armor": unit.armor,
            "attack": unit.attack,
            "move_range": unit.move_range,
            "x": unit.x,
            "y": unit.y,
            "owner": "player" if unit in player_base.units else "enemy",
        }

    @staticmethod
    def _deserialize_unit(data: dict):
        cls = UNIT_CLASSES.get(data["class_name"])
        if cls is None:
            return None
        unit = cls()
        unit.name = data["name"]
        unit.symbol = data["symbol"]
        unit.health = data["health"]
        unit.max_health = data["max_health"]
        unit.armor = data["armor"]
        unit.attack = data["attack"]
        unit.move_range = data["move_range"]
        unit.x = data["x"]
        unit.y = data["y"]
        return unit

    @staticmethod
    def _serialize_neutral(obj) -> dict:
        cls_name = obj.__class__.__name__
        value = 0
        if hasattr(obj, "bonus_attack"):
            value = obj.bonus_attack
        elif hasattr(obj, "heal_amount"):
            value = obj.heal_amount
        elif hasattr(obj, "damage"):
            value = obj.damage
        elif hasattr(obj, "scrap_amount"):
            value = obj.scrap_amount

        return {
            "class_name": cls_name,
            "x": obj.x,
            "y": obj.y,
            "is_used": obj.is_used,
            "value": value,
        }

    @staticmethod
    def _deserialize_neutral(data: dict):
        cls_name = data["class_name"]
        val = data["value"]
        if cls_name == "WeaponUpgrade":
            return WeaponUpgrade(bonus_attack=val)
        elif cls_name == "Medkit":
            return Medkit(heal_amount=val)
        elif cls_name == "Landmine":
            return Landmine(damage=val)
        elif cls_name == "ScrapCache":
            return ScrapCache(scrap_amount=val)
        return None


# Отдельная демонстрация для сдачи Задачи 4 (при запуске файла SaveManager.py напрямую)
if __name__ == "__main__":
    print("--- Демонстрация Задачи 4 (Вариант 7: Работа с JSON) ---")
    test_unit = Sniper()
    test_unit.x, test_unit.y = 5, 5
    test_base = Base(name="Тестовое Убежище", x=1, y=1)
    test_base.units.append(test_unit)

    unit_json_data = SaveManager._serialize_unit(test_unit, test_base)
    demo_file = "demo_variant7.json"

    with open(demo_file, "w", encoding="utf-8") as f:
        json.dump(unit_json_data, f, ensure_ascii=False, indent=4)
    print(f"1. Объект Снайпер сериализован и записан в '{demo_file}':")
    print(json.dumps(unit_json_data, ensure_ascii=False, indent=4))

    with open(demo_file, "r", encoding="utf-8") as f:
        loaded_data = json.load(f)
    restored_unit = SaveManager._deserialize_unit(loaded_data)
    print(f"\n2. Объект успешно восстановлен из JSON: {restored_unit.name} [{restored_unit.symbol}] на ({restored_unit.x}, {restored_unit.y}), Атака: {restored_unit.attack}")