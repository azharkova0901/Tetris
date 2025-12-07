# tetris_game/src/objects/tetromino.py

import pygame
import random
from .base_object import GameObject

# Определения форм тетрамино (координаты относительно центральной точки)
# Каждая форма - это список из 4-х возможных вращений
TETROMINOES = {
    'I': [
        [(0, -1), (0, 0), (0, 1), (0, 2)], # Вертикально
        [(-1, 0), (0, 0), (1, 0), (2, 0)], # Горизонтально
        [(0, -1), (0, 0), (0, 1), (0, 2)],
        [(-1, 0), (0, 0), (1, 0), (2, 0)]
    ],
    'J': [
        [(-1, -1), (0, -1), (0, 0), (0, 1)],
        [(-1, 0), (0, 0), (1, 0), (1, -1)],
        [(0, -1), (0, 0), (0, 1), (1, 1)],
        [(-1, 1), (-1, 0), (0, 0), (1, 0)]
    ],
    'L': [
        [(1, -1), (0, -1), (0, 0), (0, 1)],
        [(-1, 0), (0, 0), (1, 0), (-1, -1)],
        [(0, -1), (0, 0), (0, 1), (-1, 1)],
        [(1, 1), (-1, 0), (0, 0), (1, 0)]
    ],
    'O': [
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)]
    ],
    'S': [
        [(0, 0), (1, 0), (0, 1), (-1, 1)],
        [(0, 0), (0, 1), (1, 0), (1, -1)],
        [(0, 0), (1, 0), (0, 1), (-1, 1)],
        [(0, 0), (0, 1), (1, 0), (1, -1)]
    ],
    'T': [
        [(-1, 0), (0, 0), (1, 0), (0, 1)],
        [(0, -1), (0, 0), (0, 1), (1, 0)],
        [(-1, 0), (0, 0), (1, 0), (0, -1)],
        [(0, -1), (0, 0), (0, 1), (-1, 0)]
    ],
    'Z': [
        [(-1, 0), (0, 0), (0, 1), (1, 1)],
        [(0, 0), (0, -1), (1, 0), (1, 1)],
        [(-1, 0), (0, 0), (0, 1), (1, 1)],
        [(0, 0), (0, -1), (1, 0), (1, 1)]
    ]
}

class Tetromino(GameObject):
    """
    Класс, представляющий падающую фигуру (тетрамино).
    """
    def __init__(self, start_col, start_row, cell_size, colors):
        """
        Инициализация тетрамино.
        :param start_col: Начальная колонка на игровом поле.
        :param start_row: Начальная строка на игровом поле.
        :param cell_size: Размер одной ячейки в пикселях.
        :param colors: Словарь цветов для тетрамино.
        """
        # Выбираем случайную форму
        self.shape = random.choice(list(TETROMINOES.keys()))
        self.rotations = TETROMINOES[self.shape]
        self.rotation_index = 0
        self.blocks = self.rotations[self.rotation_index]
        self.color = colors[self.shape]
        
        # Координаты центральной точки тетрамино на игровом поле (в ячейках)
        self.col = start_col
        self.row = start_row
        
        self.cell_size = cell_size
        
        # Вызываем конструктор базового класса, но его x, y, width, height
        # будут пересчитываться при отрисовке, так как тетрамино состоит из блоков.
        super().__init__(0, 0, 0, 0, self.color)

    def get_block_positions(self):
        """
        Возвращает абсолютные позиции блоков тетрамино на игровом поле (в ячейках).
        """
        positions = []
        for block_col_offset, block_row_offset in self.blocks:
            positions.append((self.col + block_col_offset, self.row + block_row_offset))
        return positions

    def rotate(self):
        """
        Поворачивает тетрамино на 90 градусов.
        """
        self.rotation_index = (self.rotation_index + 1) % len(self.rotations)
        self.blocks = self.rotations[self.rotation_index]

    def move(self, d_col, d_row):
        """
        Перемещает тетрамино на d_col колонок и d_row строк.
        """
        self.col += d_col
        self.row += d_row

    def draw(self, surface, board_x, board_y):
        """
        Отрисовывает тетрамино на заданной поверхности.
        :param surface: Поверхность Pygame для отрисовки.
        :param board_x: Координата X верхнего левого угла игрового поля.
        :param board_y: Координата Y верхнего левого угла игрового поля.
        """
        for block_col, block_row in self.get_block_positions():
            # Вычисляем пиксельные координаты блока
            x = board_x + block_col * self.cell_size
            y = board_y + block_row * self.cell_size
            
            # Создаем прямоугольник для блока
            rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
            
            # Отрисовываем блок
            pygame.draw.rect(surface, self.color, rect)
            
            # Отрисовываем границу для лучшей видимости
            pygame.draw.rect(surface, (0, 0, 0), rect, 1) # Черная граница толщиной 1 пиксель
