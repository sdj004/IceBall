import frame_work
import home_mode
import play_mode
from pico2d import (
    SDL_KEYDOWN,
    SDL_MOUSEBUTTONDOWN,
    SDL_QUIT,
    SDLK_ESCAPE,
    clear_canvas,
    get_events,
    load_image,
    update_canvas,
)


SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
DIFFICULTIES = (
    ("easy", (110, 275, 360, 204), (253, 394), (95, 306, 410, 484)),
    ("normal", (517, 275, 342, 204), (600, 394), (451, 306, 749, 484)),
    ("hard", (906, 275, 361, 204), (947, 394), (790, 306, 1105, 484)),
)
START_BUTTON_BOUNDS = (435, 80, 765, 210)


class ModeChoose:
    def init(self):
        self.background = load_image("fightbackground.png")
        self.bot_mode = load_image("bot_mode.png")
        self.pvp_mode = load_image("pvp_mode.png")
        self.level_choices = load_image("bot_mode_level_choose.png")
        self.start_button = load_image("start_button.png")
        self.selected_mode = None
        self.selected_difficulty = None

    def handle_events(self):
        for event in get_events():
            if event.type == SDL_QUIT:
                frame_work.quit()
                return

            if event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
                frame_work.change_mode(home_mode.HomeMode())
                return

            if event.type != SDL_MOUSEBUTTONDOWN or getattr(event, "button", 1) != 1:
                continue

            x = event.x
            y = SCREEN_HEIGHT - event.y

            if self.selected_mode is None:
                if 225 <= x <= 550 and 185 <= y <= 615:
                    self.selected_mode = "bot"
                    return
                if 650 <= x <= 975 and 185 <= y <= 615:
                    self.selected_mode = "pvp"
                    return

            elif self.selected_mode == "bot" and self.selected_difficulty is None:
                for difficulty, _, _, bounds in DIFFICULTIES:
                    left, bottom, right, top = bounds
                    if left <= x <= right and bottom <= y <= top:
                        self.selected_difficulty = difficulty
                        return

            if (
                self.selected_mode is not None
                and (self.selected_mode == "pvp" or self.selected_difficulty is not None)
                and self._contains(START_BUTTON_BOUNDS, x, y)
            ):
                game = play_mode.PlayMode(
                    mode=self.selected_mode,
                    difficulty=self.selected_difficulty,
                )
                frame_work.change_mode(game)
                return

    def update(self):
        pass

    def render(self):
        clear_canvas()
        self.background.draw(600, 400, SCREEN_WIDTH, SCREEN_HEIGHT)

        if self.selected_mode is None:
            self.bot_mode.draw(400, 400, 320, 427)
            self.pvp_mode.draw(800, 400, 320, 429)
        elif self.selected_mode == "bot":
            self._draw_difficulty_choices()
            if self.selected_difficulty is not None:
                self.start_button.draw(600, 145, 300, 100)
        else:
            self.pvp_mode.draw(600, 465, 240, 322)
            self.start_button.draw(600, 145, 300, 100)

        update_canvas()

    def _draw_difficulty_choices(self):
        for difficulty, source, center, _ in DIFFICULTIES:
            source_x, source_y, source_width, source_height = source
            center_x, center_y = center
            scale = 0.87
            if difficulty == self.selected_difficulty:
                scale *= 1.08
            self.level_choices.clip_draw(
                source_x,
                source_y,
                source_width,
                source_height,
                center_x,
                center_y,
                source_width * scale,
                source_height * scale,
            )

    @staticmethod
    def _contains(bounds, x, y):
        left, bottom, right, top = bounds
        return left <= x <= right and bottom <= y <= top

    def finish(self):
        pass

    def pause(self):
        pass

    def resume(self):
        pass
