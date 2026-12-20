######################載入套件######################
import pygame  # 載入pygame套件
import sys  # 載入系統相關套件
import random  # 載入亂數產生套件
import os  # 載入作業系統相關套件

os.chdir(sys.path[0])  # 將工作目錄切換到程式所在的資料夾

######################全域變數######################
score = 0  # 記錄目前分數
highest_score = 0  # 記錄最高分數
game_over = False  # 記錄遊戲是否結束
initial_player_y = 0  # 記錄主角初始高度
spring_chance = 0.2  # 設定彈簧產生機率
monster_chance = 0.05  # 設定怪物產生機率
tunnel_chance = 0.02  # 設定傳送門產生機率
monster_width = 48  # 設定怪物寬度
monster_height = 48  # 設定怪物高度
springs = []  # 儲存畫面中的彈簧
monsters = []  # 儲存畫面中的怪物
tunnel_portals = []  # 儲存畫面中的隧道傳送門
next_tunnel_id = 0  # 記錄下一個傳送門編號
teleport = None  # 記錄目前的傳送動畫
teleport_duration = 1500  # 傳送動畫時間（毫秒）
tunnel_exit_platform_distance = 15  # 設定出口距離入口上方的平台數


######################函式定義######################
def load_doodle_sprites():
    """
    載入遊戲所需的圖片資源
    -從source圖片切割各種平台和彈簧
    -載入玩家角色四個方向的圖片
    return:
    """
    img_path = os.path.join("image", "src.png")  # 組合圖片路徑
    source_image = pygame.image.load(img_path).convert_alpha()  # 載入並轉換圖片
    sprite_data = {
        "std_platform": (0, 0, 116, 30),
        "moving_platform": (0, 36, 116, 30),
        "break_platform": (0, 145, 124, 33),
        "monster": (1024, 136, 176, 108),
        "spring_normal": (376, 188, 71, 35),
        "tunnel_portal": (450, 100, 145, 140),
        "player_left_jumping": os.path.join("image", "l.png"),
        "player_left_falling": os.path.join("image", "ls.png"),
        "player_right_jumping": os.path.join("image", "r.png"),
        "player_right_falling": os.path.join("image", "rs.png"),
    }
    sprites = {}  # 儲存切割或載入的精靈圖片
    for name, data in sprite_data.items():
        if name.startswith("player_"):
            try:
                sprites[name] = pygame.image.load(data).convert_alpha()  # 載入角色圖片
            except Exception as e:
                print(f"無法載入玩家圖片{name}:{e}")  # 顯示角色圖片載入錯誤
        else:
            try:
                x, y, width, height = data
                sprites[name] = source_image.subsurface(  # 從來源圖片切割平台或彈簧
                    pygame.Rect(x, y, width, height)
                )

            except ValueError as e:
                print(f"無法切割{name}:{e}")  # 顯示圖片切割錯誤

    return sprites  # 回傳所有精靈圖片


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
        self.rect = pygame.Rect(x, y, width, height)  # 建立主角矩形範圍
        self.color = color  # 記錄主角顏色
        self.speed = 5  # 設定水平移動速度
        self.velocity_y = 0  # 設定垂直速度
        self.jump_power = -12  # 設定跳躍力量
        self.gravity = 0.5  # 設定重力加速度
        self.on_plaform = False  # 記錄是否站在平台上
        self.sprites = sprites  # 記錄角色精靈圖片
        self.facing_right = True  # 記錄角色面向右方
        self.jumping = True  # 記錄角色是否在向上跳躍

    def draw(self, display_area):
        """
        繪製主角/Draw the player\n
        display_area: 繪製主角的目標視窗\n
        """
        direction = "right" if self.facing_right else "left"  # 判斷角色朝向
        state = "jumping" if self.jumping else "falling"  # 判斷角色動作
        sprite_key = f"player_{direction}_{state}"  # 組合精靈圖片名稱

        if self.sprites and sprites and sprite_key in self.sprites:
            sprite = self.sprites[sprite_key]  # 取得對應的角色圖片
            sprite = pygame.transform.scale(
                sprite, (self.rect.width, self.rect.height)
            )  # 縮放角色圖片
            sprite_rect = sprite.get_rect(
                center=self.rect.center
            )  # 取得角色圖片置中位置
            display_area.blit(sprite, sprite_rect)  # 繪製角色圖片
        else:
            pygame.draw.rect(display_area, self.color, self.rect)  # 繪製矩形角色

    def move(self, direction, bg_x):
        """
        移動主角並處理穿牆效果/Move the wrap the player\n
        direction: 移動方向(1:向右/Right, -1:向左/Left)/Direction(1: right, -1: left)\n
        bg_x: 遊戲視窗的寬度, 用於判斷是否穿牆/Window width for wrapping\n
        """
        self.rect.x += direction * self.speed  # 根據方向移動主角
        if direction > 0:
            self.facing_right = True  # 記錄角色面向右方
        elif direction < 0:
            self.facing_right = False  # 記錄角色面向左方

        if self.rect.right < 0:
            self.rect.left = bg_x  # 從右邊界移到左側外
        elif self.rect.left > bg_x:
            self.rect.right = 0  # 從左邊界移到右側外

    def apply_gravity(self):
        """
        應用重力效果/Apply gravity\n
        更新垂直速度與位置/Update vertical velocity and position\n
        """
        self.velocity_y += self.gravity  # 累加重力增加垂直速度
        self.rect.y += self.velocity_y  # 根據垂直速度移動主角

        self.jumping = self.velocity_y < 0  # 判斷主角正在上升或下降

    def check_spring_collision(self, springs):
        """
        檢查與所有彈簧的碰撞/Check collision with all springs\
        springs: 檢查所有彈簧的列表/list of springs to check\n
        return: 如果碰撞到彈簧,返回True, 否則返回False/Return True if collided with a spring, else False\n
        """

        if self.velocity_y > 0:
            check_points = max(1, int(abs(self.velocity_y) / 5))  # 計算碰撞偵測步數
            step_y = self.velocity_y / check_points  # 計算每一步的垂直移動量

            for spring in springs:
                for i in range(check_points):
                    test_rect = self.rect.copy()  # 建立此次碰撞偵測矩形
                    test_rect.y += i * step_y  # 移動偵測矩形
                    if (
                        test_rect.bottom >= spring.rect.top
                        and test_rect.bottom <= spring.rect.bottom
                        and test_rect.right >= spring.rect.left
                        and test_rect.left <= spring.rect.right
                    ):
                        self.rect.bottom = spring.rect.top  # 將主角放到彈簧頂端
                        self.velocity_y = self.jump_power * 2  # 給予彈簧強力彈跳
                        if spring_sound:
                            spring_sound.play()  # 播放彈簧音效
                        return True  # 回傳已碰到彈簧
        return False  # 回傳未碰到彈簧

    def check_platform_collision(self, platforms):
        """
        檢查主角是否與平台碰撞/Check platform collision\n
        platform: 要檢查與平台的碰撞/Platform to check\n
        """
        if self.velocity_y > 0:
            check_points = max(1, int(abs(self.velocity_y) / 5))  # 計算碰撞偵測步數
            step_y = self.velocity_y / check_points  # 計算每一步的垂直移動量
            for platform in platforms:
                if platform.is_special and platform.is_touched:
                    continue  # 跳過已被踩過的特殊平台

                for i in range(check_points):
                    test_rect = self.rect.copy()  # 建立此次碰撞偵測矩形
                    test_rect.y += i * step_y  # 移動偵測矩形
                    if (
                        test_rect.bottom >= platform.rect.top
                        and test_rect.bottom <= platform.rect.bottom
                        and test_rect.right >= platform.rect.left
                        and test_rect.left <= platform.rect.right
                    ):
                        if platform.is_special:
                            platform.is_touched = True  # 記錄特殊平台已被踩過
                        self.rect.bottom = platform.rect.top  # 將主角放到平台頂端
                        self.velocity_y = self.jump_power  # 給予主角向上跳躍速度
                        self.on_plaform = True  # 設定主角站在平台上
                        if jump_sound:
                            jump_sound.play()  # 播放跳躍音效
                        return True  # 回傳已碰到平台
        return False  # 回傳未碰到平台

    def check_monster_collision(self, monsters):
        """碰到怪物時扣除 30 分並移除該怪物，避免重複扣分。"""
        global score
        for monster in monsters[:]:  # 複製清單逐一檢查，避免移除時影響迭代
            if self.rect.colliderect(monster.rect):
                score -= 30  # 撞到怪物時扣除分數
                monsters.remove(monster)  # 移除被撞到的怪物，避免再次碰撞扣分
                return True  # 回傳已發生碰撞
        return False  # 沒有碰到任何怪物


