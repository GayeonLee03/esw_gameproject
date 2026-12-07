class Monster:
    def __init__(self, name, image, x, y, grade, hp, attack, ultimate, catch_rate):
        self.name = name
        self.image = image
        self.x = x
        self.y = y
        self.grade = grade
        self.max_hp = hp
        self.hp = hp
        self.attack = attack
        self.ultimate = ultimate
        self.catch_rate = catch_rate

    def draw(self, screen, camera_x, camera_y):
        x = self.x - camera_x
        y = self.y - camera_y
        screen.paste(self.image, (x, y), self.image)


# 몬스터별 설정: 이름, 이미지, 좌표, 등급, HP, 공격력, 궁극기공격력, 포획률
class BasicMonster(Monster):
    def __init__(self, image, x=0, y=0):
        super().__init__("Chiikawa", image, x, y, "Basic", 15, 3, 5, 0)


class CMonster(Monster):
    def __init__(self, image, x=0, y=0):
        super().__init__("Kurimanju", image, x, y, "C", 20, 4, 6, 100)


class BMonster(Monster):
    def __init__(self, image, x=0, y=0):
        super().__init__("Hachiware", image, x, y, "B", 25, 5, 7, 80)


class AMonster(Monster):
    def __init__(self, image, x=0, y=0):
        super().__init__("Usagi", image, x, y, "A", 30, 6, 8, 60)


class SMonster(Monster):
    def __init__(self, image, x=0, y=0):
        super().__init__("Rakko", image, x, y, "S", 40, 8, 10, 40)
