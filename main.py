import json
import math
import os
import random
import pygame
import asyncio

# ============================================================
# NEON ARENA — roguelite arena shooter
# ============================================================

pygame.init()

WIDTH, HEIGHT = 1920, 1080
FPS = 60
SAVE_FILE = "neon_save.json"

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON ARENA")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("consolas", 19)
SMALL = pygame.font.SysFont("consolas", 15)
TITLE = pygame.font.SysFont("consolas", 48, bold=True)
BIG = pygame.font.SysFont("consolas", 34, bold=True)

BG = (10, 13, 27)
PANEL = (22, 29, 49)
PANEL_HOVER = (35, 47, 73)
WHITE = (235, 242, 255)
MUTED = (155, 170, 195)
CYAN = (55, 225, 255)
GOLD = (255, 211, 80)
RED = (255, 75, 100)
PURPLE = (190, 105, 255)
GREEN = (90, 245, 160)

DIFFICULTIES = {
    "EASY": {
        "rounds": 5,
        "enemy_hp": 0.75,
        "enemy_speed": 0.88,
        "spawn": 1.0,
        "reward": 0.75,
        "description": "5 rund • spokojniejsi przeciwnicy",
    },
    "NORMAL": {
        "rounds": 7,
        "enemy_hp": 1.0,
        "enemy_speed": 1.0,
        "spawn": 1.0,
        "reward": 1.35,
        "description": "7 rund • standardowe wyzwanie",
    },
    "HARD": {
        "rounds": 10,
        "enemy_hp": 1.35,
        "enemy_speed": 1.12,
        "spawn": 1.18,
        "reward": 2.0,
        "description": "10 rund • wrogowie wytrzymalsi i szybsi",
    },
    "NIGHTMARE": {
        "rounds": 15,
        "enemy_hp": 1.8,
        "enemy_speed": 1.28,
        "spawn": 1.35,
        "reward": 3.0,
        "description": "15 rund • ekstremalne wyzwanie",
    },
}

CHARACTERS = {
    "CYBER SOLDIER": {
        "hp": 5,
        "speed": 275,
        "damage": 1.10,
        "color": CYAN,
        "passive": "+10% obrażeń",
        "ability": "ENERGY BLAST",
        "description": "Uniwersalny wojownik.",
    },
    "SHADOW": {
        "hp": 3,
        "speed": 355,
        "damage": 1.0,
        "color": PURPLE,
        "passive": "+30% szybkości, szybszy dash",
        "ability": "CLOAK",
        "description": "Szybka postać nastawiona na uniki.",
    },
    "TITAN": {
        "hp": 10,
        "speed": 220,
        "damage": 0.95,
        "color": (255, 150, 90),
        "passive": "redukcja otrzymywanych obrażeń",
        "ability": "ENERGY SHIELD",
        "description": "Powolny i wytrzymały.",
    },
    "ENGINEER": {
        "hp": 5,
        "speed": 275,
        "damage": 1.0,
        "color": GREEN,
        "passive": "+1 pocisk, automatyczny dron",
        "ability": "DEPLOY DRONE",
        "description": "Dron automatycznie atakuje wrogów.",
    },
    "PHANTOM": {
        "hp": 4,
        "speed": 300,
        "damage": 1.0,
        "color": (255, 85, 205),
        "passive": "wrogowie czasami wybuchają po śmierci",
        "ability": "VOID BLAST",
        "description": "Eksplozje pomagają niszczyć grupy.",
    },
}

CHARACTER_COSTS = {
    "SHADOW": 250,
    "TITAN": 350,
    "ENGINEER": 450,
    "PHANTOM": 550,
}

UPGRADE_DATA = {
    "max_hp": {
        "name": "Maksymalne HP",
        "max": 10,
        "base_cost": 150,
        "description": "+1 maksymalne HP za poziom",
    },
    "damage": {
        "name": "Obrażenia",
        "max": 10,
        "base_cost": 180,
        "description": "+5% obrażeń za poziom",
    },
    "movement_speed": {
        "name": "Szybkość ruchu",
        "max": 10,
        "base_cost": 120,
        "description": "+3% szybkości za poziom",
    },
    "magnet": {
        "name": "Magnes XP",
        "max": 10,
        "base_cost": 100,
        "description": "+10% zasięgu zbierania XP",
    },
    "credits": {
        "name": "Premia Credits",
        "max": 10,
        "base_cost": 160,
        "description": "+5% Credits za rozgrywkę",
    },
}


# ============================================================
# SAVE SYSTEM
# ============================================================

def default_save():
    return {
        "credits": 0,
        "energy_cores": 0,
        "best_score": 0,
        "total_kills": 0,
        "wins": 0,
        "runs": 0,
        "unlocked_characters": ["CYBER SOLDIER"],
        "selected_character": "CYBER SOLDIER",
        "selected_difficulty": "EASY",
        "permanent_upgrades": {
            "max_hp": 0,
            "damage": 0,
            "movement_speed": 0,
            "magnet": 0,
            "credits": 0,
        },
    }


def load_save():
    data = default_save()

    try:
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, "r", encoding="utf-8") as file:
                loaded = json.load(file)

            data.update(loaded)
            data["permanent_upgrades"] = {
                **default_save()["permanent_upgrades"],
                **loaded.get("permanent_upgrades", {}),
            }
    except (OSError, json.JSONDecodeError, TypeError):
        pass

    if data["selected_character"] not in data["unlocked_characters"]:
        data["selected_character"] = "CYBER SOLDIER"

    if data["selected_difficulty"] not in DIFFICULTIES:
        data["selected_difficulty"] = "EASY"

    return data


def save_progress():
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            json.dump(profile, file, indent=2, ensure_ascii=False)
    except OSError:
        pass


profile = load_save()


# ============================================================
# UI UTILITIES
# ============================================================

def draw_text(surface, text, font, color, x, y, center=False):
    image = font.render(str(text), True, color)
    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    surface.blit(image, rect)
    return rect


def draw_bar(surface, x, y, width, height, ratio, color, back=(43, 49, 68)):
    ratio = max(0, min(1, ratio))
    pygame.draw.rect(surface, back, (x, y, width, height), border_radius=5)

    if ratio > 0:
        pygame.draw.rect(
            surface,
            color,
            (x, y, max(1, int(width * ratio)), height),
            border_radius=5,
        )


def button(surface, rect, text, mouse_pos, accent=CYAN, font=FONT):
    hovered = rect.collidepoint(mouse_pos)
    fill = PANEL_HOVER if hovered else PANEL
    pygame.draw.rect(surface, fill, rect, border_radius=9)
    pygame.draw.rect(
        surface,
        accent if hovered else (65, 78, 105),
        rect,
        2,
        border_radius=9,
    )
    draw_text(surface, text, font, WHITE, rect.centerx, rect.centery, True)
    return rect


