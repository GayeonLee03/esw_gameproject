class MonsterBall:
    #메인에서 몬스터볼 객체 생성 시 초기 값 지정을 위한 부분
    def __init__(self, image, x, y):
        self.image = image #몬스터볼의 이미지
        self.x = x #몬스터볼의 월드에서 x좌표
        self.y = y #몬스터볼의 월드에서 y좌표
        self.count = 0 

    def draw(self, screen, camera_x, camera_y): #
        x = self.x - camera_x #월드 전체의 좌표에서 카메라 영역 값 빼줌
        y = self.y - camera_y
        screen.paste(self.image, (x, y), self.image)
