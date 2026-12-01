from PIL import Image, ImageDraw
import time
from Joystick import Joystick
from player import Player
from monster import Monster
from equipped_monster import EquippedMonster
from monster_ball import MonsterBall

def draw_world(joystick, world, player, monster):
    center_x = (240 - player.image.width) // 2
    center_y = (240 - player.image.height) // 2

    camera_x = player.x - center_x
    camera_y = player.y - center_y

    my_image = world.crop((
        camera_x,
        camera_y,
        camera_x + 240,
        camera_y + 240
    ))

    monster.draw(my_image, camera_x, camera_y)
    player.draw(my_image, camera_x, camera_y)

    joystick.disp.image(my_image)

def draw_battle(joystick, player, monster):
    battle_image = Image.open("images/battle.png").convert("RGB")
    battle_image = battle_image.resize((240, 240))

    battle_image.paste(monster.image, (145, 18), monster.image)
    battle_image.paste(player.image, (20, 170), player.image)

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
    ball = MonsterBall(Image.open("images/monster_ball.png").convert("RGBA"))

    game_state = "start"
    joystick.disp.image(start_image)

    while True:
        if game_state == "start":
            if not joystick.button_A.value:
                game_state = "world"
                draw_world(joystick, world, player, monster)
            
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

            if player.collides_with(monster):
                game_state = "battle"
                draw_battle(joystick, player, monster)

            else:
                draw_world(joystick, world, player, monster)

        elif game_state == "battle":
            pass
            

        time.sleep(0.05)


if __name__ == '__main__':
    main()
