from Units import BaseUnit
import copy

class GameBoard:
    def __init__(self, width: int, height: int, max_objects: int):
        self.width = width
        self.height = height
        self.max_objects = max_objects
        self.objects = []
        self.grid = [[' ' for _ in range(width)] for _ in range(height)]
        self._generate_borders()
        
    def _generate_borders(self):
        for y in range (self.height):
            for x in range (self.width):
                if x == 0 or x == self.width - 1 or y == 0 or y == self.height - 1:
                    self.grid[y][x] = 'X'
                    
    def AddObject (self, obj: Baseunit, x: int, y:int) -> bool:
        if (len(self.objects) > self.max_objects):
            print("Ошибка: Превышен лимит объектов на поле!")
            return False
            
        if not (0 < x < self.width - 1 and 0 < y < self.height - 1):
             print("Ошибка: Нельзя ставить объекты на границе или за ней!")
             return False
         
        if self.grid[y][x] != ' ':
            print(f"Ошибка: Клетка ({x}, {y}) уже занята!")
            return False
        
        obj.x = x
        obj.y = y
        self.objects.append(obj)
        self.grid[y][x] = obj.symbol
        return True
    
    def RemoveObject (self, obj: Baseunit):
        if obj in self.objects:
            self.grid[obj.y][obj.x] = ' '
            self.objects.remove(obj)
            obj.x, obj.y = -1, -1
            
    def move_unit(self, unit: BaseUnit, new_x: int, new_y: int) -> bool:
        if unit not in self.objects:
            print("Этого юнита нет на поле!")
            return False
        
        if 0 < new_x < self.width - 1 and 0 < new_y < self.height - 1 and self.grid[new_y][new_x] == ' ':
            self.grid[unit.y][unit.x] = ' '
            unit.move(new_x, new_y)
            self.grid[new_y][new_x] = unit.symbol
            return True
        else:
            print(f"Перемещение в ({new_x}, {new_y}) невозможно!")
            return False
        
    def copy_board(self):
        return copy.deepcopy(self)

    def display(self):
        for row in self.grid:
            print(" ".join(row))