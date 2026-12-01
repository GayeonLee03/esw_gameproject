class Player:
    def __init__(self, image, x, y):
        self.image = image
        self.x = x
        self.y = y
        self.hp = 10

    def draw(self, screen, camera_x, camera_y):
        screen.paste(
            self.image,
            (self.x - camera_x, self.y - camera_y),
            self.image
        ) #월드좌표에서 카메라 좌표를 빼면 화면에서의 좌표가 나옴

    def move(self, command, world_width, world_height):
        if command['up_pressed']:
            self.y -= 5

        if command['down_pressed']:
            self.y += 5

        if command['left_pressed']:
            self.x -= 5

        if command['right_pressed']:
            self.x += 5

        # 화면 중앙 좌표
        center_x = (240 - self.image.width) // 2
        center_y = (240 - self.image.height) // 2

        # 월드 이동 제한
        self.x = max(center_x, min(
        self.x, world_width - 240 + center_x
        ))

        self.y = max(center_y, min(
        self.y, world_height - 240 + center_y
        ))

    #몬스터랑 플레이어 충돌감지
    def collides_with(self, monster):
        return (
            self.x < monster.x + monster.image.width
            and
            self.x + self.image.width > monster.x
            and
            self.y < monster.y + monster.image.height
            and
            self.y + self.image.height > monster.y
        )