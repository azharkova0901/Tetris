# tetris_game/src/objects/base_object.py

import pygame

class GameObject:
    """
    Базовый класс для всех игровых объектов.
    Реализует общие методы для обновления состояния и отрисовки.
    """
    def __init__(self, x, y, width, height, color=(255, 255, 255)):
        """
        Инициализация игрового объекта.
        :param x: Координата X верхнего левого угла.
        :param y: Координата Y верхнего левого угла.
        :param width: Ширина объекта.
        :param height: Высота объекта.
        :param color: Цвет объекта (RGB).
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.rect = pygame.Rect(x, y, width, height)

    def update(self):
        """
        Обновление состояния объекта. Переопределяется в дочерних классах.
        """
        pass

    def draw(self, surface):
        """
        Отрисовка объекта на заданной поверхности.
        :param surface: Поверхность Pygame для отрисовки.
        """
        pygame.draw.rect(surface, self.color, self.rect)

    def move(self, dx, dy):
        """
        Перемещение объекта.
        :param dx: Смещение по оси X.
        :param dy: Смещение по оси Y.
        """
        self.x += dx
        self.y += dy
        self.rect.topleft = (self.x, self.y)

# В Тетрисе нам не нужен MovingObject, так как движение тетрамино
# управляется иначе (поклеточно), но для соответствия требованиям
# ООП архитектуры, мы можем использовать GameObject как основу.
# Основная логика движения будет в классе Tetromino.
