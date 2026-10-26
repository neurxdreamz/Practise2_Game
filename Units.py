from abc import ABC, abstractmethod


class BaseUnit(ABC):
    def __init__(self, name: str, symbol: str, health: int, armor: int, attack: int, move_range: int):
        self.name = name
        self.symbol = symbol
        self.health = health
        self.max_health = health
        self.armor = armor
        self.attack = attack
        self.move_range = move_range
        self.x = -1
        self.y = -1

    def take_damage(self, raw_damage: int):
        effective_damage = max(1, raw_damage - (self.armor // 2))
        self.health -= effective_damage
        print(f"[Бой] {self.name} получает {effective_damage} урона (Броня поглотила {raw_damage - effective_damage}). Осталось HP: {self.health}")
        return self.health <= 0

    @abstractmethod
    def move(self, new_x: int, new_y: int):
        pass

    @abstractmethod
    def special_ability(self):
        pass

    def __add__(self, item):
        item.apply_effect(self)
        return self

    def __sub__(self, trap):
        trap.apply_effect(self)
        return self

    def __mul__(self, cache):
        cache.apply_effect(self)
        return cache.scrap_amount


class Raider(BaseUnit, ABC):
    pass


class Sniper(Raider):
    def __init__(self):
        super().__init__(name="Снайпер", symbol="S", health=50, armor=10, attack=40, move_range=2)

    def move(self, new_x: int, new_y: int):
        self.x = new_x
        self.y = new_y
        print(f"[Рейдер] {self.name} скрытно перебежал на ({self.x}, {self.y}).")

    def special_ability(self):
        print(f"{self.name} включает оптический прицел: следующая атака нанесет двойной урон!")


class MachineGunner(Raider):
    def __init__(self):
        super().__init__(name="Пулеметчик", symbol="M", health=90, armor=25, attack=35, move_range=1)

    def move(self, new_x: int, new_y: int):
        self.x, self.y = new_x, new_y
        print(f"[Рейдер] {self.name} перенес тяжелый пулемет и занял позицию на ({self.x}, {self.y}).")

    def special_ability(self):
        print(f"{self.name} стреляет длинной очередью на подавление, нанося урон и снижая броню цели!")


class Mutant(BaseUnit, ABC):
    pass


class Bruiser(Mutant):
    def __init__(self):
        super().__init__(name="Громила", symbol="G", health=150, armor=5, attack=35, move_range=1)

    def move(self, new_x: int, new_y: int):
        self.x = new_x
        self.y = new_y
        print(f"[Мутант] {self.name} с ревом проломился на ({self.x}, {self.y}).")

    def special_ability(self):
        print(f"{self.name} впадает в ярость и восстанавливает 20 единиц здоровья!")


class Runner(Mutant):
    def __init__(self):
        super().__init__(name="Бегун", symbol="R", health=60, armor=0, attack=25, move_range=4)

    def move(self, new_x: int, new_y: int):
        self.x = new_x
        self.y = new_y
        print(f"[Мутант] {self.name} быстро переполз на ({self.x}, {self.y}).")

    def special_ability(self):
        print(f"{self.name} совершает прыжок и разрывает броню врага!")


class Robot(BaseUnit, ABC):
    pass


class AssaultDrone(Robot):
    def __init__(self):
        super().__init__(name="Штурмовой дрон", symbol="D", health=70, armor=30, attack=30, move_range=4)

    def move(self, new_x: int, new_y: int):
        self.x = new_x
        self.y = new_y
        print(f"[Робот] {self.name} перелетел в точку ({self.x}, {self.y}).")

    def special_ability(self):
        print(f"{self.name} активирует энергетический щит!")


class RepairBot(Robot):
    def __init__(self):
        super().__init__(name="Дрон-ремонтник", symbol=" H", health=60, armor=40, attack=10, move_range=3)

    def move(self, new_x: int, new_y: int):
        self.x = new_x
        self.y = new_y
        print(f"[Робот] {self.name} перекатился на гусеницах в ({self.x}, {self.y}).")

    def special_ability(self):
        print(f"{self.name} запускает сварочный аппарат и чинит броню союзника!")