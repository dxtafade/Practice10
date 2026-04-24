import pygame
import random
import sys

pygame.init()

# grid settings
CELL = 20
COLS = 30
ROWS = 25
HUD_H = 40  # height of score bar at top

SCREEN_W = CELL * COLS
SCREEN_H = CELL * ROWS + HUD_H

# how many foods to eat before going to next level
FOODS_PER_LEVEL = 3

# colors
BLACK  = (0, 0, 0)
WHITE  = (255, 255, 255)
GREEN  = (50, 200, 50)
DKGREEN = (0, 140, 0)
RED    = (220, 40, 40)
GRAY   = (40, 40, 40)
YELLOW = (255, 215, 0)

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20, bold=True)
big_font = pygame.font.SysFont("Arial", 42, bold=True)

# directions as (dx, dy)
UP    = (0, -1)
DOWN  = (0, 1)
LEFT  = (-1, 0)
RIGHT = (1, 0)


def get_random_food(snake_body):
    # keep trying random positions until we find one that's free
    # also avoid border (row/col 0 and last row/col are walls)
    while True:
        col = random.randint(1, COLS - 2)
        row = random.randint(1, ROWS - 2)
        if (col, row) not in snake_body:
            return (col, row)


def draw_grid():
    # draw faint grid lines so the playing field is visible
    for c in range(COLS):
        for r in range(ROWS):
            pygame.draw.rect(screen, (20, 20, 20),
                             (c * CELL, r * CELL + HUD_H, CELL, CELL), 1)


def draw_border():
    # draw the wall around the playing area
    pygame.draw.rect(screen, (80, 80, 80), (0, HUD_H, SCREEN_W, CELL * ROWS), 3)


def draw_snake(snake_body):
    for i, (c, r) in enumerate(snake_body):
        x = c * CELL
        y = r * CELL + HUD_H
        # head is darker green
        color = DKGREEN if i == 0 else GREEN
        pygame.draw.rect(screen, color, (x + 2, y + 2, CELL - 4, CELL - 4), border_radius=4)


def draw_food(food_pos):
    c, r = food_pos
    cx = c * CELL + CELL // 2
    cy = r * CELL + CELL // 2 + HUD_H
    pygame.draw.circle(screen, RED, (cx, cy), CELL // 2 - 2)


def draw_hud(score, level, foods_eaten_this_level):
    # top bar background
    pygame.draw.rect(screen, GRAY, (0, 0, SCREEN_W, HUD_H))

    score_text = font.render(f"Score: {score}", True, WHITE)
    level_text = font.render(f"Level: {level}", True, YELLOW)
    # how many foods left until next level
    left = FOODS_PER_LEVEL - (foods_eaten_this_level % FOODS_PER_LEVEL)
    next_text = font.render(f"Next level: {left}", True, GREEN)

    screen.blit(score_text, (10, 10))
    screen.blit(level_text, (SCREEN_W // 2 - level_text.get_width() // 2, 10))
    screen.blit(next_text, (SCREEN_W - next_text.get_width() - 10, 10))


def draw_game_over(score, level):
    # dark transparent overlay
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    t = big_font.render("GAME OVER", True, WHITE)
    screen.blit(t, (SCREEN_W // 2 - t.get_width() // 2, SCREEN_H // 2 - 60))

    s = font.render(f"Score: {score}   Level: {level}", True, YELLOW)
    screen.blit(s, (SCREEN_W // 2 - s.get_width() // 2, SCREEN_H // 2))

    hint = font.render("R - restart    Q - quit", True, (180, 180, 180))
    screen.blit(hint, (SCREEN_W // 2 - hint.get_width() // 2, SCREEN_H // 2 + 50))


def main():
    # snake starts in the middle of the grid, 3 cells long
    cx = COLS // 2
    cy = ROWS // 2
    snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]

    direction = RIGHT
    next_direction = RIGHT  # direction queued from keyboard

    # place first food avoiding the snake
    food = get_random_food(snake)

    score = 0
    level = 1
    total_foods = 0  # total foods eaten overall
    fps = 8          # start speed

    grow = False      # if True, snake grows on next move
    game_over = False

    while True:
        clock.tick(fps)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if game_over:
                    # restart or quit after game over
                    if event.key == pygame.K_r:
                        main()
                        return
                    if event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()
                else:
                    # change direction but don't allow 180 degree turn
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        if direction != DOWN:
                            next_direction = UP
                    if event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        if direction != UP:
                            next_direction = DOWN
                    if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        if direction != RIGHT:
                            next_direction = LEFT
                    if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        if direction != LEFT:
                            next_direction = RIGHT

        if not game_over:
            # apply queued direction
            direction = next_direction

            # calculate new head position
            head_x, head_y = snake[0]
            new_head = (head_x + direction[0], head_y + direction[1])

            # check wall collision - head goes out of bounds
            if new_head[0] <= 0 or new_head[0] >= COLS - 1 or \
               new_head[1] <= 0 or new_head[1] >= ROWS - 1:
                game_over = True

            # check self collision - head hits the body
            elif new_head in snake:
                game_over = True

            else:
                # move snake: add new head
                snake.insert(0, new_head)

                if grow:
                    # don't remove tail so snake gets longer
                    grow = False
                else:
                    snake.pop()

                # check if snake ate the food
                if snake[0] == food:
                    grow = True
                    total_foods += 1
                    score += 10 * level  # higher level = more points

                    # check if we should go to the next level
                    new_level = total_foods // FOODS_PER_LEVEL + 1
                    if new_level > level:
                        level = new_level
                        fps = fps + 2  # speed up each level

                    # spawn new food somewhere free
                    food = get_random_food(snake)

        # draw everything
        screen.fill(BLACK)
        draw_grid()
        draw_border()
        draw_food(food)
        draw_snake(snake)
        draw_hud(score, level, total_foods)

        if game_over:
            draw_game_over(score, level)

        pygame.display.flip()


main()