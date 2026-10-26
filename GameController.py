from GameBoard import GameBoard
from Base import Base
from NeutralObjects import WeaponUpgrade, Medkit, Landmine, ScrapCache
from Units import Sniper, MachineGunner, AssaultDrone
from Terrain import RadioactivePuddle


class GameController:
    def __init__(self):
        self.board = None
        self.base = None
        self.enemy_base = None
        self.turn = 1
        self.is_running = True
        self.init_new_game()

    def init_new_game(self):
        """Инициализация новой игры с двумя базами"""
        self.turn = 1
        self.board = GameBoard(width=15, height=15, max_objects=15)

        # 1. База игрока (символ B) в левом верхнем углу
        self.base = Base(name="Убежище-13", x=1, y=1, max_units=6, symbol="B", health=100)
        self.board.add_base(self.base)

        # 2. Вражеская база (символ C) в правом нижнем углу
        self.enemy_base = Base(name="Аванпост Мутантов", x=13, y=13, max_units=6, symbol="C", health=100)
        self.board.add_base(self.enemy_base)

        # Размещаем нейтральные объекты на карте
        self.board.add_neutral_object(WeaponUpgrade(bonus_attack=20), x=3, y=2)
        self.board.add_neutral_object(Landmine(damage=35), x=5, y=4)
        self.board.add_neutral_object(Medkit(heal_amount=25), x=6, y=2)
        self.board.add_neutral_object(ScrapCache(scrap_amount=40), x=4, y=6)

        # Создаем стартового юнита игрока (Снайпер)
        starter_unit = self.base.create_unit(1)
        if starter_unit:
            self.board.add_object(starter_unit, x=2, y=2)

        # Создаем вражеских защитников от базы C
        enemy_runner = self.enemy_base.create_unit(4)  # Бегун вблизи игрока для теста боя
        if enemy_runner:
            enemy_runner.name = "Бегун Аванпоста"
            self.board.add_object(enemy_runner, x=4, y=3)

        enemy_guard = self.enemy_base.create_unit(3)   # Громила у вражеской базы
        if enemy_guard:
            enemy_guard.name = "Страж Аванпоста"
            self.board.add_object(enemy_guard, x=12, y=12)

    def _find_free_spawn_point(self, target_base: Base) -> tuple[int, int] | None:
        """Ищет свободную клетку вокруг указанной базы"""
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                nx, ny = target_base.x + dx, target_base.y + dy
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
            print(f"Ваша база [B]: {self.base.health} HP | Вражеская база [C]: {self.enemy_base.health} HP")
            print("Ландшафт: . Асфальт | ^ Руины | ~ Радиация")
            print("Предметы: + Оружие | * Мина | @ Аптечка | $ Тайник лома")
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
            print(f"\nВаша База '{self.base.name}' [B] на ({self.base.x}, {self.base.y}) | Прочность: {self.base.health}/{self.base.max_health} HP")
            print(f"Вражеская База '{self.enemy_base.name}' [C] на ({self.enemy_base.x}, {self.enemy_base.y}) | Прочность: {self.enemy_base.health}/{self.enemy_base.max_health} HP")
            print(f"\nОбщие ресурсы вашей базы: {total_res}")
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
                spawn_pos = self._find_free_spawn_point(self.base)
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
            print("Броня всех ваших активных юнитов увеличена на +5!")

    def show_army_detailed(self):
        """Подробная сводка по типам и видам войск игрока"""
        snipers = sum(1 for u in self.base.units if u.symbol == "S")
        gunners = sum(1 for u in self.base.units if u.symbol == "M")
        bruisers = sum(1 for u in self.base.units if u.symbol == "G")
        runners = sum(1 for u in self.base.units if u.symbol == "R")
        drones = sum(1 for u in self.base.units if u.symbol == "D")
        bots = sum(1 for u in self.base.units if u.symbol in ("H", "B"))

        print(f"\nЧисленность вашего войска: {len(self.base.units)} единиц (Лимит: {self.base.max_units})")
        print("Из них:")
        print(f"  Рейдеры: {snipers + gunners} :: Снайперы: {snipers} | Пулеметчики: {gunners}")
        print(f"  Мутанты: {bruisers + runners} :: Громилы: {bruisers} | Бегуны: {runners}")
        print(f"  Роботы:  {drones + bots} :: Штурмовые дроны: {drones} | Дроны-ремонтники: {bots}")

    def unit_menu(self):
        """Меню управления юнитами игрока"""
        if not self.base.units:
            print("\n[Войска] У вас нет активных юнитов! Создайте их в меню базы.")
            return

        print("\n--- ВЫБОР ВАШЕГО ЮНИТА ДЛЯ ПРИКАЗА ---")
        for idx, u in enumerate(self.base.units, 1):
            print(
                f"{idx} - {u.name} [{u.symbol}] на ({u.x}, {u.y}) | "
                f"HP: {u.health}/{u.max_health} | Броня: {u.armor} | Атака: {u.attack} | Ход: {u.move_range}"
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
        print("3 - Атаковать цель (врага или базу)")
        print("4 - Оставить юнита в покое")

        cmd = input("Выбор действия: ").strip()

        if cmd == "1":
            print(f"Текущая позиция: ({unit.x}, {unit.y}). Максимальная дальность шага: {unit.move_range}")
            try:
                new_x = int(input("Введите новую координату X: ").strip())
                new_y = int(input("Введите новую координату Y: ").strip())

                # Проверяем, не пытается ли юнит встать прямо на здание базы
                if self.board.get_base_at(new_x, new_y) is not None:
                    print("[Отказ] Нельзя встать на клетку, занятую зданием базы!")
                    return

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
            self.attack_target(unit)

        elif cmd == "4":
            print(f"{unit.name} остается на позиции ({unit.x}, {unit.y}) и держит оборону.")

        else:
            print("Неизвестная команда.")

    def attack_target(self, attacker):
        """Логика атаки вражеских юнитов и вражеской базы"""
        # Влияние ландшафта: запрет стрельбы из радиоактивной лужи
        current_terrain = self.board.terrain_grid[attacker.y][attacker.x]
        if isinstance(current_terrain, RadioactivePuddle) and isinstance(attacker, (Sniper, MachineGunner)):
            print(f"[Ландшафт] {attacker.name} находится в радиоактивной луже! Испарения блокируют стрельбу!")
            return

        attack_range = 4 if isinstance(attacker, (Sniper, MachineGunner, AssaultDrone)) else 2

        # Список вражеских юнитов (те, кто не принадлежит нашей базе)
        enemy_units = [u for u in self.board.units if u not in self.base.units]

        print(f"\nДальность атаки {attacker.name}: {attack_range} кл. Доступные вражеские цели:")
        for t in enemy_units:
            dist = abs(t.x - attacker.x) + abs(t.y - attacker.y)
            status = "В зоне поражения" if dist <= attack_range else "Далеко"
            print(f"  [Юнит] {t.name} [{t.symbol}] на ({t.x}, {t.y}) | HP: {t.health} | Броня: {t.armor} ({status}, дист: {dist})")

        # Отображаем вражескую базу как цель
        if self.enemy_base and self.enemy_base.health > 0:
            base_dist = abs(self.enemy_base.x - attacker.x) + abs(self.enemy_base.y - attacker.y)
            base_status = "В зоне поражения" if base_dist <= attack_range else "Далеко"
            print(
                f"  [База] {self.enemy_base.name} [{self.enemy_base.symbol}] на ({self.enemy_base.x}, {self.enemy_base.y}) | "
                f"HP: {self.enemy_base.health}/{self.enemy_base.max_health} ({base_status}, дист: {base_dist})"
            )

        try:
            tx = int(input("\nВведите координату X цели: ").strip())
            ty = int(input("Введите координату Y цели: ").strip())
        except ValueError:
            print("Ошибка: координаты должны быть целыми числами!")
            return

        distance = abs(tx - attacker.x) + abs(ty - attacker.y)

        # 1. Проверяем, не пытается ли юнит атаковать СВОЮ базу
        target_base = self.board.get_base_at(tx, ty)
        if target_base is not None:
            if target_base == self.base:
                print(f"[Отказ] Вы не можете атаковать собственную базу '{self.base.name}'!")
                return

            if distance > attack_range:
                print(f"[Отказ] Вражеская база слишком далеко! Дистанция {distance} (макс: {attack_range}).")
                return

            # Наносим урон вражеской базе
            target_base.health -= attacker.attack
            print(f"\n[ШТУРМ БАЗЫ] {attacker.name} наносит удар по базе '{target_base.name}' на ({tx}, {ty})!")
            print(f"Нанесено {attacker.attack} урона! Прочность базы врага: {max(0, target_base.health)}/{target_base.max_health} HP.")

            if target_base.health <= 0:
                print("\n========================================================")
                print(f" ПОБЕДА! Вражеская база '{target_base.name}' полностью разрушена!")
                print(" Вы установили контроль над Пустошью! Игра окончена.")
                print("========================================================")
                self.board.bases.remove(target_base)
                self.is_running = False
            return

        # 2. Проверяем атаку по юниту
        target_unit = self.board.get_unit_at(tx, ty)
        if target_unit is None:
            print(f"[Промах] На клетке ({tx}, {ty}) нет ни врагов, ни вражеской базы!")
            return

        if target_unit in self.base.units:
            print(f"[Отказ] {target_unit.name} — ваш союзник! Атаковать своих бойцов нельзя.")
            return

        if distance > attack_range:
            print(f"[Отказ] Цель слишком далеко! Дистанция {distance} превышает дальность атаки ({attack_range}).")
            return

        mitigated = target_unit.armor // 2
        damage = max(5, attacker.attack - mitigated)
        target_unit.health -= damage

        print(f"\n[БОЙ] {attacker.name} атакует врага {target_unit.name} на ({tx}, {ty})!")
        print(f"Нанесено {damage} ед. урона (Броня поглотила {mitigated}). У цели осталось HP: {max(0, target_unit.health)}/{target_unit.max_health}")

        if target_unit.health <= 0:
            print(f"[УНИЧТОЖЕНИЕ] Вражеский боец {target_unit.name} ликвидирован!")
            self.board.remove_object(target_unit)

    def end_turn(self):
        """Завершение хода и накопление ресурсов"""
        self.turn += 1
        self.base.raider_scrap += 5
        self.base.mutant_biomass += 5
        self.base.robot_parts += 5
        print(f"\n--- Ход завершен! Наступает ход {self.turn}. База выработала +5 всех видов ресурсов. ---")