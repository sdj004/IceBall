import math
import random

from pico2d import *
from transitions import Machine
import frame_work
import game_world
import pico2d.pico2d as pico2d_core


class Snow:
    def __init__(self, x, y):
        self.x = x + 50
        self.y = y + 20
        self.origin_x = x
        self.origin_y = y
        self.xSize = 100
        self.ySize = 100
        self.exist = True
        self.throwed = False
        self.big = False
        self.speed_multiplier = 1.0
        self.SnowBall = load_image("SnowBall.png")

    def draw(self):
        if self.big and self.exist and self.throwed : self.SnowBall.draw(self.x, self.y, self.xSize * 2, self.ySize * 2)
        elif self.exist and self.throwed : self.SnowBall.draw(self.x, self.y, self.xSize, self.ySize)
        if self.exist and self.throwed and game_world.check_collision_box : draw_rectangle(*self.get_bb())

    def update(self, Mx, My):
        if self.throwed:
            moveX = abs(Mx - self.origin_x) / 30 * self.speed_multiplier
            moveY = (My - self.origin_y) / 45 * self.speed_multiplier

            self.x -= moveX
            self.y += moveY
        if self.x < 0 or self.x > 1200: self.exist = False

    def get_bb(self):
        if not self.big : return self.x - 25, self.y - 25, self.x + 25, self.y + 25
        else : return self.x - 50, self.y - 50, self.x + 50, self.y + 50

    def handle_collision(self, group, other):
        if group == "player1:snowball" : 
            self.exist = False
            print("hit")

