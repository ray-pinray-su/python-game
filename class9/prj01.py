######################載入套件######################
import pygame
import sys
import random
import os

os.chdir(sys.path[0])  # 將工作目錄切換到程式所在的資料夾

######################全域變數######################
score = 0
highest_score = 0
game_over = False
initial_player_y = 0
spring_chance = 0.2
special_platform_chance = 0.2
springs = []


######################函式定義######################
def load_doodle_sprites():
    """
    載入遊戲所需的圖片資源
    -從source圖片切割各種平台和彈簧
    -載入玩家角色四個方向的圖片
    return:
    """
    img_path = os.path.join("image", "src.png")
    source_image = pygame.image.load(img_path).convert_alpha()
    sprite_data = {
        "std_platform": (0, 0, 116, 30),
        "break_platform": (0, 145, 124, 33),
        "spring_normal": (376, 188, 71, 35),
        "player_left_jumping": os.path.join("image", "l.png"),
        "player_left_falling": os.path.join("image", "ls.png"),
        "player_right_jumping": os.path.join("image", "r.png"),
        "player_right_falling": os.path.join("image", "rs.png"),
    }
    sprites = {}
    for name, data in sprite_data.items():
        if name.startswith("player_"):
            try:
                sprites[name] = pygame.image.load(data).convert_alpha()
            except Exception as e:
                print(f"無法載入玩家圖片{name}:{e}")
        else:
            try:
                x, y, width, height = data
                sprites[name] = source_image.subsurface(
                    pygame.Rect(x, y, width, height)
                )

            except ValueError as e:
                print(f"無法切割{name}:{e}")

    return sprites


######################物件類別######################
class Player:
    def __init__(self, x, y, width, height, color, sprites=None):
        """
        初始化主角/Initialize the player\n
        x,y: 主角的左上角座標/Top-left position\n
        width,height: 主角的寬度與高度/Player's width and height\n
        color: 主角的顏色(RGB格式)/Player's color(RGB)\n
        sprites:包含玩家精靈的字典,如果為None則使用舉行繪製
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.speed = 5
        self.velocity_y = 0
        self.jump_power = -12
        self.gravity = 0.5
        self.on_plaform = False
        self.sprites = sprites
        self.facing_right = True
        self.jumping = True

    def draw(self, display_area):
        """
        繪製主角/Draw the player\n
        display_area: 繪製主角的目標視窗\n
        """
        direction = "right" if self.facing_right else "left"
        state = "jumping" if self.jumping else "falling"
        sprite_key = f"player_{direction}_{state}"

        if self.sprites and sprites and sprite_key in self.sprites:
            sprite = self.sprites[sprite_key]
            sprite = pygame.transform.scale(sprite, (self.rect.width, self.rect.height))
            sprite_rect = sprite.get_rect(center=self.rect.center)
            display_area.blit(sprite, sprite_rect)
        else:
            pygame.draw.rect(display_area, self.color, self.rect)

    def move(self, direction, bg_x):
        """
        移動主角並處理穿牆效果/Move the wrap the player\n
        direction: 移動方向(1:向右/Right, -1:向左/Left)/Direction(1: right, -1: left)\n
        bg_x: 遊戲視窗的寬度, 用於判斷是否穿牆/Window width for wrapping\n
        """
        self.rect.x += direction * self.speed
        if direction > 0:
            self.facing_right = True
        elif direction < 0:
            self.facing_right = False

        if self.rect.right < 0:
            self.rect.left = bg_x
        elif self.rect.left > bg_x:
            self.rect.right = 0

    def apply_gravity(self):
        """
        應用重力效果/Apply gravity\n
        更新垂直速度與位置/Update vertical velocity and position\n
        """
        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y

        self.jumping = self.velocity_y < 0

    def check_spring_collision(self, springs):
        """
        檢查與所有彈簧的碰撞/Check collision with all springs\
        springs: 檢查所有彈簧的列表/list of springs to check\n
        return: 如果碰撞到彈簧,返回True, 否則返回False/Return True if collided with a spring, else False\n
        """

        if self.velocity_y > 0:
            check_points = max(1, int(abs(self.velocity_y) / 5))
            step_y = self.velocity_y / check_points

            for spring in springs:
                for i in range(check_points):
                    test_rect = self.rect.copy()
                    test_rect.y += i * step_y
                    if (
                        test_rect.bottom >= spring.rect.top
                        and test_rect.bottom <= spring.rect.bottom
                        and test_rect.right >= spring.rect.left
                        and test_rect.left <= spring.rect.right
                    ):
                        self.rect.bottom = spring.rect.top
                        self.velocity_y = self.jump_power * 2
                        if spring_sound:
                            spring_sound.play()
                        return True
        return False

    def check_platform_collision(self, platforms):
        """
        檢查主角是否與平台碰撞/Check platform collision\n
        platform: 要檢查與平台的碰撞/Platform to check\n
        """
        if self.velocity_y > 0:
            check_points = max(1, int(abs(self.velocity_y) / 5))
            step_y = self.velocity_y / check_points
            for platform in platforms:
                if platform.is_special and platform.is_touched:
                    continue

                for i in range(check_points):
                    test_rect = self.rect.copy()
                    test_rect.y += i * step_y
                    if (
                        test_rect.bottom >= platform.rect.top
                        and test_rect.bottom <= platform.rect.bottom
                        and test_rect.right >= platform.rect.left
                        and test_rect.left <= platform.rect.right
                    ):
                        if platform.is_special:
                            platform.is_touched = True
                        self.rect.bottom = platform.rect.top
                        self.velocity_y = self.jump_power
                        self.on_plaform = True
                        if jump_sound:
                            jump_sound.play()
                        return True
        return False


class Platform:
    def __init__(self, x, y, width, height, color, is_special=False, sprites=None):
        """
        初始化平台/Initialize the platform\n
        x,y: 平台的左上角座標/Top-left position/n
        width,height: 平台的寬度與高度/Platform's width and height\n
        color: 平台的顏色(RGB格式)/Platform's color(RGB)\n
        is_special: 是否為特殊平(只能採一次的)/one-touch special platform\n
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.is_special = is_special
        self.is_touched = False
        self.sprites = sprites

    def draw(self, display_area):
        """
        繪製平台/Draw the platform\n
        display_area: 繪製平台的目標視窗/Target drawing surface\n
        """
        if self.is_special and self.is_touched:
            return
        sprite_key = "break_platform" if self.is_special else "std_platform"
        if self.sprites and sprites and sprite_key in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites[sprite_key], (self.rect.width, self.rect.height)
            )
            display_area.blit(sprite, self.rect)

        else:
            pygame.draw.rect(display_area, self.color, self.rect)


