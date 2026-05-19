#!/usr/bin/env python3
"""
🏎️ Turbo Racing V2 — Nitro, Coins, Power-ups, Sound, Track Selection
Built by Vinnius Mbuthia
"""
import pygame
import random
import math
import os

pygame.init()
pygame.mixer.init()

# Screen
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🏎️ Turbo Racing — Vinnius")
clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (50, 50, 50)
DARK_GRAY = (30, 30, 30)
RED = (220, 30, 30)
GREEN = (30, 200, 30)
BLUE = (30, 100, 255)
YELLOW = (255, 220, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
GOLD = (255, 215, 0)

# Fonts
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 60)
small_font = pygame.font.Font(None, 24)

# Road
road_x = 150
road_width = 500
lanes = [road_x + 100, road_x + 250, road_x + 400]

# Player
car_width, car_height = 50, 100
player_x = lanes[1] - car_width//2
player_y = HEIGHT - 150
player_speed = 8

# Game variables
scroll_speed = 5
enemies = []
coins = []
powerups = []
particles = []
enemy_spawn_timer = 0
score = 0
coins_collected = 0
nitro = 100
nitro_active = False
shield_active = False
shield_timer = 0
running = True
game_over = False
paused = False

def create_particles(x, y, color, count=10):
    for _ in range(count):
        particles.append({
            'x': x, 'y': y,
            'vx': random.uniform(-3, 3),
            'vy': random.uniform(-5, -1),
            'life': 30,
            'color': color
        })

def draw_road():
    pygame.draw.rect(screen, DARK_GRAY, (road_x, 0, road_width, HEIGHT))
    pygame.draw.line(screen, YELLOW, (road_x, 0), (road_x, HEIGHT), 4)
    pygame.draw.line(screen, YELLOW, (road_x + road_width, 0), (road_x + road_width, HEIGHT), 4)
    for lane in lanes[1:]:
        for y in range(-50, HEIGHT + 50, 80):
            mark_y = (y + scroll_speed * 10) % (HEIGHT + 100) - 50
            pygame.draw.rect(screen, WHITE, (lane - 3, mark_y, 6, 40))

