class Monster:
    def __init__(self, name, image, x, y):
        self.name = name
        self.image = image
        self.x = x
        self.y = y
        self.hp = 100

    def draw(self, screen, camera_x, camera_y):
        screen.paste(
            self.image,
            (self.x - camera_x, self.y - camera_y),
            self.image
        )