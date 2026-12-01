from PIL import Image, ImageDraw
import time
from Joystick import Joystick
from player import Player
from monster import Monster
from equipped_monster import EquippedMonster
from monster_ball import MonsterBall

def draw_world(joystick, world, player, monster, ball):
    #디스플레이 크기에서 플레이어 이미지 크기 빼서 화면 중앙 값 구하기
    center_x = (240 - player.image.width) // 2 
    center_y = (240 - player.image.height) // 2

    camera_x = player.x - center_x #조이스틱 이동에 따른 카메라 좌표 계산
    camera_y = player.y - center_y

    my_image = world.crop(( #PIL 내에 crop으로 화면 자르기
        camera_x,
        camera_y,
        camera_x + 240,
        camera_y + 240
    ))

    monster.draw(my_image, camera_x, camera_y)
    ball.draw(my_image, camera_x, camera_y)
    player.draw(my_image, camera_x, camera_y)

    # 몬스터볼 개수 표시
    draw = ImageDraw.Draw(my_image)

    draw.rectangle((175, 5, 235, 32), fill="black")

    my_image.paste(
        ball.image,
        (178, 7),
        ball.image
    )

    draw.text(
        (205, 13),
        "x" + str(ball.count),
        fill="white"
    )

    joystick.disp.image(my_image)

def draw_battle(joystick, player, monster):
    battle_image = Image.open("images/battle.png").convert("RGB")

    battle_image.paste(monster.image, (145, 18), monster.image)
    battle_image.paste(player.image, (20, 170), player.image)

    draw = ImageDraw.Draw(battle_image)

    draw.text((20, 35), str(monster.hp), fill="white")
    draw.text((180, 190), str(player.hp), fill="white")

    joystick.disp.image(battle_image)

def main():
    joystick = Joystick()

    start_image = Image.open("images/start.png").convert("RGB")
    
    world = Image.open("images/background.png").convert("RGB")

    player_image = Image.open("images/player.png").convert("RGBA")

    player = Player(
        player_image,
        (world.width - player_image.width) // 2,
        (world.height - player_image.height) // 2
    )

    monster = Monster(
        "Momo",
        Image.open("images/monster.png").convert("RGBA"),
        396, 300
    )

    equipped = EquippedMonster("Pipi", Image.open("images/equipped_monster.png").convert("RGBA"))
    ball = MonsterBall(
    Image.open("images/monster_ball.png").convert("RGBA"),
    player.x - 60,
    player.y
    )

    game_state = "start"
    escaping = False
    battle_ready = False
    attack_ready = False
    attack_time = None
    b_ready = False
    turn = 1
    joystick.disp.image(start_image)

    while True:
        if game_state == "start":
            if not joystick.button_A.value:
                game_state = "world"
                draw_world(joystick, world, player, monster, ball)
            
        elif game_state == "world":
            command = {'move': False, 'up_pressed': False, 'down_pressed': False, 'left_pressed': False, 'right_pressed': False}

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
            if player.collides_with(ball):
                ball.count += 1
                ball.respawn(world, player, monster)

            if not player.collides_with(monster):
                escaping = False

            if player.collides_with(monster) and not escaping:
                game_state = "battle"
                battle_ready = False
                attack_ready = False
                attack_time = None
                draw_battle(joystick, player, monster)

            else:
                draw_world(joystick, world, player, monster, ball)

        elif game_state == "battle":

            # 플레이어 공격
            if joystick.button_A.value:
                attack_ready = True

            elif attack_ready:
                attack_ready = False

                if (attack_time is None and
                    player.hp > 0 and monster.hp > 0):

                    monster.hp -= 1
                    draw_battle(joystick, player, monster)

                    if monster.hp > 0:
                        attack_time = time.monotonic() + 1

            # 몬스터 반격
            if attack_time is not None:
                if time.monotonic() >= attack_time:
                    player.hp -= 1
                    attack_time = None
                    draw_battle(joystick, player, monster)

            # 조이스틱을 이용한 월드 복귀
            if (joystick.button_U.value and
                joystick.button_D.value and
                joystick.button_L.value and
                joystick.button_R.value):

                battle_ready = True

            
            

        time.sleep(0.05)


if __name__ == '__main__':
    main()
