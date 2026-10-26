from GameBoard import GameBoard
from Base import Base
from NeutralObjects import WeaponUpgrade, Medkit, Landmine, ScrapCache

if __name__ == "__main__":
    # 1. Создаем поле 15x15
    wasteland = GameBoard(width=15, height=15, max_objects=10)

    # 2. Размещаем Базу (Убежище) в координатах (1, 1)
    shelter = Base(name="Убежище-13", x=1, y=1, max_units=5)
    wasteland.add_base(shelter)

    # 3. Размещаем 4 типа нейтральных объектов на карте
    wasteland.add_neutral_object(WeaponUpgrade(bonus_attack=20), x=3, y=2)  # '+' Модуль оружия
    wasteland.add_neutral_object(Landmine(damage=35), x=4, y=2)             # '*' Мина
    wasteland.add_neutral_object(Medkit(heal_amount=25), x=5, y=2)          # '@' Аптечка
    wasteland.add_neutral_object(ScrapCache(scrap_amount=50), x=6, y=2)     # '$' Тайник с ломом

    # 4. Нанимаем юнитов через Базу и ставим их на карту
    print("--- Создание войск на Базе ---")
    sniper = shelter.create_unit(1)       # 1 - Снайпер
    bruiser = shelter.create_unit(3)      # 3 - Громила
    drone = shelter.create_unit(5)        # 5 - Штурмовой дрон

    wasteland.add_object(sniper, x=2, y=2)
    wasteland.add_object(bruiser, x=2, y=5)
    wasteland.add_object(drone, x=8, y=8)

    shelter.show_status()

    print("--- Карта Пустоши (Задача 2) ---")
    print("Обозначения: B - База | . - Асфальт | ^ - Руины | ~ - Радиация")
    print("Предметы: + Улучшение оружия | * Мина | @ Аптечка | $ Тайник лома\n")
    wasteland.display()

    # 5. Демонстрируем взаимодействие Снайпера с объектами (перегрузка операторов)
    print("\n--- Снайпер идет по полосе препятствий ---")
    wasteland.move_unit(sniper, 3, 2)  # Подбирает улучшение оружия (+)
    wasteland.move_unit(sniper, 4, 2)  # Наступает на мину (-)
    wasteland.move_unit(sniper, 5, 2)  # Лечится аптечкой (+)
    wasteland.move_unit(sniper, 6, 2)  # Собирает тайник с ломом (*)

    print("\n--- Карта после похода Снайпера ---")
    wasteland.display()

    # Проверяем обновленный статус базы и параметров Снайпера
    shelter.show_status()