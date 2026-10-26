from GameBoard import GameBoard
from Base import Base
from NeutralObjects import WeaponUpgrade, Medkit, Landmine, ScrapCache
from Units import Sniper, MachineGunner, AssaultDrone, Runner
from Terrain import RadioactivePuddle


class GameController:
    def __init__(self):
        self.board = None
        self.base = None
        self.turn = 1
        self.is_running = True
        self.init_new_game()

    def init_new_game(self):
        """Инициализация новой игры со стартовыми объектами"""
        self.turn = 1
        self.board = GameBoard(width=15, height=15, max_objects=10)
        self.base = Base(name="Убежище-13", x=1, y=1, max_units=6)
        self.board.add_base(self.base)

        # Размещаем нейтральные объекты на карте
        self.board.add_neutral_object(WeaponUpgrade(bonus_attack=20), x=3, y=2)
        self.board.add_neutral_object(Landmine(damage=35), x=5, y=4)
        self.board.add_neutral_object(Medkit(heal_amount=25), x=6, y=2)
        self.board.add_neutral_object(ScrapCache(scrap_amount=40), x=4, y=6)

        # Создаем стартового юнита базы (Снайпер)
        starter_unit = self.base.create_unit(1)
        if starter_unit:
            self.board.add_object(starter_unit, x=2, y=2)

        # Размещаем вражеского дикого мутанта на (4, 3) для демонстрации атаки
        enemy_mutant = Runner()
        enemy_mutant.name = "Дикий Бегун (Враг)"
        self.board.add_object(enemy_mutant, x=4, y=3)

    def _find_free_spawn_point(self) -> tuple[int, int] | None:
        """Ищет свободную клетку вокруг базы для размещения нового юнита"""
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                nx, ny = self.base.x + dx, self.base.y + dy
                if self.board._is_inside(nx, ny):
                    if (
                        self.board.terrain_grid[ny][nx].is_walkable
                        and self.board.get_unit_at(nx, ny) is None
                        and self.board.get_base_at(nx, ny) is None
                    ):
                        return nx, ny
        return None

    def run(self):
        """Главный игровой цикл"""
        while self.is_running:
            print(f"\n================ ХОД {self.turn} ================")
            print("Обозначения: B - База | . - Асфальт | ^ - Руины | ~ - Радиация")
            print("Предметы: + Улучшение оружия | * Мина | @ Аптечка | $ Тайник лома")
            self.board.display()

            print("\nГлавное меню:")
            print("1 - Управление базой")
            print("2 - Управление юнитом")
            print("3 - Загрузить игру")
            print("4 - Сохранить игру")
            print("5 - Закончить ход")
            print("6 - Новая игра")
            print("0 - Выход из игры")

            choice = input("Выбор: ").strip()

            if choice == "1":
                self.base_menu()
            elif choice == "2":
                self.unit_menu()
            elif choice == "3":
                print("[Система] Функция загрузки будет подключена в Задаче 4 (JSON).")
            elif choice == "4":
                print("[Система] Функция сохранения будет подключена в Задаче 4 (JSON).")
            elif choice == "5":
                self.end_turn()
            elif choice == "6":
                print("\n--- Запуск новой игры! ---")
                self.init_new_game()
            elif choice == "0":
                print("Выход из игры...")
                self.is_running = False
            else:
                print("Неверный ввод! Пожалуйста, выберите пункт от 0 до 6.")

    def base_menu(self):
        """Меню управления базой"""
        print("\n--- УПРАВЛЕНИЕ БАЗОЙ ---")
        print("1 - Состояние базы")
        print("2 - Состояние войска")
        print("3 - Создание юнита")
        print("4 - Особые умения базы")
        print("0 - Назад")

        action = input("Выбор действия: ").strip()

        if action == "1":
            total_res = self.base.raider_scrap + self.base.mutant_biomass + self.base.robot_parts
            print(f"\nБаза '{self.base.name}' | Прочность: {self.base.health}/{self.base.max_health} HP")
            print(f"Общие ресурсы: {total_res}")
            print("Из них:")
            print(f"  Ресурсы на рейдеров (припасы): {self.base.raider_scrap}")
            print(f"  Ресурсы на мутантов (биомасса): {self.base.mutant_biomass}")
            print(f"  Ресурсы на роботов (детали): {self.base.robot_parts}")

        elif action == "2":
            self.show_army_detailed()

        elif action == "3":
            total_res = self.base.raider_scrap + self.base.mutant_biomass + self.base.robot_parts
            print(f"\nОбщие ресурсы: {total_res}")
            print(f"  Припасы рейдеров: {self.base.raider_scrap} | Биомасса: {self.base.mutant_biomass} | Детали: {self.base.robot_parts}")
            print("\nДоступные типы юнитов:")
            print("1 - {S} Снайпер (10 припасов)")
            print("2 - {M} Пулеметчик (15 припасов)")
            print("3 - {G} Громила (15 биомассы)")
            print("4 - {R} Бегун (10 биомассы)")
            print("5 - {D} Штурмовой дрон (15 деталей)")
            print("6 - {H} Дрон-ремонтник (10 деталей)")

            unit_choice = input("Выбор типа юнита (1-6): ").strip()
            if unit_choice.isdigit():
                spawn_pos = self._find_free_spawn_point()
                if spawn_pos is None:
                    print("[Ошибка] Вокруг базы нет свободных клеток для размещения юнита!")
                else:
                    new_unit = self.base.create_unit(int(unit_choice))
                    if new_unit:
                        self.board.add_object(new_unit, spawn_pos[0], spawn_pos[1])
                        print(f"Юнит {new_unit.name} размещен на координатах {spawn_pos}!")
                        self.show_army_detailed()
            else:
                print("Ошибка: нужно ввести число от 1 до 6.")

        elif action == "4":
            print(f"\n[Особое умение базы] '{self.base.name}' включает генераторы защитного поля!")
            for u in self.base.units:
                u.armor += 5
            print("Броня всех активных союзных юнитов увеличена на +5!")

    def show_army_detailed(self):
        """Подробная сводка по типам и видам войск"""
        snipers = sum(1 for u in self.base.units if u.symbol == "S")
        gunners = sum(1 for u in self.base.units if u.symbol == "M")
        bruisers = sum(1 for u in self.base.units if u.symbol == "G")
        runners = sum(1 for u in self.base.units if u.symbol == "R")
        drones = sum(1 for u in self.base.units if u.symbol == "D")
        bots = sum(1 for u in self.base.units if u.symbol in ("H", "B"))

        print(f"\nЧисленность войска: {len(self.base.units)} единиц (Лимит: {self.base.max_units})")
        print("Из них:")
        print(f"  Рейдеры: {snipers + gunners} :: Снайперы: {snipers} | Пулеметчики: {gunners}")
        print(f"  Мутанты: {bruisers + runners} :: Громилы: {bruisers} | Бегуны: {runners}")
        print(f"  Роботы:  {drones + bots} :: Штурмовые дроны: {drones} | Дроны-ремонтники: {bots}")

    def unit_menu(self):
        """Меню управления юнитами"""
        if not self.base.units:
            print("\n[Войска] У вас пока нет активных юнитов! Создайте их на базе.")
            return

        print("\n--- ВЫБОР ЮНИТА ДЛЯ ПРИКАЗА ---")
        for idx, u in enumerate(self.base.units, 1):
            print(
                f"{idx} - {u.name} [{u.symbol}] на ({u.x}, {u.y}) | "
                f"HP: {u.health}/{u.max_health} | Броня: {u.armor} | Атака: {u.attack} | Дальность хода: {u.move_range}"
            )

        choice = input("Выберите номер юнита (или 0 для отмены): ").strip()
        if not choice.isdigit() or int(choice) == 0:
            return

        idx = int(choice) - 1
        if not (0 <= idx < len(self.base.units)):
            print("Неверный номер юнита!")
            return

        unit = self.base.units[idx]

        print(f"\nЮнит {unit.symbol} ({unit.name}) готов к приказу!")
        print("1 - Перемещение")
        print("2 - Использование способности")
        print("3 - Атаковать цель")
        print("4 - Оставить юнита в покое")

        cmd = input("Выбор действия: ").strip()

        if cmd == "1":
            print(f"Текущая позиция: ({unit.x}, {unit.y}). Максимальная дальность шага: {unit.move_range}")
            try:
                new_x = int(input("Введите новую координату X: ").strip())
                new_y = int(input("Введите новую координату Y: ").strip())

                distance = abs(new_x - unit.x) + abs(new_y - unit.y)
                if distance > unit.move_range:
                    print(f"[Отказ] Слишком далеко! Дистанция {distance} превышает дальность хода юнита ({unit.move_range}).")
                else:
                    self.board.move_unit(unit, new_x, new_y)
            except ValueError:
                print("Ошибка: координаты должны быть целыми числами!")

        elif cmd == "2":
            unit.special_ability()

        elif cmd == "3":
            self.attack_unit(unit)

        elif cmd == "4":
            print(f"{unit.name} остается на позиции ({unit.x}, {unit.y}) и держит оборону.")

        else:
            print("Неизвестная команда.")

    def attack_unit(self, attacker):
        """Логика атаки другой цели на карте"""
        # Влияние ландшафта: запрет атаки из радиоактивной лужи для стрелков
        current_terrain = self.board.terrain_grid[attacker.y][attacker.x]
        if isinstance(current_terrain, RadioactivePuddle) and isinstance(attacker, (Sniper, MachineGunner)):
            print(f"[Ландшафт] {attacker.name} находится в радиоактивной луже! Помехи и испарения блокируют прицельную стрельбу!")
            return

        # Определяем дальность атаки (стрелки бьют на 4 клетки, ближний бой — на 2)
        attack_range = 4 if isinstance(attacker, (Sniper, MachineGunner, AssaultDrone)) else 2

        # Показываем список всех остальных юнитов на поле
        targets = [u for u in self.board.units if u != attacker]
        if not targets:
            print("[Бой] На карте нет других целей для атаки!")
            return

        print(f"\nДальность атаки {attacker.name}: {attack_range} кл. Доступные цели на карте:")
        for t in targets:
            dist = abs(t.x - attacker.x) + abs(t.y - attacker.y)
            status = "В зоне поражения" if dist <= attack_range else "Далеко"
            print(f"  -> {t.name} [{t.symbol}] на координатах ({t.x}, {t.y}) | HP: {t.health} | Броня: {t.armor} ({status}, дистанция: {dist})")

        try:
            tx = int(input("Введите координату X цели: ").strip())
            ty = int(input("Введите координату Y цели: ").strip())
        except ValueError:
            print("Ошибка: координаты должны быть целыми числами!")
            return

        target = self.board.get_unit_at(tx, ty)
        if target is None:
            print(f"[Промах] На клетке ({tx}, {ty}) никого нет!")
            return

        if target == attacker:
            print("Юнит не может атаковать сам себя!")
            return

        distance = abs(tx - attacker.x) + abs(ty - attacker.y)
        if distance > attack_range:
            print(f"[Отказ] Цель слишком далеко! Дистанция {distance} превышает дальность атаки ({attack_range}).")
            return

        # Расчет урона с учетом брони цели
        mitigated = target.armor // 2
        damage = max(5, attacker.attack - mitigated)
        target.health -= damage

        print(f"\n[БОЙ] {attacker.name} атакует {target.name} на ({tx}, {ty})!")
        print(f"Нанесено {damage} ед. урона (Броня поглотила {mitigated}). У цели осталось HP: {max(0, target.health)}/{target.max_health}")

        if target.health <= 0:
            print(f"[УНИЧТОЖЕНИЕ] {target.name} повержен в бою!")
            self.board.remove_object(target)

    def end_turn(self):
        """Завершение хода и накопление ресурсов"""
        self.turn += 1
        self.base.raider_scrap += 5
        self.base.mutant_biomass += 5
        self.base.robot_parts += 5
        print(f"\n--- Ход завершен! Наступает ход {self.turn}. База выработала +5 всех видов ресурсов. ---")