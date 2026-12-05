import random

class MonsterBall:
    def __init__(self, image, x, y):
        self.image = image
        self.x = x
        self.y = y
        self.count = 0

    def draw(self, screen, camera_x, camera_y):
        screen.paste(
            self.image,
            (self.x - camera_x, self.y - camera_y),
            self.image
        )

    def respawn(self, world, player, monster):
        center_x = (240 - player.image.width) // 2
        center_y = (240 - player.image.height) // 2

        while True:
            self.x = random.randint(
                center_x, world.width - 240 + center_x
            )
            self.y = random.randint(
                center_y, world.height - 240 + center_y
            )

            if not player.collides_with(self):
                break