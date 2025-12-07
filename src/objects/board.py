# tetris_game/src/objects/board.py

import pygame
from .base_object import GameObject

class Board(GameObject):
    """
    Класс, представляющий игровое поле Тетриса.
    Хранит состояние всех зафиксированных блоков.
    """
    def __init__(self, rows, cols, cell_size, colors, board_x, board_y):
        """
        Инициализация игрового поля.
        :param rows: Количество строк.
        :param cols: Количество колонок.
        :param cell_size: Размер одной ячейки в пикселях.
        :param colors: Словарь цветов.
        :param board_x: Координата X верхнего левого угла поля.
        :param board_y: Координата Y верхнего левого угла поля.
        """
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.colors = colors
        
        # Игровое поле: двумерный список, где 0 - пусто, 
        # а другие значения - это цвета зафиксированных блоков.
        # Для простоты будем хранить ключи цветов ('I', 'J', 'L', и т.д.)
        self.grid = [[0 for _ in range(cols)] for _ in range(rows)]
        
        # Вычисляем размеры в пикселях
        width = cols * cell_size
        height = rows * cell_size
        
        # Вызываем конструктор базового класса
        super().__init__(board_x, board_y, width, height, colors['grid'])

    def is_valid_position(self, tetromino):
        """
        Проверяет, находится ли тетрамино в допустимой позиции (внутри поля и не пересекается с зафиксированными блоками).
        """
        for col, row in tetromino.get_block_positions():
            # Проверка границ
            if col < 0 or col >= self.cols or row >= self.rows:
                return False
            # Проверка на пересечение с зафиксированными блоками (игнорируем строки выше поля)
            if row >= 0 and self.grid[row][col] != 0:
                return False
        return True

    def lock_tetromino(self, tetromino):
        """
        Фиксирует тетрамино на игровом поле.
        """
        for col, row in tetromino.get_block_positions():
            if row >= 0: # Игнорируем блоки, которые находятся выше поля
                self.grid[row][col] = tetromino.shape

    def check_and_clear_lines(self):
        """
        Проверяет, есть ли заполненные линии, удаляет их и возвращает количество удаленных линий.
        """
        lines_cleared = 0
        new_grid = []
        
        for row in self.grid:
            if 0 in row:
                # Линия не заполнена, оставляем ее
                new_grid.append(row)
            else:
                # Линия заполнена, увеличиваем счетчик
                lines_cleared += 1
        
        # Добавляем пустые строки сверху
        for _ in range(lines_cleared):
            new_grid.insert(0, [0 for _ in range(self.cols)])
            
        self.grid = new_grid
        return lines_cleared

    def draw(self, surface):
        """
        Отрисовка игрового поля и зафиксированных блоков.
        """
        # 1. Отрисовка фона поля
        pygame.draw.rect(surface, (50, 50, 50), self.rect) # Темно-серый фон
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 3) # Белая рамка

        # 2. Отрисовка зафиксированных блоков
        for r in range(self.rows):
            for c in range(self.cols):
                block_type = self.grid[r][c]
                if block_type != 0:
                    # Получаем цвет блока
                    color = self.colors[block_type]
                    
                    # Вычисляем пиксельные координаты
                    x = self.x + c * self.cell_size
                    y = self.y + r * self.cell_size
                    
                    rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
                    
                    # Отрисовываем блок
                    pygame.draw.rect(surface, color, rect)
                    
                    # Отрисовываем границу
                    pygame.draw.rect(surface, (0, 0, 0), rect, 1)

        # 3. Отрисовка сетки (опционально, но помогает)
        # for r in range(self.rows):
        #     y = self.y + r * self.cell_size
        #     pygame.draw.line(surface, self.colors['grid'], (self.x, y), (self.x + self.width, y))
        # for c in range(self.cols):
        #     x = self.x + c * self.cell_size
        #     pygame.draw.line(surface, self.colors['grid'], (x, self.y), (x, self.y + self.height))
