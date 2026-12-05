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
def random_place(obj, world, player, objects):
    center_x = (240 - player.image.width) // 2
    center_y = (240 - player.image.height) // 2

    while True:
        obj.x = random.randint(center_x, world.width - 240 + center_x)
        obj.y = random.randint(center_y, world.height - 240 + center_y)

        if player.collides_with(obj):
            continue

        overlap = False
        for other in objects:
            if other is not obj:
                if abs(obj.x - other.x) < 45 and abs(obj.y - other.y) < 45:
                    overlap = True

        if not overlap:
            break


def draw_world(joystick, world, player, monsters, ball, equipped):
    center_x = (240 - player.image.width) // 2
    center_y = (240 - player.image.height) // 2
    camera_x = player.x - center_x
    camera_y = player.y - center_y

    my_image = world.crop((camera_x, camera_y, camera_x + 240, camera_y + 240))
    draw = ImageDraw.Draw(my_image)

    for monster in monsters:
        monster.draw(my_image, camera_x, camera_y)
        draw.text((monster.x - camera_x, monster.y - camera_y - 12),
                  monster.grade, fill="white", stroke_width=1, stroke_fill="black")

    ball.draw(my_image, camera_x, camera_y)
    player.draw(my_image, camera_x, camera_y)

    # 화면 위에 장착 몬스터와 몬스터볼 개수 표시
    draw.rectangle((3, 5, 140, 27), fill="black")
    draw.text((7, 10), equipped.name + " [" + equipped.grade + "]", fill="white")
    draw.rectangle((175, 5, 235, 32), fill="black")
    my_image.paste(ball.image, (178, 7), ball.image)
    draw.text((205, 13), "x" + str(ball.count), fill="white")

    joystick.disp.image(my_image)


