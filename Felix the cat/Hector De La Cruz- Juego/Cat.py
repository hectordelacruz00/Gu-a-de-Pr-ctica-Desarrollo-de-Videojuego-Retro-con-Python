import pygame
import sys
from pathlib import Path

pygame.init()

# ================= CONFIG =================
WIDTH, HEIGHT = 1280, 720
FPS = 60
GRAVITY = 0.8
LIVES_START = 3

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Felix The Cat - Retro Adventure")
clock = pygame.time.Clock()

# ================= COLORES =================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (80, 200, 120)
DARK_GREEN = (40, 140, 80)
RED = (200, 0, 0)
YELLOW = (255, 220, 70)
LIGHT_BLUE = (135, 206, 250)
DARK_GRAY = (40, 40, 40)

# ================= FUENTES =================
TITLE_FONT = pygame.font.SysFont("arialblack", 50)
MENU_FONT = pygame.font.SysFont("arialblack", 28)
SMALL_FONT = pygame.font.SysFont("arial", 22)

# ================= ESTADOS =================
MENU = "menu"
GAME = "game"
CONTROLS = "controls"
state = MENU

menu_options = ["JUGAR", "CONTROLES", "SALIR"]
menu_index = 0

# ================= ASSETS =================
ASSETS = Path(".")
PLAYER_SIZE = (100, 100)
ENEMY_SIZE = (100, 100)
GOAL_SIZE = (140, 140)

# Cargar sprites
player_img = pygame.image.load(ASSETS / "felix.png").convert_alpha()
player_img = pygame.transform.scale(player_img, PLAYER_SIZE)

enemy_img = pygame.image.load(ASSETS / "enemy.png").convert_alpha()
enemy_img = pygame.transform.scale(enemy_img, ENEMY_SIZE)

goal_img = pygame.image.load(ASSETS / "goal.png").convert_alpha()
goal_img = pygame.transform.scale(goal_img, GOAL_SIZE)

# ================= CLASES =================
class Player:
    def __init__(self):
        self.start_x = 100
        self.start_y = 450
        self.rect = pygame.Rect(self.start_x, self.start_y, *PLAYER_SIZE)
        self.vel_y = 0
        self.speed = 6
        self.jump_power = -16
        self.on_ground = False

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        self.rect.left = max(self.rect.left, 0)
        self.rect.right = min(self.rect.right, WIDTH)

    def jump(self):
        if self.on_ground:
            self.vel_y = self.jump_power
            self.on_ground = False

    def apply_gravity(self, platforms):
        self.vel_y += GRAVITY
        self.rect.y += self.vel_y
        self.on_ground = False
        for p in platforms:
            if self.rect.colliderect(p) and self.vel_y >= 0:
                self.rect.bottom = p.top
                self.vel_y = 0
                self.on_ground = True

    def reset(self):
        self.rect.topleft = (self.start_x, self.start_y)
        self.vel_y = 0

    def draw(self):
        screen.blit(player_img, self.rect)


class Enemy:
    def __init__(self, x, y, left, right):
        self.rect = pygame.Rect(x, y, *ENEMY_SIZE)
        self.speed = 3
        self.left = left
        self.right = right

    def move(self):
        self.rect.x += self.speed
        if self.rect.left <= self.left or self.rect.right >= self.right:
            self.speed *= -1

    def draw(self):
        screen.blit(enemy_img, self.rect)


class Goal:
    def __init__(self, x=1050, y=240):
        self.rect = pygame.Rect(x, y, *GOAL_SIZE)

    def draw(self):
        screen.blit(goal_img, self.rect)

# ================= NIVELES =================
levels = [
    {   # Nivel 1
        "platforms": [
            pygame.Rect(0, HEIGHT - 50, WIDTH, 50),
            pygame.Rect(300, 520, 300, 20),
            pygame.Rect(700, 420, 250, 20),
            pygame.Rect(450, 320, 200, 20),
        ],
        "enemy": {"x": 500, "y": 470, "left": 500, "right": 800},
        "goal": {"x": 1050, "y": 240}
    },
    {   # Nivel 2
        "platforms": [
            pygame.Rect(0, HEIGHT - 50, WIDTH, 50),
            pygame.Rect(200, 550, 200, 20),
            pygame.Rect(500, 450, 250, 20),
            pygame.Rect(800, 350, 150, 20),
            pygame.Rect(100, 300, 150, 20),
        ],
        "enemy": {"x": 400, "y": 500, "left": 400, "right": 700},
        "goal": {"x": 1100, "y": 260}
    }
]

current_level = 0

# ================= INSTANCIAS =================
player = Player()
enemy = Enemy(500, 470, 500, 800)
goal = Goal()
lives = LIVES_START

