#############載入套件 / Import packages#############
import pygame  # 載入 pygame 套件
import sys  # 載入系統功能
import os  # 載入作業系統功能
from pygame.locals import *  # 載入 pygame 常數


############定義函式 / Define functions#############
def roll_bg():
    """
    實現背景捲動效果\n
    -持續更新roll_y變數\n
    繪製上下兩部分背景圖片實現連續捲動\n
    """
    global roll_y

    screen.blit(img_bg, [0, roll_y - bg_y])  # 繪製上半部分背景圖片
    screen.blit(img_bg, [0, roll_y])  # 繪製下半部分背景圖片
    roll_y = (roll_y + 10) % bg_y  # 更新捲動位置，並取餘數以實現循環


##################初始化設定 / Setup##################
# 初始化遊戲
os.chdir(sys.path[0])  # 設定目前工作目錄
pygame.init()  # 初始化 pygame
clock = pygame.time.Clock()  # 建立時鐘

###############載入圖片 / Load images###############
# 載入背景圖片
img_bg = pygame.image.load("image/space.png")  # 載入背景圖片
img_player_m = pygame.image.load("image/fighter_M.png")  # 載入玩家圖片
img_player_l = pygame.image.load("image/fighter_L.png")  # 載入玩家圖片
img_player_r = pygame.image.load("image/fighter_R.png")  # 載入玩家圖片

img_burner = pygame.image.load("image/starship_burner.png")  # 載入火焰圖片
img_missile = pygame.image.load("image/bullet.png")  # 載入飛彈圖片

player_sprites = {
    "fighter_M": img_player_m,
    "fighter_L": img_player_l,
    "fighter_R": img_player_r,
}  # 建立玩家圖片字典

##########遊戲視窗設定 / Game window settings###########
# 設定視窗標題
pygame.display.set_caption("Galaxy Lancer")  # 設定視窗標題

# 取得背景圖片尺寸作為視窗大小
bg_x = img_bg.get_width()  # 取得背景圖片寬度
bg_y = img_bg.get_height()  # 取得背景圖片高度
bg_size = (bg_x, bg_y)  # 設定視窗尺寸

# 建立視窗
screen = pygame.display.set_mode(bg_size)  # 建立遊戲視窗

# 初始化背景捲動位置
roll_y = 0  # 設定背景捲動初始位置


##############物件類別 / Object classes###############
class Player:
    def __init__(self, x, y, width, height, color, sprites=None, burner_img=None):
        self.rect = pygame.Rect(x, y, width, height)  # 建立玩家矩形
        self.color = color  # 設定玩家顏色
        self.speed = 10  # 設定玩家速度
        self.sprites = sprites  # 設定玩家圖片
        self.facing_direction = "M"

        self.burner_img = burner_img
        self.burner_shift = 0  # 火焰偏移量

    def draw(self, screen):
        """
        繪製太空船在螢幕上\n
        根據當前方向狀態選擇正確的太空船圖片\n
        並在太空船底部繪製火焰推進效果\n
        """
        keys = pygame.key.get_pressed()  # 取得按鍵狀態
        show_burner = True
        if keys[K_DOWN]:  # 檢查是否按下下鍵
            show_burner = False  # 不顯示火焰

        if self.burner_img and show_burner:
            burner_w = self.rect.width // 4
            burner_h = self.rect.height // 2

            self.burner_shift = (self.burner_shift + 1) % 3

            burner_img = pygame.transform.scale(
                self.burner_img, (burner_w, burner_h)
            )  # 縮放火焰圖片

            burner_x = self.rect.centerx - burner_w // 2
            burner_y = (
                self.rect.bottom - burner_h // 2 + self.burner_shift
            )  # 火焰位置隨時間上下移動

            screen.blit(burner_img, (burner_x, burner_y))  # 繪製火焰圖片

        if self.sprites:  # 檢查玩家圖片是否存在
            sprite_key = f"fighter_{self.facing_direction}"
            if sprite_key in self.sprites:  # 檢查玩家圖片是否存在
                sprite = pygame.transform.scale(
                    self.sprites[sprite_key], (self.rect.width, self.rect.height)
                )  # 縮放玩家圖片
                screen.blit(sprite, self.rect)  # 繪製玩家圖片
                return

        pygame.draw.rect(screen, self.color, self.rect)  # 繪製玩家方塊

    def handle_imput(self, keys):
        """
        處理玩家輸入並移動飛船\n
        keys: pygame.key.get_pressed() 回傳的按鍵狀態\n
        """
        moved = False  # 記錄是否有移動
        if keys[K_LEFT] and self.rect.left > 0:  # 檢查是否按下左鍵且玩家未超出左邊界
            self.rect.x -= self.speed  # 玩家向左移動
            self.facing_direction = "L"  # 設定玩家方向為左
            moved = True

        if (
            keys[K_RIGHT] and self.rect.right < bg_x
        ):  # 檢查是否按下右鍵且玩家未超出右邊界
            self.rect.x += self.speed  # 玩家向右移動
            self.facing_direction = "R"  # 設定玩家方向為右
            moved = True

        if not moved:
            self.facing_direction = "M"

        if keys[K_UP] and self.rect.top > 0:  # 檢查是否按下上鍵且玩家未超出上邊界
            self.rect.y -= self.speed  # 玩家向上移動

        if (
            keys[K_DOWN] and self.rect.bottom < bg_y
        ):  # 檢查是否按下下鍵且玩家未超出下邊界
            self.rect.y += self.speed  # 玩家向下移動


