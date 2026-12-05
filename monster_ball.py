class MonsterBall:
    def __init__(self, image, x, y):
        self.image = image
        self.x = x
        self.y = y
        self.count = 0

    def draw(self, screen, camera_x, camera_y):
        x = self.x - camera_x
        y = self.y - camera_y
        screen.paste(self.image, (x, y), self.image)
