from PIL import Image, ImageDraw
import time
import random
from Joystick import Joystick
from player import Player
from monster import BasicMonster, CMonster, BMonster, AMonster, SMonster
from equipped_monster import EquippedMonster
from monster_ball import MonsterBall

# 플레이어가 갈 수 있는 범위 안에서 랜덤 위치 생성
# 몬스터와 볼이 서로 겹치지 않도록 함
# item : 무작위로 배치할 객체
# items : 무작위로 배치할 객체 리스트
def random_place(item, world, player, items):
    center_x = (240 - player.image.width) // 2
    center_y = (240 - player.image.height) // 2

    while True:
        #플레이어는 항상 월드 중앙에 있으므로 생성되는 위치 제한
        item.x = random.randint(center_x, world.width - 240 + center_x)
        item.y = random.randint(center_y, world.height - 240 + center_y)

        if player.collides_with(item):
            continue #item이 플레이어랑 처음부터 겹치면 다시 while문

        overlap = False
        for other in items:
            if other is item:
                continue #자기 자신과 동일한 객체인지 비교

            if abs(item.x - other.x) < 45 and abs(item.y - other.y) < 45:
                overlap = True
                break
            #절댓값 구해서 다른 객체랑 겹치는지 확인

        if not overlap:
            break


def draw_world(joystick, world, player, monsters, ball, my_monster):
    center_x = (240 - player.image.width) // 2
    center_y = (240 - player.image.height) // 2
    camera_x = player.x - center_x
    camera_y = player.y - center_y

    #PIL에 있는 이미지 자르기 메소드
    screen = world.crop((camera_x, camera_y, camera_x + 240, camera_y + 240))
    draw = ImageDraw.Draw(screen)

    for monster in monsters:
        monster.draw(screen, camera_x, camera_y)
        x = monster.x - camera_x #등급 표시
        y = monster.y - camera_y
        #등급 표시
        draw.text((x, y - 12), monster.grade, fill="white", #글씨 색
                  stroke_width=1, stroke_fill="black") #테두리

    ball.draw(screen, camera_x, camera_y)
    player.draw(screen, camera_x, camera_y)

    # 화면 위에 장착 몬스터와 몬스터볼 개수 표시
    #(왼쪽 위, 오른쪽 하단)
    draw.rectangle((3, 5, 140, 27), fill="black") #왼쪽 위 검은색 사각형
    draw.text((7, 10), my_monster.name + " [" + my_monster.grade + "]", fill="white")

    draw.rectangle((175, 5, 235, 32), fill="black") #오른쪽 위 검은색 사각형
    screen.paste(ball.image, (178, 7), ball.image)
    draw.text((205, 13), "x" + str(ball.count), fill="white")

    joystick.disp.image(screen)


def draw_battle(joystick, my_monster, enemy, ball, menu, turn, message=""):
    battle_image = Image.open("images/battle.png").convert("RGB") #배틀배경 이미지 불러오기

    my_x = 60 - my_monster.image.width // 2
    my_y = 128 - my_monster.image.height

    enemy_x = 186 - enemy.image.width // 2
    enemy_y = 86 - enemy.image.height

    battle_image.paste(my_monster.image, (my_x, my_y), my_monster.image)
    battle_image.paste(enemy.image, (enemy_x, enemy_y), enemy.image)

    draw = ImageDraw.Draw(battle_image)

    draw.text((30, 5), str(ball.count), fill="black") #몬스터볼 개수 표시
    draw.text((8, 27), "Turn: " + str(turn), fill="white") #턴 개수

    if turn % 3 == 0: 
        draw.text((8, 37), "B: ULT READY", fill="yellow")
    else:
        draw.text((8, 37), "B: Wait " + str(3 - turn % 3), fill="white")
    draw.text((8, 47), my_monster.name + " [" + my_monster.grade + "]", fill="white")
    draw.text((8, 62), "HP: " + str(my_monster.hp) + "/" + str(my_monster.max_hp), fill="white")
    draw.text((141, 15), enemy.name + " [" + enemy.grade + "]", fill="white")
    draw.text((141, 30), "HP: " + str(enemy.hp) + "/" + str(enemy.max_hp), fill="white")

    # 선택한 메뉴에 테두리 그리기
    menu_x = 5 + menu * 79
    draw.rectangle((menu_x, 165, menu_x + 71, 235), outline="white", width=3)

    if message == "":
        if menu == 0:
            message = "A: Heal"
        elif menu == 2:
            message = "A: Run"
        elif turn % 3 == 0:
            message = "A: Attack  B: ULT READY!"
        else:
            message = "A: Attack  B: Wait " + str(3 - turn % 3)
    draw.rectangle((0, 149, 239, 160), fill="black")
    draw.text((5, 149), message, fill="white")
    joystick.disp.image(battle_image)


