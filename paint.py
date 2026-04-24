import pygame
import sys
import math

pygame.init()

WIDTH = 900
HEIGHT = 650
TOOLBAR = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 14)

# colors for palette
COLORS = [
    (0, 0, 0),
    (255, 255, 255),
    (255, 0, 0),
    (0, 200, 0),
    (0, 0, 255),
    (255, 255, 0),
    (255, 165, 0),
    (128, 0, 128),
    (0, 200, 200),
    (255, 0, 180),
    (139, 69, 19),
    (128, 128, 128),
]

def draw_toolbar(surface, current_tool, current_color, brush_r, eraser_r):
    pygame.draw.rect(surface, (210, 210, 210), (0, 0, WIDTH, TOOLBAR))

    for i, c in enumerate(COLORS):
        x = 10 + i * 36
        pygame.draw.rect(surface, c, (x, 8, 30, 20))
        if c == current_color:
            pygame.draw.rect(surface, (0, 0, 0), (x, 8, 30, 20), 3)
        else:
            pygame.draw.rect(surface, (80, 80, 80), (x, 8, 30, 20), 1)

    # tool buttons
    tools = ["Pencil", "Rect", "Circle", "Eraser"]
    for i, t in enumerate(tools):
        bx = 10 + i * 85
        by = 33
        color = (70, 120, 220) if t.lower() == current_tool else (170, 170, 170)
        pygame.draw.rect(surface, color, (bx, by, 78, 22))
        label = font.render(t, True, (255, 255, 255) if t.lower() == current_tool else (0, 0, 0))
        surface.blit(label, (bx + 5, by + 4))

    # brush size info
    bs_text = font.render(f"Brush: {brush_r}", True, (50, 50, 50))
    surface.blit(bs_text, (460, 10))
    pygame.draw.rect(surface, (150, 150, 150), (540, 8, 20, 18))
    pygame.draw.rect(surface, (150, 150, 150), (564, 8, 20, 18))
    surface.blit(font.render("-", True, (0,0,0)), (547, 8))
    surface.blit(font.render("+", True, (0,0,0)), (570, 8))

    er_text = font.render(f"Eraser: {eraser_r}  [-][+]", True, (50, 50, 50))
    surface.blit(er_text, (460, 34))
    pygame.draw.rect(surface, (150, 150, 150), (545, 33, 20, 18))
    pygame.draw.rect(surface, (150, 150, 150), (569, 33, 20, 18))
    surface.blit(font.render("-", True, (0,0,0)), (551, 33))
    surface.blit(font.render("+", True, (0,0,0)), (575, 33))

    # active color preview
    pygame.draw.rect(surface, current_color, (WIDTH - 100, 10, 40, 40))
    pygame.draw.rect(surface, (0, 0, 0), (WIDTH - 100, 10, 40, 40), 2)

    # clear button
    pygame.draw.rect(surface, (200, 50, 50), (WIDTH - 55, 18, 48, 24))
    surface.blit(font.render("Clear", True, (255, 255, 255)), (WIDTH - 52, 22))


