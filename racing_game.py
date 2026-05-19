#!/usr/bin/env python3
"""
🏎️ High-Speed Racing Game — Built by Vinnius Mbuthia
"""
import pygame
import random
import math

pygame.init()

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

# Road
road_x = 150
road_width = 500
lanes = [road_x + 100, road_x + 250, road_x + 400]
lane_markings = []
scroll_speed = 5

# Player car
car_width, car_height = 50, 100
player_x = lanes[1] - car_width//2
player_y = HEIGHT - 150
player_speed = 8

# Enemy cars
enemies = []
enemy_spawn_timer = 0
enemy_speed = 4

# Game state
score = 0
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 72)
running = True
game_over = False

def draw_road():
    # Asphalt
    pygame.draw.rect(screen, DARK_GRAY, (road_x, 0, road_width, HEIGHT))
    # Road edges
    pygame.draw.line(screen, WHITE, (road_x, 0), (road_x, HEIGHT), 4)
    pygame.draw.line(screen, WHITE, (road_x + road_width, 0), (road_x + road_width, HEIGHT), 4)
    # Lane markings
    for lane in lanes[1:]:
        for y in range(-50, HEIGHT + 50, 80):
            mark_y = (y + scroll_speed * 10) % (HEIGHT + 100) - 50
            pygame.draw.rect(screen, WHITE, (lane - 3, mark_y, 6, 40))

def draw_player_car(x, y):
    # Car body
    pygame.draw.rect(screen, BLUE, (x, y, car_width, car_height), border_radius=8)
    # Windshield
    pygame.draw.rect(screen, (150, 200, 255), (x + 8, y + 10, car_width - 16, 25), border_radius=4)
    # Wheels
    pygame.draw.rect(screen, BLACK, (x - 5, y + 10, 10, 20), border_radius=3)
    pygame.draw.rect(screen, BLACK, (x + car_width - 5, y + 10, 10, 20), border_radius=3)
    pygame.draw.rect(screen, BLACK, (x - 5, y + 65, 10, 20), border_radius=3)
    pygame.draw.rect(screen, BLACK, (x + car_width - 5, y + 65, 10, 20), border_radius=3)
    # Headlights
    pygame.draw.circle(screen, YELLOW, (x + 12, y - 3), 6)
    pygame.draw.circle(screen, YELLOW, (x + car_width - 12, y - 3), 6)

def draw_enemy_car(x, y, color):
    pygame.draw.rect(screen, color, (x, y, car_width, car_height), border_radius=8)
    pygame.draw.rect(screen, BLACK, (x + 8, y + 10, car_width - 16, 25), border_radius=4)
    pygame.draw.rect(screen, BLACK, (x - 5, y + 10, 10, 20), border_radius=3)
    pygame.draw.rect(screen, BLACK, (x + car_width - 5, y + 10, 10, 20), border_radius=3)
    pygame.draw.rect(screen, BLACK, (x - 5, y + 65, 10, 20), border_radius=3)
    pygame.draw.rect(screen, BLACK, (x + car_width - 5, y + 65, 10, 20), border_radius=3)
    # Taillights
    pygame.draw.circle(screen, RED, (x + 12, y + car_height + 3), 6)
    pygame.draw.circle(screen, RED, (x + car_width - 12, y + car_height + 3), 6)

def draw_hud():
    speed_text = font.render(f"Speed: {scroll_speed * 20} km/h", True, WHITE)
    score_text = font.render(f"Score: {score}", True, YELLOW)
    screen.blit(speed_text, (20, 20))
    screen.blit(score_text, (20, 55))

def check_collision(rect1, rect2):
    return rect1.colliderect(rect2)

# Game loop
while running:
    screen.fill(BLACK)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                # Restart
                player_y = HEIGHT - 150
                player_x = lanes[1] - car_width//2
                enemies = []
                score = 0
                scroll_speed = 5
                enemy_speed = 4
                game_over = False
    
    if not game_over:
        # Input
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x > road_x + 10:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < road_x + road_width - car_width - 10:
            player_x += player_speed
        if keys[pygame.K_UP] and scroll_speed < 15:
            scroll_speed += 0.1
            enemy_speed += 0.05
        if keys[pygame.K_DOWN] and scroll_speed > 3:
            scroll_speed -= 0.1
            enemy_speed -= 0.05
        
        # Draw road
        draw_road()
        
        # Player car
        player_rect = pygame.Rect(player_x, player_y, car_width, car_height)
        draw_player_car(player_x, player_y)
        
        # Spawn enemies
        enemy_spawn_timer += 1
        if enemy_spawn_timer > max(20, 80 - scroll_speed * 4):
            enemy_spawn_timer = 0
            lane = random.choice(lanes)
            colors = [RED, GREEN, (255, 165, 0), (128, 0, 128), (255, 192, 203)]
            enemies.append({
                'x': lane - car_width//2,
                'y': -car_height - random.randint(0, 300),
                'color': random.choice(colors)
            })
        
        # Update enemies
        for enemy in enemies[:]:
            enemy['y'] += enemy_speed
            enemy_rect = pygame.Rect(enemy['x'], enemy['y'], car_width, car_height)
            draw_enemy_car(enemy['x'], enemy['y'], enemy['color'])
            
            # Collision
            if check_collision(player_rect, enemy_rect):
                game_over = True
            
            # Remove off-screen
            if enemy['y'] > HEIGHT + 100:
                enemies.remove(enemy)
                score += 10
        
        # Increase difficulty
        if score > 0 and score % 100 == 0:
            enemy_speed += 0.1
            scroll_speed = min(15, scroll_speed + 0.2)
        
        draw_hud()
    
    else:
        # Game Over screen
        screen.fill(BLACK)
        game_over_text = big_font.render("GAME OVER", True, RED)
        score_text = font.render(f"Final Score: {score}", True, WHITE)
        restart_text = font.render("Press R to Restart", True, YELLOW)
        
        screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 80))
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
        screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
