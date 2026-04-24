import pygame
import random
import sys

pygame.init()

# screen settings
SCREEN_W = 400
SCREEN_H = 600
FPS = 60

# road boundaries
ROAD_LEFT = 60
ROAD_RIGHT = 340
LANE_W = (ROAD_RIGHT - ROAD_LEFT) // 3  # 3 lanes

# colors
WHITE  = (255, 255, 255)
BLACK  = (0, 0, 0)
GRAY   = (90, 90, 90)
YELLOW = (255, 215, 0)
GOLD   = (200, 160, 0)
RED    = (210, 30, 30)
BLUE   = (30, 90, 210)
LT_BLU = (160, 210, 255)
GRASS  = (45, 120, 45)
GREEN  = (0, 180, 0)

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Racer")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22, bold=True)
big_font = pygame.font.SysFont("Arial", 48, bold=True)
small_font = pygame.font.SysFont("Arial", 14, bold=True)


def get_random_lane_x(obj_width):
    # pick a random lane (0, 1 or 2) and center the object in it
    lane = random.randint(0, 2)
    return ROAD_LEFT + lane * LANE_W + (LANE_W - obj_width) // 2


def draw_road(offset):
    # grass on both sides
    screen.fill(GRASS)
    # main road
    pygame.draw.rect(screen, GRAY, (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, SCREEN_H))
    # edge lines
    pygame.draw.rect(screen, WHITE, (ROAD_LEFT - 4, 0, 4, SCREEN_H))
    pygame.draw.rect(screen, WHITE, (ROAD_RIGHT, 0, 4, SCREEN_H))

    # dashed lane dividers - 2 lines for 3 lanes
    line_h = 55
    line_gap = 35
    segment = line_h + line_gap

    for lane in range(1, 3):
        x = ROAD_LEFT + LANE_W * lane - 2
        y = offset - segment  # start above screen
        while y < SCREEN_H:
            pygame.draw.rect(screen, WHITE, (x, y, 4, line_h))
            y += segment


def draw_player(x, y):
    w, h = 38, 68
    # car body
    pygame.draw.rect(screen, BLUE, (x, y, w, h), border_radius=6)
    # windshield and rear window
    pygame.draw.rect(screen, LT_BLU, (x + 5, y + 8, w - 10, 18))
    pygame.draw.rect(screen, LT_BLU, (x + 5, y + h - 22, w - 10, 12))
    # wheels
    for wx, wy in [(x - 6, y + 6), (x + w - 2, y + 6), (x - 6, y + h - 22), (x + w - 2, y + h - 22)]:
        pygame.draw.rect(screen, BLACK, (wx, wy, 8, 14), border_radius=2)


def draw_enemy(x, y, color):
    w, h = 38, 68
    pygame.draw.rect(screen, color, (x, y, w, h), border_radius=6)
    pygame.draw.rect(screen, LT_BLU, (x + 5, y + h - 22, w - 10, 12))
    for wx, wy in [(x - 6, y + 6), (x + w - 2, y + 6), (x - 6, y + h - 22), (x + w - 2, y + h - 22)]:
        pygame.draw.rect(screen, BLACK, (wx, wy, 8, 14), border_radius=2)