class Platform:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        color,
        is_special=False,
        sprites=None,
        is_moving=False,
        speed=0,
    ):
        """
        初始化平台/Initialize the platform\n
        x,y: 平台的左上角座標/Top-left position/n
        width,height: 平台的寬度與高度/Platform's width and height\n
        color: 平台的顏色(RGB格式)/Platform's color(RGB)\n
        is_special: 是否為特殊平(只能採一次的)/one-touch special platform\n
        """
        self.rect = pygame.Rect(x, y, width, height)  # 建立平台矩形範圍
        self.color = color  # 記錄平台顏色
        self.is_special = is_special  # 記錄是否為特殊平台
        self.is_touched = False  # 記錄特殊平台是否已被踩過
        self.sprites = sprites  # 記錄平台精靈圖片
        self.is_moving = is_moving and not is_special  # 設定是否為左右移動平台
        self.speed = speed if self.is_moving else 0  # 設定每幀水平移動量
        self.move_direction = 1  # 設定初始水平移動方向

    def update(self, boundary_width):
        """更新平台的水平位置並在左右邊界反向。"""
        if not self.is_moving:
            return  # 一般平台不需要更新水平位置

        self.rect.x += self.move_direction * self.speed  # 依目前方向和速度移動平台
        if self.rect.left < 0:
            self.rect.left = 0  # 將平台限制在視窗左邊界內
            self.move_direction = 1  # 碰到左邊界後改向右移動
        elif self.rect.right > boundary_width:
            self.rect.right = boundary_width  # 將平台限制在視窗右邊界內
            self.move_direction = -1  # 碰到右邊界後改向左移動

    def draw(self, display_area):
        """
        繪製平台/Draw the platform\n
        display_area: 繪製平台的目標視窗/Target drawing surface\n
        """
        if self.is_special and self.is_touched:
            return  # 已消失的特殊平台不繪製
        if self.is_moving:
            sprite_key = "moving_platform"  # 選擇藍色移動平台圖片
        else:
            sprite_key = (
                "break_platform" if self.is_special else "std_platform"
            )  # 選擇一般或特殊平台圖片
        if self.sprites and sprites and sprite_key in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites[sprite_key],
                (self.rect.width, self.rect.height),  # 縮放平台圖片
            )
            display_area.blit(sprite, self.rect)  # 繪製平台圖片

        elif self.is_moving:
            pygame.draw.rect(display_area, (0, 120, 255), self.rect)  # 繪製藍色降級平台
        else:
            pygame.draw.rect(display_area, self.color, self.rect)  # 繪製矩形平台