# 포획 화면에 상대 몬스터를 크게 표시
def draw_capture(joystick, enemy, ball, filename, message=""):
    screen = Image.open("images/" + filename).convert("RGB")
    picture = enemy.image.resize((58, 68))
    x = (240 - picture.width) // 2
    y = (240 - picture.height) // 2
    screen.paste(picture, (x, y), picture)

    draw = ImageDraw.Draw(screen)
    if filename == "capture.png":
        draw.text((8, 8), "Balls: " + str(ball.count), fill="white")
        draw.text((8, 24), "Catch: " + str(enemy.catch_rate) + "%", fill="white")
        draw.text((160, 8), "B: Skip", fill="white")
    if message != "":
        draw.text((8, 42), message, fill="white")
    joystick.disp.image(screen)

# 포획이 끝나면 체력 회복 후 위치를 바꿈
def finish_battle(my_monster, enemy, world, player, items):
    my_monster.hp = my_monster.max_hp
    enemy.hp = enemy.max_hp
    random_place(enemy, world, player, items)

# 몬스터볼 1개 사용
def try_capture(enemy, ball, my_monster, player):
    if ball.count == 0:
        return False

    ball.count -= 1

    number = random.randint(1, 100) #1~100까지의 난수 설정
    if number <= enemy.catch_rate:
        my_monster.equip(enemy)
        player.image = enemy.image
        return True
    return False