# ================= FUNCIONES =================
def load_level(level_index):
    global platforms, enemy, goal
    level = levels[level_index]
    platforms = level["platforms"]
    enemy_data = level["enemy"]
    goal_data = level["goal"]
    
    enemy.rect.topleft = (enemy_data["x"], enemy_data["y"])
    enemy.left = enemy_data["left"]
    enemy.right = enemy_data["right"]
    
    goal.rect.topleft = (goal_data["x"], goal_data["y"])
    
    player.reset()

def draw_lives(lives):
    for i in range(lives):
        x = 10 + i * 35
        y = 10
        pygame.draw.rect(screen, RED, (x + 2, y, 6, 12))
        pygame.draw.rect(screen, RED, (x + 8, y, 6, 12))
        pygame.draw.polygon(screen, RED, [(x, y + 6), (x + 16, y + 6), (x + 8, y + 20)])

def draw_menu():
    screen.fill(LIGHT_BLUE)
    title_surface = TITLE_FONT.render("FELIX THE CAT", True, BLACK)
    title_rect = title_surface.get_rect(center=(WIDTH // 2, 120))
    screen.blit(title_surface, title_rect)

    for i, option in enumerate(menu_options):
        color = BLACK if i == menu_index else (100, 100, 100)
        text = MENU_FONT.render(option, True, color)
        screen.blit(text, (WIDTH // 2 - 100, 300 + i * 60))

def draw_controls():
    screen.fill(LIGHT_BLUE)
    title_surface = TITLE_FONT.render("CONTROLES", True, BLACK)
    title_rect = title_surface.get_rect(center=(WIDTH // 2, 80))
    pygame.draw.rect(screen, YELLOW, title_rect.inflate(30, 20))
    pygame.draw.rect(screen, BLACK, title_rect.inflate(30, 20), 3)
    screen.blit(title_surface, title_rect)

    controls = [
        ("Moverse", "Flechas / A / D"),
        ("Saltar", "Barra espaciadora"),
        ("Volver al menú", "ESC"),
    ]
    start_y = 180
    button_width = 450
    button_height = 60
    spacing = 30
    for i, (action, key) in enumerate(controls):
        rect = pygame.Rect(WIDTH // 2 - button_width // 2,
                           start_y + i * (button_height + spacing),
                           button_width, button_height)
        pygame.draw.rect(screen, DARK_GRAY, rect)
        pygame.draw.rect(screen, YELLOW, rect, 3)
        action_surface = MENU_FONT.render(action, True, WHITE)
        action_rect = action_surface.get_rect(midleft=(rect.x + 15, rect.centery))
        screen.blit(action_surface, action_rect)
        key_surface = MENU_FONT.render(key, True, LIGHT_BLUE)
        key_rect = key_surface.get_rect(midright=(rect.x + rect.width - 15, rect.centery))
        screen.blit(key_surface, key_rect)
    back_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 80, 300, 50)
    pygame.draw.rect(screen, YELLOW, back_rect)
    pygame.draw.rect(screen, BLACK, back_rect, 3)
    back_surface = SMALL_FONT.render("Presiona ESC para volver", True, BLACK)
    back_rect_text = back_surface.get_rect(center=back_rect.center)
    screen.blit(back_surface, back_rect_text)

def draw_game():
    screen.fill(LIGHT_BLUE)
    for p in platforms:
        pygame.draw.rect(screen, GREEN, p)
        pygame.draw.rect(screen, DARK_GREEN, p, 3)
    player.draw()
    enemy.draw()
    goal.draw()
    draw_lives(lives)

# ================= INICIALIZAR PRIMER NIVEL =================
load_level(current_level)

# ================= LOOP PRINCIPAL =================
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if state == MENU and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                menu_index = (menu_index - 1) % len(menu_options)
            if event.key == pygame.K_DOWN:
                menu_index = (menu_index + 1) % len(menu_options)
            if event.key == pygame.K_RETURN:
                if menu_options[menu_index] == "JUGAR":
                    state = GAME
                elif menu_options[menu_index] == "CONTROLES":
                    state = CONTROLS
                else:
                    pygame.quit()
                    sys.exit()
        elif state == CONTROLS and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                state = MENU
        elif state == GAME and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player.jump()

    keys = pygame.key.get_pressed()

    if state == MENU:
        draw_menu()
    elif state == CONTROLS:
        draw_controls()
    elif state == GAME:
        player.move(keys)
        player.apply_gravity(platforms)
        enemy.move()

        if player.rect.colliderect(enemy.rect):
            lives -= 1
            player.reset()
            pygame.time.delay(300)
            if lives <= 0:
                lives = LIVES_START
                current_level = 0
                state = MENU

        if player.rect.colliderect(goal.rect):
            current_level += 1
            if current_level >= len(levels):
                lives = LIVES_START
                current_level = 0
                state = MENU
            else:
                load_level(current_level)

        draw_game()

    pygame.display.flip()
    clock.tick(FPS)
