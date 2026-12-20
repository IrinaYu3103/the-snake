import sys
from random import choice, randint

import pygame as pg

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

TURNS = {
    pg.K_UP: (UP, DOWN),
    pg.K_DOWN: (DOWN, UP),
    pg.K_LEFT: (LEFT, RIGHT),
    pg.K_RIGHT: (RIGHT, LEFT),
}

BOARD_BACKGROUND_COLOR = (0, 0, 0)

BORDER_COLOR = (93, 216, 228)

APPLE_COLOR = (255, 0, 0)

SNAKE_COLOR = (0, 255, 0)

SPEED = 20

POSITION = (0, 0)

SNAKE_POSITION = (
    (GRID_WIDTH // 2) * GRID_SIZE,
    (GRID_HEIGHT // 2) * GRID_SIZE,
)


screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

pg.display.set_caption('Змейка')

clock = pg.time.Clock()


class GameObject:
    """Базовый класс объектов с параметрами: положение и цвет."""

    def __init__(
        self,
        position=POSITION,
        body_color=BOARD_BACKGROUND_COLOR
    ):
        """Создаёт игровой объект.

        Args:
            position: Координаты объекта на игровом поле.
            body_color: Цвет объекта.
        """
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Отрисовка игровых объектов."""
        raise NotImplementedError(
            f'Метод draw не переопределён в классе {self.__class__.__name__}'
        )

    def draw_cell(self, position, color=None):
        """Рисует клетку игрового объекта."""
        color = color or self.body_color

        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Создаем игровой объект - яблоко."""

    def __init__(
        self,
        position=POSITION,
        body_color=APPLE_COLOR,
        occupied_positions=()
    ):
        """Задаем случайное положение на игровом поле и указываем цвет."""
        super().__init__(position, body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=()):
        """Выбирает случайную свободную позицию для яблока.

        Args:
            occupied_positions: Позиции клеток, занятых змейкой.
        """
        while True:
            x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
            y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            self.position = (x, y)

            if self.position not in occupied_positions:
                break

    def draw(self):
        """Задаем форму яблока и отрисовываем на экране."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Создаем игровой объект - змейка."""

    def __init__(
        self,
        position=SNAKE_POSITION,
        body_color=SNAKE_COLOR
    ):
        """Задаем параметры змейки: цвет, длину."""
        super().__init__(position, body_color)
        self.positions = [self.position]
        self.last = None
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def draw(self):
        """Рисует змейку и стирает клетку, оставленную хвостом."""
        for position in self.positions[1:]:
            self.draw_cell(position)

        self.draw_cell(self.get_head_position())

        if self.last:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR)

    def move(self):
        """Передвигает змейку на одну клетку по текущему направлению."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        )

        self.positions.insert(0, new_head)
        self.last = None

        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def reset(self):
        """Возвращает змейку в начальное состояние в центре поля."""
        self.positions = [self.position]
        self.length = 1
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применяет новое направление движения, если оно задано."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш и закрытие игрового окна."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                pg.quit()
                sys.exit()
            if event.key in TURNS:
                new_direction, opposite = TURNS[event.key]
                if game_object.direction != opposite:
                    game_object.next_direction = new_direction


def main():
    """Запускаем игру."""
    pg.init()
    snake = Snake(SNAKE_POSITION)
    apple = Apple(occupied_positions=snake.positions)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)
        elif snake.get_head_position() in snake.positions[4:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)
            apple.randomize_position(snake.positions)

        apple.draw()
        snake.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