class Spring:
    def __init__(self, x, y, width, height, color, sprites=None, platform=None):
        """
        初始化彈簧道具/Ceate a spring\n
        x,y: 彈簧的左上角座標/Top-left corner\n
        width,height: 彈簧的寬度與高度/Spring size\n
        color: 彈簧的顏色(RGB格式)/Spring color(RGB)\n
        """
        self.rect = pygame.Rect(x, y, width, height)  # 建立彈簧矩形範圍
        self.color = color  # 記錄彈簧顏色
        self.sprites = sprites  # 記錄彈簧精靈圖片
        self.platform = platform  # 記錄彈簧所在的平台參照
        self.platform_offset_x = (
            x - platform.rect.x if platform is not None else 0
        )  # 記錄建立時相對平台左座標的水平偏移量

    def follow_platform(self):
        """依保存的平台參照更新彈簧水平座標。"""
        if self.platform is not None:
            self.rect.x = self.platform.rect.x + self.platform_offset_x

    def draw(self, display_area):
        """
        繪製彈簧/Draw the spring\n
        display_area: 繪製彈簧的目標視窗/window to draw on\n
        """
        if self.sprites and "spring_normal" in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites["spring_normal"],
                (self.rect.width, self.rect.height),  # 縮放彈簧圖片
            )
            display_area.blit(sprite, self.rect)  # 繪製彈簧圖片
        else:
            pygame.draw.rect(display_area, self.color, self.rect)  # 繪製矩形彈簧

    def move_with_platform(self, dy):
        """
        隨平台移動/Move with the platform\n
        dy: 垂直移動的距離/Vertical distance\n
        """
        self.rect.y += dy  # 隨平台垂直移動彈簧


