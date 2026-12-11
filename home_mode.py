import frame_work
import mode_choose
from pico2d import (
    SDL_KEYDOWN,
    SDL_QUIT,
    SDLK_ESCAPE,
    SDLK_RETURN,
    clear_canvas,
    get_events,
    load_image,
    load_music,
    update_canvas,
)


_background_music = None


class HomeMode:
    def init(self):
        global _background_music

        self.image = load_image("mainBackground.png")
        if _background_music is None:
            _background_music = load_music("Video-Project-16.wav")
            _background_music.repeat_play()

    def handle_events(self):
        for event in get_events():
            if event.type == SDL_QUIT:
                frame_work.quit()
                return
            if event.type == SDL_KEYDOWN:
                if event.key == SDLK_ESCAPE:
                    frame_work.quit()
                    return
                if event.key == SDLK_RETURN:
                    frame_work.change_mode(mode_choose.ModeChoose())
                    return

    def update(self):
        pass

    def render(self):
        clear_canvas()
        self.image.draw(600, 400, 1200, 800)
        update_canvas()

    def finish(self):
        pass

    def pause(self):
        pass

    def resume(self):
        pass


def stop_background_music():
    global _background_music

    if _background_music is not None:
        _background_music.stop()
        _background_music = None
