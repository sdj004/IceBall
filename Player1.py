from pico2d import *
from transitions import Machine
import frame_work
import math
import game_world
import pico2d.pico2d as pico2d_core

mouseclick = 0
class Snow:
    def __init__(self, x, y):
        self.x = x + 50.0
        self.y = y + 20.0
        self.xSize = 100
        self.ySize = 100
        self.exist = True
        self.SnowBall = load_image("SnowBall.png")
        self.throwed = False
        self.big = False
        self.speed_multiplier = 1.0

    def draw(self):
        if self.big and self.exist and self.throwed : self.SnowBall.draw(self.x, self.y, self.xSize * 2, self.ySize * 2)
        elif self.throwed and self.exist : self.SnowBall.draw(self.x, self.y, self.xSize, self.ySize)
        if self.throwed and self.exist and game_world.check_collision_box : draw_rectangle(*self.get_bb())

    def update(self, Mx, My, playerX, playerY):
        if self.throwed:
            moveX = abs(Mx - playerX) / 30 * self.speed_multiplier
            moveY = (800 - My - playerY) / 30 * self.speed_multiplier
        
            self.x += moveX
            self.y += moveY
        if self.x > 1200 : self.exist = False

    def get_bb(self):
        if not self.big : return self.x - 25, self.y - 25, self.x + 25, self.y + 25
        else : return self.x - 50, self.y - 50, self.x + 50, self.y + 50

    def handle_collision(self, group, other):
        if group == "player2:snowball" : 
            print("hit")
            self.exist = False           