class Monster:
    def __init__(self, x, y, width, height, sprites=None, platform=None):
        """初始化怪物，並保存其所在平台以便跟隨平台移動。"""
        self.rect = pygame.Rect(x, y, width, height)  # 建立怪物的碰撞範圍
        self.sprites = sprites  # 記錄怪物圖片
        self.platform = platform  # 記錄怪物所在的平台
        self.platform_offset_x = x - platform.rect.x if platform is not None else 0  # 保存怪物相對平台的水平位置

    def follow_platform(self):
        """將怪物維持在所屬平台上方的原相對水平位置。"""
        if self.platform is not None:
            self.rect.x = self.platform.rect.x + self.platform_offset_x  # 隨平台水平移動
            self.rect.bottom = self.platform.rect.top  # 讓怪物保持在平台上方

    def move_with_platform(self, dy):
        """隨鏡頭垂直移動怪物。"""
        self.rect.y += dy  # 平台因鏡頭移動時，同步調整怪物的垂直位置

    def draw(self, display_area):
        """繪製怪物精靈；圖片不可用時以紫色橢圓代替。"""
        if self.sprites and "monster" in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites["monster"], (self.rect.width, self.rect.height)  # 將怪物圖片縮放至碰撞範圍大小
            )
            display_area.blit(sprite, self.rect)  # 將怪物圖片繪製到畫面
        else:
            pygame.draw.ellipse(display_area, (180, 40, 160), self.rect)  # 圖片未載入時繪製紫色橢圓


class TunnelPortal:
    def __init__(self, platform, portal_id, sprites=None):
        self.platform = platform  # 記錄傳送門所在的平台
        self.portal_id = portal_id  # 記錄傳送門編號
        self.used = False  # 記錄傳送門是否已被使用
        self.width = 60  # 設定傳送門寬度
        self.height = 60  # 設定傳送門高度
        self.offset_x = (platform.rect.width - self.width) // 2  # 計算傳送門在平台上的置中位置
        self.sprites = sprites  # 記錄傳送門圖片
        self.rect = pygame.Rect(
            platform.rect.x + self.offset_x,
            platform.rect.top - self.height + 5,
            self.width,
            self.height,
        )  # 建立傳送門範圍，放置在平台上方

    # 同步傳送門與所屬平台的位置
    def follow_platform(self):
        self.rect.x = self.platform.rect.x + self.offset_x  # 保持傳送門在平台水平中央
        self.rect.bottom = self.platform.rect.top + 5  # 維持傳送門與平台的垂直相對位置

    # 依鏡頭移動距離調整傳送門的垂直位置
    def move_with_camera(self, dy):
        self.rect.y += dy  # 鏡頭捲動時讓傳送門和畫面中的平台同步移動

    def draw(self, display_area):
        if self.sprites and "tunnel_portal" in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites["tunnel_portal"], (self.rect.width, self.rect.height)  # 將傳送門圖片縮放至設定大小
            )
            display_area.blit(sprite, self.rect)  # 繪製傳送門圖片
            return  # 已繪製圖片，不再使用幾何圖形繪製

        color = (125, 125, 125) if self.used else (40, 100, 230)  # 已使用的門呈灰色，未使用的門呈藍色
        pygame.draw.ellipse(display_area, color, self.rect, 5)  # 繪製傳送門外框
        inner_rect = self.rect.inflate(-14, -14)  # 建立較小的內圈範圍
        pygame.draw.ellipse(display_area, (190, 225, 255), inner_rect)  # 繪製傳送門內部


def maybe_add_monster(platform):
    """以固定機率在新平台上方建立怪物。"""
    if random.random() < monster_chance:
        x = platform.rect.x + (platform.rect.width - monster_width) // 2  # 計算怪物水平置中位置
        y = platform.rect.top - monster_height  # 將怪物放在平台上方
        monsters.append(Monster(x, y, monster_width, monster_height, sprites, platform))  # 建立怪物並加入清單


def maybe_add_tunnel(platform):
    """以設定機率在新平台上方建立傳送門入口。"""
    global next_tunnel_id
    if random.random() < tunnel_chance:
        tunnel_portals.append(TunnelPortal(platform, next_tunnel_id, sprites))  # 隨機建立傳送門入口
        next_tunnel_id += 1  # 更新下一個傳送門的編號


######################初始化設定######################
pygame.init()  # 啟動pygame
pygame.mixer.init()  # 啟動音效播放模組