def draw_coin(x, y):
    r = 11
    pygame.draw.circle(screen, YELLOW, (x, y), r)
    pygame.draw.circle(screen, GOLD, (x, y), r, 2)
    lbl = small_font.render("$", True, GOLD)
    screen.blit(lbl, (x - lbl.get_width() // 2, y - lbl.get_height() // 2))


def draw_hud(score, coins):
    s = font.render(f"Score: {score}", True, WHITE)
    c = font.render(f"Coins: {coins}", True, YELLOW)
    screen.blit(s, (10, 8))
    screen.blit(c, (SCREEN_W - c.get_width() - 10, 8))


def draw_game_over(score, coins):
    # dark overlay
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    go = big_font.render("GAME OVER", True, RED)
    sc = font.render(f"Score: {score}", True, WHITE)
    co = font.render(f"Coins: {coins}", True, YELLOW)
    hint = font.render("R - restart   Q - quit", True, WHITE)

    screen.blit(go, (SCREEN_W // 2 - go.get_width() // 2, 180))
    screen.blit(sc, (SCREEN_W // 2 - sc.get_width() // 2, 260))
    screen.blit(co, (SCREEN_W // 2 - co.get_width() // 2, 300))
    screen.blit(hint, (SCREEN_W // 2 - hint.get_width() // 2, 360))


def main():
    # player position
    player_x = SCREEN_W // 2 - 19
    player_y = SCREEN_H - 110
    player_w = 38
    player_h = 68
    player_speed = 5

    # road scroll offset for animation
    road_offset = 0
    road_scroll_speed = 5

    # enemies - each enemy is a dict with x, y, speed, color
    enemies = []
    enemy_timer = 0
    enemy_interval = 80  # frames between spawns

    # coins - each coin is a dict with x, y, speed
    coins = []
    coin_timer = 0
    coin_interval = random.randint(100, 180)

    score = 0
    coin_count = 0
    game_over = False

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key == pygame.K_r:
                        main()
                        return
                    if event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

        if not game_over:
            keys = pygame.key.get_pressed()

            # move player, keep inside road
            if keys[pygame.K_LEFT] and player_x > ROAD_LEFT:
                player_x -= player_speed
            if keys[pygame.K_RIGHT] and player_x + player_w < ROAD_RIGHT:
                player_x += player_speed
            if keys[pygame.K_UP] and player_y > 0:
                player_y -= player_speed
            if keys[pygame.K_DOWN] and player_y + player_h < SCREEN_H:
                player_y += player_speed

            # increase speed as score grows
            current_speed = 4 + score // 5
            road_scroll_speed = 5 + score // 8

            # scroll the road
            road_offset = (road_offset + road_scroll_speed) % (55 + 35)

            # spawn enemies
            enemy_timer += 1
            if enemy_timer >= enemy_interval:
                enemy_timer = 0
                enemy_interval = random.randint(55, 110)
                enemies.append({
                    "x": get_random_lane_x(38),
                    "y": -68,
                    "speed": current_speed,
                    "color": random.choice([(200, 40, 40), (180, 90, 0), (140, 0, 140)])
                })

            # spawn coins
            coin_timer += 1
            if coin_timer >= coin_interval:
                coin_timer = 0
                coin_interval = random.randint(90, 200)
                coins.append({
                    "x": random.randint(ROAD_LEFT + 13, ROAD_RIGHT - 13),
                    "y": -11,
                    "speed": current_speed
                })

            # update enemies
            player_rect = pygame.Rect(player_x + 4, player_y + 4, player_w - 8, player_h - 8)

            for en in enemies[:]:
                en["y"] += en["speed"]
                if en["y"] > SCREEN_H:
                    enemies.remove(en)
                    score += 1  # passed an enemy = +1 point
                else:
                    en_rect = pygame.Rect(en["x"] + 4, en["y"] + 4, 30, 60)
                    if en_rect.colliderect(player_rect):
                        game_over = True

            # update coins
            for co in coins[:]:
                co["y"] += co["speed"]
                if co["y"] - 11 > SCREEN_H:
                    coins.remove(co)
                else:
                    co_rect = pygame.Rect(co["x"] - 11, co["y"] - 11, 22, 22)
                    if co_rect.colliderect(player_rect):
                        coins.remove(co)
                        coin_count += 1  # collected a coin!

        # draw everything
        draw_road(road_offset)

        for en in enemies:
            draw_enemy(en["x"], en["y"], en["color"])

        for co in coins:
            draw_coin(co["x"], co["y"])

        draw_player(player_x, player_y)
        draw_hud(score, coin_count)

        if game_over:
            draw_game_over(score, coin_count)

        pygame.display.flip()


main()