class Player2:
    HIT_CHANCES = {1: 0.60, 2: 0.70, 3: 0.75}
    MISS_AIM_OFFSET = 400.0
    THROW_INTERVAL_MULTIPLIERS = {1: 2.0, 2: 4.0, 3: 1.0}

    def __init__(self, level=2, opponent=None):
        self.level = level
        self.opponent = opponent
        self.run = load_image("run2.png")
        self.hit = load_image("hit2.png")
        self.throw = load_image("throwSnowBall2.png")
        self.make = load_image("makeSnowBall2.png")
        self.x = 1000
        self.y = 200
        self.move_timer = 0.0
        self.move_target_x = self.x
        self.move_target_y = self.y
        self.dirX = 0
        self.dirY = 0
        self.DirX = 'left'
        self.DirY = 'up'
        self.frame = 0
        self.invincible_since = 0.0
        self.invincible_until = 0.0
        self.action = 0
        self.snowBall = False
        self.startMake = 0
        self.endMake = 0
        self.make_elapsed = 0.0
        self.throw_elapsed = 0.0
        self.make_cooldown_remaining = 0.0
        self.snowball_speed_multiplier = 1.0
        self.throw_twice = False
        self.pending_second_throw = None
        self.Mx = 0
        self.My = 0
        self.xSize = 300
        self.ySize = 300
        self.makeTime = 0.75
        self.power = None
        self.Snow = []
        self.bigSnowball = False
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
        self.MOVE_INTERVAL = 1.5 * self.level
        self.MOVE_X_RANGE = (701.0, 1099.0)
        self.MOVE_Y_RANGE = (151.0, 399.0)
        self.INVINCIBILITY_DURATION = 2.0
        self.BLINK_INTERVAL = 0.1        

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
                 'source' : ['IDLE', 'MAKE', 'RUN'], 'dest' : 'MAKE'},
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
            self.throw.clip_composite_draw(self.frame * 720, (5 - self.action) * 720, 720, 720, 0, 'h', self.x, self.y, self.xSize - (self.y * 0.2), self.ySize - (self.y * 0.2))
            

        if self.state in "HIT":
            pico2d_core.SDL_SetRenderDrawBlendMode(
            pico2d_core.renderer,
            pico2d_core.SDL_BLENDMODE_BLEND,
            )
            draw_circle(self.x, self.y, 150, 255, 0, 0, 127, True)
            if self.DirX == "right" : self.hit.clip_draw(self.frame * 720, (5 - self.action) * 720, 720, 720, self.x, self.y, self.xSize - 20 - (self.y * 0.2), self.ySize - 20 - (self.y * 0.2))
            else : self.hit.clip_composite_draw(self.frame * 720, (5 - self.action) * 720, 720, 720, 0, 'h', self.x, self.y, self.xSize - 20 - (self.y * 0.2), self.ySize - 20 - (self.y * 0.2))

    def _is_blink_hidden(self):
        now = get_time()
        return (
            now < self.invincible_until
            and int((now - self.invincible_since) / self.BLINK_INTERVAL) % 2 == 1
        )

    def update(self):
        frame_time = frame_work.frame_time
        self._update_bot_make(frame_time)
        self._throw_snowball()
        self._update_second_throw()
        self._update_movement_target(frame_time)

        for snow in self.Snow[:]:
            snow.update(self.Mx, self.My)

        if self.state in "HIT":
            for _ in range(2):
                if self.action == 5:
                    self.frame += 1
                    if self.frame >= 2:
                        self.frame = 0
                        self.action = 0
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

        if self.state == "THROW":
            self.throw_elapsed += frame_time

        if self.state in "THROW":

            if self.action < 5 : 
                self.frame = (self.frame + 1) % 12
                if self.frame == 11: 
                    self.action = (self.action + 1) % 6
                    self.frame = 0
            else : 
                self.frame = (self.frame + 1) % 3
                if self.frame == 2 : 
                    self.action = (self.action + 1) % 6
                    self.frame = 0
                    self._schedule_next_make()
                    self.start_idle()

            game_world.handle_collisions()

        inactive_snowballs = [snow for snow in self.Snow if not snow.exist]
        for snow in inactive_snowballs:
            game_world.remove_collision_pair(snow)
        self.Snow = [snow for snow in self.Snow if snow.exist]

        self._update_movement(frame_time)
        direction_length = math.hypot(self.dirX, self.dirY)
        direction_x = self.dirX
        direction_y = self.dirY
        if direction_length > 1.0:
            direction_x /= direction_length
            direction_y /= direction_length

        next_x = self.x + direction_x * self.RUN_SPEED_PPS * frame_time
        next_y = self.y + direction_y * self.RUN_SPEED_PPS * frame_time
        if 700.0 < next_x < 1100.0:
            self.x = next_x
        if 150.0 < next_y < 400.0:
            self.y = next_y

    def _update_movement_target(self, frame_time):
        self.move_timer += frame_time
        if self.move_timer >= self.MOVE_INTERVAL:
            self.move_timer %= self.MOVE_INTERVAL
            self._choose_movement_target()

    def _update_movement(self, frame_time):
        if self.state == "HIT":
            self.dirX = 0
            self.dirY = 0
            return

        if self.state == "MAKE" and self.make_elapsed >= self.makeTime / 2:
            self.dirX = 0
            self.dirY = 0
            return

        delta_x = self.move_target_x - self.x
        delta_y = self.move_target_y - self.y
        distance = math.hypot(delta_x, delta_y)
        if distance <= self.RUN_SPEED_PPS * frame_time:
            self.x = self.move_target_x
            self.y = self.move_target_y
            self.dirX = 0
            self.dirY = 0
            if self.state == "RUN":
                self.start_idle()
            return

        self.dirX = delta_x / distance
        self.dirY = delta_y / distance
        self.DirX = "right" if self.dirX > 0 else "left"
        self.DirY = "up" if self.dirY > 0 else "down"
        if self.state == "IDLE":
            self.start_run()

    def _update_bot_make(self, frame_time):
        if self.state == "MAKE":
            self.make_elapsed += frame_time
            if self.make_elapsed >= self.makeTime + 0.01:
                self.endMake = get_time()
                temp_snow = Snow(self.x, self.y)
                if self.bigSnowball:
                    temp_snow.big = True
                self.snowBall = True
                self.Snow.append(temp_snow)
                self.start_idle()
                self.frame = 0
                self.action = 0
            return

        if not self.snowBall and self.state in ("IDLE", "RUN"):
            self.make_cooldown_remaining = max(
                0.0, self.make_cooldown_remaining - frame_time
            )
            if self.make_cooldown_remaining > 0.0:
                return

            self.startMake = get_time()
            self.make_elapsed = 0.0
            self.make_frame_progress = 0.0
            self.action = 0
            self.frame = 0
            self._choose_movement_target()
            self.make_snowball()

    def _schedule_next_make(self):
        multiplier = self.THROW_INTERVAL_MULTIPLIERS[self.level]
        base_interval = self.throw_elapsed + self.makeTime + 0.01
        self.make_cooldown_remaining = (multiplier - 1.0) * base_interval
        self.throw_elapsed = 0.0

    def _choose_movement_target(self):
        self.move_target_x = random.uniform(*self.MOVE_X_RANGE)
        self.move_target_y = random.uniform(*self.MOVE_Y_RANGE)

    def _throw_snowball(self):
        if (
            not self.snowBall
            or self.opponent is None
            or self.state not in ("IDLE", "RUN")
        ):
            return

        self.Mx = self.opponent.x
        target_y = self.opponent.y + 50.0
        self.My = self.y + (target_y - (self.y + 20.0)) * 1.5
        if random.random() >= self.HIT_CHANCES[self.level]:
            self.My += self.MISS_AIM_OFFSET

        snowball = self.Snow[-1]
        self.throw_elapsed = 0.0
        self.start_throw()
        snowball.speed_multiplier = self.snowball_speed_multiplier
        snowball.throwed = True
        game_world.add_collision_pair("player1:snowball", self.opponent, snowball)
        self.snowBall = False
        if self.throw_twice:
            self.pending_second_throw = (
                get_time() + 0.3, self.Mx, self.My,
                snowball.speed_multiplier, snowball.big,
            )

    def _update_second_throw(self):
        if self.pending_second_throw is None:
            return

        due_at, aim_x, aim_y, speed_multiplier, is_big = (
            self.pending_second_throw
        )
        if get_time() < due_at:
            return

        self.pending_second_throw = None
        snowball = Snow(self.x, self.y)
        snowball.speed_multiplier = speed_multiplier
        snowball.big = is_big
        snowball.throwed = True
        self.Snow.append(snowball)
        self.Mx = aim_x
        self.My = aim_y
        game_world.add_collision_pair("player1:snowball", self.opponent, snowball)

    def ProcessEvent(self, run_game, events, player):

        for event in events:
            if event.type == SDL_QUIT:
                run_game = False
                break

            if self.state in ('RUN', 'IDLE', 'MAKE'):
                if event.type == SDL_KEYDOWN and event.key == SDLK_SPACE:
                    if self.snowBall == True :
                        self.Mx = player.x
                        self.My = player.y
                        self.start_throw()
                        self.Snow[len(self.Snow) - 1].throwed = True
                        self.Snow[len(self.Snow) - 1].exist = True
                        self.Snow[len(self.Snow) - 1].exist = True
                        game_world.add_collision_pair("player1:snowball", player, self.Snow[len(self.Snow)-1])
                        self.snowBall = False
                        

            if self.state in ('IDLE', 'MAKE'):
                if event.type == SDL_KEYDOWN and event.key == SDLK_KP_0:
                    self.startMake = get_time()
                    self.make_frame_progress = 0.0
                    self.action = 0
                    self.frame = 0
                    self.make_snowball()
                elif self.state == "MAKE" and event.type == SDL_KEYUP:
                    self.endMake = get_time()
                    print(f"make time : {self.endMake - self.startMake}")
                    MakeTime = self.endMake - self.startMake
                    if MakeTime >= self.makeTime - 0.1: 
                        temp_snow = Snow(self.x, self.y)
                        if self.bigSnowball : temp_snow.big = True
                        self.snowBall = True
                        self.Snow.append(temp_snow)
                    self.start_idle()
                    self.frame = 0
                    self.action = 0

            if self.state in ('IDLE', 'MAKE', 'RUN', 'THROW'):
                
                if event.type == SDL_KEYDOWN and event.key == SDLK_LEFT:
                    if self.DirX == "right" : self.dirX = 0
                    self.dirX -= 1
                    self.start_run()
                    self.DirX = "left"
                if event.type == SDL_KEYDOWN and event.key == SDLK_RIGHT:
                    if self.DirX == "left" : self.dirX = 0
                    self.dirX += 1
                    self.start_run()
                    self.DirX = "right"
                if event.type == SDL_KEYDOWN and event.key == SDLK_UP:
                    if self.DirY == "down" : self.dirY = 0
                    self.dirY += 1
                    self.start_run()
                    self.DirY = "up"
                if event.type == SDL_KEYDOWN and event.key == SDLK_DOWN:
                    if self.DirY == "up" : self.dirY = 0
                    self.dirY -= 1
                    self.start_run()
                    self.DirY = "down"
                elif self.state in "RUN" and event.type == SDL_KEYUP:
                    self.start_idle()
                    if self.dirX < 0 : self.dirX += 1
                    elif self.dirX > 0 : self.dirX -= 1

                    if self.dirY < 0 : self.dirY += 1
                    elif self.dirY > 0 : self.dirY -= 1 

                    self.frame = 0
                    self.action = 0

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
            
        if group == "player2:snowball":
            now = get_time()
            if now < self.invincible_until:
                return
            self.invincible_since = now
            self.invincible_until = now + self.INVINCIBILITY_DURATION
            print("player 2: out")
            if self.state == "THROW":
                self._schedule_next_make()
            if self.state != "HIT" : 
                self.start_hit()
                self.action = 0
                self.frame = 0
           