def main():
    joystick = Joystick()
    start_image = Image.open("images/start.png").convert("RGB")
    rule_image = Image.open("images/rule.png").convert("RGB")
    world = Image.open("images/background.png").convert("RGB")
    player_image = Image.open("images/player.png").convert("RGBA") #투명배경
    start_x = (world.width - player_image.width) // 2
    start_y = (world.height - player_image.height) // 2
    player = Player(player_image, start_x, start_y)

    basic = BasicMonster(player_image)
    my_monster = EquippedMonster(basic)

    # 등급마다 다른 34 x 40 이미지 사용 리스트
    monsters = [
        CMonster(Image.open("images/monster_C.png").convert("RGBA")),
        BMonster(Image.open("images/monster_B.png").convert("RGBA")),
        AMonster(Image.open("images/monster_A.png").convert("RGBA")),
        SMonster(Image.open("images/monster_S.png").convert("RGBA"))
    ]

    ball = MonsterBall(Image.open("images/monster_ball.png").convert("RGBA"), 0, 0)
    ball.count = 1  # 처음에도 포획을 시도할 수 있도록 한 개 지급

    # 객체 리스트
    items = monsters + [ball]
    for item in items:
        random_place(item, world, player, items)

    game_state = "start"
    enemy = None
    avoid_enemy = None  # 도망치거나 패배한 직후 재충돌 방지
    menu = 1  # 0: 회복, 1: 공격, 2: 도망
    turn = 1

    # 버튼을 길게 눌러도 한 번만 처리
    prev_a = False
    prev_b = False
    prev_left = False
    prev_right = False
    joystick.disp.image(start_image)

    while True:
        a = not joystick.button_A.value
        b = not joystick.button_B.value
        left = not joystick.button_L.value
        right = not joystick.button_R.value

        press_a = a and not prev_a
        press_b = b and not prev_b
        press_left = left and not prev_left
        press_right = right and not prev_right

        prev_a = a
        prev_b = b
        prev_left = left
        prev_right = right

        if game_state == "start":
            if press_a:
                game_state = "rule"
                joystick.disp.image(rule_image)

        elif game_state == "rule":
            if press_a:
                game_state = "world"
                draw_world(joystick, world, player, monsters, ball, my_monster)

        elif game_state == "world":
            up = not joystick.button_U.value
            down = not joystick.button_D.value
            player.move(up, down, left, right, world.width, world.height)

            if player.collides_with(ball):
                ball.count += 1
                random_place(ball, world, player, items)

            if avoid_enemy is not None: #배틀에서 지거나 도망 시 재배틀 방지
                if not player.collides_with(avoid_enemy):
                    avoid_enemy = None

            for wild in monsters:
                if player.collides_with(wild) and wild is not avoid_enemy:
                    enemy = wild
                    game_state = "battle"
                    menu = 1 #공격을 기본
                    turn = 1
                    draw_battle(joystick, my_monster, enemy, ball, menu, turn)
                    break

            if game_state == "world":
                draw_world(joystick, world, player, monsters, ball, my_monster)

        elif game_state == "battle":
            if press_left and menu > 0: #조이스틱으로 메뉴 왼쪽
                menu -= 1
                draw_battle(joystick, my_monster, enemy, ball, menu, turn)

            elif press_right and menu < 2: #조이스틱으로 메뉴 오른쪽
                menu += 1
                draw_battle(joystick, my_monster, enemy, ball, menu, turn)

            acted = False  # 공격 또는 회복을 했을 때만 한 턴 진행
            message = ""

            if press_a:
                if menu == 0: #회복
                    my_monster.hp += my_monster.max_hp // 2

                    if my_monster.hp > my_monster.max_hp:
                        my_monster.hp = my_monster.max_hp

                    message = "Healed!"
                    acted = True

                elif menu == 1:#단순 공격
                    enemy.hp -= my_monster.attack
                    if enemy.hp < 0:
                        enemy.hp = 0
                    message = "ATK: -" + str(my_monster.attack)
                    acted = True

                elif menu == 2: #도망
                    enemy.hp = enemy.max_hp
                    my_monster.hp = my_monster.max_hp
                    avoid_enemy = enemy
                    game_state = "world"

            # 궁극기는 공격 메뉴에서 3의 배수 턴에 사용 가능
            elif press_b and menu == 1:
                if turn % 3 == 0:
                    enemy.hp -= my_monster.ultimate
                    if enemy.hp < 0:
                        enemy.hp = 0
                    message = "ULT: -" + str(my_monster.ultimate)
                    acted = True
                else: #3의 배수 턴이 아니면
                    draw_battle(joystick, my_monster, enemy, ball, menu, turn,
                                "ULT not ready!")

            if acted:
                # 내 공격 결과 먼저 표시
                draw_battle(joystick, my_monster, enemy, ball, menu, turn, message)
                time.sleep(1) #1초 대기

                if enemy.hp == 0:
                    game_state = "capture"
                    draw_capture(joystick, enemy, ball, "capture.png")
                else:
                    # 상대도 3턴마다 궁극기 사용
                    if turn % 3 == 0:
                        damage = enemy.ultimate
                        message += " / Enemy ULT -" + str(damage)
                    else:
                        damage = enemy.attack
                        message += " / Enemy -" + str(damage)

                    my_monster.hp -= damage
                    if my_monster.hp < 0:
                        my_monster.hp = 0

                    if my_monster.hp == 0:
                        draw_battle(joystick, my_monster, enemy, ball, menu, turn, "You lost!")
                        time.sleep(1)

                        my_monster.hp = my_monster.max_hp
                        enemy.hp = enemy.max_hp
                        avoid_enemy = enemy

                        game_state = "world"
                    else:
                        # 다음 턴으로 이동
                        turn += 1
                        draw_battle(joystick, my_monster, enemy, ball, menu, turn, message)

        elif game_state == "capture":
            # 공격 버튼에서 손을 떼고 다시 눌러야 포획됨
            if press_a:
                if ball.count == 0:
                    draw_capture(joystick, enemy, ball, "capture.png", "No monster balls!")
                    time.sleep(1.5)
                elif try_capture(enemy, ball, my_monster, player):
                    draw_capture(joystick, enemy, ball, "capture_success.png")
                    time.sleep(2)
                    if enemy.grade == "S":
                        ending_image = Image.open("images/ending.png").convert("RGB")
                        joystick.disp.image(ending_image)
                        game_state = "ending"
                        continue  # 월드 복귀를 건너뛰고 엔딩 화면 유지
                else:
                    draw_capture(joystick, enemy, ball, "capture_fail.png")
                    time.sleep(2)

                finish_battle(my_monster, enemy, world, player, items)
                game_state = "world"

            elif press_b:
                finish_battle(my_monster, enemy, world, player, items)
                game_state = "world"

        time.sleep(0.05)


if __name__ == '__main__':
    main()