try:
    jump_sound = pygame.mixer.Sound("jump.mp3")  # 載入跳躍音效
    print(f"成功載彈簧音效")  # 顯示跳躍音效載入結果
except Exception as e:
    print(f"無法載入彈簧音效:{e}")  # 顯示跳躍音效載入錯誤
    jump_sound = None  # 音效載入失敗時設為無音效
try:
    spring_sound = pygame.mixer.Sound("spring.mp3")  # 載入彈簧音效
    print(f"成功載彈簧音效")  # 顯示彈簧音效載入結果
except Exception as e:
    print(f"無法載入彈簧音效:{e}")  # 顯示彈簧音效載入錯誤
    spring_sound = None  # 音效載入失敗時設為無音效

FPS = pygame.time.Clock()  # 建立時鐘物件，用來限制每秒更新次數
######################遊戲視窗設定######################
bg_x = 400  # 設定視窗寬度
bg_y = 600  # 設定視窗高度
bg_size = (bg_x, bg_y)  # 組合視窗大小
pygame.display.set_caption("Doodle Jump")  # 設定視窗標題
screen = pygame.display.set_mode(bg_size)  # 建立遊戲視窗

######################載入圖片######################
try:
    sprites = load_doodle_sprites()  # 載入精靈圖片
    use_sprites = True  # 設定使用精靈圖片
    print(f"成功載入{len(sprites)}個精靈圖片")  # 顯示載入圖片數量

except Exception as e:
    print(f"載入精靈圖片時發生錯誤:{e}")  # 顯示圖片載入錯誤
    print("將以簡單圖形進行遊戲")  # 提示改用簡單圖形
    sprites = None  # 清除精靈圖片
    use_sprites = False  # 設定不使用精靈圖片
######################主角設定######################
player_w = 50  # 設定主角寬度
player_h = 50  # 設定主角高度
player_x = (bg_x - player_w) // 2  # 設定主角水平置中位置
player_y = bg_y - player_h - 50  # 設定主角初始垂直位置
player = Player(
    player_x, player_y, player_w, player_h, (0, 255, 0), sprites
)  # 建立主角物件

#####################平台設定######################
platform_w = 80  # 設定平台寬度
platform_h = 20  # 設定平台高度
platforms = []  # 儲存所有平台
platform_x = (bg_x - platform_w) // 2  # 設定初始平台水平置中位置
platform_y = bg_y - platform_h - 10  # 設定初始平台垂直位置
platform = Platform(
    platform_x, platform_y, platform_w, platform_h, (100, 100, 100), False, sprites
)
platforms.append(platform)  # 將初始平台加入列表
maybe_add_tunnel(platform)

platform_count = random.randint(8, 10) + 10  # 隨機設定初始平台總數，確保畫面有足夠的平台
for i in range(platform_count):
    x = random.randint(0, bg_x - platform_w)  # 隨機設定平台水平位置
    y = (bg_y - 100) - (i * 60)  # 設定平台垂直間距
    platform = Platform(x, y, platform_w, platform_h, (100, 100, 100), False, sprites)
    platforms.append(platform)  # 將隨機平台加入列表
    maybe_add_monster(platform)  # 隨機在平台上方建立怪物
    maybe_add_tunnel(platform)

######################字型設定######################
font = pygame.font.Font("../fonts/NotoSansTC-Regular (1).ttf", 24)  # 載入遊戲文字字型


######################自訂函式######################
def get_break_platform_chance(current_score):
    """依分數線性提高破裂平台機率，最高不超過 40%。"""
    return min(max(current_score, 0) / 1000, 0.4)  # 分數每增加 1000，機率增加至上限 0.4


