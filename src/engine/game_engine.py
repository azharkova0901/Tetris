# tetris_game/src/engine/game_engine.py

import pygame
import json
import os

class GameEngine:
    """
    Класс, управляющий основной логикой игры, состоянием и игровым циклом.
    """
    def __init__(self, game_config, graphics_config):
        """
        Инициализация игрового движка.
        :param game_config: Словарь с настройками игры.
        :param graphics_config: Словарь с графическими настройками.
        """
        self.game_config = game_config
        self.graphics_config = graphics_config
        self.state = "MENU" # Возможные состояния: MENU, PLAYING, PAUSED, GAME_OVER
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.board = None # Здесь будет экземпляр класса Board
        self.current_tetromino = None # Здесь будет экземпляр класса Tetromino

        # Настройка таймера для автоматического падения тетрамино
        self.fall_time = 0
        self.fall_speed = self.game_config['game']['initial_speed'] # в миллисекундах
        self.fall_event = pygame.USEREVENT + 1
        pygame.time.set_timer(self.fall_event, self.fall_speed)

    def handle_event(self, event):
        """
        Обработка пользовательского ввода.
        """
        if self.state == "PLAYING":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.move_tetromino(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    self.move_tetromino(1, 0)
                elif event.key == pygame.K_DOWN:
                    self.move_tetromino(0, 1)
                elif event.key == pygame.K_UP:
                    self.rotate_tetromino()
                elif event.key == pygame.K_SPACE:
                    self.hard_drop()
                elif event.key == pygame.K_p:
                    self.state = "PAUSED"
        elif self.state == "PAUSED":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                self.state = "PLAYING"
        elif self.state == "MENU":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.start_game()

    def update_on_fall_event(self):
        """
        Обновление состояния игры при срабатывании таймера падения.
        """
        if self.state == "PLAYING":
            self.move_tetromino(0, 1)

    def start_game(self):
        """
        Начинает новую игру.
        """
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.board.grid = [[0 for _ in range(self.board.cols)] for _ in range(self.board.rows)]
        self.spawn_new_tetromino()
        self.state = "PLAYING"

    def spawn_new_tetromino(self):
        """
        Создает новое тетрамино.
        """
        from objects.tetromino import Tetromino
        start_col = self.game_config['game']['cols'] // 2 - 1
        start_row = 0
        self.current_tetromino = Tetromino(
            start_col, 
            start_row, 
            self.game_config['game']['cell_size'], 
            self.game_config['colors']
        )
        
        # Проверка на Game Over
        if not self.board.is_valid_position(self.current_tetromino):
            self.state = "GAME_OVER"

    def move_tetromino(self, d_col, d_row):
        """
        Пытается переместить текущее тетрамино.
        """
        if self.current_tetromino is None:
            return

        self.current_tetromino.move(d_col, d_row)
        
        if not self.board.is_valid_position(self.current_tetromino):
            # Если движение недопустимо, откатываем
            self.current_tetromino.move(-d_col, -d_row)
            
            # Если движение было вниз (падение), то фиксируем тетрамино
            if d_row == 1:
                self.lock_and_check_lines()

    def rotate_tetromino(self):
        """
        Пытается повернуть текущее тетрамино.
        """
        if self.current_tetromino is None:
            return

        self.current_tetromino.rotate()
        
        if not self.board.is_valid_position(self.current_tetromino):
            # Если вращение недопустимо, откатываем
            # Для простоты, откатываем на 3 поворота (что эквивалентно 1 обратному)
            for _ in range(3):
                self.current_tetromino.rotate()

    def hard_drop(self):
        """
        Мгновенное падение тетрамино.
        """
        if self.current_tetromino is None:
            return

        while self.board.is_valid_position(self.current_tetromino):
            self.current_tetromino.move(0, 1)
        
        # Откатываем на одну позицию вверх, так как последняя была недопустима
        self.current_tetromino.move(0, -1)
        
        self.lock_and_check_lines()

    def lock_and_check_lines(self):
        """
        Фиксирует тетрамино, проверяет и удаляет заполненные линии, обновляет счет.
        """
        self.board.lock_tetromino(self.current_tetromino)
        lines_cleared = self.board.check_and_clear_lines()
        
        if lines_cleared > 0:
            self.update_score(lines_cleared)
            
        self.spawn_new_tetromino()

    def update_score(self, lines_cleared):
        """
        Обновляет счет и уровень.
        """
        score_per_line = self.game_config['game']['score_per_line']
        
        # Классическая система очков Тетриса (1, 2, 3, 4 линии)
        points = 0
        if lines_cleared == 1:
            points = 1 * score_per_line
        elif lines_cleared == 2:
            points = 3 * score_per_line
        elif lines_cleared == 3:
            points = 5 * score_per_line
        elif lines_cleared >= 4:
            points = 8 * score_per_line # Тетрис!
            
        self.score += points * self.level
        self.lines_cleared += lines_cleared
        
        # Обновление уровня каждые 10 линий
        new_level = (self.lines_cleared // 10) + 1
        if new_level > self.level:
            self.level = new_level
            # Увеличение скорости падения
            new_speed = self.game_config['game']['initial_speed'] * (0.8 ** (self.level - 1))
            self.fall_speed = max(100, int(new_speed)) # Минимальная скорость 100 мс
            pygame.time.set_timer(self.fall_event, self.fall_speed)
        if self.current_tetromino is None:
            return

        while self.board.is_valid_position(self.current_tetromino):
            self.current_tetromino.move(0, 1)
        
        # Откатываем на одну позицию вверх, так как последняя была недопустима
        self.current_tetromino.move(0, -1)
        
        self.lock_and_check_lines()

    def lock_and_check_lines(self):
        """
        Фиксирует тетрамино, проверяет и удаляет заполненные линии, обновляет счет.
        """
        self.board.lock_tetromino(self.current_tetromino)
        lines_cleared = self.board.check_and_clear_lines()
        
        if lines_cleared > 0:
            self.update_score(lines_cleared)
            
        self.spawn_new_tetromino()

    def update_score(self, lines_cleared):
        """
        Обновляет счет и уровень.
        """
        score_per_line = self.game_config['game']['score_per_line']
        
        # Классическая система очков Тетриса (1, 2, 3, 4 линии)
        if lines_cleared == 1:
            points = 1 * score_per_line
        elif lines_cleared == 2:
            points = 3 * score_per_line
        elif lines_cleared == 3:
            points = 5 * score_per_line
        elif lines_cleared >= 4:
            points = 8 * score_per_line # Тетрис!
            
        self.score += points * self.level
        self.lines_cleared += lines_cleared
        
        # Обновление уровня каждые 10 линий
        new_level = (self.lines_cleared // 10) + 1
        if new_level > self.level:
            self.level = new_level
            # Увеличение скорости падения
            new_speed = self.game_config['game']['initial_speed'] * (0.8 ** (self.level - 1))
            self.fall_speed = max(100, int(new_speed)) # Минимальная скорость 100 мс
            pygame.time.set_timer(self.fall_event, self.fall_speed)

    def update(self):
        """
        Обновление состояния игры. Вызывается каждый кадр.
        """
        if self.state == "PLAYING":
            # Логика обновления игры (в основном, не нужна, так как все
            # происходит по событиям: ввод пользователя или таймер падения)
            pass
        elif self.state == "MENU":
            # Логика меню
            pass
        elif self.state == "GAME_OVER":
            # Логика экрана "Игра окончена"
            pass

    def draw(self, surface):
        """
        Отрисовка всех игровых элементов.
        """
        if self.state == "PLAYING" or self.state == "PAUSED":
            # Отрисовка игрового поля
            self.board.draw(surface)
            # Отрисовка текущего тетрамино
            if self.current_tetromino:
                self.current_tetromino.draw(surface, self.board.x, self.board.y)
            # Отрисовка UI (счет, уровень)
            self.draw_ui(surface)
            
            if self.state == "PAUSED":
                self.draw_paused(surface)
                
        elif self.state == "MENU":
            self.draw_menu(surface)
        elif self.state == "GAME_OVER":
            # Отрисовка игрового поля (чтобы показать, где игра закончилась)
            self.board.draw(surface)
            self.draw_game_over(surface)

    def draw_ui(self, surface):
        """
        Отрисовка пользовательского интерфейса (счет, уровень и т.д.).
        """
        font_size = self.graphics_config['font']['size']
        font = pygame.font.Font(None, font_size)
        text_color = self.game_config['colors']['text']

        score_text = font.render(f"Score: {self.score}", True, text_color)
        level_text = font.render(f"Level: {self.level}", True, text_color)
        
        # Размещение текста справа от игрового поля
        # (Предполагается, что игровое поле будет слева)
        # Это будет уточнено после создания класса Board
        surface.blit(score_text, (500, 50))
        surface.blit(level_text, (500, 100))

    def draw_menu(self, surface):
        """
        Отрисовка меню.
        """
        font_size = self.graphics_config['font']['size']
        font = pygame.font.Font(None, font_size)
        text_color = self.game_config['colors']['text']
        
        title_text = font.render("TETRIS", True, text_color)
        start_text = font.render("Press SPACE to Start", True, text_color)
        
        surface.blit(title_text, (surface.get_width() // 2 - title_text.get_width() // 2, 
                                  surface.get_height() // 3))
        surface.blit(start_text, (surface.get_width() // 2 - start_text.get_width() // 2, 
                                  surface.get_height() // 3 + 100))

    def draw_paused(self, surface):
        """
        Отрисовка экрана паузы.
        """
        font_size = self.graphics_config['font']['size']
        font = pygame.font.Font(None, font_size)
        text_color = self.game_config['colors']['text']
        
        paused_text = font.render("PAUSED", True, text_color)
        
        surface.blit(paused_text, (surface.get_width() // 2 - paused_text.get_width() // 2, 
                                   surface.get_height() // 2))

    def draw_game_over(self, surface):
        """
        Отрисовка экрана "Игра окончена".
        """
        font_size = self.graphics_config['font']['size']
        font = pygame.font.Font(None, font_size)
        text_color = self.game_config['colors']['text']
        
        game_over_text = font.render("GAME OVER", True, text_color)
        score_text = font.render(f"Final Score: {self.score}", True, text_color)
        
        surface.blit(game_over_text, (surface.get_width() // 2 - game_over_text.get_width() // 2, 
                                      surface.get_height() // 3))
        surface.blit(score_text, (surface.get_width() // 2 - score_text.get_width() // 2, 
                                  surface.get_height() // 3 + 100))
