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
    def __init__(self, x, y, width, height, color, sprites=None):
        self.rect = pygame.Rect(x, y, width, height)  # 建立玩家矩形
        self.color = color  # 設定玩家顏色
        self.speed = 10  # 設定玩家速度
        self.sprites = sprites  # 設定玩家圖片
        self.facing_direction = "M"

    def draw(self, screen):
        """
        繪製太空船在螢幕上\n
        根據當前方向狀態選擇正確的太空船圖片\n
        """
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


##############玩家設定 / Player settings###############
player_w = 80  # 設定玩家寬度
player_h = 80  # 設定玩家高度
player_x = (bg_x - player_w) // 2  # 設定玩家水平置中
player_y = bg_y - player_h - 50  # 設定玩家與底部距離
player = Player(
    player_x, player_y, player_w, player_h, (0, 255, 0), player_sprites
)  # 建立玩家

##############主程式 / Main program###############

# 取得使用者輸入
while True:  # 持續執行遊戲
    clock.tick(60)  # 限制每秒更新次數
    for event in pygame.event.get():  # 取得事件
        # 檢查按鍵事件
        if event.type == QUIT:  # 檢查是否關閉視窗
            sys.exit()  # 結束程式
        elif event.type == KEYDOWN:  # 檢查按鍵是否按下
            if event.key == K_F1:  # 檢查是否按下 F1
                screen = pygame.display.set_mode(bg_size, FULLSCREEN)  # 切換至全螢幕
            elif event.key == K_ESCAPE:  # 檢查是否按下 ESC
                screen = pygame.display.set_mode(bg_size)  # 切回視窗模式

    # 取得按鍵狀態
    keys = pygame.key.get_pressed()  # 取得按鍵狀態
    player.handle_imput(keys)  # 處理玩家輸入

    # 更新遊戲畫面
    roll_bg()  # 更新背景捲動
    player.draw(screen)  # 繪製玩家
    pygame.display.update()  # 更新遊戲畫面
