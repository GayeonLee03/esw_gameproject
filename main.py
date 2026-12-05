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


def draw_battle(joystick, equipped, monster, ball, menu, message=""):
    battle_image = Image.open("images/battle.png").convert("RGB")

    # 플레이어가 아니라 장착 몬스터가 왼쪽 발판에 등장
    battle_image.paste(equipped.image,
                       (60 - equipped.image.width // 2, 128 - equipped.image.height),
                       equipped.image)
    battle_image.paste(monster.image,
                       (186 - monster.image.width // 2, 86 - monster.image.height),
                       monster.image)

    draw = ImageDraw.Draw(battle_image)
    draw.text((30, 5), str(ball.count), fill="black")
    draw.text((8, 47), equipped.name + " [" + equipped.grade + "]", fill="white")
    draw.text((8, 62), "HP: " + str(equipped.hp) + "/" + str(equipped.max_hp), fill="white")
    draw.text((141, 15), monster.name + " [" + monster.grade + "]", fill="white")
    draw.text((141, 30), "HP: " + str(monster.hp) + "/" + str(monster.max_hp), fill="white")

    if message != "":
        # 포획 화면 또는 전투 결과 표시
        draw.rectangle((0, 160, 239, 239), fill="black")
        draw.multiline_text((10, 172), message, fill="white", spacing=5)
    elif menu == 0:
        draw.rectangle((5, 165, 76, 235), outline="white", width=3)
    elif menu == 1:
        draw.rectangle((84, 165, 155, 235), outline="white", width=3)
    elif menu == 2:
        draw.rectangle((163, 165, 234, 235), outline="white", width=3)

    joystick.disp.image(battle_image)


def main():
    joystick = Joystick()
    start_image = Image.open("images/start.png").convert("RGB")
    world = Image.open("images/background.png").convert("RGB")
    player_image = Image.open("images/player.png").convert("RGBA")

    player = Player(player_image,
                    (world.width - player_image.width) // 2,
                    (world.height - player_image.height) // 2)

    # 기본 몬스터 장착
    basic = BasicMonster(Image.open("images/equipped_monster.png").convert("RGBA"))
    equipped = EquippedMonster(basic)

    # 기존 야생 몬스터 이미지를 공통으로 사용
    monster_image = Image.open("images/monster.png").convert("RGBA")
    monsters = [CMonster(monster_image), BMonster(monster_image),
                AMonster(monster_image), SMonster(monster_image)]
    ball = MonsterBall(Image.open("images/monster_ball.png").convert("RGBA"), 0, 0)

    objects = monsters + [ball]
    for obj in objects:
        random_place(obj, world, player, objects)

    game_state = "start"
    monster = None  # 현재 전투 중인 상대
    escaped_monster = None
    menu = 1
    menu_ready = False
    attack_ready = False
    attack_time = None
    capture_ready = False
    joystick.disp.image(start_image)

    while True:
        if game_state == "start":
            if not joystick.button_A.value:
                game_state = "world"
                draw_world(joystick, world, player, monsters, ball, equipped)

        elif game_state == "world":
            command = {'move': False, 'up_pressed': False, 'down_pressed': False,
                       'left_pressed': False, 'right_pressed': False}

            if not joystick.button_U.value:
                command['up_pressed'] = True
                command['move'] = True
            if not joystick.button_D.value:
                command['down_pressed'] = True
                command['move'] = True
            if not joystick.button_L.value:
                command['left_pressed'] = True
                command['move'] = True
            if not joystick.button_R.value:
                command['right_pressed'] = True
                command['move'] = True

            player.move(command, world.width, world.height)

            # 몬스터볼을 주우면 개수 증가 후 다른 위치에 생성
            if player.collides_with(ball):
                ball.count += 1
                random_place(ball, world, player, objects)

            # 도망친 상대와 떨어지면 다시 전투할 수 있음
            if escaped_monster is not None:
                if not player.collides_with(escaped_monster):
                    escaped_monster = None

            # 네 마리 중 충돌한 몬스터와 전투 시작
            for wild in monsters:
                if player.collides_with(wild) and wild is not escaped_monster:
                    monster = wild
                    game_state = "battle"
                    menu = 1
                    menu_ready = False
                    attack_ready = False
                    attack_time = None
                    draw_battle(joystick, equipped, monster, ball, menu)
                    break

            if game_state == "world":
                draw_world(joystick, world, player, monsters, ball, equipped)

        elif game_state == "battle":
            # 조이스틱 좌우로 회복, 공격, 도망 선택
            if joystick.button_L.value and joystick.button_R.value:
                menu_ready = True
            elif menu_ready:
                menu_ready = False
                if not joystick.button_L.value and menu > 0:
                    menu -= 1
                elif not joystick.button_R.value and menu < 2:
                    menu += 1
                draw_battle(joystick, equipped, monster, ball, menu)

            # A 버튼으로 선택한 메뉴 실행
            if joystick.button_A.value:
                attack_ready = True
            elif attack_ready:
                attack_ready = False
                if attack_time is None:
                    if menu == 0:
                        equipped.hp = min(equipped.max_hp, equipped.hp + 10)
                        attack_time = time.monotonic() + 1
                    elif menu == 1:
                        monster.hp = max(0, monster.hp - equipped.attack)
                        if monster.hp > 0:
                            attack_time = time.monotonic() + 1
                    elif menu == 2:
                        monster.hp = monster.max_hp
                        equipped.hp = equipped.max_hp
                        escaped_monster = monster
                        game_state = "world"

                    if game_state == "battle":
                        draw_battle(joystick, equipped, monster, ball, menu)

            # 상대 몬스터의 반격
            if attack_time is not None and time.monotonic() >= attack_time:
                equipped.hp = max(0, equipped.hp - monster.attack)
                attack_time = None
                draw_battle(joystick, equipped, monster, ball, menu)

            if game_state == "battle":
                if monster.hp == 0:
                    attack_time = None
                    game_state = "capture"
                    capture_ready = False
                    draw_battle(joystick, equipped, monster, ball, menu,
                                "Catch chance: " + str(monster.catch_rate) + "%\nA: Catch    B: Skip")

                elif equipped.hp == 0:
                    draw_battle(joystick, equipped, monster, ball, menu, "You lost!")
                    time.sleep(1)
                    equipped.hp = equipped.max_hp
                    monster.hp = monster.max_hp
                    random_place(monster, world, player, objects)
                    game_state = "world"

        elif game_state == "capture":
            # 몬스터볼이 없으면 포획할 수 없음
            if ball.count == 0:
                message = "No monster balls!"
            else:
                # 공격 버튼을 놓은 후 다시 눌러야 포획됨
                if joystick.button_A.value and joystick.button_B.value:
                    capture_ready = True

                if not capture_ready:
                    time.sleep(0.05)
                    continue

                if not joystick.button_A.value:
                    ball.count -= 1
                    number = random.randint(1, 100)
                    if number <= monster.catch_rate:
                        message = monster.name + " caught!"
                        equipped.equip(monster)

                        # S등급 몬스터 포획 성공 시 엔딩
                        if monster.grade == "S":
                            draw_battle(joystick, equipped, monster, ball, menu, message)
                            time.sleep(1)

                            ending_image = Image.open("images/ending.png").convert("RGB")
                            ending_image = ending_image.resize((240, 240))
                            joystick.disp.image(ending_image)

                            game_state = "ending"
                            continue
                    else:
                        message = "Catch failed!"
                elif not joystick.button_B.value:
                    message = "Catch skipped!"
                else:
                    time.sleep(0.05)
                    continue

            draw_battle(joystick, equipped, monster, ball, menu, message)
            time.sleep(1)
            equipped.hp = equipped.max_hp
            monster.hp = monster.max_hp
            random_place(monster, world, player, objects)
            game_state = "world"

        time.sleep(0.05)


if __name__ == '__main__':
    main()
