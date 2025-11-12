import pygame
import random
import math
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
BROWN = (139, 69, 19)
SKY_BLUE = (135, 206, 235)

class Player:
    def __init__(self):
        self.width = 30
        self.height = 50
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 150
        self.speed = 5
        self.jump_velocity = 0
        self.is_jumping = False
        self.gravity = 0.5
        self.lane = 1  # 0: left, 1: center, 2: right
        self.lane_width = 100
        self.lane_positions = [SCREEN_WIDTH // 2 - self.lane_width, 
                              SCREEN_WIDTH // 2, 
                              SCREEN_WIDTH // 2 + self.lane_width]
        
    def move_left(self):
        if self.lane > 0:
            self.lane -= 1
            
    def move_right(self):
        if self.lane < 2:
            self.lane += 1
            
    def jump(self):
        if not self.is_jumping:
            self.jump_velocity = -12
            self.is_jumping = True
            
    def update(self):
        # Update position based on lane
        target_x = self.lane_positions[self.lane] - self.width // 2
        self.x += (target_x - self.x) * 0.2
        
        # Handle jumping
        if self.is_jumping:
            self.y += self.jump_velocity
            self.jump_velocity += self.gravity
            
            if self.y >= SCREEN_HEIGHT - 150:
                self.y = SCREEN_HEIGHT - 150
                self.is_jumping = False
                self.jump_velocity = 0
                
    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))
        # Draw face
        pygame.draw.circle(screen, WHITE, (self.x + self.width // 2, self.y + 15), 8)
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Obstacle:
    def __init__(self, lane, speed):
        self.width = 40
        self.height = 40
        self.lane = lane
        self.lane_width = 100
        self.lane_positions = [SCREEN_WIDTH // 2 - self.lane_width, 
                              SCREEN_WIDTH // 2, 
                              SCREEN_WIDTH // 2 + self.lane_width]
        self.x = self.lane_positions[lane] - self.width // 2
        self.y = -self.height
        self.speed = speed
        
    def update(self):
        self.y += self.speed
        
    def draw(self, screen):
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
        
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT

class Coin:
    def __init__(self, lane, speed):
        self.width = 20
        self.height = 20
        self.lane = lane
        self.lane_width = 100
        self.lane_positions = [SCREEN_WIDTH // 2 - self.lane_width, 
                              SCREEN_WIDTH // 2, 
                              SCREEN_WIDTH // 2 + self.lane_width]
        self.x = self.lane_positions[lane] - self.width // 2
        self.y = -self.height
        self.speed = speed
        
    def update(self):
        self.y += self.speed
        
    def draw(self, screen):
        pygame.draw.circle(screen, (255, 215, 0), (self.x + self.width // 2, self.y + self.height // 2), 10)
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
        
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Temple Run Clone")
        self.clock = pygame.time.Clock()
        self.reset_game()
        
    def reset_game(self):
        self.player = Player()
        self.obstacles = []
        self.coins = []
        self.score = 0
        self.distance = 0
        self.speed = 5
        self.game_over = False
        self.obstacle_timer = 0
        self.coin_timer = 0
        
    def spawn_obstacle(self):
        if random.random() < 0.02:  # 2% chance each frame
            lane = random.randint(0, 2)
            self.obstacles.append(Obstacle(lane, self.speed))
            
    def spawn_coin(self):
        if random.random() < 0.015:  # 1.5% chance each frame
            lane = random.randint(0, 2)
            self.coins.append(Coin(lane, self.speed))
            
    def check_collisions(self):
        player_rect = self.player.get_rect()
        
        # Check obstacle collisions
        for obstacle in self.obstacles[:]:
            if player_rect.colliderect(obstacle.get_rect()):
                self.game_over = True
                return
                
        # Check coin collisions
        for coin in self.coins[:]:
            if player_rect.colliderect(coin.get_rect()):
                self.coins.remove(coin)
                self.score += 10
                
    def update(self):
        if self.game_over:
            return
            
        self.player.update()
        
        # Update obstacles
        for obstacle in self.obstacles[:]:
            obstacle.update()
            if obstacle.is_off_screen():
                self.obstacles.remove(obstacle)
                self.score += 1
                
        # Update coins
        for coin in self.coins[:]:
            coin.update()
            if coin.is_off_screen():
                self.coins.remove(coin)
                
        # Spawn new objects
        self.spawn_obstacle()
        self.spawn_coin()
        
        # Check collisions
        self.check_collisions()
        
        # Increase difficulty
        self.distance += self.speed / 60
        if self.distance % 100 == 0:
            self.speed += 0.1
            
    def draw(self):
        self.screen.fill(SKY_BLUE)
        
        # Draw ground
        pygame.draw.rect(self.screen, BROWN, (0, SCREEN_HEIGHT - 100, SCREEN_WIDTH, 100))
        
        # Draw lanes
        for i in range(3):
            lane_x = self.player.lane_positions[i]
            pygame.draw.line(self.screen, WHITE, (lane_x, SCREEN_HEIGHT - 100), 
                           (lane_x, SCREEN_HEIGHT), 2)
        
        # Draw player
        self.player.draw(self.screen)
        
        # Draw obstacles
        for obstacle in self.obstacles:
            obstacle.draw(self.screen)
            
        # Draw coins
        for coin in self.coins:
            coin.draw(self.screen)
            
        # Draw UI
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        distance_text = font.render(f"Distance: {int(self.distance)}m", True, WHITE)
        speed_text = font.render(f"Speed: {self.speed:.1f}", True, WHITE)
        
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(distance_text, (10, 50))
        self.screen.blit(speed_text, (10, 90))
        
        if self.game_over:
            game_over_font = pygame.font.Font(None, 72)
            game_over_text = game_over_font.render("GAME OVER", True, RED)
            restart_text = font.render("Press R to restart", True, WHITE)
            
            self.screen.blit(game_over_text, 
                           (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(restart_text, 
                           (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2 + 20))
        
        pygame.display.flip()
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
                
            if event.type == pygame.KEYDOWN:
                if self.game_over and event.key == pygame.K_r:
                    self.reset_game()
                elif event.key == pygame.K_SPACE:
                    self.player.jump()
                elif event.key == pygame.K_LEFT:
                    self.player.move_left()
                elif event.key == pygame.K_RIGHT:
                    self.player.move_right()
                elif event.key == pygame.K_a:  # Alternative controls
                    self.player.move_left()
                elif event.key == pygame.K_d:
                    self.player.move_right()
                    
        # Continuous movement for smoother controls
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player.move_left()
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player.move_right()
            
        return True
        
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
