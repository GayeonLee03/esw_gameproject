class EquippedMonster:
    def __init__(self, monster):
        self.equip(monster)

    def equip(self, monster):
        # 야생 몬스터와 별도로 장착 몬스터의 정보를 저장
        self.name = monster.name
        self.image = monster.image
        self.grade = monster.grade
        self.max_hp = monster.max_hp
        self.hp = self.max_hp
        self.attack = monster.attack

    def draw(self, screen):
        screen.paste(self.image, (8, 205), self.image)
