""" where the entrypoint for pygbag lies by default """

from config import colour, emscripten
from logic import *
import asyncio
import pygame

class App:
    def __init__(self) -> None:
        pygame.display.init(); pygame.font.init()
        pygame.display.set_caption("whiteboard")

        if emscripten:
            self.emscripten_setup()
        else:
            self.native_setup()

        self.clock = pygame.time.Clock()
        App.FPS = self.events.FPS

    def emscripten_setup(self) -> None:
        """ extra init for browser (or mobile web specifically) """
        from platform import window
        display = pygame.display.set_mode((window.innerWidth, window.innerHeight))
        display.fill(colour["black"]) # initial background colour
        window.canvas.style.width = f"{display.width}px"
        window.canvas.style.height = f"{display.height}px"
        window.canvas.style.imageRendering = "pixelated"
        # TODO: better mobile/touchscreen detection 
        if window.screen.width < window.screen.height:
            self.events = TouchscreenEventHandler(display)
        else: self.events = WebEventHandler(display)

    def native_setup(self) -> None:
        """ extra init for native, local, or direct interpret """
        pygame.display.set_icon(pygame.image.load("favicon.png"))
        display = pygame.display.set_mode((960, 540)); display.fill(colour["black"])
        self.events = EventHandler(display)

    def step(self):
        """ inside usual main loop; sleep outside """
        self.clock.tick(App.FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            # mobile/touchscreen support (not properly tested)
            if event.type == pygame.FINGERDOWN:
                self.events.fingerdown(event)
            if event.type == pygame.FINGERMOTION:
                self.events.fingermotion(event)
            if event.type == pygame.MULTIGESTURE:
                self.events.multigesture(event)
            if event.type == pygame.FINGERUP:
                self.events.fingerup(event)

            if event.type == pygame.DROPFILE:
                self.events.dropfile(event)

            if event.type == pygame.MOUSEWHEEL:
                self.events.mousewheel(event)

            if event.type == pygame.MOUSEBUTTONDOWN:
                self.events.mousebuttondown(event)
            if event.type == pygame.MOUSEMOTION:
                self.events.mousemotion(event)
            if event.type == pygame.MOUSEBUTTONUP:
                self.events.mousebuttonup(event)

            if event.type == pygame.KEYDOWN:
                self.events.keydown(event)
            if event.type == pygame.TEXTINPUT:
                self.events.textinput(event)

        self.events.update()
        pygame.display.flip()
        return True

async def main() -> None:
    """ entrypoint for pygbag with main loop """
    try:
        app = App()
        while app.step():
            await asyncio.sleep(0)

    except Exception:
        if not emscripten: raise # leave it
        from platform import window 
        from traceback import format_exc
        window.alert(format_exc()[-100:]) # otherwise hidden

    finally:
        pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())
