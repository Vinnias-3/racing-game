#!/usr/bin/env python3
"""
🏁 Street Racing Championship — Compete Against AI Racers
Built by Vinnius Mbuthia
"""
import pygame
import random
import math

pygame.init()

# Screen
WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🏁 Street Racing — Vinnius")
clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (60, 60, 60)
DARK_GRAY = (35, 35, 35)
RED = (220, 30, 30)
GREEN = (30, 200, 30)
BLUE = (30, 100, 255)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)
PURPLE = (160, 0, 200)
CYAN = (0, 220, 220)
PINK = (255, 80, 180)

# Fonts
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 70)
small_font = pygame.font.Font(None, 22)

# Track
TRACK_LENGTH = 5000  # Total race distance
road_x = 100
road_width = 700
lanes = [road_x + 120, road_x + 280, road_x + 440, road_x + 600]
car_width, car_height = 45, 90

# Camera/scroll
camera_y = 0

# Player
player = {
    'x': lanes[1] - car_width//2,
    'y': TRACK_LENGTH - 200,
    'speed': 0,
    'max_speed': 12,
    'accel': 0.3,
    'nitro': 100,
    'position': 1,  # Current race position
    'finished': False,
    'finish_time': 0
}

# AI Racers (5 opponents)
racer_names = ["Razor", "Vortex", "Shadow", "Blaze", "Storm"]
racer_colors = [RED, ORANGE, PURPLE, PINK, CYAN]
racers = []

def create_racers():
    global racers
    racers = []
    for i in range(5):
        racers.append({
            'name': racer_names[i],
            'color': racer_colors[i],
            'x': lanes[i % 4] - car_width//2,
            'y': TRACK_LENGTH - 300 - (i * 60),
            'speed': 0,
            'base_speed': 7 + random.uniform(-1, 2),
            'aggression': random.uniform(0.3, 0.9),
            'lane_change_timer': random.randint(20, 80),
            'finished': False,
            'finish_time': 0
        })

create_racers()

# Game state
race_started = False
race_finished = False
countdown = 3
countdown_timer = 0
elapsed_time = 0
total_elapsed = 0
finished_positions = []
screen_shake = 0

