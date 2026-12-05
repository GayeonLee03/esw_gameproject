class EquippedMonster:
    def __init__(self, monster):
        self.equip(monster)

    # 잡은 몬스터의 능력치로 교체
    def equip(self, monster):
        self.name = monster.name
        self.image = monster.image
        self.grade = monster.grade
        self.max_hp = monster.max_hp
        self.hp = self.max_hp
        self.attack = monster.attack
        self.ultimate = monster.ultimate

    def draw(self, screen):
        screen.paste(self.image, (8, 205), self.image)