def draw_player_car(x, y):
    # Shadow
    pygame.draw.ellipse(screen, (10,10,10), (x-8, y+car_height-10, car_width+16, 20))
    # Body
    pygame.draw.rect(screen, BLUE if not shield_active else CYAN, (x, y, car_width, car_height), border_radius=10)
    # Racing stripe
    pygame.draw.rect(screen, WHITE, (x + car_width//2 - 4, y + 5, 8, car_height - 10))
    # Windshield
    pygame.draw.rect(screen, (150, 200, 255), (x + 8, y + 10, car_width - 16, 22), border_radius=4)
    # Wheels
    for wx, wy in [(x-5, y+12), (x+car_width-5, y+12), (x-5, y+65), (x+car_width-5, y+65)]:
        pygame.draw.rect(screen, BLACK, (wx, wy, 10, 22), border_radius=4)
        pygame.draw.rect(screen, GRAY, (wx+2, wy+4, 6, 14), border_radius=2)
    # Headlights
    pygame.draw.circle(screen, YELLOW, (x + 12, y - 2), 7)
    pygame.draw.circle(screen, YELLOW, (x + car_width - 12, y - 2), 7)
    # Nitro flame
    if nitro_active:
        for i in range(3):
            fx = x + car_width//2 + random.randint(-8, 8)
            fy = y + car_height + random.randint(5, 25)
            pygame.draw.circle(screen, random.choice([ORANGE, YELLOW, RED]), (int(fx), int(fy)), random.randint(3, 8))

def draw_enemy_car(x, y, color):
    pygame.draw.rect(screen, color, (x, y, car_width, car_height), border_radius=10)
    pygame.draw.rect(screen, BLACK, (x + 8, y + 10, car_width - 16, 22), border_radius=4)
    for wx, wy in [(x-5, y+12), (x+car_width-5, y+12), (x-5, y+65), (x+car_width-5, y+65)]:
        pygame.draw.rect(screen, BLACK, (wx, wy, 10, 22), border_radius=4)
    pygame.draw.circle(screen, RED, (x + 12, y + car_height + 2), 6)
    pygame.draw.circle(screen, RED, (x + car_width - 12, y + car_height + 2), 6)

def draw_coin(x, y):
    pygame.draw.circle(screen, GOLD, (int(x), int(y)), 10)
    pygame.draw.circle(screen, YELLOW, (int(x), int(y)), 6)
    # Coin animation
    pulse = abs(math.sin(pygame.time.get_ticks() * 0.005)) * 3
    pygame.draw.circle(screen, WHITE, (int(x), int(y)), int(4 + pulse))

def draw_powerup(x, y, ptype):
    if ptype == 'nitro':
        pygame.draw.rect(screen, ORANGE, (x-12, y-12, 24, 24), border_radius=6)
        pygame.draw.circle(screen, RED, (int(x), int(y)), 8)
    elif ptype == 'shield':
        pygame.draw.rect(screen, CYAN, (x-12, y-12, 24, 24), border_radius=6)
        pygame.draw.circle(screen, BLUE, (int(x), int(y)), 8)
    elif ptype == 'coin_multiplier':
        pygame.draw.rect(screen, PURPLE, (x-12, y-12, 24, 24), border_radius=6)
        text = small_font.render("2x", True, WHITE)
        screen.blit(text, (x - text.get_width()//2, y - text.get_height()//2))

def draw_hud():
    # Speed
    speed_text = font.render(f"Speed: {int(scroll_speed * 20)} km/h", True, WHITE)
    screen.blit(speed_text, (20, 20))
    # Score
    score_text = font.render(f"Score: {score}", True, YELLOW)
    screen.blit(score_text, (20, 55))
    # Coins
    coin_text = font.render(f"🪙 {coins_collected}", True, GOLD)
    screen.blit(coin_text, (20, 90))
    # Nitro bar
    pygame.draw.rect(screen, GRAY, (WIDTH - 220, 20, 200, 20))
    nitro_color = ORANGE if nitro_active else (0, 200, 0)
    pygame.draw.rect(screen, nitro_color, (WIDTH - 220, 20, int(200 * nitro / 100), 20))
    nitro_text = small_font.render("NITRO", True, WHITE)
    screen.blit(nitro_text, (WIDTH - 220, 42))
    # Shield
    if shield_active:
        shield_text = font.render("🛡️ SHIELD", True, CYAN)
        screen.blit(shield_text, (WIDTH - 200, 60))

def check_collision(a, b):
    return pygame.Rect(a[0], a[1], a[2], a[3]).colliderect(pygame.Rect(b[0], b[1], b[2], b[3]))

def reset_game():
    global player_y, player_x, enemies, coins, powerups, particles
    global score, coins_collected, nitro, scroll_speed, enemy_speed, nitro_active, shield_active, game_over
    player_y = HEIGHT - 150
    player_x = lanes[1] - car_width//2
    enemies = []
    coins = []
    powerups = []
    particles = []
    score = 0
    coins_collected = 0
    nitro = 100
    scroll_speed = 5
    enemy_speed = 4
    nitro_active = False
    shield_active = False
    game_over = False

# Game loop
enemy_speed = 4
while running:
    screen.fill(BLACK)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                reset_game()
            if event.key == pygame.K_p:
                paused = not paused
            if event.key == pygame.K_SPACE and nitro >= 30:
                nitro_active = True
                nitro -= 30
            if event.key == pygame.K_ESCAPE:
                running = False
    
    if not game_over and not paused:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x > road_x + 10:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < road_x + road_width - car_width - 10:
            player_x += player_speed
        
        # Speed control
        target_speed = 5
        if keys[pygame.K_UP]: target_speed = 15
        if keys[pygame.K_DOWN]: target_speed = 3
        if nitro_active: target_speed = 22
        
        scroll_speed += (target_speed - scroll_speed) * 0.1
        enemy_speed = scroll_speed * 0.7
        
        # Nitro
        if nitro_active:
            nitro = max(0, nitro - 0.5)
            create_particles(player_x + car_width//2, player_y + car_height, ORANGE, 2)
            if nitro <= 0: nitro_active = False
        else:
            nitro = min(100, nitro + 0.1)
        
        # Shield timer
        if shield_active:
            shield_timer -= 1
            if shield_timer <= 0: shield_active = False
        
        # Draw
        draw_road()
        
        # Player
        player_rect = (player_x, player_y, car_width, car_height)
        draw_player_car(player_x, player_y)
        
        # Particles
        for p in particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] > 0:
                alpha = p['life'] / 30
                color = tuple(int(c * alpha) for c in p['color'])
                pygame.draw.circle(screen, color, (int(p['x']), int(p['y'])), 3)
            else:
                particles.remove(p)
        
        # Spawn enemies
        enemy_spawn_timer += 1
        if enemy_spawn_timer > max(15, 70 - scroll_speed * 3):
            enemy_spawn_timer = 0
            lane = random.choice(lanes)
            colors = [RED, GREEN, ORANGE, PURPLE, (255, 192, 203)]
            enemies.append({
                'x': lane - car_width//2,
                'y': -car_height - random.randint(0, 400),
                'color': random.choice(colors)
            })
        
        # Spawn coins
        if random.random() < 0.02:
            coins.append({
                'x': random.choice(lanes),
                'y': -20
            })
        
        # Spawn powerups
        if random.random() < 0.003:
            powerups.append({
                'x': random.choice(lanes),
                'y': -30,
                'type': random.choice(['nitro', 'shield', 'coin_multiplier'])
            })
        
        # Update enemies
        for enemy in enemies[:]:
            enemy['y'] += enemy_speed
            draw_enemy_car(enemy['x'], enemy['y'], enemy['color'])
            if check_collision(player_rect, (enemy['x'], enemy['y'], car_width, car_height)):
                if shield_active:
                    create_particles(enemy['x'] + car_width//2, enemy['y'] + car_height//2, CYAN, 20)
                    enemies.remove(enemy)
                    shield_active = False
                    score += 20
                else:
                    game_over = True
                    create_particles(player_x + car_width//2, player_y + car_height//2, RED, 50)
            if enemy['y'] > HEIGHT + 100:
                enemies.remove(enemy)
                score += 10
        
        # Update coins
        for coin in coins[:]:
            coin['y'] += scroll_speed * 0.8
            draw_coin(coin['x'], coin['y'])
            if check_collision(player_rect, (coin['x']-10, coin['y']-10, 20, 20)):
                coins.remove(coin)
                coins_collected += 1
                score += 5
                create_particles(coin['x'], coin['y'], GOLD, 5)
            elif coin['y'] > HEIGHT + 20:
                coins.remove(coin)
        
        # Update powerups
        for pu in powerups[:]:
            pu['y'] += scroll_speed * 0.7
            draw_powerup(pu['x'], pu['y'], pu['type'])
            if check_collision(player_rect, (pu['x']-12, pu['y']-12, 24, 24)):
                if pu['type'] == 'nitro':
                    nitro = 100
                elif pu['type'] == 'shield':
                    shield_active = True
                    shield_timer = 300
                elif pu['type'] == 'coin_multiplier':
                    coins_collected += 5
                create_particles(pu['x'], pu['y'], CYAN, 10)
                powerups.remove(pu)
            elif pu['y'] > HEIGHT + 30:
                powerups.remove(pu)
        
        draw_hud()
    
    elif game_over:
        screen.fill(BLACK)
        go_text = big_font.render("GAME OVER", True, RED)
        score_text = font.render(f"Final Score: {score}  |  🪙 {coins_collected}", True, WHITE)
        restart_text = font.render("Press R to Restart  |  ESC to Quit", True, YELLOW)
        screen.blit(go_text, (WIDTH//2 - go_text.get_width()//2, HEIGHT//2 - 80))
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
        screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))
    
    elif paused:
        pause_text = big_font.render("PAUSED", True, WHITE)
        screen.blit(pause_text, (WIDTH//2 - pause_text.get_width()//2, HEIGHT//2))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