def draw_battle(joystick, equipped, monster, ball, menu, turn, message=""):
    battle_image = Image.open("images/battle.png").convert("RGB")
    battle_image.paste(equipped.image,
                       (60 - equipped.image.width // 2, 128 - equipped.image.height),
                       equipped.image)
    battle_image.paste(monster.image,
                       (186 - monster.image.width // 2, 86 - monster.image.height),
                       monster.image)
    draw = ImageDraw.Draw(battle_image)
    draw.text((30, 5), str(ball.count), fill="black")
    draw.text((8, 27), "Turn: " + str(turn), fill="white")
    if turn % 3 == 0:
        draw.text((8, 37), "B: ULT READY", fill="yellow")
    else:
        draw.text((8, 37), "B: Wait " + str(3 - turn % 3), fill="white")
    draw.text((8, 47), equipped.name + " [" + equipped.grade + "]", fill="white")
    draw.text((8, 62), "HP: " + str(equipped.hp) + "/" + str(equipped.max_hp), fill="white")
    draw.text((141, 15), monster.name + " [" + monster.grade + "]", fill="white")
    draw.text((141, 30), "HP: " + str(monster.hp) + "/" + str(monster.max_hp), fill="white")

    # 메뉴 선택과 궁극기 사용 가능 여부 표시
    if menu == 0:
        draw.rectangle((5, 165, 76, 235), outline="white", width=3)
    elif menu == 1:
        draw.rectangle((84, 165, 155, 235), outline="white", width=3)
    elif menu == 2:
        draw.rectangle((163, 165, 234, 235), outline="white", width=3)

    if message == "":
        if menu == 1:
            if turn % 3 == 0:
                message = "A: Attack  B: ULT READY!"
            else:
                message = "A: Attack  B: Wait " + str(3 - turn % 3)
        elif menu == 0:
            message = "A: Heal"
        else:
            message = "A: Run"
    draw.rectangle((0, 149, 239, 160), fill="black")
    draw.text((5, 149), message, fill="white")
    joystick.disp.image(battle_image)


# 포획 안내, 실패, 성공 화면에 같은 상대 몬스터를 표시
# 원본 월드용 이미지는 34 x 40 그대로 유지

def draw_capture(joystick, monster, ball, filename, message=""):
    screen = Image.open("images/" + filename).convert("RGB")
    picture = monster.image.resize((58, 68))
    x = (240 - picture.width) // 2
    y = (240 - picture.height) // 2
    screen.paste(picture, (x, y), picture)

    draw = ImageDraw.Draw(screen)
    if filename == "capture.png":
        draw.text((8, 8), "Balls: " + str(ball.count), fill="white")
        draw.text((8, 24), "Catch: " + str(monster.catch_rate) + "%", fill="white")
        draw.text((160, 8), "B: Skip", fill="white")
    if message != "":
        draw.text((8, 42), message, fill="white")
    joystick.disp.image(screen)


# 전투가 끝난 뒤 체력을 회복하고 상대를 다른 위치에 배치

def finish_battle(equipped, monster, world, player, objects):
    equipped.hp = equipped.max_hp
    monster.hp = monster.max_hp
    random_place(monster, world, player, objects)


# 몬스터볼 한 개로 한 번만 포획 시도

def try_capture(monster, ball, equipped, player):
    if ball.count == 0:
        return False

    ball.count -= 1
    number = random.randint(1, 100)
    if number <= monster.catch_rate:
        equipped.equip(monster)
        player.image = monster.image
        return True
    return False


def main():
    joystick = Joystick()
    start_image = Image.open("images/start.png").convert("RGB")
    rule_image = Image.open("images/rule.png").convert("RGB")
    world = Image.open("images/background.png").convert("RGB")
    player_image = Image.open("images/player.png").convert("RGBA")
    player = Player(player_image,
                    (world.width - player_image.width) // 2,
                    (world.height - player_image.height) // 2)

    basic = BasicMonster(Image.open("images/player.png").convert("RGBA"))
    equipped = EquippedMonster(basic)

    # 등급마다 다른 34 x 40 이미지 사용
    monsters = [
        CMonster(Image.open("images/monster_C.png").convert("RGBA")),
        BMonster(Image.open("images/monster_B.png").convert("RGBA")),
        AMonster(Image.open("images/monster_A.png").convert("RGBA")),
        SMonster(Image.open("images/monster_S.png").convert("RGBA"))
    ]

    ball = MonsterBall(Image.open("images/monster_ball.png").convert("RGBA"), 0, 0)
    ball.count = 1  # 처음에도 포획을 시도할 수 있도록 한 개 지급

    objects = monsters + [ball]
    for obj in objects:
        random_place(obj, world, player, objects)

    game_state = "start"
    monster = None
    escaped_monster = None
    menu = 1
    turn = 1

    # 버튼을 계속 누르고 있어도 한 번만 실행되도록 이전 상태 저장
    old_a = False
    old_b = False
    old_left = False
    old_right = False
    joystick.disp.image(start_image)

    while True:
        a = not joystick.button_A.value
        b = not joystick.button_B.value
        left = not joystick.button_L.value
        right = not joystick.button_R.value

        a_pressed = a and not old_a
        b_pressed = b and not old_b
        left_pressed = left and not old_left
        right_pressed = right and not old_right

        old_a = a
        old_b = b
        old_left = left
        old_right = right

        if game_state == "start":
            if a_pressed:
                game_state = "rule"
                joystick.disp.image(rule_image)

        elif game_state == "rule":
            if a_pressed:
                game_state = "world"
                draw_world(joystick, world, player, monsters, ball, equipped)

        elif game_state == "world":
            command = {'move': False, 'up_pressed': not joystick.button_U.value,
                       'down_pressed': not joystick.button_D.value,
                       'left_pressed': left, 'right_pressed': right}
            command['move'] = (command['up_pressed'] or command['down_pressed']
                               or left or right)
            player.move(command, world.width, world.height)

            if player.collides_with(ball):
                ball.count += 1
                random_place(ball, world, player, objects)

            if escaped_monster is not None:
                if not player.collides_with(escaped_monster):
                    escaped_monster = None

            for wild in monsters:
                if player.collides_with(wild) and wild is not escaped_monster:
                    monster = wild
                    game_state = "battle"
                    menu = 1
                    turn = 1
                    draw_battle(joystick, equipped, monster, ball, menu, turn)
                    break

            if game_state == "world":
                draw_world(joystick, world, player, monsters, ball, equipped)

        elif game_state == "battle":
            if left_pressed and menu > 0:
                menu -= 1
                draw_battle(joystick, equipped, monster, ball, menu, turn)
            elif right_pressed and menu < 2:
                menu += 1
                draw_battle(joystick, equipped, monster, ball, menu, turn)

            action = False  # 공격 또는 회복을 했을 때만 한 턴 진행
            message = ""

            if a_pressed:
                if menu == 0:
                    equipped.hp = min(equipped.max_hp, equipped.hp + equipped.max_hp // 2)
                    message = "Healed!"
                    action = True
                elif menu == 1:
                    monster.hp = max(0, monster.hp - equipped.attack)
                    message = "ATK: -" + str(equipped.attack)
                    action = True
                elif menu == 2:
                    monster.hp = monster.max_hp
                    equipped.hp = equipped.max_hp
                    escaped_monster = monster
                    game_state = "world"

            # 궁극기는 공격 메뉴에서 3, 6, 9...턴에 사용 가능
            elif b_pressed and menu == 1:
                if turn % 3 == 0:
                    monster.hp = max(0, monster.hp - equipped.ultimate)
                    message = "ULT: -" + str(equipped.ultimate)
                    action = True
                else:
                    draw_battle(joystick, equipped, monster, ball, menu, turn,
                                "ULT not ready!")

            if action:
                # 내 공격 결과 먼저 표시
                draw_battle(joystick, equipped, monster, ball, menu, turn, message)
                time.sleep(1)

                if monster.hp == 0:
                    
                    game_state = "capture"
                    draw_capture(joystick, monster, ball, "capture.png")
                else:
                    # 상대도 3턴마다 궁극기 사용
                    if turn % 3 == 0:
                        damage = monster.ultimate
                        message += " / Enemy ULT -" + str(damage)
                    else:
                        damage = monster.attack
                        message += " / Enemy -" + str(damage)

                    equipped.hp = max(0, equipped.hp - damage)

                    if equipped.hp == 0:
                        draw_battle(joystick, equipped, monster, ball, menu, turn, "You lost!")
                        time.sleep(1)
                        
                        equipped.hp = equipped.max_hp
                        monster.hp = monster.max_hp
                        escaped_monster = monster

                        game_state = "world"
                    else:
                        # 다음 턴으로 이동하고 결과를 보여 줌
                        # sleep 없이 바로 다음 버튼 입력을 받을 수 있음
                        turn += 1
                        draw_battle(joystick, equipped, monster, ball, menu, turn, message)

        elif game_state == "capture":
            # 공격 버튼에서 손을 떼고 다시 눌러야 포획됨
            if a_pressed:
                if ball.count == 0:
                    draw_capture(joystick, monster, ball, "capture.png", "No monster balls!")
                    time.sleep(1.5)
                elif try_capture(monster, ball, equipped, player):
                    draw_capture(joystick, monster, ball, "capture_success.png")
                    time.sleep(2)
                    if monster.grade == "S":
                        ending_image = Image.open("images/ending.png").convert("RGB")
                        joystick.disp.image(ending_image)
                        game_state = "ending"
                        continue  # 월드 복귀를 건너뛰고 엔딩 화면 유지
                else:
                    draw_capture(joystick, monster, ball, "capture_fail.png")
                    time.sleep(2)

                finish_battle(equipped, monster, world, player, objects)
                game_state = "world"

            elif b_pressed:
                finish_battle(equipped, monster, world, player, objects)
                game_state = "world"

        time.sleep(0.05)


if __name__ == '__main__':
    main()
