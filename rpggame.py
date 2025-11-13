import pygame
import sys
import random
from enum import Enum

# Инициализация Pygame
pygame.init()

# Константы
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 100, 255)
RED = (255, 50, 50)
GREEN = (50, 200, 50)
GRAY = (150, 150, 150)
YELLOW = (255, 255, 0)

class GameState(Enum):
    MAIN_MENU = 1
    CHARACTER_CREATION = 2
    BATTLE = 3

class Character:
    def __init__(self, name, strength=0, agility=0, crit_chance=0, defense=0):
        self.name = name
        self.strength = strength
        self.agility = agility
        self.crit_chance = crit_chance
        self.defense = defense
        # Рассчитываем производные характеристики
        self.max_hp = 100 + strength * 10
        self.current_hp = self.max_hp
        self.base_damage = 20 + strength * 5
        self.dodge_chance = agility * 2.5
        self.accuracy_bonus = agility * 1
        self.crit_chance_percent = crit_chance * 2.5
        self.damage_reduction = defense * 1

    def attack(self, target):
        # Проверка на попадание
        hit_chance = 90 + self.accuracy_bonus - target.dodge_chance
        hit_chance = max(10, min(95, hit_chance))
        if random.randint(1, 100) > hit_chance:
            return 0, "Промах!"
        # Расчет урона
        damage = self.base_damage
        # Проверка на крит
        is_critical = random.randint(1, 100) <= self.crit_chance_percent
        if is_critical:
            damage *= 2
            damage = int(damage)
        # Применение защиты
        damage_reduction = target.damage_reduction
        damage = max(1, int(damage * (1 - damage_reduction / 100)))
        target.current_hp -= damage
        target.current_hp = max(0, target.current_hp)
        if is_critical:
            return damage, f"КРИТИЧЕСКИЙ УРОН! {damage}"
        return damage, f"Нанесено урона: {damage}"

    def is_alive(self):
        return self.current_hp > 0

    def reset_hp(self):
        self.current_hp = self.max_hp