def update_camera():
    """
    更新相機位置和平台/Update the camera and platforms\n
    -當玩家上升到螢幕的一半高度以上時,固定玩家在螢幕中間/Above half height, keep the player in the middle\n
    -將所有平台向下移動,製造出玩家上升的效果/Move all platforms down so the player seems to climb\n
    -移除超出螢幕的舊平台/Remove platforms below the screen\n
    -生成新的平台/Add new platforms above\n
    -更新所有彈簧位置,並移除超出畫面的彈簧/Move springs and remove those off-screen\n
    """
    global score, initial_player_y, springs, monsters, tunnel_portals, teleport
    screen_middle = bg_y // 2  # 計算螢幕中央高度

    if player.rect.y < screen_middle:  # 主角高於螢幕中央時更新畫面
        camera_move = screen_middle - player.rect.y  # 計算畫面移動距離
        player.rect.y = screen_middle  # 固定主角在螢幕中央

        score += int(camera_move / 10)  # 累加攀爬分數

        for platform in platforms:  # 逐一移動平台
            platform.rect.y += camera_move  # 相機往上移時，平台在畫面上向下移動

        for spring in springs:  # 逐一移動彈簧
            spring.move_with_platform(camera_move)  # 同步彈簧垂直位置

        for monster in monsters:  # 逐一移動怪物
            monster.move_with_platform(camera_move)  # 同步怪物垂直位置
        for portal in tunnel_portals:  # 逐一移動傳送門
            portal.move_with_camera(camera_move)  # 同步傳送門的垂直位置
        if teleport is not None:
            teleport["start_y"] += camera_move  # 鏡頭捲動時同步修正傳送動畫起點

        y_min = bg_y  # 先以視窗底部作為基準，接著找出仍存在平台的最高位置
        for platform in platforms[:]:  # 檢查所有平台
            if platform.rect.top > bg_y:  # 平台移出畫面下方
                platforms.remove(platform)  # 移除超出畫面的平台
            if platform.rect.top < y_min:  # 找出最上方平台，供新平台接續生成
                y_min = platform.rect.top  # 更新最高平台高度

        for spring in springs[:]:  # 檢查所有彈簧
            if spring.rect.top > bg_y:  # 彈簧移出畫面下方
                springs.remove(spring)  # 移除超出畫面的彈簧
        for portal in tunnel_portals[:]:  # 複製清單以便安全移除過期傳送門
            if portal.platform not in platforms or portal.rect.top > bg_y:
                tunnel_portals.remove(portal)  # 移除所屬平台已消失或已離開畫面的傳送門

        if len(platforms) < platform_count:  # 平台數量不足時補充
            x = random.randint(0, bg_x - platform_w)  # 隨機設定新平台水平位置
            y = y_min - 60  # 設定新平台在上方

            if score > 100 and random.random() < get_break_platform_chance(
                score
            ):  # 隨分數提高破裂平台機率，最高 40%
                platform = Platform(
                    x, y, platform_w, platform_h, (255, 0, 0), True, sprites
                )
            else:
                is_moving = score > 50 and random.random() < 0.25  # 分數超過 50 後有機會產生移動平台
                platform = Platform(
                    x,
                    y,
                    platform_w,
                    platform_h,
                    (100, 100, 100),
                    False,
                    sprites,
                    is_moving,
                    3 if is_moving else 0,
                )

            platforms.append(platform)  # 將新平台加入列表
            maybe_add_monster(platform)  # 隨機在新平台上方建立怪物
            maybe_add_tunnel(platform)

            if random.random() < spring_chance:  # 隨機決定是否建立彈簧
                spring_w = 35  # 設定彈簧寬度
                spring_h = 20  # 設定彈簧高度
                spring_x = (
                    platform.rect.x + (platform_w - spring_w) // 2
                )  # 計算彈簧水平置中位置
                spring_y = platform.rect.y - spring_h  # 設定彈簧在平台上方
                spring = Spring(
                    spring_x,
                    spring_y,
                    spring_w,
                    spring_h,
                    (255, 215, 0),
                    sprites,
                    platform,
                )
                springs.append(spring)  # 將彈簧加入列表


def start_teleport(portal):
    """碰到傳送門時在上方第 15 個平台建立出口，並啟動 1.5 秒傳送動畫。"""
    global teleport, next_tunnel_id
    if portal.used:
        return False  # 已使用過的傳送門不能再次啟動

    portal.used = True  # 標記入口已使用
    sorted_platforms = sorted(platforms, key=lambda platform: platform.rect.top)
    portal_platform_index = sorted_platforms.index(portal.platform)
    destination_platform_index = max(
        0, portal_platform_index - tunnel_exit_platform_distance
    )  # 平台不足 15 個時使用目前最上方的平台
    destination_platform = sorted_platforms[destination_platform_index]
    destination = TunnelPortal(
        destination_platform, next_tunnel_id, sprites
    )  # 在入口上方第 15 個平台建立出口
    next_tunnel_id += 1  # 更新下一個傳送門的編號
    destination.used = True  # 標記目的地已使用
    tunnel_portals.append(destination)  # 將出口加入畫面傳送門清單
    player.velocity_y = 0  # 傳送期間停止主角垂直移動
    teleport = {
        "start_x": player.rect.centerx,  # 保存傳送動畫起點的水平中心座標
        "start_y": player.rect.centery,  # 保存傳送動畫起點的垂直中心座標
        "destination": destination,  # 保存本次傳送的目的地物件
        "started_at": pygame.time.get_ticks(),  # 記錄動畫開始時間（毫秒）
    }  # 建立傳送動畫所需狀態
    return True  # 回報已成功啟動傳送


