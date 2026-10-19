from GameBoard import GameBoard
from units import Sniper, Bruiser, AssaultDrone

if __name__ == "__main__":
    # Создаем поле 15x15 с лимитом в 10 объектов
    wasteland = GameBoard(width=15, height=15, max_objects=10)

    # Создаем разных юнитов
    sniper = Sniper()
    mutant = Bruiser()
    drone = AssaultDrone()

    # Размещаем их на поле
    wasteland.add_object(sniper, 2, 2)
    wasteland.add_object(mutant, 7, 7)
    wasteland.add_object(drone, 10, 4)

    print("--- Игровое поле после размещения юнитов ---")
    wasteland.display()

    # Пробуем переместить снайпера
    print("\n--- Ход Снайпера ---")
    wasteland.move_unit(sniper, 3, 3)
    wasteland.display()

    # Проверяем копирование поля
    backup_board = wasteland.copy_board()
    print(f"\nКопия поля успешно создана. Объектов в копии: {len(backup_board.objects)}")