def main():
    canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR))
    canvas.fill((255, 255, 255))

    tool = "pencil"
    color = (0, 0, 0)
    brush_r = 5
    eraser_r = 15

    drawing = False
    start_x = 0
    start_y = 0
    prev_x = 0
    prev_y = 0

    # we save a copy of canvas when starting rect/circle so we can preview
    canvas_backup = None

    while True:
        clock.tick(60)
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # keyboard shortcuts like in the original
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_p:
                    tool = "pencil"
                if event.key == pygame.K_r:
                    tool = "rect"
                if event.key == pygame.K_c:
                    tool = "circle"
                if event.key == pygame.K_e:
                    tool = "eraser"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # check toolbar clicks first
                if my < TOOLBAR:
                    # color swatches
                    for i, c in enumerate(COLORS):
                        sx = 10 + i * 36
                        if sx <= mx <= sx + 30 and 8 <= my <= 28:
                            color = c

                    # tool buttons
                    tool_names = ["pencil", "rect", "circle", "eraser"]
                    for i, t in enumerate(tool_names):
                        bx = 10 + i * 85
                        if bx <= mx <= bx + 78 and 33 <= my <= 55:
                            tool = t

                    # brush size buttons
                    if 540 <= mx <= 560 and 8 <= my <= 26:
                        brush_r = max(1, brush_r - 1)
                    if 564 <= mx <= 584 and 8 <= my <= 26:
                        brush_r = min(40, brush_r + 1)

                    # eraser size buttons
                    if 545 <= mx <= 565 and 33 <= my <= 51:
                        eraser_r = max(5, eraser_r - 2)
                    if 569 <= mx <= 589 and 33 <= my <= 51:
                        eraser_r = min(50, eraser_r + 2)

                    # clear button
                    if WIDTH - 55 <= mx <= WIDTH - 7 and 18 <= my <= 42:
                        canvas.fill((255, 255, 255))

                else:
                    # start drawing on canvas
                    drawing = True
                    cx = mx
                    cy = my - TOOLBAR
                    start_x = cx
                    start_y = cy
                    prev_x = cx
                    prev_y = cy

                    if tool == "pencil":
                        pygame.draw.circle(canvas, color, (cx, cy), brush_r)
                    elif tool == "eraser":
                        pygame.draw.circle(canvas, (255, 255, 255), (cx, cy), eraser_r)
                    elif tool in ("rect", "circle"):
                        canvas_backup = canvas.copy()

            if event.type == pygame.MOUSEMOTION and drawing:
                cx = max(0, min(WIDTH - 1, mx))
                cy = max(0, min(HEIGHT - TOOLBAR - 1, my - TOOLBAR))

                if tool == "pencil":
                    pygame.draw.line(canvas, color, (prev_x, prev_y), (cx, cy), brush_r * 2)
                    pygame.draw.circle(canvas, color, (cx, cy), brush_r)
                    prev_x = cx
                    prev_y = cy

                elif tool == "eraser":
                    pygame.draw.circle(canvas, (255, 255, 255), (cx, cy), eraser_r)
                    prev_x = cx
                    prev_y = cy

                elif tool == "rect":
                    # restore backup and redraw rect so user sees preview
                    canvas.blit(canvas_backup, (0, 0))
                    rx = min(start_x, cx)
                    ry = min(start_y, cy)
                    rw = abs(cx - start_x)
                    rh = abs(cy - start_y)
                    pygame.draw.rect(canvas, color, (rx, ry, rw, rh), 2)

                elif tool == "circle":
                    canvas.blit(canvas_backup, (0, 0))
                    center_x = (start_x + cx) // 2
                    center_y = (start_y + cy) // 2
                    radius = int(math.hypot(cx - start_x, cy - start_y) / 2)
                    if radius > 0:
                        pygame.draw.circle(canvas, color, (center_x, center_y), radius, 2)

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if drawing:
                    cx = max(0, min(WIDTH - 1, mx))
                    cy = max(0, min(HEIGHT - TOOLBAR - 1, my - TOOLBAR))

                    # finalize shape
                    if tool == "rect":
                        canvas.blit(canvas_backup, (0, 0))
                        rx = min(start_x, cx)
                        ry = min(start_y, cy)
                        rw = abs(cx - start_x)
                        rh = abs(cy - start_y)
                        pygame.draw.rect(canvas, color, (rx, ry, rw, rh), 2)

                    elif tool == "circle":
                        canvas.blit(canvas_backup, (0, 0))
                        center_x = (start_x + cx) // 2
                        center_y = (start_y + cy) // 2
                        radius = int(math.hypot(cx - start_x, cy - start_y) / 2)
                        if radius > 0:
                            pygame.draw.circle(canvas, color, (center_x, center_y), radius, 2)

                    drawing = False
                    canvas_backup = None

        # draw everything
        screen.fill((255, 255, 255))
        screen.blit(canvas, (0, TOOLBAR))
        draw_toolbar(screen, tool, color, brush_r, eraser_r)

        # show eraser cursor
        if tool == "eraser":
            pygame.draw.circle(screen, (100, 100, 100), (mx, my), eraser_r, 2)

        pygame.display.flip()


main()