class Spring:
    def __init__(self, x, y, width, height, color, sprites=None):
        """
        初始化彈簧道具/Ceate a spring\n
        x,y: 彈簧的左上角座標/Top-left corner\n
        width,height: 彈簧的寬度與高度/Spring size\n
        color: 彈簧的顏色(RGB格式)/Spring color(RGB)\n
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.sprites = sprites

    def draw(self, display_area):
        """
        繪製彈簧/Draw the spring\n
        display_area: 繪製彈簧的目標視窗/window to draw on\n
        """
        if self.sprites and "spring_normal" in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites["spring_normal"], (self.rect.width, self.rect.height)
            )
            display_area.blit(sprite, self.rect)
        else:
            pygame.draw.rect(display_area, self.color, self.rect)

    def move_with_platform(self, dy):
        """
        隨平台移動/Move with the platform\n
        dy: 垂直移動的距離/Vertical distance\n
        """
        self.rect.y += dy


######################初始化設定######################
pygame.init()
pygame.mixer.init()

try:
    jump_sound = pygame.mixer.Sound("jump.mp3")
    print(f"成功載彈簧音效")
except Exception as e:
    print(f"無法載入彈簧音效:{e}")
    jump_sound = None
try:
    spring_sound = pygame.mixer.Sound("spring.mp3")
    print(f"成功載彈簧音效")
except Exception as e:
    print(f"無法載入彈簧音效:{e}")
    spring_sound = None

FPS = pygame.time.Clock()
######################遊戲視窗設定######################
bg_x = 400
bg_y = 600
bg_size = (bg_x, bg_y)
pygame.display.set_caption("Doodle Jump")
screen = pygame.display.set_mode(bg_size)

######################載入圖片######################
try:
    sprites = load_doodle_sprites()
    use_sprites = True
    print(f"成功載入{len(sprites)}個精靈圖片")

except Exception as e:
    print(f"載入精靈圖片時發生錯誤:{e}")
    print("將以簡單圖形進行遊戲")
    sprites = None
    use_sprites = False
######################主角設定######################
player_w = 50
player_h = 50
player_x = (bg_x - player_w) // 2
player_y = bg_y - player_h - 50
player = Player(player_x, player_y, player_w, player_h, (0, 255, 0), sprites)

#####################平台設定######################
platform_w = 80
platform_h = 20
platforms = []
platform_x = (bg_x - platform_w) // 2
platform_y = bg_y - platform_h - 10
platform = Platform(
    platform_x, platform_y, platform_w, platform_h, (100, 100, 100), False, sprites
)
platforms.append(platform)

platform_count = random.randint(8, 10) + 10
for i in range(platform_count):
    x = random.randint(0, bg_x - platform_w)
    y = (bg_y - 100) - (i * 60)
    platform = Platform(x, y, platform_w, platform_h, (100, 100, 100), False, sprites)
    platforms.append(platform)

######################字型設定######################
font = pygame.font.Font("../fonts/NotoSansTC-Regular (1).ttf", 24)


######################自訂函式######################
def update_camera():
    """
    更新相機位置和平台/Update the camera and platforms\n
    -當玩家上升到螢幕的一半高度以上時,固定玩家在螢幕中間/Above half height, keep the player in the middle\n
    -將所有平台向下移動,製造出玩家上升的效果/Move all platforms down so the player seems to climb\n
    -移除超出螢幕的舊平台/Remove platforms below the screen\n
    -生成新的平台/Add new platforms above\n
    -更新所有彈簧位置,並移除超出畫面的彈簧/Move springs and remove those off-screen\n
    """
    global score, initial_player_y, springs
    screen_middle = bg_y // 2

    if player.rect.y < screen_middle:
        camera_move = screen_middle - player.rect.y
        player.rect.y = screen_middle

        score += int(camera_move / 10)

        for platform in platforms:
            platform.rect.y += camera_move

        for spring in springs:
            spring.move_with_platform(camera_move)

        y_min = bg_y
        for platform in platforms[:]:
            if platform.rect.top > bg_y:
                platforms.remove(platform)
            if platform.rect.top < y_min:
                y_min = platform.rect.top

        for spring in springs[:]:
            if spring.rect.top > bg_y:
                springs.remove(spring)

        if len(platforms) < platform_count:
            x = random.randint(0, bg_x - platform_w)
            y = y_min - 60

            if score > 100 and random.random() < special_platform_chance:
                platform = Platform(
                    x, y, platform_w, platform_h, (255, 0, 0), True, sprites
                )
            else:
                platform = Platform(
                    x, y, platform_w, platform_h, (100, 100, 100), False, sprites
                )

            platforms.append(platform)

            if random.random() < spring_chance:
                spring_w = 35
                spring_h = 20
                spring_x = platform.rect.x + (platform_w - spring_w) // 2
                spring_y = platform.rect.y - spring_h
                spring = Spring(
                    spring_x, spring_y, spring_w, spring_h, (255, 215, 0), sprites
                )
                springs.append(spring)


def reset_game():
    """
    重置遊戲狀態/Reset the game state\n
    -重設玩家位置/Reset player position\n
    -清空並重新生成平台/Clear and rebuild platforms\n
    -清空並重置彈簧/Clear and reset springs\n
    -重設分數和遊戲狀態/Reset the score and game state\n
    """
    global score, game_over, platforms, initial_player_y, highest_score
    player.rect.x = (bg_x - player_w) // 2
    player.rect.y = bg_y - player_h - 50
    player.velocity_y = 0

    platforms.clear()
    springs.clear()

    platform_x = (bg_x - platform_w) // 2
    platform_y = bg_y - platform_h - 10
    platform = Platform(
        platform_x, platform_y, platform_w, platform_h, (100, 100, 100), False, sprites
    )
    platforms.append(platform)

    for i in range(platform_count - 1):
        x = random.randint(0, bg_x - platform_w)
        y = (bg_y - 100) - (i * 60)
        platform = Platform(
            x, y, platform_w, platform_h, (100, 100, 100), False, sprites
        )
        platforms.append(platform)

        if random.random() < spring_chance:
            spring_w = 35
            spring_h = 20
            spring_x = platform.rect.x + (platform_w - spring_w) // 2
            spring_y = platform.rect.y - spring_h
            spring = Spring(
                spring_x, spring_y, spring_w, spring_h, (255, 215, 0), sprites
            )
            springs.append(spring)

    score = 0
    game_over = False
    initial_player_y = player.rect.y


######################主程式######################
while True:
    FPS.tick(60)
    screen.fill((255, 255, 255))

    if not game_over:
        update_camera()

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            player.move(-1, bg_x)
        if keys[pygame.K_RIGHT]:
            player.move(1, bg_x)

        player.apply_gravity()
        if not player.check_spring_collision(springs):
            player.check_platform_collision(platforms)

        if player.rect.top > bg_y:
            game_over = True
            if score > highest_score:
                highest_score = score
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()
        elif event.type == pygame.KEYDOWN and game_over:
            reset_game()
    for platform in platforms:
        platform.draw(screen)

    for spring in springs:
        spring.draw(screen)
    player.draw(screen)
    score_text = font.render(f"Score: {score}", True, (0, 0, 0))
    screen.blit(score_text, (10, 10))

    if game_over:
        game_over_text = font.render(
            "Game Over! Press any key to restart.", True, (0, 0, 0)
        )
        highest_score_text = font.render(
            f"Highest Score: {highest_score}", True, (0, 0, 0)
        )
        text_rect = game_over_text.get_rect(center=(bg_x / 2, bg_y / 2))
        score_rect = highest_score_text.get_rect(center=(bg_x / 2, bg_y / 2 + 40))
        screen.blit(game_over_text, text_rect)
        screen.blit(highest_score_text, score_rect)
    pygame.display.update()
