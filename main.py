import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cozy Voxel Axolotl Pond — Minecraft Style")
clock = pygame.time.Clock()

# Palette Voxel / Minecraft Nocturne & Cherry Blossom
SKY_BG = (16, 18, 34)
GRASS_TOP = (92, 168, 78)
GRASS_SIDE = (72, 136, 62)
DIRT_BLOCK = (118, 82, 56)
DIRT_DARK = (92, 62, 42)
WATER_DEEP = (28, 74, 128)
WATER_TOP = (48, 118, 185)
WATER_HIGHLIGHT = (95, 168, 225)
CHERRY_PINK = (255, 178, 210)
CHERRY_DARK = (232, 135, 175)
LANTERN_FRAME = (48, 52, 68)
LANTERN_GLOW = (255, 215, 110)
GLOW_BERRY = (255, 195, 75)
OUTLINE = (24, 22, 34)
TEXT_COLOR = (245, 246, 255)
GRAY = (138, 146, 172)

AXOLOTL_VARIANTS = [
    {"name": "Rose Leucistique", "body": (252, 182, 206), "gills": (235, 85, 135), "belly": (255, 218, 232)},
    {"name": "Doré", "body": (250, 212, 95), "gills": (235, 145, 45), "belly": (255, 236, 165)},
    {"name": "Cyan", "body": (165, 235, 245), "gills": (75, 175, 215), "belly": (215, 248, 255)},
    {"name": "Bleu Rare", "body": (115, 138, 235), "gills": (245, 145, 85), "belly": (168, 186, 252)},
]

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class PixelHeart:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vy = random.uniform(-1.3, -0.8)
        self.life = 75
        self.max_life = 75

    def update(self):
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        s = pygame.Surface((18, 16), pygame.SRCALPHA)
        col = (255, 95, 135, alpha)
        # Cœur carré style Minecraft (pixels 3x3)
        pixels = [
            (1, 0), (2, 0), (4, 0), (5, 0),
            (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
            (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2),
            (1, 3), (2, 3), (3, 3), (4, 3), (5, 3),
            (2, 4), (3, 4), (4, 4),
            (3, 5),
        ]
        for px, py in pixels:
            pygame.draw.rect(s, col, (px * 2, py * 2, 2, 2))
        surface.blit(s, (int(self.x) - 7, int(self.y) - 6))


class CherryPetal:
    def __init__(self, water_y):
        self.x = random.uniform(40, WIDTH - 40)
        self.y = random.uniform(75, water_y - 40)
        self.water_y = water_y
        self.vx = random.uniform(-0.4, 0.4)
        self.vy = random.uniform(0.6, 1.2)
        self.phase = random.uniform(0, math.pi * 2)
        self.floating = False
        self.float_life = 180

    def update(self):
        self.phase += 0.05
        if not self.floating:
            self.x += self.vx + math.sin(self.phase) * 0.45
            self.y += self.vy
            if self.y >= self.water_y + random.uniform(-2, 12):
                self.floating = True
        else:
            self.x += math.sin(self.phase * 0.5) * 0.2
            self.float_life -= 1

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        pygame.draw.rect(surface, CHERRY_PINK, (ix, iy, 6, 4))
        pygame.draw.rect(surface, CHERRY_DARK, (ix + 2, iy + 2, 4, 3))


class GlowBerry:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.phase += 0.08
        self.y += math.sin(self.phase) * 0.25

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        # Halo doré cubique
        halo = pygame.Surface((26, 26), pygame.SRCALPHA)
        pygame.draw.rect(halo, (*GLOW_BERRY, 55), (0, 0, 26, 26))
        surface.blit(halo, (ix - 13, iy - 13))
        # Baie lumineuse en pixels
        pygame.draw.rect(surface, OUTLINE, (ix - 6, iy - 6, 12, 12))
        pygame.draw.rect(surface, GLOW_BERRY, (ix - 4, iy - 4, 8, 8))
        pygame.draw.rect(surface, (255, 248, 200), (ix - 2, iy - 2, 4, 4))


class VoxelAxolotl:
    def __init__(self, x, y, variant):
        self.x = float(x)
        self.y = float(y)
        self.variant = variant
        self.vx = random.choice([-1.1, 1.1])
        self.vy = random.uniform(-0.3, 0.3)
        self.facing_right = self.vx > 0
        self.swim_phase = random.uniform(0, math.pi * 2)
        self.change_timer = random.randint(60, 150)

    def update(self, berries, hearts, bounds):
        left, top, right, bottom = bounds
        self.swim_phase += 0.14

        target_berry = None
        if berries:
            target_berry = min(berries, key=lambda b: math.hypot(b.x - self.x, b.y - self.y))

        if target_berry:
            dx = target_berry.x - self.x
            dy = target_berry.y - self.y
            dist = math.hypot(dx, dy)
            if dist > 4:
                self.vx = (dx / dist) * 1.75
                self.vy = (dy / dist) * 1.35
                self.facing_right = self.vx >= 0
            if dist < 24:
                berries.remove(target_berry)
                for _ in range(4):
                    hearts.append(PixelHeart(self.x + random.randint(-14, 14), self.y - 24))
        else:
            self.change_timer -= 1
            if self.change_timer <= 0:
                self.change_timer = random.randint(70, 160)
                self.vx = random.uniform(-1.3, 1.3)
                if abs(self.vx) < 0.4:
                    self.vx = 0.8 if random.random() < 0.5 else -0.8
                self.vy = random.uniform(-0.45, 0.45)
                self.facing_right = self.vx >= 0

        self.x += self.vx
        self.y += self.vy

        if self.x < left + 55:
            self.x = left + 55
            self.vx = abs(self.vx)
            self.facing_right = True
        elif self.x > right - 55:
            self.x = right - 55
            self.vx = -abs(self.vx)
            self.facing_right = False

        if self.y < top + 28:
            self.y = top + 28
            self.vy = abs(self.vy)
        elif self.y > bottom - 28:
            self.y = bottom - 28
            self.vy = -abs(self.vy)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        d = 1 if self.facing_right else -1
        bob = int(math.sin(self.swim_phase) * 2)
        tail_wag = int(math.sin(self.swim_phase * 1.5) * 4)

        body_col = self.variant["body"]
        gill_col = self.variant["gills"]
        belly_col = self.variant["belly"]

        # Queue cubique ondulante à l'arrière
        tail_x = ix - d * 34
        pygame.draw.rect(surface, OUTLINE, (tail_x - 12, iy - 6 + bob + tail_wag, 24, 12))
        pygame.draw.rect(surface, body_col, (tail_x - 10, iy - 4 + bob + tail_wag, 20, 8))
        pygame.draw.rect(surface, gill_col, (tail_x - 8, iy - 7 + bob + tail_wag, 16, 3))

        # Corps cubique principal
        pygame.draw.rect(surface, OUTLINE, (ix - 22, iy - 12 + bob, 44, 24))
        pygame.draw.rect(surface, body_col, (ix - 20, iy - 10 + bob, 40, 20))
        pygame.draw.rect(surface, belly_col, (ix - 16, iy + 2 + bob, 32, 6))

        # Petites pattes cubiques qui pagaient
        leg_shift = int(math.cos(self.swim_phase) * 3)
        pygame.draw.rect(surface, OUTLINE, (ix - 14 + leg_shift, iy + 10 + bob, 8, 8))
        pygame.draw.rect(surface, body_col, (ix - 12 + leg_shift, iy + 10 + bob, 4, 6))
        pygame.draw.rect(surface, OUTLINE, (ix + 8 - leg_shift, iy + 10 + bob, 8, 8))
        pygame.draw.rect(surface, body_col, (ix + 10 - leg_shift, iy + 10 + bob, 4, 6))

        # Tête cubique à l'avant
        head_x = ix + d * 22
        pygame.draw.rect(surface, OUTLINE, (head_x - 15, iy - 15 + bob, 30, 28))
        pygame.draw.rect(surface, body_col, (head_x - 13, iy - 13 + bob, 26, 24))

        # Branchies externes caractéristiques (3 touffes pixelisées de chaque côté)
        for gy in (-11, -4, 3):
            gx_back = head_x - d * 15
            pygame.draw.rect(surface, OUTLINE, (gx_back - 5, iy + gy - 1 + bob, 10, 6))
            pygame.draw.rect(surface, gill_col, (gx_back - 4, iy + gy + bob, 8, 4))

        # Yeux noirs écartés et petit sourire pixel art
        eye_front = head_x + d * 7
        eye_side = head_x - d * 2
        pygame.draw.rect(surface, (20, 20, 28), (eye_front - 2, iy - 5 + bob, 5, 5))
        pygame.draw.rect(surface, (20, 20, 28), (eye_side - 2, iy - 5 + bob, 5, 5))
        pygame.draw.rect(surface, gill_col, (head_x + d * 1, iy + 3 + bob, 6, 3))


def draw_voxel_scene(surface, water_top_y, lanterns, ticks):
    surface.fill(SKY_BG)

    # Étoiles carrées style Minecraft dans le ciel nocturne
    for i in range(28):
        sx = (i * 137 + 45) % (WIDTH - 60) + 30
        sy = (i * 73 + 85) % (water_top_y - 110) + 80
        if math.sin(ticks * 0.003 + i) > -0.3:
            pygame.draw.rect(surface, (235, 242, 255), (sx, sy, 4, 4))

    # Lune carrée style Minecraft en haut à droite
    moon_x, moon_y = WIDTH - 155, 115
    pygame.draw.rect(surface, (255, 246, 210), (moon_x, moon_y, 44, 44))
    pygame.draw.rect(surface, (238, 224, 175), (moon_x + 8, moon_y + 8, 12, 12))
    pygame.draw.rect(surface, (238, 224, 175), (moon_x + 24, moon_y + 22, 10, 10))

    # Lanternes cubiques suspendues
    for lx, ly in lanterns:
        sway = int(math.sin(ticks * 0.0025 + lx) * 3)
        pygame.draw.line(surface, LANTERN_FRAME, (lx, 75), (lx + sway, ly), 2)
        # Halo chaud
        halo = pygame.Surface((76, 76), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*LANTERN_GLOW, 38), (38, 38), 38)
        surface.blit(halo, (lx + sway - 38, ly + 12 - 38))
        # Corps cubique de la lanterne
        pygame.draw.rect(surface, LANTERN_FRAME, (lx + sway - 10, ly, 20, 24))
        pygame.draw.rect(surface, LANTERN_GLOW, (lx + sway - 6, ly + 5, 12, 14))
        pygame.draw.rect(surface, (255, 250, 220), (lx + sway - 3, ly + 8, 6, 8))

    # Bassin d'eau central (style coupe voxel)
    pond_left = 120
    pond_right = WIDTH - 120
    pond_bottom = HEIGHT - 50

    pygame.draw.rect(surface, WATER_DEEP, (pond_left, water_top_y, pond_right - pond_left, pond_bottom - water_top_y))
    pygame.draw.rect(surface, WATER_TOP, (pond_left, water_top_y, pond_right - pond_left, 22))
    # Reflets pixelisés à la surface de l'eau
    for rx in range(pond_left + 24, pond_right - 40, 64):
        shift = int(math.sin(ticks * 0.003 + rx) * 8)
        pygame.draw.rect(surface, WATER_HIGHLIGHT, (rx + shift, water_top_y + 6, 26, 4))

    # Blocs d'herbe et de terre sur les berges gauche, droite et fond
    block_size = 40
    # Berge gauche
    for bx in range(0, pond_left, block_size):
        for by in range(water_top_y - 20, HEIGHT, block_size):
            pygame.draw.rect(surface, DIRT_BLOCK, (bx, by, block_size, block_size))
            pygame.draw.rect(surface, OUTLINE, (bx, by, block_size, block_size), 2)
            if by == water_top_y - 20:
                pygame.draw.rect(surface, GRASS_TOP, (bx, by, block_size, 12))
                pygame.draw.rect(surface, GRASS_SIDE, (bx, by + 12, block_size, 6))

    # Berge droite
    for bx in range(pond_right, WIDTH, block_size):
        for by in range(water_top_y - 20, HEIGHT, block_size):
            pygame.draw.rect(surface, DIRT_BLOCK, (bx, by, block_size, block_size))
            pygame.draw.rect(surface, OUTLINE, (bx, by, block_size, block_size), 2)
            if by == water_top_y - 20:
                pygame.draw.rect(surface, GRASS_TOP, (bx, by, block_size, 12))
                pygame.draw.rect(surface, GRASS_SIDE, (bx, by + 12, block_size, 6))

    # Fond du bassin (blocs de terre & sable)
    for bx in range(pond_left, pond_right, block_size):
        pygame.draw.rect(surface, DIRT_DARK, (bx, pond_bottom, block_size, HEIGHT - pond_bottom))
        pygame.draw.rect(surface, OUTLINE, (bx, pond_bottom, block_size, HEIGHT - pond_bottom), 2)