class Button:
    def __init__(self, x, y, width, height, text, color=GRAY, hover_color=GREEN):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False

    def draw(self, screen, font):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, BLACK, self.rect, 2, border_radius=10)
        text_surface = font.render(self.text, True, BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)

    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("RPG Balance Master")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.SysFont('arial', 48)
        self.font_medium = pygame.font.SysFont('arial', 32)
        self.font_small = pygame.font.SysFont('arial', 24)
        self.state = GameState.MAIN_MENU
        self.player = None
        self.enemy = None
        self.battle_log = []
        self.battle_active = False
        self.battle_result = None

        # Система уровней и очков
        self.current_enemy_level = 10  # Первый враг — 10 уровня
        self.available_points = 10
        self.strength_points = 0
        self.agility_points = 0
        self.crit_points = 0
        self.defense_points = 0

        self.create_buttons()

    def create_buttons(self):
        # Главное меню
        self.play_button = Button(500, 300, 200, 60, "Играть")
        self.quit_button = Button(500, 400, 200, 60, "Выход")
        # Создание/улучшение персонажа
        self.create_button = Button(500, 500, 200, 60, "Продолжить")
        self.strength_plus = Button(600, 200, 40, 40, "+")
        self.strength_minus = Button(400, 200, 40, 40, "-")
        self.agility_plus = Button(600, 260, 40, 40, "+")
        self.agility_minus = Button(400, 260, 40, 40, "-")
        self.crit_plus = Button(600, 320, 40, 40, "+")
        self.crit_minus = Button(400, 320, 40, 40, "-")
        self.defense_plus = Button(600, 380, 40, 40, "+")
        self.defense_minus = Button(400, 380, 40, 40, "-")

    def generate_enemy(self, level):
        points = level * 2
        strength = random.randint(0, min(5, points))
        points -= strength
        agility = random.randint(0, min(5, points)) if points > 0 else 0
        points -= agility
        crit = random.randint(0, min(5, points)) if points > 0 else 0
        points -= crit
        defense = points if points > 0 else 0
        return Character("Враг", strength, agility, crit, defense)

    def handle_main_menu(self, event):
        mouse_pos = pygame.mouse.get_pos()
        self.play_button.check_hover(mouse_pos)
        self.quit_button.check_hover(mouse_pos)
        if self.play_button.is_clicked(mouse_pos, event):
            self.state = GameState.CHARACTER_CREATION
        elif self.quit_button.is_clicked(mouse_pos, event):
            pygame.quit()
            sys.exit()

    def handle_character_creation(self, event):
        mouse_pos = pygame.mouse.get_pos()
        buttons = [self.strength_plus, self.strength_minus,
                   self.agility_plus, self.agility_minus,
                   self.crit_plus, self.crit_minus,
                   self.defense_plus, self.defense_minus,
                   self.create_button]
        for button in buttons:
            button.check_hover(mouse_pos)

        if self.strength_plus.is_clicked(mouse_pos, event) and self.available_points > 0:
            self.strength_points += 1
            self.available_points -= 1
        elif self.strength_minus.is_clicked(mouse_pos, event) and self.strength_points > 0:
            self.strength_points -= 1
            self.available_points += 1
        elif self.agility_plus.is_clicked(mouse_pos, event) and self.available_points > 0:
            self.agility_points += 1
            self.available_points -= 1
        elif self.agility_minus.is_clicked(mouse_pos, event) and self.agility_points > 0:
            self.agility_points -= 1
            self.available_points += 1
        elif self.crit_plus.is_clicked(mouse_pos, event) and self.available_points > 0:
            self.crit_points += 1
            self.available_points -= 1
        elif self.crit_minus.is_clicked(mouse_pos, event) and self.crit_points > 0:
            self.crit_points -= 1
            self.available_points += 1
        elif self.defense_plus.is_clicked(mouse_pos, event) and self.available_points > 0:
            self.defense_points += 1
            self.available_points -= 1
        elif self.defense_minus.is_clicked(mouse_pos, event) and self.defense_points > 0:
            self.defense_points -= 1
            self.available_points += 1
        elif self.create_button.is_clicked(mouse_pos, event):
            # Создаём или обновляем игрока
            self.player = Character("Герой", self.strength_points, self.agility_points,
                                    self.crit_points, self.defense_points)
            self.enemy = self.generate_enemy(self.current_enemy_level)
            self.state = GameState.BATTLE
            self.battle_active = False
            self.battle_log = []
            self.battle_result = None

    def handle_battle(self, event):
        if not self.battle_result:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.battle_active:
                self.battle_active = True
                self.battle_log = []
                while self.player.is_alive() and self.enemy.is_alive():
                    # Ход игрока
                    damage, message = self.player.attack(self.enemy)
                    self.battle_log.append(f"Герой: {message}")
                    if not self.enemy.is_alive():
                        self.battle_result = "ПОБЕДА"
                        break
                    # Ход врага
                    damage, message = self.enemy.attack(self.player)
                    self.battle_log.append(f"Враг: {message}")
                    if not self.player.is_alive():
                        self.battle_result = "ПОРАЖЕНИЕ"
                        break
                self.battle_active = False
        else:
            # После боя: ждём нажатия пробела
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if self.battle_result == "ПОБЕДА":
                    # Начисляем 1 очко и повышаем уровень врага
                    self.available_points += 1
                    self.current_enemy_level += 1
                    # Возвращаемся к распределению очков
                    self.state = GameState.CHARACTER_CREATION
                    # Сохраняем текущие характеристики для улучшения
                    self.strength_points = self.player.strength
                    self.agility_points = self.player.agility
                    self.crit_points = self.player.crit_chance
                    self.defense_points = self.player.defense
                else:
                    # Поражение — выход
                    pygame.quit()
                    sys.exit()

    def draw_main_menu(self):
        self.screen.fill(WHITE)
        title = self.font_large.render("RPG Balance Master", True, BLUE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))
        self.play_button.draw(self.screen, self.font_medium)
        self.quit_button.draw(self.screen, self.font_medium)

    def draw_character_creation(self):
        self.screen.fill(WHITE)
        title = self.font_large.render("Улучшение персонажа", True, BLUE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))

        points_text = self.font_medium.render(f"Доступно очков: {self.available_points}", True, BLACK)
        self.screen.blit(points_text, (SCREEN_WIDTH // 2 - points_text.get_width() // 2, 120))

        y_pos = 200
        stats = [
            ("Сила:", self.strength_points, "10 HP, 5 урона"),
            ("Ловкость:", self.agility_points, "2.5% уворот, 1% меткость"),
            ("Крит шанс:", self.crit_points, "2.5% крит шанс"),
            ("Защита:", self.defense_points, "1% снижение урона")
        ]
        for stat_name, points, description in stats:
            stat_text = self.font_medium.render(f"{stat_name} {points}", True, BLACK)
            desc_text = self.font_small.render(description, True, GRAY)
            self.screen.blit(stat_text, (450, y_pos))
            self.screen.blit(desc_text, (450, y_pos + 30))
            y_pos += 80

        self.strength_plus.draw(self.screen, self.font_medium)
        self.strength_minus.draw(self.screen, self.font_medium)
        self.agility_plus.draw(self.screen, self.font_medium)
        self.agility_minus.draw(self.screen, self.font_medium)
        self.crit_plus.draw(self.screen, self.font_medium)
        self.crit_minus.draw(self.screen, self.font_medium)
        self.defense_plus.draw(self.screen, self.font_medium)
        self.defense_minus.draw(self.screen, self.font_medium)

        self.create_button.draw(self.screen, self.font_medium)

    def draw_battle(self):
        self.screen.fill(WHITE)
        pygame.draw.circle(self.screen, BLUE, (200, 300), 60)
        pygame.draw.polygon(self.screen, RED, [(900, 240), (870, 360), (930, 360)])

        # Статистика игрока
        player_stats = [
            f"HP: {self.player.current_hp}/{self.player.max_hp}",
            f"Сила: {self.player.strength}",
            f"Ловкость: {self.player.agility}",
            f"Крит: {self.player.crit_chance_percent}%",
            f"Защита: {self.player.damage_reduction}%",
            f"Урон: {self.player.base_damage}",
            f"Уворот: {self.player.dodge_chance}%"
        ]
        for i, stat in enumerate(player_stats):
            text = self.font_small.render(stat, True, BLUE)
            self.screen.blit(text, (350, 200 + i * 30))

        # Статистика врага
        enemy_stats = [
            f"HP: {self.enemy.current_hp}/{self.enemy.max_hp}",
            f"Сила: {self.enemy.strength}",
            f"Ловкость: {self.enemy.agility}",
            f"Крит: {self.enemy.crit_chance_percent}%",
            f"Защита: {self.enemy.damage_reduction}%",
            f"Урон: {self.enemy.base_damage}",
            f"Уворот: {self.enemy.dodge_chance}%"
        ]
        for i, stat in enumerate(enemy_stats):
            text = self.font_small.render(stat, True, RED)
            self.screen.blit(text, (700, 200 + i * 30))

        # Лог боя
        log_y = 450
        for i, message in enumerate(self.battle_log[-8:]):
            text = self.font_small.render(message, True, BLACK)
            self.screen.blit(text, (100, log_y + i * 25))

        # Результат боя
        if self.battle_result:
            color = BLUE if self.battle_result == "ПОБЕДА" else RED
            result_text = self.font_large.render(self.battle_result, True, color)
            self.screen.blit(result_text, (SCREEN_WIDTH // 2 - result_text.get_width() // 2, 400))
            instruction = self.font_small.render("Нажми ПРОБЕЛ, чтобы продолжить", True, BLACK)
            self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 500))
        else:
            instruction = self.font_small.render("Нажми ПРОБЕЛ для начала боя", True, BLACK)
            self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 350))

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if self.state == GameState.MAIN_MENU:
                    self.handle_main_menu(event)
                elif self.state == GameState.CHARACTER_CREATION:
                    self.handle_character_creation(event)
                elif self.state == GameState.BATTLE:
                    self.handle_battle(event)

            if self.state == GameState.MAIN_MENU:
                self.draw_main_menu()
            elif self.state == GameState.CHARACTER_CREATION:
                self.draw_character_creation()
            elif self.state == GameState.BATTLE:
                self.draw_battle()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()