def draw_background(surface, time_value=0):
    surface.fill(BG)

    offset = int(time_value * 8) % 50
    for x in range(-50 + offset, WIDTH + 50, 50):
        pygame.draw.line(surface, (19, 25, 43), (x, 0), (x, HEIGHT))
    for y in range(-50 + offset, HEIGHT + 50, 50):
        pygame.draw.line(surface, (19, 25, 43), (0, y), (WIDTH, y))

    pygame.draw.rect(surface, (35, 95, 120), (10, 10, WIDTH - 20, HEIGHT - 20), 1)


def wrap_text(text, font, max_width):
    result = []
    line = ""

    for word in text.split():
        test = f"{line} {word}".strip()

        if font.size(test)[0] > max_width and line:
            result.append(line)
            line = word
        else:
            line = test

    if line:
        result.append(line)

    return result


# ============================================================
# ENEMIES AND PROJECTILES
# ============================================================

ENEMY_INFO = {
    "Runner": {"color": RED, "radius": 13, "speed": 185, "hp": 1, "xp": 8},
    "Chaser": {"color": (255, 145, 70), "radius": 18, "speed": 105, "hp": 2, "xp": 12},
    "Swarm": {"color": GREEN, "radius": 10, "speed": 150, "hp": 1, "xp": 6},
    "Tank": {"color": PURPLE, "radius": 25, "speed": 58, "hp": 8, "xp": 28},
    "Shooter": {"color": GOLD, "radius": 17, "speed": 65, "hp": 3, "xp": 20},
}


class Bullet:
    def __init__(self, position, direction, damage, speed=680, color=CYAN, pierce=0):
        self.pos = pygame.Vector2(position)
        self.vel = pygame.Vector2(direction).normalize() * speed
        self.damage = damage
        self.color = color
        self.radius = 5
        self.pierce = pierce
        self.hit = set()
        self.life = 2.0

    def update(self, dt):
        self.pos += self.vel * dt
        self.life -= dt

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, self.pos, self.radius)
        pygame.draw.circle(surface, WHITE, self.pos, 2)

    def dead(self):
        return (
            self.life <= 0
            or self.pos.x < -25
            or self.pos.x > WIDTH + 25
            or self.pos.y < -25
            or self.pos.y > HEIGHT + 25
        )


class EnemyBullet:
    def __init__(self, position, direction):
        self.pos = pygame.Vector2(position)
        self.vel = pygame.Vector2(direction).normalize() * 310
        self.radius = 6
        self.life = 3

    def update(self, dt):
        self.pos += self.vel * dt
        self.life -= dt

    def draw(self, surface):
        pygame.draw.circle(surface, RED, self.pos, self.radius)
        pygame.draw.circle(surface, (255, 190, 195), self.pos, 2)

    def dead(self):
        return (
            self.life <= 0
            or self.pos.x < -30
            or self.pos.x > WIDTH + 30
            or self.pos.y < -30
            or self.pos.y > HEIGHT + 30
        )


class Crystal:
    def __init__(self, position, value):
        self.pos = pygame.Vector2(position)
        self.value = value

    def update(self, dt, player, magnet_range):
        direction = player - self.pos
        distance = direction.length()

        if 0 < distance < magnet_range:
            self.pos += direction.normalize() * 300 * dt

    def draw(self, surface):
        x, y = self.pos
        points = [(x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y)]
        pygame.draw.polygon(surface, CYAN, points)
        pygame.draw.polygon(surface, WHITE, points, 1)


class Particle:
    def __init__(self, position, color):
        self.pos = pygame.Vector2(position)
        angle = random.random() * math.tau
        speed = random.uniform(50, 230)
        self.vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
        self.color = color
        self.life = random.uniform(0.2, 0.48)
        self.lifetime = self.life

    def update(self, dt):
        self.pos += self.vel * dt
        self.vel *= 0.92
        self.life -= dt

    def draw(self, surface):
        if self.life > 0:
            radius = max(1, int(4 * self.life / self.lifetime))
            pygame.draw.circle(surface, self.color, self.pos, radius)


