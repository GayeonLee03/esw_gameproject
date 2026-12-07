class Player:
    def __init__(self, image, x, y):
        self.image = image
        self.x = x
        self.y = y

    def draw(self, screen, camera_x, camera_y):
        x = self.x - camera_x
        y = self.y - camera_y
        screen.paste(self.image, (x, y), self.image)

    def move(self, up, down, left, right, world_width, world_height):
        if up:
            self.y -= 5 

        if down:
            self.y += 5

        if left:
            self.x -= 5

        if right:
            self.x += 5

        # 화면 중앙 좌표
        center_x = (240 - self.image.width) // 2
        center_y = (240 - self.image.height) // 2

        # 월드 이동 제한
        max_x = world_width - 240 + center_x #플레이어가 움직일 수 있는 월드에서의 최대
        max_y = world_height - 240 + center_y

        if self.x < center_x:
            self.x = center_x
        if self.x > max_x:
            self.x = max_x
        if self.y < center_y:
            self.y = center_y
        if self.y > max_y:
            self.y = max_y

    # 좌우 또는 위아래가 떨어져 있으면 충돌하지 않음
    #아래 조건 중 하나라도 만족하면 접촉X
    def collides_with(self, other):
        if self.x >= other.x + other.image.width:
            return False
        if self.x + self.image.width <= other.x:
            return False
        if self.y >= other.y + other.image.height:
            return False
        if self.y + self.image.height <= other.y:
            return False
        return True 
