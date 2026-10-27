from GameBoard import GameBoard
from Base import Base
from NeutralObjects import WeaponUpgrade, Medkit, Landmine, ScrapCache
from Units import Sniper, MachineGunner, AssaultDrone, Runner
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

        # 1. База игрока (символ B, зеленая) в левом верхнем углу
        self.base = Base(name="Убежище-13", x=1, y=1, max_units=6, symbol="B", health=100)
        self.board.add_base(self.base)

        # 2. Вражеская база (символ C, красная) в правом нижнем углу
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
        enemy_runner = self.enemy_base.create_unit(4)
        if enemy_runner:
            enemy_runner.name = "Бегун Аванпоста"
            self.board.add_object(enemy_runner, x=5, y=3)

        enemy_guard = self.enemy_base.create_unit(3)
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
        """Главный игровой цикл (1 активное действие = 1 ход)"""
        while self.is_running:
            print(f"\n================ ХОД {self.turn} (ВАШ ХОД: 1 действие) ================")
            print(f"Ваша база [B]: {self.base.health} HP | Вражеская база [C]: {self.enemy_base.health} HP")
            print("Ландшафт: . Асфальт | ^ Руины | ~ Радиация")
            print("Предметы: + Оружие | * Мина | @ Аптечка | $ Тайник лома")
            self.board.display()

            print("\nГлавное меню:")
            print("1 - Управление базой")
            print("2 - Управление юнитом")
            print("3 - Загрузить игру")
            print("4 - Сохранить игру")
            print("5 - Пропустить / Закончить ход")
            print("6 - Новая игра")
            print("0 - Выход из игры")

            choice = input("Выбор: ").strip()

            if choice == "1":
                action_taken = self.base_menu()
                if action_taken and self.is_running:
                    self.end_turn()

            elif choice == "2":
                action_taken = self.unit_menu()
                if action_taken and self.is_running:
                    self.end_turn()

            elif choice == "3":
                print("[Система] Функция загрузки будет подключена в Задаче 4 (JSON).")
            elif choice == "4":
                print("[Система] Функция сохранения будет подключена в Задаче 4 (JSON).")
            elif choice == "5":
                print("[Ход] Вы решили пропустить ход.")
                self.end_turn()
            elif choice == "6":
                print("\n--- Запуск новой игры! ---")
                self.init_new_game()
            elif choice == "0":
                print("Выход из игры...")
                self.is_running = False
            else:
                print("Неверный ввод! Пожалуйста, выберите пункт от 0 до 6.")

    def base_menu(self) -> bool:
        """
        Меню управления базой.
        Возвращает True, если было совершено активное действие (тратит ход).
        """
        print("\n--- УПРАВЛЕНИЕ БАЗОЙ ---")
        print("1 - Состояние базы (не тратит ход)")
        print("2 - Состояние войска (не тратит ход)")
        print("3 - Создание юнита (ТРАТИТ ХОД)")
        print("4 - Особые умения базы (ТРАТИТ ХОД)")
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
            return False  # Просмотр информации не тратит ход

        elif action == "2":
            self.show_army_detailed()
            return False  # Просмотр информации не тратит ход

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

            unit_choice = input("Выбор типа юнита (1-6, 0 - отмена): ").strip()
            if unit_choice.isdigit() and 1 <= int(unit_choice) <= 6:
                spawn_pos = self._find_free_spawn_point(self.base)
                if spawn_pos is None:
                    print("[Ошибка] Вокруг базы нет свободных клеток для размещения юнита!")
                    return False

                new_unit = self.base.create_unit(int(unit_choice))
                if new_unit:
                    self.board.add_object(new_unit, spawn_pos[0], spawn_pos[1])
                    print(f"Юнит {new_unit.name} размещен на координатах {spawn_pos}!")
                    self.show_army_detailed()
                    return True  # Успешное создание юнита тратит ход!
            return False

        elif action == "4":
            print(f"\n[Особое умение базы] '{self.base.name}' включает генераторы защитного поля!")
            for u in self.base.units:
                u.armor += 5
            print("Броня всех ваших активных юнитов увеличена на +5!")
            return True  # Использование умения базы тратит ход!

        return False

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

    def unit_menu(self) -> bool:
        """
        Меню управления юнитами игрока.
        Возвращает True, если юнит совершил действие (тратит ход).
        """
        if not self.base.units:
            print("\n[Войска] У вас нет активных юнитов! Создайте их в меню базы.")
            return False

        print("\n--- ВЫБОР ВАШЕГО ЮНИТА ДЛЯ ПРИКАЗА ---")
        for idx, u in enumerate(self.base.units, 1):
            print(
                f"{idx} - {u.name} [{u.symbol}] на ({u.x}, {u.y}) | "
                f"HP: {u.health}/{u.max_health} | Броня: {u.armor} | Атака: {u.attack} | Ход: {u.move_range}"
            )

        choice = input("Выберите номер юнита (или 0 для отмены): ").strip()
        if not choice.isdigit() or int(choice) == 0:
            return False

        idx = int(choice) - 1
        if not (0 <= idx < len(self.base.units)):
            print("Неверный номер юнита!")
            return False

        unit = self.base.units[idx]

        print(f"\nЮнит {unit.symbol} ({unit.name}) готов к приказу! (Выполнение приказа завершит ваш ход)")
        print("1 - Перемещение")
        print("2 - Использование способности")
        print("3 - Атаковать цель (врага или базу)")
        print("4 - Оставить юнита в покое (пропуск хода)")
        print("0 - Отмена")

        cmd = input("Выбор действия: ").strip()

        if cmd == "1":
            print(f"Текущая позиция: ({unit.x}, {unit.y}). Максимальная дальность шага: {unit.move_range}")
            try:
                new_x = int(input("Введите новую координату X: ").strip())
                new_y = int(input("Введите новую координату Y: ").strip())

                if self.board.get_base_at(new_x, new_y) is not None:
                    print("[Отказ] Нельзя встать на клетку, занятую зданием базы!")
                    return False

                distance = abs(new_x - unit.x) + abs(new_y - unit.y)
                if distance == 0:
                    print("[Отказ] Юнит уже находится на этой клетке!")
                    return False
                if distance > unit.move_range:
                    print(f"[Отказ] Слишком далеко! Дистанция {distance} превышает дальность хода юнита ({unit.move_range}).")
                    return False

                # Если перемещение прошло успешно — ход завершается
                return self.board.move_unit(unit, new_x, new_y)
            except ValueError:
                print("Ошибка: координаты должны быть целыми числами!")
                return False

        elif cmd == "2":
            unit.special_ability()
            return True

        elif cmd == "3":
            return self.attack_target(unit)

        elif cmd == "4":
            print(f"{unit.name} остается на позиции ({unit.x}, {unit.y}) и держит оборону.")
            return True

        return False

    def attack_target(self, attacker) -> bool:
        """
        Логика атаки вражеских юнитов и вражеской базы.
        Возвращает True, если атака состоялась (тратит ход).
        """
        current_terrain = self.board.terrain_grid[attacker.y][attacker.x]
        if isinstance(current_terrain, RadioactivePuddle) and isinstance(attacker, (Sniper, MachineGunner)):
            print(f"[Ландшафт] {attacker.name} находится в радиоактивной луже! Испарения блокируют стрельбу!")
            return False

        attack_range = 4 if isinstance(attacker, (Sniper, MachineGunner, AssaultDrone)) else 2
        enemy_units = [u for u in self.board.units if u not in self.base.units]

        print(f"\nДальность атаки {attacker.name}: {attack_range} кл. Доступные вражеские цели:")
        for t in enemy_units:
            dist = abs(t.x - attacker.x) + abs(t.y - attacker.y)
            status = "В зоне поражения" if dist <= attack_range else "Далеко"
            print(f"  [Юнит] {t.name} [{t.symbol}] на ({t.x}, {t.y}) | HP: {t.health} | Броня: {t.armor} ({status}, дист: {dist})")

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
            return False

        distance = abs(tx - attacker.x) + abs(ty - attacker.y)

        # 1. Проверка атаки по базе
        target_base = self.board.get_base_at(tx, ty)
        if target_base is not None:
            if target_base == self.base:
                print(f"[Отказ] Вы не можете атаковать собственную базу '{self.base.name}'!")
                return False

            if distance > attack_range:
                print(f"[Отказ] Вражеская база слишком далеко! Дистанция {distance} (макс: {attack_range}).")
                return False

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
            return True

        # 2. Проверка атаки по юниту
        target_unit = self.board.get_unit_at(tx, ty)
        if target_unit is None:
            print(f"[Промах] На клетке ({tx}, {ty}) нет ни врагов, ни вражеской базы!")
            return False

        if target_unit in self.base.units:
            print(f"[Отказ] {target_unit.name} — ваш союзник! Атаковать своих бойцов нельзя.")
            return False

        if distance > attack_range:
            print(f"[Отказ] Цель слишком далеко! Дистанция {distance} превышает дальность атаки ({attack_range}).")
            return False

        mitigated = target_unit.armor // 2
        damage = max(5, attacker.attack - mitigated)
        target_unit.health -= damage

        print(f"\n[БОЙ] {attacker.name} атакует врага {target_unit.name} на ({tx}, {ty})!")
        print(f"Нанесено {damage} ед. урона (Броня поглотила {mitigated}). У цели осталось HP: {max(0, target_unit.health)}/{target_unit.max_health}")

        if target_unit.health <= 0:
            print(f"[УНИЧТОЖЕНИЕ] Вражеский боец {target_unit.name} ликвидирован!")
            self.board.remove_object(target_unit)

        return True

    def enemy_turn(self):
        """Ход ИИ: ровно 1 действие за ход (либо спавн юнита, либо ход/атака одним бойцом)"""
        print("\n>>> ХОД ПРОТИВНИКА (ИИ выбирает 1 действие) <<<")

        self.enemy_base.mutant_biomass += 5
        enemy_units_list = [u for u in self.board.units if u not in self.base.units]

        # Вариант действия 1: Если у ИИ меньше 2 юнитов и хватает ресурсов, он строит нового бойца
        if len(enemy_units_list) < 2 and len(self.enemy_base.units) < self.enemy_base.max_units and self.enemy_base.mutant_biomass >= 15:
            spawn_pos = self._find_free_spawn_point(self.enemy_base)
            if spawn_pos:
                self.enemy_base.mutant_biomass -= 15
                new_enemy = Runner()
                new_enemy.name = "Патрульный Мутант"
                self.enemy_base.units.append(new_enemy)
                self.board.add_object(new_enemy, spawn_pos[0], spawn_pos[1])
                print(f"[ИИ Действие] Вражеская база создала бойца '{new_enemy.name}' на координатах {spawn_pos}!")
                return

        if not enemy_units_list:
            print("[ИИ Действие] У противника нет активных бойцов, база копит ресурсы.")
            return

        # Вариант действия 2: ИИ выбирает одного активного юнита (ближайшего к целям игрока)
        targets = self.base.units + [self.base]

        def min_dist_to_player(e_unit):
            return min(abs(t.x - e_unit.x) + abs(t.y - e_unit.y) for t in targets)

        active_enemy = min(enemy_units_list, key=min_dist_to_player)
        closest_target = min(targets, key=lambda t: abs(t.x - active_enemy.x) + abs(t.y - active_enemy.y))
        dist = abs(closest_target.x - active_enemy.x) + abs(closest_target.y - active_enemy.y)

        attack_range = 2
        if dist <= attack_range:
            # ИИ атакует!
            target_name = closest_target.name if hasattr(closest_target, "name") else "Ваша База [B]"
            armor_val = closest_target.armor if hasattr(closest_target, "armor") else 0
            damage = max(5, active_enemy.attack - (armor_val // 2))
            closest_target.health -= damage

            print(f"[ИИ АТАКА] {active_enemy.name} на ({active_enemy.x}, {active_enemy.y}) атакует '{target_name}' на ({closest_target.x}, {closest_target.y})!")
            print(f"Нанесено {damage} ед. урона. У цели осталось HP: {max(0, closest_target.health)}")

            if closest_target in self.base.units and closest_target.health <= 0:
                print(f"[ПОТЕРЯ] Ваш боец {closest_target.name} погиб!")
                self.board.remove_object(closest_target)
            elif closest_target == self.base and self.base.health <= 0:
                print("\n========================================================")
                print(" ПОРАЖЕНИЕ! Ваша база 'Убежище-13' была разрушена врагами!")
                print("========================================================")
                self.is_running = False
        else:
            # ИИ делает шаг к цели
            dx = 1 if closest_target.x > active_enemy.x else (-1 if closest_target.x < active_enemy.x else 0)
            dy = 1 if closest_target.y > active_enemy.y else (-1 if closest_target.y < active_enemy.y else 0)

            # Пробуем пойти по диагонали/прямой или обходим препятствие
            candidates = [(active_enemy.x + dx, active_enemy.y + dy), (active_enemy.x + dx, active_enemy.y), (active_enemy.x, active_enemy.y + dy)]
            moved = False
            for nx, ny in candidates:
                if (
                    self.board._is_inside(nx, ny)
                    and self.board.terrain_grid[ny][nx].is_walkable
                    and self.board.get_unit_at(nx, ny) is None
                    and self.board.get_base_at(nx, ny) is None
                ):
                    self.board.move_unit(active_enemy, nx, ny)
                    print(f"[ИИ Движение] {active_enemy.name} переместился на ({nx}, {ny}).")
                    moved = True
                    break

            if not moved:
                print(f"[ИИ Действие] {active_enemy.name} заблокирован препятствиями и пропускает ход.")

    def end_turn(self):
        """Автоматическая передача хода ИИ после 1 действия игрока"""
        if not self.is_running:
            return

        # Ход компьютера (1 ответное действие)
        self.enemy_turn()

        if self.is_running:
            self.turn += 1
            self.base.raider_scrap += 5
            self.base.mutant_biomass += 5
            self.base.robot_parts += 5
            print(f"\n--- Наступает ход {self.turn}. Ваша база выработала +5 всех видов ресурсов. ---")