class Enemy:
    def __init__(self, kind, round_number, difficulty, boss=False):
        self.boss = boss
        self.kind = kind
        self.shooter_timer = random.uniform(1.0, 1.8)
        self.summon_timer = 4.0
        self.attack_timer = 2.8
        self.attack_phase = 0
        self.charge_timer = 0
        self.charge_direction = pygame.Vector2(0, 0)

        side = random.choice(("top", "bottom", "left", "right"))

        if side == "top":
            x, y = random.randint(30, WIDTH - 30), -40
        elif side == "bottom":
            x, y = random.randint(30, WIDTH - 30), HEIGHT + 40
        elif side == "left":
            x, y = -40, random.randint(30, HEIGHT - 30)
        else:
            x, y = WIDTH + 40, random.randint(30, HEIGHT - 30)

        self.pos = pygame.Vector2(x, y)
        diff = DIFFICULTIES[difficulty]

        if boss:
            self.name = "MECHA BEAST"
            self.color = (255, 55, 115)
            self.radius = 52
            self.speed = 95 + round_number * 3
            self.max_hp = int((320 + round_number * 55) * diff["enemy_hp"])
            self.hp = self.max_hp
            self.xp = 320 + round_number * 35
            self.shooter_timer = 1.0
            self.summon_timer = 3.5
            self.attack_timer = 2.8
        else:
            info = ENEMY_INFO[kind]
            self.name = kind
            self.color = info["color"]
            self.radius = info["radius"]
            self.speed = info["speed"] * diff["enemy_speed"] * (1 + round_number * 0.025)
            self.max_hp = max(
                1,
                int((info["hp"] + round_number // 3) * diff["enemy_hp"]),
            )
            self.hp = self.max_hp
            self.xp = info["xp"] + round_number

    def update(self, dt, player, enemy_bullets, extra_enemies):
        direction = player - self.pos
        distance = direction.length()

        if self.boss:
            # W drugiej fazie boss przyspiesza i częściej atakuje.
            enraged = self.hp <= self.max_hp * 0.5
            move_speed = self.speed * (1.45 if enraged else 1.0)

            if self.charge_timer > 0:
                self.pos += self.charge_direction * 650 * dt
                self.charge_timer -= dt
            elif distance > 0:
                self.pos += direction.normalize() * move_speed * dt

            # Przywoływanie grupy Runnerów.
            self.summon_timer -= dt
            if self.summon_timer <= 0:
                self.summon_timer = 3.2 if enraged else 4.5
                amount = 5 if enraged else 3

                for _ in range(amount):
                    extra_enemies.append(("Runner", self.pos.copy()))

            # Pięć pocisków kierowanych w stronę gracza.
            self.shooter_timer -= dt
            if self.shooter_timer <= 0 and distance > 0:
                self.shooter_timer = 0.9 if enraged else 1.35
                base_angle = math.atan2(direction.y, direction.x)
                offsets = (-0.52, -0.26, 0, 0.26, 0.52)

                for offset in offsets:
                    shot_dir = pygame.Vector2(
                        math.cos(base_angle + offset),
                        math.sin(base_angle + offset),
                    )
                    enemy_bullets.append(EnemyBullet(self.pos, shot_dir))

            # Zmieniane ataki specjalne.
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                self.attack_timer = 2.4 if enraged else 3.5
                self.attack_phase = (self.attack_phase + 1) % 4

                if self.attack_phase == 0:
                    # Okrąg pocisków.
                    count = 24 if enraged else 18
                    for i in range(count):
                        angle = math.tau * i / count
                        shot_dir = pygame.Vector2(math.cos(angle), math.sin(angle))
                        enemy_bullets.append(EnemyBullet(self.pos, shot_dir))

                elif self.attack_phase == 1 and distance > 0:
                    # Szeroki wachlarz skierowany na gracza.
                    base_angle = math.atan2(direction.y, direction.x)
                    for offset in (-0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75):
                        shot_dir = pygame.Vector2(
                            math.cos(base_angle + offset),
                            math.sin(base_angle + offset),
                        )
                        enemy_bullets.append(EnemyBullet(self.pos, shot_dir))

                elif self.attack_phase == 2:
                    # Dwa okręgi pocisków w przeciwnych kierunkach.
                    count = 14
                    for i in range(count):
                        angle = math.tau * i / count
                        for extra_angle in (0, math.pi / count):
                            shot_dir = pygame.Vector2(
                                math.cos(angle + extra_angle),
                                math.sin(angle + extra_angle),
                            )
                            enemy_bullets.append(EnemyBullet(self.pos, shot_dir))

                else:
                    # Szarża w kierunku gracza.
                    if distance > 0:
                        self.charge_direction = direction.normalize()
                        self.charge_timer = 0.42
                        self.shooter_timer = min(self.shooter_timer, 0.35)

        elif self.kind == "Shooter":
            if distance > 245 and distance > 0:
                self.pos += direction.normalize() * self.speed * dt
            elif distance < 175 and distance > 0:
                self.pos -= direction.normalize() * self.speed * dt

            self.shooter_timer -= dt

            if self.shooter_timer <= 0 and distance > 0:
                self.shooter_timer = 1.8
                enemy_bullets.append(EnemyBullet(self.pos, direction))

        elif distance > 0:
            self.pos += direction.normalize() * self.speed * dt

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, self.pos, self.radius)
        pygame.draw.circle(surface, WHITE, self.pos, self.radius, 2)

        if self.boss:
            draw_text(surface, "BOSS", SMALL, WHITE, self.pos.x, self.pos.y, True)
        elif self.max_hp > 1:
            draw_bar(
                surface,
                self.pos.x - self.radius,
                self.pos.y - self.radius - 9,
                self.radius * 2,
                4,
                self.hp / self.max_hp,
                RED,
            )


# ============================================================
# RUN STATE AND UPGRADES
# ============================================================

def create_run():
    character_name = profile["selected_character"]
    character = CHARACTERS[character_name]
    upgrades = profile["permanent_upgrades"]

    max_hp = character["hp"] + upgrades["max_hp"]
    move_speed = character["speed"] * (1 + upgrades["movement_speed"] * 0.03)
    damage = character["damage"] * (1 + upgrades["damage"] * 0.05)

    dash_cooldown = 0.72 if character_name == "SHADOW" else 1.1

    return {
        "character": character_name,
        "difficulty": profile["selected_difficulty"],
        "player": pygame.Vector2(WIDTH / 2, HEIGHT / 2),
        "hp": max_hp,
        "max_hp": max_hp,
        "speed": move_speed,
        "damage": damage,
        "fire_rate": 0.24,
        "bullet_speed": 680,
        "multishot": 2 if character_name == "ENGINEER" else 1,
        "pierce": 0,
        "magnet_range": 90 * (1 + upgrades["magnet"] * 0.1),
        "round": 1,
        "round_timer": 0,
        "round_goal": 5,
        "round_spawned": 0,
        "spawn_timer": 0.4,
        "round_kills": 0,
        "score": 0,
        "kills": 0,
        "xp": 0,
        "level": 1,
        "xp_goal": 35,
        "bullets": [],
        "enemy_bullets": [],
        "enemies": [],
        "crystals": [],
        "particles": [],
        "upgrade_cards": [],
        "upgrade_rects": [],
        "paused": False,
        "upgrade_pending": False,
        "game_over": False,
        "complete": False,
        "dash_timer": 0,
        "dash_duration": 0.16,
        "dash_cooldown": 0,
        "dash_cooldown_max": dash_cooldown,
        "dash_direction": pygame.Vector2(1, 0),
        "invulnerable": 0,
        "shot_timer": 0,
        "ability_cooldown": 0,
        "ability_cooldown_max": 12,
        "ability_timer": 0,
        "drone_timer": 0,
        "drones": [],
        "elapsed": 0,
        "round_reward": 0,
        "boss_defeated": False,
        "notice": "",
        "notice_timer": 0,
    }


UPGRADES = [
    ("MOC +1", "damage"),
    ("SZYBSZY OSTRZAŁ", "fire_rate"),
    ("DODATKOWY POCISK", "multishot"),
    ("POCISKI PRZEBIJAJĄCE", "pierce"),
    ("SZYBSZY RUCH", "speed"),
    ("LEPSZY MAGNES XP", "magnet"),
    ("NAPRAWA +2 HP", "heal"),
    ("MAKSYMALNE HP +1", "max_hp"),
]


def enemies_for_round(round_number):
    return round_number * 5


def open_upgrade(run, guaranteed=False):
    cards = random.sample(UPGRADES, 3)

    if guaranteed and "heal" not in [item[1] for item in cards]:
        cards[-1] = ("NAPRAWA +2 HP", "heal")

    run["upgrade_cards"] = cards
    run["upgrade_pending"] = True


def apply_upgrade(run, upgrade):
    kind = upgrade[1]

    if kind == "damage":
        run["damage"] += 0.45
    elif kind == "fire_rate":
        run["fire_rate"] = max(0.07, run["fire_rate"] * 0.82)
    elif kind == "multishot":
        run["multishot"] = min(7, run["multishot"] + 1)
    elif kind == "pierce":
        run["pierce"] += 1
    elif kind == "speed":
        run["speed"] *= 1.1
    elif kind == "magnet":
        run["magnet_range"] += 90
    elif kind == "heal":
        run["hp"] = min(run["max_hp"], run["hp"] + 2)
    elif kind == "max_hp":
        run["max_hp"] += 1
        run["hp"] += 1


def start_round(run):
    run["round_timer"] = 0
    run["round_kills"] = 0
    run["round_spawned"] = 0
    run["round_goal"] = enemies_for_round(run["round"])
    run["spawn_timer"] = 0.4
    run["boss_defeated"] = False
    run["enemies"].clear()
    run["enemy_bullets"].clear()

    final_round = DIFFICULTIES[run["difficulty"]]["rounds"]

    if run["round"] == final_round:
        run["round_goal"] = 1
        run["round_spawned"] = 1
        run["enemies"].append(
            Enemy("Boss", run["round"], run["difficulty"], boss=True)
        )
        run["notice"] = "BOSS: MECHA BEAST"
        run["notice_timer"] = 3.0
    else:
        run["notice"] = (
            f"RUNDA {run['round']} — POKONAJ {run['round_goal']} WROGÓW"
        )
        run["notice_timer"] = 2.0


def choose_enemy_kind(run):
    round_number = run["round"]
    difficulty = run["difficulty"]

    kinds = ["Runner", "Chaser"]
    weights = [3, 4]

    if round_number >= 2:
        kinds.append("Swarm")
        weights.append(3)

    if round_number >= 3:
        kinds.append("Tank")
        weights.append(2)

    if round_number >= 3 or difficulty in ("HARD", "NIGHTMARE"):
        kinds.append("Shooter")
        weights.append(2 if difficulty in ("HARD", "NIGHTMARE") else 1)

    return random.choices(kinds, weights=weights, k=1)[0]


def shoot(run, target):
    player = run["player"]
    direction = pygame.Vector2(target) - player

    if direction.length_squared() == 0:
        return

    direction = direction.normalize()
    count = run["multishot"]

    for index in range(count):
        offset = index - (count - 1) / 2
        shot_dir = direction.rotate(offset * 10)
        run["bullets"].append(
            Bullet(
                player,
                shot_dir,
                run["damage"],
                run["bullet_speed"],
                color=CYAN,
                pierce=run["pierce"],
            )
        )


def add_particles(run, position, color, count=8):
    for _ in range(count):
        run["particles"].append(Particle(position, color))


def kill_enemy(run, enemy):
    if enemy not in run["enemies"]:
        return

    run["enemies"].remove(enemy)
    run["kills"] += 1
    run["round_kills"] += 1
    run["score"] += 25 if enemy.boss else 10
    run["crystals"].append(Crystal(enemy.pos, enemy.xp))
    add_particles(run, enemy.pos, enemy.color, 15 if enemy.boss else 8)

    if enemy.boss:
        run["boss_defeated"] = True
        run["round_reward"] += 150
        run["notice"] = "BOSS POKONANY!"
        run["notice_timer"] = 3.0

    elif run["character"] == "PHANTOM" and random.random() < 0.2:
        for other in run["enemies"][:]:
            if other.pos.distance_to(enemy.pos) < 85:
                other.hp -= 2

                if other.hp <= 0:
                    kill_enemy(run, other)


def finish_round(run):
    diff = DIFFICULTIES[run["difficulty"]]
    reward = int(
        (50 + run["round"] * 22 + run["round_kills"] * 3)
        * diff["reward"]
    )
    run["round_reward"] += reward
    run["notice"] = f"RUNDA UKOŃCZONA: +{reward} CREDITS"
    run["notice_timer"] = 2.5

    if run["round"] >= diff["rounds"]:
        run["complete"] = True
        run["game_over"] = True
        return

    run["round"] += 1
    run["hp"] = min(run["max_hp"], run["hp"] + 1)
    open_upgrade(run, guaranteed=True)
    start_round(run)


def record_run(run):
    profile["runs"] += 1
    profile["total_kills"] += run["kills"]
    profile["best_score"] = max(profile["best_score"], run["score"])

    permanent_bonus = 1 + profile["permanent_upgrades"]["credits"] * 0.05

    if run["complete"]:
        earned = int(run["round_reward"] * permanent_bonus)
        profile["wins"] += 1

        if run["difficulty"] in ("HARD", "NIGHTMARE"):
            profile["energy_cores"] += 1
    else:
        earned = int(run["round_reward"] * 0.3 * permanent_bonus)

    profile["credits"] += earned
    run["final_credits"] = earned
    save_progress()


# ============================================================
# MENUS
# ============================================================

scene = "menu"
menu_notice = ""
menu_notice_timer = 0
run = None
game_clock = 0.0


def main_menu(mouse_pos):
    draw_background(screen, game_clock)

    draw_text(screen, "NEON ARENA", TITLE, CYAN, WIDTH // 2, 105, True)
    draw_text(
        screen,
        "SURVIVE  •  EVOLVE  •  CONQUER",
        SMALL,
        MUTED,
        WIDTH // 2,
        154,
        True,
    )
    draw_text(
        screen,
        f"CREDITS: {profile['credits']}     ENERGY CORES: {profile['energy_cores']}",
        FONT,
        GOLD,
        WIDTH // 2,
        205,
        True,
    )

    items = [
        ("NOWA GRA", "start"),
        ("POSTACIE", "characters"),
        ("BAZA — PERMANENTNE ULEPSZENIA", "base"),
        ("STATYSTYKI", "stats"),
        ("WYJŚCIE", "quit"),
    ]

    rects = {}
    start_y = 260

    for index, (label, action) in enumerate(items):
        rect = pygame.Rect(WIDTH // 2 - 220, start_y + index * 62, 440, 48)
        button(screen, rect, label, mouse_pos)
        rects[action] = rect

    draw_text(
        screen,
        f"Najlepszy wynik: {profile['best_score']}   •   Zwycięstwa: {profile['wins']}",
        SMALL,
        MUTED,
        WIDTH // 2,
        615,
        True,
    )

    return rects


def character_screen(mouse_pos):
    draw_background(screen, game_clock)
    draw_text(screen, "WYBÓR POSTACI", TITLE, CYAN, WIDTH // 2, 70, True)
    draw_text(screen, f"CREDITS: {profile['credits']}", FONT, GOLD, WIDTH // 2, 120, True)

    rects = {}
    names = list(CHARACTERS.keys())
    card_w = 300
    card_h = 145
    gap_x = 24
    gap_y = 18
    start_x = (WIDTH - (card_w * 3 + gap_x * 2)) // 2
    start_y = 165

    for index, name in enumerate(names):
        row, col = divmod(index, 3)
        rect = pygame.Rect(
            start_x + col * (card_w + gap_x),
            start_y + row * (card_h + gap_y),
            card_w,
            card_h,
        )
        info = CHARACTERS[name]
        unlocked = name in profile["unlocked_characters"]
        selected = name == profile["selected_character"]
        border = info["color"] if selected else (65, 78, 105)

        pygame.draw.rect(
            screen,
            PANEL_HOVER if rect.collidepoint(mouse_pos) else PANEL,
            rect,
            border_radius=10,
        )
        pygame.draw.rect(screen, border, rect, 2, border_radius=10)

        draw_text(screen, name, FONT, info["color"], rect.x + 16, rect.y + 12)
        draw_text(
            screen,
            f"HP: {info['hp']}   SPEED: {info['speed']}",
            SMALL,
            WHITE,
            rect.x + 16,
            rect.y + 43,
        )

        for line_index, line in enumerate(wrap_text(info["passive"], SMALL, card_w - 30)[:2]):
            draw_text(
                screen,
                line,
                SMALL,
                MUTED,
                rect.x + 16,
                rect.y + 67 + line_index * 19,
            )

        if unlocked:
            label = "WYBRANA" if selected else "WYBIERZ"
        else:
            label = f"ODBLOKUJ: {CHARACTER_COSTS.get(name, 999)} C"

        draw_text(
            screen,
            label,
            SMALL,
            GOLD if not unlocked else GREEN,
            rect.x + 16,
            rect.bottom - 26,
        )
        rects[name] = rect

    diff_y = 500
    draw_text(screen, "TRUDNOŚĆ", FONT, WHITE, WIDTH // 2, diff_y, True)
    difficulty_rects = {}

    labels = list(DIFFICULTIES.keys())
    width = 180
    gap = 15
    total = len(labels) * width + (len(labels) - 1) * gap
    first_x = (WIDTH - total) // 2

    for index, difficulty in enumerate(labels):
        rect = pygame.Rect(first_x + index * (width + gap), diff_y + 30, width, 48)
        selected = difficulty == profile["selected_difficulty"]
        button(
            screen,
            rect,
            difficulty,
            mouse_pos,
            accent=GOLD if selected else CYAN,
        )
        difficulty_rects[difficulty] = rect

    description = DIFFICULTIES[profile["selected_difficulty"]]["description"]
    draw_text(screen, description, SMALL, MUTED, WIDTH // 2, 598, True)

    back = pygame.Rect(24, 24, 130, 42)
    button(screen, back, "← MENU", mouse_pos)

    return rects, difficulty_rects, back


def base_screen(mouse_pos):
    draw_background(screen, game_clock)
    draw_text(screen, "BAZA • LABORATORIUM", TITLE, CYAN, WIDTH // 2, 70, True)
    draw_text(screen, f"CREDITS: {profile['credits']}", FONT, GOLD, WIDTH // 2, 125, True)

    rects = {}
    keys = list(UPGRADE_DATA.keys())
    card_w = 430
    card_h = 115
    gap = 16
    start_x = (WIDTH - card_w * 2 - gap) // 2
    start_y = 170

    for index, key in enumerate(keys):
        row, col = divmod(index, 2)
        x = start_x + col * (card_w + gap)
        y = start_y + row * (card_h + gap)
        rect = pygame.Rect(x, y, card_w, card_h)
        data = UPGRADE_DATA[key]
        level = profile["permanent_upgrades"][key]
        cost = data["base_cost"] * (level + 1)

        pygame.draw.rect(
            screen,
            PANEL_HOVER if rect.collidepoint(mouse_pos) else PANEL,
            rect,
            border_radius=10,
        )
        pygame.draw.rect(screen, (65, 78, 105), rect, 2, border_radius=10)

        draw_text(screen, f"{data['name']}  {level}/{data['max']}", FONT, WHITE, x + 16, y + 12)
        draw_text(screen, data["description"], SMALL, MUTED, x + 16, y + 43)

        if level >= data["max"]:
            cost_text = "MAKSIMUM"
        else:
            cost_text = f"ULEPSZ: {cost} C"

        draw_text(
            screen,
            cost_text,
            SMALL,
            GREEN if level >= data["max"] else GOLD,
            x + 16,
            y + 75,
        )
        rects[key] = rect

    back = pygame.Rect(24, 24, 130, 42)
    button(screen, back, "← MENU", mouse_pos)

    draw_text(
        screen,
        "Postęp zapisuje się automatycznie w neon_save.json",
        SMALL,
        MUTED,
        WIDTH // 2,
        635,
        True,
    )

    return rects, back


def stats_screen(mouse_pos):
    draw_background(screen, game_clock)
    draw_text(screen, "STATYSTYKI", TITLE, CYAN, WIDTH // 2, 95, True)

    stats = [
        f"Credits: {profile['credits']}",
        f"Energy Cores: {profile['energy_cores']}",
        f"Najlepszy wynik: {profile['best_score']}",
        f"Łącznie zabójstw: {profile['total_kills']}",
        f"Rozgrywek: {profile['runs']}",
        f"Zwycięstw: {profile['wins']}",
        f"Odblokowane postacie: {len(profile['unlocked_characters'])}/{len(CHARACTERS)}",
    ]

    for index, text in enumerate(stats):
        draw_text(screen, text, FONT, WHITE, WIDTH // 2, 210 + index * 43, True)

    back = pygame.Rect(24, 24, 130, 42)
    button(screen, back, "← MENU", mouse_pos)
    return back


# ============================================================
# ABILITIES AND GAME DRAWING
# ============================================================

def handle_ability(run):
    character = run["character"]
    player = run["player"]
    run["ability_cooldown"] = run["ability_cooldown_max"]

    if character == "CYBER SOLDIER":
        for enemy in run["enemies"][:]:
            if enemy.pos.distance_to(player) < 190:
                enemy.hp -= 12
                add_particles(run, enemy.pos, CYAN, 10)

                if enemy.hp <= 0:
                    kill_enemy(run, enemy)

        run["invulnerable"] = max(run["invulnerable"], 0.35)

    elif character == "SHADOW":
        run["ability_timer"] = 2.0
        run["invulnerable"] = 2.0

    elif character == "TITAN":
        run["ability_timer"] = 3.0
        run["invulnerable"] = 3.0

    elif character == "ENGINEER":
        run["drones"].append({"angle": 0.0, "timer": 0.0})
        run["notice"] = "DRON ROZMIESZCZONY"
        run["notice_timer"] = 1.5

    elif character == "PHANTOM":
        for enemy in run["enemies"][:]:
            if enemy.pos.distance_to(player) < 230:
                enemy.hp -= 18
                add_particles(run, enemy.pos, PURPLE, 12)

                if enemy.hp <= 0:
                    kill_enemy(run, enemy)

        run["invulnerable"] = max(run["invulnerable"], 0.45)


def draw_game(run, mouse_pos):
    draw_background(screen, run["elapsed"])

    for crystal in run["crystals"]:
        crystal.draw(screen)

    for particle in run["particles"]:
        particle.draw(screen)

    for bullet in run["bullets"]:
        bullet.draw(screen)

    for bullet in run["enemy_bullets"]:
        bullet.draw(screen)

    for enemy in run["enemies"]:
        enemy.draw(screen)

    for drone in run["drones"]:
        angle = drone["angle"]
        pos = run["player"] + pygame.Vector2(math.cos(angle), math.sin(angle)) * 45
        pygame.draw.circle(screen, GREEN, pos, 9)
        pygame.draw.circle(screen, WHITE, pos, 9, 1)

    character = CHARACTERS[run["character"]]
    player_color = character["color"]

    if run["invulnerable"] > 0 and int(pygame.time.get_ticks() / 80) % 2 == 0:
        player_color = WHITE

    pygame.draw.circle(screen, player_color, run["player"], 16)
    pygame.draw.circle(screen, WHITE, run["player"], 16, 2)

    pygame.draw.circle(screen, WHITE, mouse_pos, 9, 1)
    pygame.draw.line(
        screen,
        WHITE,
        (mouse_pos[0] - 12, mouse_pos[1]),
        (mouse_pos[0] + 12, mouse_pos[1]),
        1,
    )
    pygame.draw.line(
        screen,
        WHITE,
        (mouse_pos[0], mouse_pos[1] - 12),
        (mouse_pos[0], mouse_pos[1] + 12),
        1,
    )

    diff = DIFFICULTIES[run["difficulty"]]
    total_rounds = diff["rounds"]

    draw_text(
        screen,
        f"{run['character']}  •  {run['difficulty']}",
        SMALL,
        character["color"],
        16,
        12,
    )
    draw_text(screen, f"RUNDA {run['round']}/{total_rounds}", FONT, GOLD, 16, 36)
    draw_text(
        screen,
        f"WYNIK: {run['score']}   ZABÓJSTWA: {run['kills']}",
        SMALL,
        WHITE,
        16,
        65,
    )

    draw_text(screen, "HP", SMALL, WHITE, WIDTH - 205, 15)

    for i in range(run["max_hp"]):
        color = RED if i < run["hp"] else (55, 44, 58)
        pygame.draw.rect(
            screen,
            color,
            (WIDTH - 165 + i * 21, 16, 15, 17),
            border_radius=4,
        )

    draw_text(
        screen,
        f"LVL {run['level']}  XP {run['xp']}/{run['xp_goal']}",
        SMALL,
        WHITE,
        WIDTH // 2,
        HEIGHT - 49,
        True,
    )
    draw_bar(
        screen,
        WIDTH // 2 - 180,
        HEIGHT - 25,
        360,
        9,
        run["xp"] / max(1, run["xp_goal"]),
        CYAN,
    )

    if run["round"] == total_rounds:
        boss = next((enemy for enemy in run["enemies"] if enemy.boss), None)

        if boss:
            draw_text(screen, "MECHA BEAST", FONT, RED, WIDTH // 2, 18, True)
            draw_bar(
                screen,
                WIDTH // 2 - 220,
                46,
                440,
                15,
                boss.hp / boss.max_hp,
                RED,
            )
    else:
        draw_text(
            screen,
            f"POKONAJ WROGÓW: {run['round_kills']}/{run['round_goal']}",
            SMALL,
            WHITE,
            WIDTH // 2,
            18,
            True,
        )
        draw_bar(
            screen,
            WIDTH // 2 - 180,
            41,
            360,
            9,
            run["round_kills"] / max(1, run["round_goal"]),
            GOLD,
        )

    ability_name = character["ability"]

    if run["ability_cooldown"] <= 0:
        ability_label = f"Q: {ability_name} — GOTOWE"
    else:
        ability_label = f"Q: {ability_name} — {run['ability_cooldown']:.1f}s"

    draw_text(screen, ability_label, SMALL, CYAN, 16, HEIGHT - 70)
    draw_text(
        screen,
        "WASD: ruch  •  LPM: strzał  •  SPACE: dash  •  P: pauza  •  ESC: menu",
        SMALL,
        MUTED,
        16,
        HEIGHT - 47,
    )

    if run["notice_timer"] > 0:
        draw_text(screen, run["notice"], BIG, GOLD, WIDTH // 2, 105, True)

    if run["paused"]:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        screen.blit(overlay, (0, 0))
        draw_text(screen, "PAUZA", TITLE, CYAN, WIDTH // 2, HEIGHT // 2 - 30, True)
        draw_text(
            screen,
            "P — wróć do gry     ESC — menu",
            FONT,
            WHITE,
            WIDTH // 2,
            HEIGHT // 2 + 30,
            True,
        )

    if run["upgrade_pending"]:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        screen.blit(overlay, (0, 0))

        draw_text(
            screen,
            "WYBIERZ ULEPSZENIE",
            TITLE,
            GOLD,
            WIDTH // 2,
            HEIGHT // 2 - 130,
            True,
        )

        card_w, card_h, gap = 260, 190, 20
        first_x = (WIDTH - (card_w * 3 + gap * 2)) // 2
        card_y = HEIGHT // 2 - 75
        card_rects = []

        descriptions = {
            "damage": "Pociski zadają większe obrażenia.",
            "fire_rate": "Strzelasz szybciej.",
            "multishot": "Wystrzeliwujesz dodatkowy pocisk.",
            "pierce": "Pociski przenikają przez wrogów.",
            "speed": "Zwiększa szybkość poruszania.",
            "magnet": "XP przyciąga się z większej odległości.",
            "heal": "Natychmiast odzyskujesz do 2 HP.",
            "max_hp": "Zwiększa maksymalne HP i leczy.",
        }

        for index, card in enumerate(run["upgrade_cards"]):
            rect = pygame.Rect(
                first_x + index * (card_w + gap),
                card_y,
                card_w,
                card_h,
            )
            pygame.draw.rect(
                screen,
                PANEL_HOVER if rect.collidepoint(mouse_pos) else PANEL,
                rect,
                border_radius=12,
            )
            pygame.draw.rect(screen, CYAN, rect, 2, border_radius=12)
            draw_text(screen, str(index + 1), BIG, CYAN, rect.centerx, rect.y + 42, True)
            draw_text(screen, card[0], SMALL, WHITE, rect.centerx, rect.y + 100, True)

            lines = wrap_text(descriptions[card[1]], SMALL, card_w - 24)

            for line_index, text in enumerate(lines[:3]):
                draw_text(
                    screen,
                    text,
                    SMALL,
                    MUTED,
                    rect.centerx,
                    rect.y + 135 + line_index * 19,
                    True,
                )

            card_rects.append((rect, card))

        run["upgrade_rects"] = card_rects


# ============================================================
# MAIN LOOP
# ============================================================

#running = True

async def main():
    global game_clock
    global menu_notice_timer
    global scene
    global menu_notice
    global run
    #while running:
    while True:
        dt = min(clock.tick(FPS) / 1000, 0.033)     
        game_clock += dt
        mouse_pos = pygame.mouse.get_pos()

        if menu_notice_timer > 0:
            menu_notice_timer -= dt

        for event in pygame.event.get():
            #if event.type == pygame.QUIT:
            #    running = False
            if event.type == pygame.QUIT: #or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                return

            

            
            # MAIN MENU
            if scene == "menu":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    rects = main_menu(mouse_pos)

                    if rects["start"].collidepoint(event.pos):
                        scene = "characters"
                    elif rects["characters"].collidepoint(event.pos):
                        scene = "characters"
                    elif rects["base"].collidepoint(event.pos):
                        scene = "base"
                    elif rects["stats"].collidepoint(event.pos):
                        scene = "stats"
                    elif rects["quit"].collidepoint(event.pos):
                        #running = False
                        #return
                        scene = "game_over"

            # CHARACTER SELECT
            elif scene == "characters":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    character_rects, difficulty_rects, back = character_screen(mouse_pos)

                    if back.collidepoint(event.pos):
                        scene = "menu"
                    else:
                        for name, rect in character_rects.items():
                            if rect.collidepoint(event.pos):
                                if name in profile["unlocked_characters"]:
                                    profile["selected_character"] = name
                                    save_progress()
                                else:
                                    cost = CHARACTER_COSTS.get(name, 999)

                                    if profile["credits"] >= cost:
                                        profile["credits"] -= cost
                                        profile["unlocked_characters"].append(name)
                                        profile["selected_character"] = name
                                        save_progress()
                                    else:
                                        menu_notice = f"Potrzeba {cost} Credits"
                                        menu_notice_timer = 2

                        for difficulty, rect in difficulty_rects.items():
                            if rect.collidepoint(event.pos):
                                profile["selected_difficulty"] = difficulty
                                save_progress()

                        start_rect = pygame.Rect(WIDTH // 2 - 170, 625, 340, 50)

                        if start_rect.collidepoint(event.pos):
                            run = create_run()
                            start_round(run)
                            scene = "game"

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    scene = "menu"

            # BASE
            elif scene == "base":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    upgrade_rects, back = base_screen(mouse_pos)

                    if back.collidepoint(event.pos):
                        scene = "menu"
                    else:
                        for key, rect in upgrade_rects.items():
                            if rect.collidepoint(event.pos):
                                data = UPGRADE_DATA[key]
                                level = profile["permanent_upgrades"][key]

                                if level < data["max"]:
                                    cost = data["base_cost"] * (level + 1)

                                    if profile["credits"] >= cost:
                                        profile["credits"] -= cost
                                        profile["permanent_upgrades"][key] += 1
                                        save_progress()
                                    else:
                                        menu_notice = "Za mało Credits"
                                        menu_notice_timer = 2

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    scene = "menu"

            # STATS
            elif scene == "stats":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    back = stats_screen(mouse_pos)

                    if back.collidepoint(event.pos):
                        scene = "menu"

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    scene = "menu"

            # GAME
            elif scene == "game" and run:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if not run["game_over"]:
                            record_run(run)
                        scene = "menu"

                    elif (
                        event.key == pygame.K_p
                        and not run["upgrade_pending"]
                        and not run["game_over"]
                    ):
                        run["paused"] = not run["paused"]

                    elif event.key == pygame.K_r and run["game_over"]:
                        run = create_run()
                        start_round(run)

                    elif (
                        event.key == pygame.K_q
                        and not run["paused"]
                        and not run["upgrade_pending"]
                        and not run["game_over"]
                    ):
                        if run["ability_cooldown"] <= 0:
                            handle_ability(run)

                    elif (
                        event.key == pygame.K_SPACE
                        and not run["paused"]
                        and not run["upgrade_pending"]
                        and not run["game_over"]
                    ):
                        if run["dash_cooldown"] <= 0:
                            keys = pygame.key.get_pressed()
                            direction = pygame.Vector2(
                                keys[pygame.K_d] - keys[pygame.K_a],
                                keys[pygame.K_s] - keys[pygame.K_w],
                            )

                            if direction.length_squared() == 0:
                                direction = pygame.Vector2(mouse_pos) - run["player"]

                            if direction.length_squared() > 0:
                                run["dash_direction"] = direction.normalize()
                                run["dash_timer"] = run["dash_duration"]
                                run["dash_cooldown"] = run["dash_cooldown_max"]
                                run["invulnerable"] = max(run["invulnerable"], 0.22)

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if run["upgrade_pending"]:
                        for rect, card in run.get("upgrade_rects", []):
                            if rect.collidepoint(event.pos):
                                apply_upgrade(run, card)
                                run["upgrade_pending"] = False
                                break
                    elif not run["paused"] and not run["game_over"]:
                        shoot(run, event.pos)
            #emabula
            elif scene == "game_over": #and run:
                screen.fill((0, 0, 0))

                font = pygame.font.Font(None, 100)
                text = font.render("GAME OVER", True, (255, 0, 0))

                text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))

                screen.blit(text, text_rect)

                pygame.display.flip()
        # UPDATE
        if (
            scene == "game"
            and run
            and not run["paused"]
            and not run["upgrade_pending"]
            and not run["game_over"]
        ):  
            run["elapsed"] += dt
            run["shot_timer"] = max(0, run["shot_timer"] - dt)
            run["dash_cooldown"] = max(0, run["dash_cooldown"] - dt)
            run["ability_cooldown"] = max(0, run["ability_cooldown"] - dt)
            run["invulnerable"] = max(0, run["invulnerable"] - dt)
            run["ability_timer"] = max(0, run["ability_timer"] - dt)
            run["notice_timer"] = max(0, run["notice_timer"] - dt)

            player = run["player"]
            keys = pygame.key.get_pressed()

            movement = pygame.Vector2(
                keys[pygame.K_d] - keys[pygame.K_a],
                keys[pygame.K_s] - keys[pygame.K_w],
            )

            if movement.length_squared() > 0:
                movement = movement.normalize()

            if run["dash_timer"] > 0:
                player += run["dash_direction"] * 900 * dt
                run["dash_timer"] -= dt
            else:
                player += movement * run["speed"] * dt

            player.x = max(18, min(WIDTH - 18, player.x))
            player.y = max(18, min(HEIGHT - 18, player.y))

            # Continuous fire.
            if pygame.mouse.get_pressed()[0] and run["shot_timer"] <= 0:
                shoot(run, mouse_pos)
                run["shot_timer"] = run["fire_rate"]

            # Engineer's passive drone.
            if run["character"] == "ENGINEER":
                run["drone_timer"] -= dt

                if run["drone_timer"] <= 0 and run["enemies"]:
                    target = min(
                        run["enemies"],
                        key=lambda enemy: enemy.pos.distance_to(player),
                    )
                    target.hp -= 1.5
                    run["drone_timer"] = 0.65
                    add_particles(run, target.pos, GREEN, 3)

                    if target.hp <= 0:
                        kill_enemy(run, target)

            # Engineer's active drones.
            for drone in run["drones"]:
                drone["angle"] += dt * 2.5
                drone["timer"] -= dt

                if drone["timer"] <= 0 and run["enemies"]:
                    target = min(
                        run["enemies"],
                        key=lambda enemy: enemy.pos.distance_to(player),
                    )
                    target.hp -= 2
                    drone["timer"] = 0.55

                    if target.hp <= 0:
                        kill_enemy(run, target)

            diff_data = DIFFICULTIES[run["difficulty"]]
            last_round = run["round"] == diff_data["rounds"]

            if last_round:
                boss_alive = any(enemy.boss for enemy in run["enemies"])

                if not boss_alive and run["boss_defeated"]:
                    finish_round(run)
            else:
                run["spawn_timer"] -= dt

                if run["round_spawned"] < run["round_goal"] and run["spawn_timer"] <= 0:
                    kind = choose_enemy_kind(run)
                    run["enemies"].append(
                        Enemy(kind, run["round"], run["difficulty"])
                    )
                    run["round_spawned"] += 1
                    run["spawn_timer"] = max(0.12, 0.35 / diff_data["spawn"])

                if run["round_kills"] >= run["round_goal"] and not run["enemies"]:
                    finish_round(run)

            extra_enemies = []

            # Update enemies and collisions.
            for enemy in run["enemies"][:]:
                enemy.update(dt, player, run["enemy_bullets"], extra_enemies)

                if (
                    enemy.pos.distance_to(player) < enemy.radius + 15
                    and run["invulnerable"] <= 0
                ):
                    damage_taken = 0.5 if run["character"] == "TITAN" else 1
                    run["hp"] -= damage_taken
                    run["invulnerable"] = 0.85

                    knockback = player - enemy.pos
                    if knockback.length_squared() > 0:
                        player += knockback.normalize() * 35

                    if run["hp"] <= 0:
                        run["hp"] = 0
                        run["game_over"] = True

            for kind, position in extra_enemies:
                new_enemy = Enemy(kind, run["round"], run["difficulty"])
                new_enemy.pos = position.copy() + pygame.Vector2(
                    random.randint(-35, 35),
                    random.randint(-35, 35),
                )
                run["enemies"].append(new_enemy)

            # Player bullets.
            for bullet in run["bullets"][:]:
                bullet.update(dt)

                if bullet.dead():
                    run["bullets"].remove(bullet)
                    continue

                for enemy in run["enemies"][:]:
                    if enemy in bullet.hit:
                        continue

                    if bullet.pos.distance_to(enemy.pos) < bullet.radius + enemy.radius:
                        bullet.hit.add(enemy)
                        enemy.hp -= bullet.damage
                        add_particles(run, enemy.pos, enemy.color, 3)

                        if enemy.hp <= 0:
                            kill_enemy(run, enemy)

                        if bullet.pierce > 0:
                            bullet.pierce -= 1
                        else:
                            if bullet in run["bullets"]:
                                run["bullets"].remove(bullet)
                            break

            # Enemy bullets.
            for bullet in run["enemy_bullets"][:]:
                bullet.update(dt)

                if bullet.dead():
                    run["enemy_bullets"].remove(bullet)
                elif bullet.pos.distance_to(player) < bullet.radius + 15:
                    run["enemy_bullets"].remove(bullet)

                    if run["invulnerable"] <= 0:
                        damage_taken = 0.5 if run["character"] == "TITAN" else 1
                        run["hp"] -= damage_taken
                        run["invulnerable"] = 0.85

                        if run["hp"] <= 0:
                            run["hp"] = 0
                            run["game_over"] = True

            # XP crystals.
            permanent_magnet = profile["permanent_upgrades"]["magnet"]
            magnet_range = run["magnet_range"] * (1 + permanent_magnet * 0.1)

            for crystal in run["crystals"][:]:
                crystal.update(dt, player, magnet_range)

                if crystal.pos.distance_to(player) < 22:
                    run["xp"] += crystal.value
                    run["crystals"].remove(crystal)

                    if run["xp"] >= run["xp_goal"]:
                        run["xp"] -= run["xp_goal"]
                        run["level"] += 1
                        run["xp_goal"] = int(35 + run["level"] * 19)
                        open_upgrade(run)
                        break

            # Particles.
            for particle in run["particles"][:]:
                particle.update(dt)

                if particle.life <= 0:
                    run["particles"].remove(particle)

        # Give end-of-run rewards just once.
        if scene == "game" and run and run["game_over"] and "final_credits" not in run:
            record_run(run)

        # DRAW
        if scene == "menu":
            main_menu(mouse_pos)

            if menu_notice_timer > 0:
                draw_text(screen, menu_notice, FONT, RED, WIDTH // 2, 655, True)

        elif scene == "characters":
            character_screen(mouse_pos)
            start_rect = pygame.Rect(WIDTH // 2 - 170, 625, 340, 50)
            button(screen, start_rect, "ROZPOCZNIJ GRĘ", mouse_pos, accent=GOLD)

            if menu_notice_timer > 0:
                draw_text(screen, menu_notice, SMALL, RED, WIDTH // 2, 680, True)

        elif scene == "base":
            base_screen(mouse_pos)

            if menu_notice_timer > 0:
                draw_text(screen, menu_notice, SMALL, RED, WIDTH // 2, 670, True)

        elif scene == "stats":
            stats_screen(mouse_pos)

        elif scene == "game" and run:
            draw_game(run, mouse_pos)

            if run["game_over"]:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 205))
                screen.blit(overlay, (0, 0))

                if run["complete"]:
                    heading = "POZIOM UKOŃCZONY!"
                    heading_color = GOLD
                else:
                    heading = "RUNDA ZAKOŃCZONA"
                    heading_color = RED

                draw_text(
                    screen,
                    heading,
                    TITLE,
                    heading_color,
                    WIDTH // 2,
                    HEIGHT // 2 - 95,
                    True,
                )
                draw_text(
                    screen,
                    f"Wynik: {run['score']}  •  Zabójstwa: {run['kills']}",
                    FONT,
                    WHITE,
                    WIDTH // 2,
                    HEIGHT // 2 - 30,
                    True,
                )
                draw_text(
                    screen,
                    f"Credits zdobyte: {run.get('final_credits', 0)}",
                    FONT,
                    GOLD,
                    WIDTH // 2,
                    HEIGHT // 2 + 10,
                    True,
                )
                draw_text(
                    screen,
                    "R — ponów próbę     ESC — menu",
                    SMALL,
                    MUTED,
                    WIDTH // 2,
                    HEIGHT // 2 + 65,
                    True,
                )

        pygame.display.flip()
        await asyncio.sleep(0)

#pygame.quit()
asyncio.run(main())

