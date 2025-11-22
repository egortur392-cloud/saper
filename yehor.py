# pip install panda3d

from direct.showbase.ShowBase import ShowBase
from direct.task import Task
from panda3d.core import (WindowProperties,
                          CollisionTraverser,
                          CollisionHandlerPusher,
                          loadPrcFileData,
                          CollisionNode,
                          CollisionSphere,
                          CollisionBox,
                          Point3,
                          AmbientLight,
                          DirectionalLight,
                          PointLight,
                          Spotlight,
                          PerspectiveLens,
                          Vec4)
from direct.showbase import Audio3DManager
import math

from direct.gui.OnscreenText import OnscreenText
from panda3d.core import TextNode
import time

from direct.gui.DirectGui import DirectButton, DirectFrame  # ⬅️
from random import randint

# loadPrcFileData("", "fullscreen true")
#loadPrcFileData("", "win-size 1920 1080")


class Game(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)

        #  Завантаження моделей
        self.player = loader.loadModel('models/panda')
        self.player.setPos(50, 50, 0)
        self.player.setScale(0.7)
        self.player.reparentTo(render)

        self.model_cafe = loader.loadModel('models/bedroom/bedroom')
        self.model_cafe.setScale(10)
        self.model_cafe.reparentTo(render)
        self.model_cafe.setPos(0, 0, -29)
        self.model_cafe.setH(self.model_cafe.getH() - 20)




        #  Камера
        self.disableMouse()
        self.camera_distance = 60
        self.camera_height = 20
        self.camera_angle_h = 0

        # Сховати курсор
        props = WindowProperties()
        props.setCursorHidden(True)
        self.win.requestProperties(props)

        # Щоб камера могла рухатись від миші
        self.center_mouse()

        #  Клавіші
        self.keys = {"w": False, "s": False, "a": False, "d": False}
        for key in self.keys.keys():
            self.accept(key, self.set_key, [key, True])
            self.accept(f"{key}-up", self.set_key, [key, False])

        # Мишка
        self.accept("escape", exit)  # Вихід по ESC
        self.taskMgr.add(self.update, "UpdateTask")
        self.taskMgr.add(self.mouse_update, "MouseTask")

        # Налаштовуємо світло
        # Розсіяне світло
        ambient = AmbientLight('ambient')
        ambient.setColor(Vec4(0.1, 0.1, 0.1, 1))  # трохи сірувате світло
        ambient_np = render.attachNewNode(ambient)
        render.setLight(ambient_np)
        # спрямоване світло (сонце)
        sun = DirectionalLight('sun')
        sun.setColor(Vec4(0.5, 0.5, 0.5, 1))  # теплий відтінок сонця
        sun_np = render.attachNewNode(sun)
        sun_np.setHpr(20, -70, 0)  # кут падіння світла
        render.setLight(sun_np)


        # Створюємо звуковий менеджер
        self.audio3d = Audio3DManager.Audio3DManager(base.sfxManagerList[0], camera)

        # Фонова музика
        self.bg_music = loader.loadMusic('sounds/artileria.mp3')
        self.bg_music.setLoop(True)
        self.bg_music.play()

        self.flower_collect_sound = loader.loadSfx('sounds/zvuk-vzryva.mp3')


        self.start_time = time.time()
        self.timer_text = OnscreenText(
            text="Time: 0 s",
            pos=(-1, 0.7),
            scale=0.07,
            mayChange=True,
            align=TextNode.ALeft,  # вирівнювання
            fg=(1, 1, 1, 1),  # колір (білий)
        )

        # Додаємо задачу, яка виконується щотакту
        self.taskMgr.add(self.update_timer, "UpdateTimerTask")

        self.flowers = []
        self.generate_flowers()

        self.keys["e"] = False
        self.accept("e", self.set_key, ["e", True])
        self.accept("e-up", self.set_key, ["e", False])

        self.collect_flower_text = OnscreenText(
            text="20 flowers left",
            pos=(-1, 0.5),
            scale=0.07,
            mayChange=True,
            align=TextNode.ALeft,  # вирівнювання
            fg=(1, 1, 1, 1),  # колір (білий)
        )

        self.taskMgr.add(self.collect_flower, "CollectMinsTask")

    #  Обробка клавіш
    def set_key(self, key, value):
        self.keys[key] = value

    #  Центрування миші
    def center_mouse(self):
        self.win.movePointer(0, int(self.win.getXSize() / 2), int(self.win.getYSize() / 2))

    #  Рух камери мишкою
    def mouse_update(self, task):
        if self.mouseWatcherNode.hasMouse():
            x = self.win.getPointer(0).getX()
            center_x = self.win.getXSize() / 2

            # Поворот за мишкою
            self.camera_angle_h -= (x - center_x) * 0.2

            # Повернути мишку назад до центру
            self.center_mouse()
        return Task.cont

    #  Ігровий цикл
    def update(self, task):
        speed = 0.5

        #  Рух гравця (WASD)
        if self.keys["w"]: self.player.setY(self.player, -speed)
        if self.keys["s"]: self.player.setY(self.player, speed)
        if self.keys["a"]: self.player.setX(self.player, speed)
        if self.keys["d"]: self.player.setX(self.player, -speed)

        #  Оберт гравця спиною до камери
        self.player.setH(self.camera_angle_h + 180)

        #  оберт камери по колу
        px, py, pz = self.player.getPos()
        rad = math.radians(self.camera_angle_h)
        cam_x = px + self.camera_distance * math.sin(rad)
        cam_y = py - self.camera_distance * math.cos(rad)

        self.camera.setPos(cam_x, cam_y, pz + self.camera_height)
        self.camera.lookAt(self.player.getPos() + Point3(0, 0, 10))

        return Task.cont

    def update_timer(self, task):
        elapsed = int(time.time() - self.start_time)
        self.timer_text.setText(f"Time: {elapsed} c")
        return Task.cont

    def generate_flowers(self):
        for i in range(20):
            flower = loader.loadModel('models/hockeypuck/hockeypuck')
            flower.setPos(randint(-14, 159), randint(2, 128), 0)
            flower.setScale(20)
            flower.reparentTo(render)
            self.flowers.append(flower)

    def collect_flower(self, task):
        # Квітку можна зібрати ТІЛЬКИ якщо натиснута клавіша E
        if not self.keys["e"]:
            return Task.cont

        player_pos = self.player.getPos(render)
        for flower in self.flowers[:]:
            flower_pos = flower.getPos(render)
            distance = (player_pos - flower_pos).length()
            if distance < 5:
                flower.removeNode()
                self.flowers.remove(flower)
                self.flower_collect_sound.play()
                self.collect_flower_text.setText(str(len(self.flowers)) + " flowers left")
        return Task.cont


base = Game()
base.run()