class Missile:
    def __init__(self, x, y, width, height, speed, img=None):
        self.rect = pygame.Rect(x, y, width, height)  # 建立飛彈矩形
        self.speed = speed  # 設定飛彈速度
        self.active = False  # 設定飛彈是否正在飛
        self.img = img  # 設定飛彈圖片

    def move(self):
        """
        移動飛彈\n
        若飛彈超出螢幕範圍則將其設為非活動狀態\n
        """
        if self.active:  # 檢查飛彈是否正在飛
            self.rect.y += self.speed  # 移動飛彈
            if self.rect.bottom < 0:  # 檢查飛彈是否超出螢幕範圍
                self.active = False  # 將飛彈設為非活動狀態

    def draw(self, screen):
        if not self.active:
            return

        if self.img:
            missile_img = pygame.transform.scale(
                self.img, (self.rect.width, self.rect.height)
            )  # 縮放飛彈圖片
            screen.blit(missile_img, self.rect)  # 繪製飛彈圖片
        else:
            pygame.draw.rect(screen, (255, 255, 0), self.rect)  # 繪製黃色飛彈方塊

    def launch(self, x, y):
        """
        發射飛彈,將飛彈移動到指定位置並啟動飛彈\n
        x,y: 飛彈發射位置\n
        """
        self.rect.centerx = x
        self.rect.bottom = y
        self.active = True  # 啟動飛彈


##############玩家設定 / Player settings###############
player_w = 80  # 設定玩家寬度
player_h = 80  # 設定玩家高度
player_x = (bg_x - player_w) // 2  # 設定玩家水平置中
player_y = bg_y - player_h - 50  # 設定玩家與底部距離
player = Player(
    player_x, player_y, player_w, player_h, (0, 255, 0), player_sprites, img_burner
)  # 建立玩家

##############飛彈設定 / Missile settings###############
missile_w = 12  # 設定飛彈寬度
missile_h = 32  # 設定飛彈高度
missile_speed = -20  # 設定飛彈速度
MISSILE_MAX = 10
missiles = [
    Missile(0, 0, missile_w, missile_h, missile_speed, img_missile)
    for _ in range(MISSILE_MAX)
]

msl_cooldown = 0  # 設定飛彈冷卻時間
msl_cooldown_max = 15  # 設定飛彈冷卻最大值

##############主程式 / Main program###############

# 取得使用者輸入
while True:  # 持續執行遊戲
    clock.tick(60)  # 限制每秒更新次數

    if msl_cooldown > 0:
        msl_cooldown -= 1
    for event in pygame.event.get():  # 取得事件
        # 檢查按鍵事件
        if event.type == QUIT:  # 檢查是否關閉視窗
            sys.exit()  # 結束程式
        elif event.type == KEYDOWN:  # 檢查按鍵是否按下
            if event.key == K_F1:  # 檢查是否按下 F1
                screen = pygame.display.set_mode(bg_size, FULLSCREEN)  # 切換至全螢幕
            elif event.key == K_ESCAPE:  # 檢查是否按下 ESC
                screen = pygame.display.set_mode(bg_size)  # 切回視窗模式
            elif event.key == K_SPACE and msl_cooldown == 0:
                for msl in missiles:
                    if not msl.active:
                        msl.launch(player.rect.centerx, player.rect.centery)  # 發射飛彈
                        msl_cooldown = msl_cooldown_max
                        break
    # 取得按鍵狀態
    keys = pygame.key.get_pressed()  # 取得按鍵狀態
    player.handle_imput(keys)  # 處理玩家輸入
    for msl in missiles:
        msl.move()  # 移動飛彈

    # 更新遊戲畫面
    roll_bg()  # 更新背景捲動
    for msl in missiles:
        msl.draw(screen)  # 繪製飛彈
    player.draw(screen)  # 繪製玩家
    pygame.display.update()  # 更新遊戲畫面