def draw_track():
    global camera_y
    camera_y = max(0, player['y'] - HEIGHT//2)
    
    # Grass
    screen.fill(GREEN)
    # Road
    road_top = road_x - camera_y * 0
    pygame.draw.rect(screen, DARK_GRAY, (road_x, 0, road_width, HEIGHT))
    
    # Road edges
    pygame.draw.rect(screen, YELLOW, (road_x, 0, 5, HEIGHT))
    pygame.draw.rect(screen, YELLOW, (road_x + road_width - 5, 0, 5, HEIGHT))
    
    # Lane markings
    for lane in lanes[1:]:
        for y in range(-50, HEIGHT + 50, 60):
            mark_y = (y + (camera_y * 0.8) % 60) % (HEIGHT + 60) - 30
            pygame.draw.rect(screen, WHITE, (lane - 2, mark_y, 4, 35))
    
    # Side details (trees, buildings)
    for i in range(0, TRACK_LENGTH, 200):
        obj_y = i - camera_y
        if -100 < obj_y < HEIGHT + 100:
            # Trees on left
            pygame.draw.circle(screen, (20, 80, 20), (road_x - 50, int(obj_y)), 25)
            pygame.draw.rect(screen, (60, 40, 20), (road_x - 55, int(obj_y) + 20, 10, 30))
            # Trees on right
            pygame.draw.circle(screen, (20, 80, 20), (road_x + road_width + 50, int(obj_y)), 25)

def draw_car(x, y, color, is_player=False, name=""):
    screen_y = int(y - camera_y)
    if screen_y < -car_height or screen_y > HEIGHT + car_height:
        return
    
    # Shadow
    pygame.draw.ellipse(screen, (10,10,10), (x-6, screen_y+car_height-8, car_width+12, 16))
    
    # Body
    body_color = BLUE if is_player else color
    pygame.draw.rect(screen, body_color, (x, screen_y, car_width, car_height), border_radius=8)
    
    # Racing stripe (player only)
    if is_player:
        pygame.draw.rect(screen, WHITE, (x + car_width//2 - 3, screen_y + 5, 6, car_height - 10))
    
    # Windshield
    pygame.draw.rect(screen, (120, 180, 240), (x + 7, screen_y + 8, car_width - 14, 20), border_radius=3)
    # Rear window
    pygame.draw.rect(screen, (80, 140, 200), (x + 7, screen_y + car_height - 30, car_width - 14, 18), border_radius=3)
    
    # Wheels
    for wx, wy in [(x-4, screen_y+10), (x+car_width-6, screen_y+10), 
                   (x-4, screen_y+60), (x+car_width-6, screen_y+60)]:
        pygame.draw.rect(screen, (20,20,20), (wx, wy, 10, 20), border_radius=3)
    
    # Headlights
    if is_player:
        pygame.draw.circle(screen, YELLOW, (x + 10, screen_y - 1), 5)
        pygame.draw.circle(screen, YELLOW, (x + car_width - 10, screen_y - 1), 5)
    # Taillights
    pygame.draw.circle(screen, RED, (x + 10, screen_y + car_height + 1), 4)
    pygame.draw.circle(screen, RED, (x + car_width - 10, screen_y + car_height + 1), 4)
    
    # Name tag
    if name:
        name_text = small_font.render(name, True, WHITE)
        screen.blit(name_text, (x - name_text.get_width()//2 + car_width//2, screen_y - 20))

def update_racer(racer, delta):
    """AI racer logic"""
    if racer['finished']:
        return
    
    # Random lane changes
    racer['lane_change_timer'] -= 1
    if racer['lane_change_timer'] <= 0:
        racer['lane_change_timer'] = random.randint(30, 90)
        target_lane = random.choice(lanes)
        racer['x'] += (target_lane - car_width//2 - racer['x']) * racer['aggression']
    
    # Speed
    target_speed = racer['base_speed'] + random.uniform(-1, 2)
    racer['speed'] += (target_speed - racer['speed']) * 0.1
    
    # Move forward
    racer['y'] -= racer['speed']
    
    # Check finish
    if racer['y'] <= 50 and not racer['finished']:
        racer['finished'] = True
        racer['finish_time'] = elapsed_time
        finished_positions.append(racer['name'])

def draw_race_progress():
    # Track progress bar at top
    bar_x, bar_y = 20, 10
    bar_width = WIDTH - 40
    bar_height = 8
    
    # Background
    pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_width, bar_height))
    
    # Player progress
    player_progress = 1 - (player['y'] / TRACK_LENGTH)
    player_bar = int(bar_width * player_progress)
    pygame.draw.rect(screen, BLUE, (bar_x, bar_y, player_bar, bar_height))
    
    # AI progress dots
    for racer in racers:
        r_progress = 1 - (racer['y'] / TRACK_LENGTH)
        dot_x = bar_x + int(bar_width * r_progress)
        pygame.draw.circle(screen, racer['color'], (dot_x, bar_y + bar_height//2), 6)
    
    # Player dot
    p_dot_x = bar_x + int(bar_width * player_progress)
    pygame.draw.circle(screen, WHITE, (p_dot_x, bar_y + bar_height//2), 8)
    pygame.draw.circle(screen, BLUE, (p_dot_x, bar_y + bar_height//2), 5)
    
    # Distance text
    dist_text = small_font.render(f"Distance: {max(0, int(player['y']))}m / {TRACK_LENGTH}m", True, WHITE)
    screen.blit(dist_text, (bar_x, bar_y + 15))

def draw_position():
    # Current position
    all_racers = [player] + racers
    sorted_racers = sorted(all_racers, key=lambda r: r['y'])
    
    for i, r in enumerate(sorted_racers):
        if r == player:
            player['position'] = i + 1
            break
    
    pos_text = font.render(f"Position: {player['position']}/6", True, YELLOW)
    screen.blit(pos_text, (WIDTH - 200, 35))
    
    # Mini leaderboard
    y_offset = 70
    for i, name in enumerate(finished_positions):
        medal = ['🥇','🥈','🥉','4️⃣','5️⃣','6️⃣'][i]
        pos_text = small_font.render(f"{medal} {name}", True, GOLD_COLOR if i < 3 else WHITE)
        screen.blit(pos_text, (WIDTH - 180, y_offset))
        y_offset += 22

def draw_hud():
    # Speed
    speed = int(player['speed'] * 20)
    speed_text = font.render(f"Speed: {speed} km/h", True, WHITE)
    screen.blit(speed_text, (20, 35))
    
    # Time
    time_text = font.render(f"Time: {elapsed_time:.1f}s", True, WHITE)
    screen.blit(time_text, (20, 65))
    
    # Nitro bar
    nitro_x, nitro_y = 20, 95
    pygame.draw.rect(screen, GRAY, (nitro_x, nitro_y, 150, 15))
    pygame.draw.rect(screen, ORANGE, (nitro_x, nitro_y, int(150 * player['nitro'] / 100), 15))
    nitro_text = small_font.render("NITRO [SPACE]", True, WHITE)
    screen.blit(nitro_text, (nitro_x, nitro_y + 18))

def reset_race():
    global player, race_started, race_finished, countdown, elapsed_time
    global finished_positions, total_elapsed
    player['y'] = TRACK_LENGTH - 200
    player['x'] = lanes[1] - car_width//2
    player['speed'] = 0
    player['nitro'] = 100
    player['position'] = 1
    player['finished'] = False
    player['finish_time'] = 0
    create_racers()
    race_started = False
    race_finished = False
    countdown = 3
    elapsed_time = 0
    total_elapsed = 0
    finished_positions = []

# Main game loop
running = True
while running:
    delta = clock.tick(60) / 1000.0
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                reset_race()
            if event.key == pygame.K_SPACE and player['nitro'] >= 25:
                player['nitro'] -= 25
                player['speed'] = min(18, player['speed'] + 8)
            if event.key == pygame.K_RETURN and not race_started:
                race_started = True
                countdown_timer = pygame.time.get_ticks()
    
    # Countdown
    if not race_started and not race_finished:
        screen.fill(BLACK)
        title = big_font.render("🏁 STREET RACING", True, YELLOW)
        start_text = font.render("Press ENTER to Start", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 100))
        screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, HEIGHT//2))
        
        # Show racers
        y = HEIGHT//2 + 50
        for i, r in enumerate(racers):
            r_text = font.render(f"🏎️ {r['name']}", True, r['color'])
            screen.blit(r_text, (WIDTH//2 - 80, y))
            y += 30
    
    elif race_started and not race_finished:
        # Countdown
        if countdown > 0:
            elapsed_ms = pygame.time.get_ticks() - countdown_timer
            if elapsed_ms > 1000:
                countdown -= 1
                countdown_timer = pygame.time.get_ticks()
        else:
            # Race is active
            elapsed_time += delta
            total_elapsed += delta
            
            # Player input
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                player['x'] -= 6
            if keys[pygame.K_RIGHT]:
                player['x'] += 6
            if keys[pygame.K_UP]:
                player['speed'] = min(player['max_speed'], player['speed'] + player['accel'])
            if keys[pygame.K_DOWN]:
                player['speed'] = max(1, player['speed'] - 0.5)
            
            # Friction
            player['speed'] *= 0.99
            
            # Nitro recharge
            player['nitro'] = min(100, player['nitro'] + 0.05)
            
            # Move player
            player['y'] -= player['speed']
            
            # Check finish
            if player['y'] <= 50 and not player['finished']:
                player['finished'] = True
                player['finish_time'] = elapsed_time
                finished_positions.append("YOU")
            
            # Clamp to road
            player['x'] = max(road_x + 5, min(road_x + road_width - car_width - 5, player['x']))
            
            # Update AI
            for racer in racers:
                update_racer(racer, delta)
            
            # Check if all finished
            all_finished = player['finished'] and all(r['finished'] for r in racers)
            if all_finished:
                race_finished = True
        
        # Draw
        screen.fill(BLACK)
        draw_track()
        
        # Draw AI cars
        for racer in racers:
            draw_car(racer['x'], racer['y'], racer['color'], name=racer['name'])
        
        # Draw player
        draw_car(player['x'], player['y'], BLUE, is_player=True, name="YOU")
        
        # Countdown overlay
        if countdown > 0:
            cd_text = big_font.render(str(countdown), True, YELLOW)
            screen.blit(cd_text, (WIDTH//2 - cd_text.get_width()//2, HEIGHT//2 - 50))
        
        draw_race_progress()
        draw_position()
        draw_hud()
    
    elif race_finished:
        screen.fill(BLACK)
        finish_text = big_font.render("RACE COMPLETE!", True, YELLOW)
        screen.blit(finish_text, (WIDTH//2 - finish_text.get_width()//2, 80))
        
        # Results
        y = 180
        for i, name in enumerate(finished_positions):
            medal = ['🥇','🥈','🥉','4️⃣','5️⃣','6️⃣'][i]
            color = GOLD_COLOR if i < 3 else WHITE
            r_text = font.render(f"{medal} {name}", True, color)
            screen.blit(r_text, (WIDTH//2 - 100, y))
            y += 35
        
        if player['finished']:
            your_time = font.render(f"Your Time: {player['finish_time']:.2f}s", True, CYAN)
            screen.blit(your_time, (WIDTH//2 - 120, y + 20))
        
        restart_text = font.render("Press R to Race Again", True, WHITE)
        screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT - 60))
    
    pygame.display.flip()

pygame.quit()