class Player1:
    INVINCIBILITY_DURATION = 2.0
    BLINK_INTERVAL = 0.1

    def __init__(self):
        self.run = load_image("run1.png")
        self.hit = load_image("hit1.png")
        self.throw = load_image("throwSnowBall1.png")
        self.make = load_image("makeSnowBall1.png")
        self.x = 200.0
        self.y = 200.0
        self.dirX = 0
        self.dirY = 0
        self.DirX = 'right'
        self.DirY = 'up'
        self.frame = 0
        self.invincible_since = 0.0
        self.invincible_until = 0.0
        self.action = 0
        self.snowBall = False
        self.startMake = 0
        self.endMake = 0
        self.Mx = 0.0
        self.My = 0.0
        self.xSize = 300.0
        self.ySize = 300.0
        self.makeTime = 0.75
        self.power = None
        self.Snow = []
        self.bigSnowball = False
        self.snowball_speed_multiplier = 1.0
        self.throw_twice = False
        self.pending_second_throw = None
        self.PIXEL_PER_METER = (300.0 / 1.7)
        self.RUN_SPEED_KMPH = 10.0
        self.RUN_SPEED_MPM = (self.RUN_SPEED_KMPH * 1000.0 / 60.0)
        self.RUN_SPEED_MPS = (self.RUN_SPEED_MPM / 60.0)
        self.RUN_SPEED_PPS = (self.RUN_SPEED_MPS * self.PIXEL_PER_METER)
        self.STRIDE_LENGTH_M = 0.8
        self.RUN_FRAMES_PER_STRIDE = 12
        self.RUN_FRAMES_PER_SECOND = self.RUN_SPEED_MPS / self.STRIDE_LENGTH_M * self.RUN_FRAMES_PER_STRIDE
        self.MAKE_ACTION_COUNT = 7
        self.MAKE_FRAMES_PER_ACTION = 12
        self.make_frame_progress = 0.0
        self.run_frame_progress = 0.0

        self.machine = Machine(
            model=self,
            states=['IDLE', 'HIT', 'RUN', 'THROW', "MAKE"],
            transitions=[
                {'trigger': 'start_throw',
                 'source': ['RUN', 'IDLE', 'MAKE'], 'dest': 'THROW'},
                {'trigger': 'start_hit',
                 'source': ['THROW', 'IDLE', 'MAKE', 'RUN'], 'dest': 'HIT'},
                {'trigger': 'start_run',
                 'source': ['IDLE', 'MAKE', 'RUN', 'THROW'], 'dest': 'RUN'},
                {'trigger': 'start_idle',
                 'source': ['HIT', 'RUN', 'THROW', "MAKE"], 'dest': 'IDLE'},
                {'trigger' : 'make_snowball',
                 'source' : ['IDLE', 'MAKE'], 'dest' : 'MAKE'}, 
            ],
                initial='IDLE',
                auto_transitions=False,
        )

    def draw(self):
        for i in range(len(self.Snow)):
            self.Snow[i].draw()

        if self._is_blink_hidden():
            return

        if self.state in "RUN":
            if self.DirX == "right" : self.run.clip_draw(self.frame * 720, (5 - self.action) * 720, 720, 720, self.x, self.y, self.xSize - (self.y * 0.2), self.ySize - (self.y * 0.2))
            else : self.run.clip_composite_draw(self.frame * 720, (5 - self.action) * 720, 720, 720, 0, 'h', self.x, self.y, self.xSize - (self.y * 0.2), self.ySize - (self.y * 0.2))

        if self.state in "IDLE":
            if self.DirX == "right" : self.make.clip_draw(0 * 720, 6 * 720, 720, 720, self.x, self.y, self.xSize - (self.y * 0.2), self.ySize - (self.y * 0.2))
            else : self.make.clip_composite_draw(0 * 720, 6 * 720, 720, 720, 0, 'h', self.x, self.y, self.xSize - (self.y * 0.2), self.ySize - (self.y * 0.2))

        if self.state in "MAKE":
            if self.DirX == "right" : self.make.clip_draw(self.frame * 720, (6 - self.action) * 720, 720, 720, self.x, self.y, self.xSize - (self.y * 0.2), self.ySize - (self.y * 0.2))
            else : self.make.clip_composite_draw(self.frame * 720, (6 - self.action) * 720, 720, 720, 0, 'h', self.x, self.y, self.xSize - (self.y * 0.2), self.ySize - (self.y * 0.2))

        if self.state in "THROW":
            self.throw.clip_draw(self.frame * 720, (5 - self.action) * 720, 720, 720, self.x, self.y, self.ySize - (self.y * 0.2), self.ySize - (self.y * 0.2))

        if self.state in "HIT":
            pico2d_core.SDL_SetRenderDrawBlendMode(
                pico2d_core.renderer,
                pico2d_core.SDL_BLENDMODE_BLEND,
            )
            draw_circle(self.x, self.y, 150, 255, 0, 0, 127, True)
            if self.DirX == "right" : self.hit.clip_draw(self.frame * 720, (5 - self.action) * 720, 720, 720, self.x, self.y, self.ySize - (self.y * 0.2), self.ySize - (self.y * 0.2))
            else : self.hit.clip_composite_draw(self.frame * 720, (5 - self.action) * 720, 720, 720, 0, 'h', self.x, self.y, self.xSize - (self.y * 0.2), self.ySize - (self.y * 0.2))

    def _is_blink_hidden(self):
        now = get_time()
        return (
            now < self.invincible_until
            and int(
                (now - self.invincible_since + 1e-9) / self.BLINK_INTERVAL
            ) % 2 == 1
        )

    def update(self):
        self._update_second_throw()

        for snow in self.Snow[:]:
            snow.update(self.Mx, self.My, self.x, self.y)

        if self.state in "HIT":
            for _ in range(2):
                if self.action == 5:
                    self.frame += 1
                    if self.frame >= 2:
                        self.action = 0
                        self.frame = 0
                        self.start_idle()
                        break
                else:
                    self.frame += 1
                    if self.frame >= 11:
                        self.action = (self.action + 1) % 6
                        self.frame = 0

        if self.state in "RUN":
            frame_count = self.RUN_FRAMES_PER_STRIDE
            frames_per_second = self.RUN_FRAMES_PER_SECOND
            self.run_frame_progress = (
                self.run_frame_progress
                + frames_per_second * frame_work.frame_time
            ) % frame_count
            self.frame = int(self.run_frame_progress)

        if self.state in "MAKE":
            total_frames = self.MAKE_ACTION_COUNT * self.MAKE_FRAMES_PER_ACTION
            frames_per_second = total_frames / self.makeTime
            self.make_frame_progress = min(
                self.make_frame_progress + frames_per_second * frame_work.frame_time,
                total_frames - 1,
            )
            frame_index = int(self.make_frame_progress)
            self.action, self.frame = divmod(
                frame_index, self.MAKE_FRAMES_PER_ACTION
            )

        if self.state in "THROW":

            if self.action < 5 : 
                self.frame = (self.frame + 1) % 12
                if self.frame == 11: 
                    self.action = (self.action + 1) % 6
                    self.frame = 0
            else : 
                self.frame = (self.frame + 1) % 3
                if self.frame == 2 : 
                    self.action = 0
                    self.frame = 0
                    self.start_idle()

            game_world.handle_collisions()

        inactive_snowballs = [snow for snow in self.Snow if not snow.exist]
        for snow in inactive_snowballs:
            game_world.remove_collision_pair(snow)
        self.Snow = [snow for snow in self.Snow if snow.exist]

        direction_length = math.hypot(self.dirX, self.dirY)
        direction_x = self.dirX
        direction_y = self.dirY
        if direction_length > 1.0:
            direction_x /= direction_length
            direction_y /= direction_length

        frame_time = frame_work.frame_time
        next_x = self.x + direction_x * self.RUN_SPEED_PPS * frame_time
        next_y = self.y + direction_y * self.RUN_SPEED_PPS * frame_time
        if 100.0 < next_x < 500.0:
            self.x = next_x
        if 150.0 < next_y < 400.0:
            self.y = next_y

    def _launch_snowball(
        self, snowball, target, aim_x, aim_y, schedule_second=True,
        speed_multiplier=None, is_big=None,
    ):
        self.Mx = aim_x
        self.My = aim_y
        if speed_multiplier is None:
            speed_multiplier = self.snowball_speed_multiplier
        if is_big is None:
            is_big = snowball.big

        snowball.speed_multiplier = speed_multiplier
        snowball.big = is_big
        snowball.throwed = True
        snowball.exist = True
        game_world.add_collision_pair("player2:snowball", target, snowball)

        if schedule_second and self.throw_twice:
            self.pending_second_throw = (
                get_time() + 0.3, target, aim_x, aim_y,
                speed_multiplier, is_big,
            )

    def _update_second_throw(self):
        if self.pending_second_throw is None:
            return

        due_at, target, aim_x, aim_y, speed_multiplier, is_big = (
            self.pending_second_throw
        )
        if get_time() < due_at:
            return

        self.pending_second_throw = None
        snowball = Snow(self.x, self.y)
        self.Snow.append(snowball)
        self._launch_snowball(
            snowball, target, aim_x, aim_y, schedule_second=False,
            speed_multiplier=speed_multiplier, is_big=is_big,
        )

    def ProcessEvent(self, run_game, events, player2):
        global mouseclick
        for event in events:
            if event.type == SDL_QUIT:
                run_game = False
                break

            if self.state in ('RUN', 'IDLE', 'MAKE'):
                if event.type == SDL_MOUSEBUTTONDOWN:
                    if self.snowBall == True :
                        self.Mx = event.x
                        self.My = event.y
                        self.start_throw()
                        self._launch_snowball(
                            self.Snow[-1], player2, self.Mx, self.My
                        )
                        print(f"{mouseclick} : mouse click")
                        mouseclick += 1
                        self.snowBall = False
                        

            if self.state in ('IDLE', 'MAKE'):
                if (
                    self.state == "IDLE"
                    and event.type == SDL_KEYDOWN
                    and event.key == SDLK_LSHIFT
                ):
                    self.startMake = get_time()
                    self.make_frame_progress = 0.0
                    self.action = 0
                    self.frame = 0
                    self.make_snowball()
                elif (
                    self.state == "MAKE"
                    and event.type == SDL_KEYUP
                    and event.key == SDLK_LSHIFT
                ):
                    self.endMake = get_time()
                    print(f"make time : {self.endMake - self.startMake}")
                    MakeTime = self.endMake - self.startMake
                    if not self.snowBall and MakeTime >= self.makeTime - 0.1: 
                        temp_snow = Snow(self.x, self.y)
                        if self.bigSnowball : temp_snow.big = True
                        self.snowBall = True
                        self.Snow.append(temp_snow)
                    self.start_idle()
                    self.frame = 0
                    self.action = 0
                    self.run_frame_progress = 0.0

            if self.state in ('IDLE', 'MAKE', 'RUN', 'THROW'):
                if event.type == SDL_KEYDOWN and event.key == SDLK_a:
                    self.action = 0
                    if self.DirX == "right" : self.dirX = 0.0
                    self.dirX -= 1.0
                    self.start_run()
                    self.DirX = "left"
                    print("left")
                if event.type == SDL_KEYDOWN and event.key == SDLK_d:
                    self.action = 0
                    if self.DirX == "left" : self.dirX = 0.0
                    self.dirX += 1.0
                    self.start_run()
                    self.DirX = "right"
                    print("right")
                if event.type == SDL_KEYDOWN and event.key == SDLK_w:
                    self.action = 0
                    if self.DirY == "down" : self.dirY = 0.0
                    self.dirY += 1.0
                    self.start_run()
                    self.DirY = "up"
                    print("up")
                if event.type == SDL_KEYDOWN and event.key == SDLK_s:
                    self.action = 0
                    if self.DirY == "up" : self.dirY = 0.0
                    self.dirY -= 1.0
                    self.start_run()
                    self.DirY = "down"
                    print("down")
                elif (
                    self.state in "RUN"
                    and event.type == SDL_KEYUP
                    and event.key in (SDLK_a, SDLK_d, SDLK_w, SDLK_s)
                ):
                    self.start_idle()
                    if self.dirX < 0 : self.dirX += 1.0
                    elif self.dirX > 0 : self.dirX -= 1.0

                    if self.dirY < 0 : self.dirY += 1.0
                    elif self.dirY > 0 : self.dirY -= 1.0

                    self.frame = 0
                    self.action = 0
                    self.run_frame_progress = 0.0
                    print("None")

        return run_game

    def get_bb(self):
        if self.state in "RUN":
            bounds = (-60, -100, 60, 100)
        elif self.state in "IDLE":
            bounds = (-25, -110, 25, 110)
        elif self.state in "MAKE" and 2 <= self.action <= 4:
            bounds = (-50, -115, 50, 70)
        elif self.state in "MAKE":
            bounds = (-50, -110, 50, 100)
        elif self.state in "THROW":
            bounds = (-40, -110, 40, 110)
        elif self.state in "HIT":
            bounds = (-60, -100, 60, 100)
        else:
            return None

        if self.xSize > 300.0:
            scale_x = 1.0 + (self.xSize - 300.0) / 300.0
        elif self.xSize < 300.0:
            scale_x = 1.0 - (300.0 - self.xSize) / 300.0
        else:
            scale_x = 1.0

        if self.ySize > 300.0:
            scale_y = 1.0 + (self.ySize - 300.0) / 300.0
        elif self.ySize < 300.0:
            scale_y = 1.0 - (300.0 - self.ySize - 10) / 300.0
        else:
            scale_y = 1.0

        left, bottom, right, top = bounds
        bottom = max(bottom, 0)
        return (
            self.x + left * scale_x,
            self.y + bottom * scale_y,
            self.x + right * scale_x,
            self.y + top * scale_y,
        )

    def handle_collision(self, group, other):
        global game_framework
        
        if group == "player1:snowball":
            now = get_time()
            if now < self.invincible_until:
                return
            self.invincible_since = now
            self.invincible_until = now + self.INVINCIBILITY_DURATION
            print("player 1: out")
            if self.state != "HIT" : 
                self.start_hit()
                self.action = 0
                self.frame = 0
       