import pygame
import os
import random # Needed for enemy movement later

# --- 1. CONFIGURATION ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 480
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
CAPTION = "SEO Quest: The AI Slop Battle"
FPS = 60 

# Path setup for assets
ASSET_DIR = os.path.join(os.path.dirname(__file__), 'assets')
BACKGROUND_IMAGE_PATH = os.path.join(ASSET_DIR, 'background.png')
PLAYER_IMAGE_PATH = os.path.join(ASSET_DIR, 'player.png')
# NEW: Path for the enemy
ENEMY_IMAGE_PATH = os.path.join(ASSET_DIR, 'ai_slop.png')

# Define a floor height constant for simplicity
GROUND_Y = SCREEN_HEIGHT - 10

# --- 2. INITIALIZATION ---
pygame.init()
screen = pygame.display.set_mode(SCREEN_SIZE)
pygame.display.set_caption(CAPTION)
clock = pygame.time.Clock()

# --- 3. LOAD ASSETS (Using Safe Loading Method) ---
try:
    # Load and scale background
    background_img = pygame.image.load(BACKGROUND_IMAGE_PATH)
    background_img = pygame.transform.scale(background_img, SCREEN_SIZE)
    
    # Load player sprite and scale
    player_img = pygame.image.load(PLAYER_IMAGE_PATH) 
    player_width = 32
    player_height = 48
    player_img = pygame.transform.scale(player_img, (player_width, player_height))
    
    # NEW: Load enemy sprite and scale
    slop_img = pygame.image.load(ENEMY_IMAGE_PATH) 
    slop_width = 40
    slop_height = 40
    slop_img = pygame.transform.scale(slop_img, (slop_width, slop_height))
    
except pygame.error as e:
    print(f"Error loading asset: {e}")
    print("\n--- CRITICAL ASSET FIX TIP ---")
    print("Ensure all three files (background.png, player.png, ai_slop.png) are in the 'assets' folder.")
    print("-------------------")
    pygame.quit()
    quit()


# --- 4. PLAYER CLASS ---
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = player_img
        self.rect = self.image.get_rect()
        self.reset()
        
        self.vel_x = 0
        self.vel_y = 0
        self.speed = 5
        self.on_ground = True

    def reset(self):
        # Resets player position to the start
        self.rect.x = 50 
        self.rect.y = GROUND_Y - self.rect.height
        
    def update(self):
        # Apply horizontal movement
        self.rect.x += self.vel_x
        
        # Gravity effect
        if not self.on_ground:
            self.vel_y += 0.5 
        
        self.rect.y += self.vel_y
        
        # Simple floor collision
        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.vel_y = 0
            self.on_ground = True

    def jump(self):
        if self.on_ground:
            self.vel_y = -12
            self.on_ground = False


# --- 5. ENEMY CLASS (AI Slop) ---
class AISlop(pygame.sprite.Sprite):
    def __init__(self, x_pos):
        super().__init__()
        self.image = slop_img
        self.rect = self.image.get_rect()
        self.rect.x = x_pos
        self.rect.y = GROUND_Y - self.rect.height
        self.speed = 1
        # Randomly choose initial direction
        self.direction = random.choice([-1, 1])

    def update(self):
        # Simple back-and-forth movement
        self.rect.x += self.speed * self.direction
        
        # Simple screen boundary check (for now)
        if self.rect.left < 0 or self.rect.right > SCREEN_WIDTH:
            self.direction *= -1 # Reverse direction

# --- 6. GAME OBJECTS SETUP ---
player = Player()
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()

# Add initial enemy slops
enemy_positions = [100, 200, 450,500, 650, 800]
for pos in enemy_positions:
    slop = AISlop(pos)
    enemies.add(slop)
    all_sprites.add(slop)

all_sprites.add(player)


# --- 7. GAME LOOP ---
running = True
while running:
    # 7a. Process Input (Events)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # Input handling remains the same...
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                player.vel_x = -player.speed
            if event.key == pygame.K_RIGHT:
                player.vel_x = player.speed
            if event.key == pygame.K_SPACE:
                player.jump()
                
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT and player.vel_x < 0:
                player.vel_x = 0
            if event.key == pygame.K_RIGHT and player.vel_x > 0:
                player.vel_x = 0

    # 7b. Update
    all_sprites.update()
    
    # --- COLLISION DETECTION ---
    # Check for collisions between the player and any enemy
    hit_slops = pygame.sprite.spritecollide(player, enemies, False) 
    
    for slop in hit_slops:
        # Determine if the player is jumping on top of the enemy
        # This check looks at where the player's bottom hits the enemy's top
        if player.rect.bottom - player.vel_y < slop.rect.top:
            # Player is landing on top: DEFEAT ENEMY (Mario-style)
            player.vel_y = -8 # Give a small bounce up
            slop.kill()      # Remove the enemy from all groups
            print("AI Slop defeated!")
        else:
            # Player hits enemy from the side/bottom: PLAYER DEFEAT
            print("Player hit! Restarting...")
            player.reset()
            # You might want to add a life counter or other penalty here

    # 7c. Draw / Render
    screen.blit(background_img, (0, 0))
    all_sprites.draw(screen) 

    # 7d. Flip display and control FPS
    pygame.display.flip()
    clock.tick(FPS)

# --- 8. QUIT ---
pygame.quit()