water_top_y = 290
pond_bounds = (120, water_top_y, WIDTH - 120, HEIGHT - 50)

axolotls = [
    VoxelAxolotl(WIDTH // 2 - 90, water_top_y + 110, AXOLOTL_VARIANTS[0]),
    VoxelAxolotl(WIDTH // 2 + 110, water_top_y + 185, AXOLOTL_VARIANTS[1]),
    VoxelAxolotl(WIDTH // 2, water_top_y + 235, AXOLOTL_VARIANTS[2]),
]
berries = []
hearts = []
petals = [CherryPetal(water_top_y) for _ in range(22)]
lanterns = [(190, 155), (WIDTH - 230, 175)]

running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mx, my = mouse_pos
                if pond_bounds[0] + 20 < mx < pond_bounds[2] - 20 and pond_bounds[1] + 15 < my < pond_bounds[3] - 15:
                    berries.append(GlowBerry(mx, my))

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                if len(axolotls) < 8:
                    # 15% de chance d'obtenir le rare axolotl bleu !
                    variant = AXOLOTL_VARIANTS[3] if random.random() < 0.15 else random.choice(AXOLOTL_VARIANTS[:3])
                    ax = random.uniform(pond_bounds[0] + 70, pond_bounds[2] - 70)
                    ay = random.uniform(pond_bounds[1] + 50, pond_bounds[3] - 45)
                    axolotls.append(VoxelAxolotl(ax, ay, variant))
            elif event.key == pygame.K_l:
                if len(lanterns) < 6:
                    lanterns.append((random.randint(150, WIDTH - 150), random.randint(120, 210)))
            elif event.key == pygame.K_r:
                axolotls = [
                    VoxelAxolotl(WIDTH // 2 - 90, water_top_y + 110, AXOLOTL_VARIANTS[0]),
                    VoxelAxolotl(WIDTH // 2 + 110, water_top_y + 185, AXOLOTL_VARIANTS[1]),
                ]
                berries = []
                hearts = []

    if len(petals) < 28 and random.random() < 0.08:
        petals.append(CherryPetal(water_top_y))

    for p in petals[:]:
        p.update()
        if p.floating and p.float_life <= 0:
            petals.remove(p)

    for b in berries:
        b.update()

    for axo in axolotls:
        axo.update(berries, hearts, pond_bounds)

    for h in hearts[:]:
        h.update()
        if h.life <= 0:
            hearts.remove(h)

    # --- RENDU GRAPHIQUE ---
    draw_voxel_scene(screen, water_top_y, lanterns, pygame.time.get_ticks())

    for p in petals:
        p.draw(screen)

    for b in berries:
        b.draw(screen)

    for axo in axolotls:
        axo.draw(screen)

    for h in hearts:
        h.draw(screen)

    # --- HUD ET INSTRUCTIONS ---
    title_txt = font_medium.render("VOXEL AXOLOTL POND — BASSIN CHERRY BLOSSOM", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(
        f"Axolotls : {len(axolotls)} | Baies lumineuses : {len(berries)} | Lanternes : {len(lanterns)}",
        True,
        CHERRY_PINK,
    )
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("CLIC DANS L'EAU : Baie lumineuse | A : Ajouter Axolotl | L : Lanterne | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()