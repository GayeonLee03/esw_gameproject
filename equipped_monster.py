class EquippedMonster: #현재 장착하고 있는 캐릭터 클래스
    def __init__(self, monster): #캐릭터 객체 생성 시 초기 능력치 설정을 위한 함수
        self.equip(monster)

    #장착할 몬스터들 각각의 능력치 저장을 위한 함수
    def equip(self, monster):
        self.name = monster.name
        self.image = monster.image
        self.grade = monster.grade
        self.max_hp = monster.max_hp
        self.hp = self.max_hp
        self.attack = monster.attack
        self.ultimate = monster.ultimate

    #현재 장착한 캐릭터를 그리는 함수
    #paste()는 PIL라이브러리에 있는 이미지 위에 이미지를 합성하는 함수
    def draw(self, screen):
        screen.paste(self.image, (8, 205), self.image)