def update_teleport():
    """更新傳送動畫，並在傳送期間讓鏡頭繼續跟隨角色。"""
    global teleport
    # 以經過時間除以動畫總長度取得 0 到 1 的動畫進度
    progress = min(
        (pygame.time.get_ticks() - teleport["started_at"]) / teleport_duration, 1
    )
    destination = teleport["destination"]
    target_x, target_y = destination.rect.center  # 取得目的地中心座標
    player.rect.center = (
        round(teleport["start_x"] + (target_x - teleport["start_x"]) * progress),
        round(teleport["start_y"] + (target_y - teleport["start_y"]) * progress),
    )  # 依動畫進度將主角從入口平滑移動至目的地
    player.velocity_y = 0  # 動畫期間固定垂直速度，避免重力干擾
    update_camera()  # 傳送期間仍更新鏡頭和遊戲世界

    if progress >= 1:
        player.rect.center = destination.rect.center  # 確保動畫結束時主角精確位於目的地
        teleport = None  # 清除動畫狀態，恢復一般遊戲更新


def reset_game():
    """
    重置遊戲狀態/Reset the game state\n
    -重設玩家位置/Reset player position\n
    -清空並重新生成平台/Clear and rebuild platforms\n
    -清空並重置彈簧/Clear and reset springs\n
    -重設分數和遊戲狀態/Reset the score and game state\n
    """
    global score, game_over, platforms, initial_player_y, highest_score
    global next_tunnel_id, teleport
    player.rect.x = (bg_x - player_w) // 2  # 重設主角水平位置
    player.rect.y = bg_y - player_h - 50  # 重設主角垂直位置
    player.velocity_y = 0  # 重設主角垂直速度
    tunnel_portals.clear()  # 清除所有舊傳送門
    next_tunnel_id = 0  # 重設傳送門編號
    teleport = None  # 清除尚未完成的傳送動畫

    platforms.clear()  # 清除所有平台
    springs.clear()  # 清除所有彈簧
    monsters.clear()  # 清除所有怪物

    platform_x = (bg_x - platform_w) // 2  # 設定初始平台水平置中位置
    platform_y = bg_y - platform_h - 10  # 設定初始平台垂直位置
    platform = Platform(
        platform_x, platform_y, platform_w, platform_h, (100, 100, 100), False, sprites
    )
    platforms.append(platform)  # 將初始平台加入列表
    maybe_add_tunnel(platform)

    for i in range(platform_count - 1):  # 重新建立其餘平台
        x = random.randint(0, bg_x - platform_w)  # 隨機設定平台水平位置
        y = (bg_y - 100) - (i * 60)  # 設定平台垂直間距
        platform = Platform(
            x, y, platform_w, platform_h, (100, 100, 100), False, sprites
        )
        platforms.append(platform)  # 將平台加入列表
        maybe_add_monster(platform)  # 隨機在平台上方建立怪物
        maybe_add_tunnel(platform)

        if random.random() < spring_chance:  # 隨機決定是否建立彈簧
            spring_w = 35  # 設定彈簧寬度
            spring_h = 20  # 設定彈簧高度
            spring_x = (
                platform.rect.x + (platform_w - spring_w) // 2
            )  # 計算彈簧水平置中位置
            spring_y = platform.rect.y - spring_h  # 設定彈簧在平台上方
            spring = Spring(
                spring_x,
                spring_y,
                spring_w,
                spring_h,
                (255, 215, 0),
                sprites,
                platform,
            )
            springs.append(spring)  # 將彈簧加入列表

    score = 0  # 將目前分數歸零
    game_over = False  # 設定遊戲回到進行中狀態
    initial_player_y = player.rect.y  # 保存重設後主角的初始高度


