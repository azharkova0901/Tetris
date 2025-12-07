# tetris_game/src/main.py

import pygame
import json
import os
from engine.game_engine import GameEngine
from objects.board import Board
from objects.tetromino import Tetromino

# Установка пути к конфигурационным файлам
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config')

def load_config(filename):
    """Загружает конфигурационный файл JSON."""
    filepath = os.path.join(CONFIG_PATH, filename)
    with open(filepath, 'r') as f:
        return json.load(f)

def main():
    """Основная функция для запуска игры."""
    # 1. Инициализация Pygame
    pygame.init()

    # 2. Загрузка конфигурации
    game_config = load_config('game_config.json')
    graphics_config = load_config('graphics.json')

    # 3. Настройка окна
    screen_width = graphics_config['window']['width']
    screen_height = graphics_config['window']['height']
    screen_caption = graphics_config['window']['caption']
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption(screen_caption)

    # Инициализация GameEngine
    game_engine = GameEngine(game_config, graphics_config)

    # Вычисление размеров игрового поля для центрирования
    board_width = game_config['game']['cols'] * game_config['game']['cell_size']
    board_height = game_config['game']['rows'] * game_config['game']['cell_size']
    
    # Центрирование игрового поля по горизонтали, с небольшим отступом сверху
    board_x = (screen_width - board_width) // 2 - 150 # Сдвиг влево для UI справа
    board_y = (screen_height - board_height) // 2

    # Инициализация игрового поля и передача его в GameEngine
    game_engine.board = Board(
        game_config['game']['rows'], 
        game_config['game']['cols'], 
        game_config['game']['cell_size'], 
        game_config['colors'],
        board_x,
        board_y
    )

    # Инициализация первого тетрамино
    start_col = game_config['game']['cols'] // 2 - 1
    start_row = 0
    game_engine.current_tetromino = Tetromino(
        start_col, 
        start_row, 
        game_config['game']['cell_size'], 
        game_config['colors']
    )

    # 4. Основной игровой цикл

    # 4. Основной игровой цикл
    running = True
    clock = pygame.time.Clock()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Обработка таймера падения
            if event.type == game_engine.fall_event:
                game_engine.update_on_fall_event()

            # Обработка других событий (ввод пользователя)
            game_engine.handle_event(event)

        # Обновление состояния игры (логика, не зависящая от событий)
        game_engine.update()

        # Отрисовка
        screen.fill(game_config['colors']['background'])
        game_engine.draw(screen)

        # Обновление экрана
        pygame.display.flip()

        # Ограничение FPS
        clock.tick(60)

    pygame.quit()

if __name__ == '__main__':
    main()