######################主程式######################
while True:
    FPS.tick(60)  # 限制遊戲更新速度為60FPS
    screen.fill((255, 255, 255))  # 每一幀重新清除畫面，避免殘留上一幀內容

    if not game_over:  # 遊戲進行中時更新遊戲
        if teleport is not None:
            update_teleport()  # 傳送動畫進行中時只更新傳送流程
        else:
            update_camera()  # 更新相機與平台位置
            for platform in platforms:  # 逐一更新平台水平位置
                platform.update(bg_x)
            for spring in springs:  # 同步彈簧與所屬平台的水平位置
                spring.follow_platform()
            for monster in monsters:  # 同步怪物與所屬平台位置
                monster.follow_platform()
            for portal in tunnel_portals:  # 更新傳送門相對於平台的位置
                portal.follow_platform()  # 讓傳送門跟隨移動平台
            for monster in monsters[:]:  # 移除已離開視窗下方的怪物
                if monster.platform not in platforms or monster.rect.top >= bg_y:
                    monsters.remove(monster)
            keys = pygame.key.get_pressed()  # 取得目前按住的按鍵狀態

            if keys[pygame.K_LEFT]:  # 偵測左方向鍵
                player.move(-1, bg_x)  # 讓主角向左移動
            if keys[pygame.K_RIGHT]:  # 偵測右方向鍵
                player.move(1, bg_x)  # 讓主角向右移動

            player.apply_gravity()  # 更新垂直速度和主角位置
            entered_portal = next(
                (
                    portal
                    for portal in tunnel_portals
                    if not portal.used and player.rect.colliderect(portal.rect)
                ),
                None,
            )  # 找出主角目前碰到的第一個未使用傳送門
            if entered_portal is None or not start_teleport(entered_portal):
                player.check_monster_collision(monsters)  # 檢查怪物碰撞並扣分
                if not player.check_spring_collision(springs):  # 未碰到彈簧時檢查平台
                    player.check_platform_collision(platforms)  # 檢查主角與平台碰撞

            if player.rect.top > bg_y:  # 主角完全掉出畫面下方
                game_over = True  # 設定遊戲結束
                if score > highest_score:  # 目前分數高於最高分
                    highest_score = score  # 更新最高分數
    for event in pygame.event.get():  # 逐一處理本幀收到的視窗及鍵盤事件
        if event.type == pygame.QUIT:  # 偵測視窗關閉事件
            sys.exit()  # 結束程式
        elif event.type == pygame.KEYDOWN and game_over:  # 遊戲結束時偵測按鍵
            reset_game()  # 按鍵後重置遊戲
    for platform in platforms:  # 逐一繪製目前畫面中的平台
        platform.draw(screen)  # 在視窗上繪製平台

    for spring in springs:  # 逐一繪製目前畫面中的彈簧
        spring.draw(screen)  # 在視窗上繪製彈簧
    for monster in monsters:  # 逐一繪製怪物
        monster.draw(screen)  # 在視窗上繪製怪物
    for portal in tunnel_portals:
        portal.draw(screen)  # 在畫面上繪製傳送門
    if teleport is None:
        player.draw(screen)  # 繪製主角
    score_text = font.render(f"Score: {score}", True, (0, 0, 0))  # 將目前分數轉成可繪製的文字影像
    screen.blit(score_text, (10, 10))  # 在畫面左上方顯示分數

    if game_over:  # 遊戲結束時顯示結束訊息和最高分
        game_over_text = font.render(
            "Game Over! Press any key to restart.", True, (0, 0, 0)
        )
        highest_score_text = font.render(
            f"Highest Score: {highest_score}", True, (0, 0, 0)
        )
        text_rect = game_over_text.get_rect(
            center=(bg_x / 2, bg_y / 2)
        )  # 設定結束訊息在視窗中央的位置
        score_rect = highest_score_text.get_rect(
            center=(bg_x / 2, bg_y / 2 + 40)
        )  # 設定最高分文字位置
        screen.blit(game_over_text, text_rect)  # 將遊戲結束訊息繪製到畫面
        screen.blit(highest_score_text, score_rect)  # 將最高分繪製到畫面
    elif teleport is not None:
        teleport_text = font.render("Teleporting...", True, (0, 0, 0))  # 建立傳送中的提示文字
        teleport_rect = teleport_text.get_rect(center=(bg_x / 2, 40))  # 設定提示文字的置中位置
        screen.blit(teleport_text, teleport_rect)  # 顯示傳送中的提示
    pygame.display.update()  # 更新整個遊戲視窗
