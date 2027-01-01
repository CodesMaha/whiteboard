""" handling events (according to detected os) individually """

import pygame
from logic.key_gesture import KeypressHandler, GestureHandler
from config import emscripten, colour, root
if emscripten:
    from platform import window, jsiter
from logic.elms_init import Elm, init_elms
from graphics import Brush, UndoStack, Sidebar, Moveable
from asyncio import create_task


class EventHandler:
    """ handle native events (acting as base class) """
    FPS = 120
    def __init__(self, display: pygame.Surface):
        self.display = display
        self.brush = Brush(display)
        self.undo = UndoStack(self.brush.noui_display)

        self.sidebar = Sidebar(self.display) # ui_update
        self.sidebar.add_elms(*init_elms(self.display.width // 36))
        self.sidebar.init_right(self.display.width - self.display.width // 24, self.display.width // 48)

        self.keypresses = KeypressHandler(self)
        self.moveable: Moveable = Moveable(display)
        self.last_click_ticks: int | None = None

    def ui_update(self) -> None:
        """ calls after ui interaction """
        for id in self.sidebar.clicked:
            if id is Elm.HIDE:
                self.sidebar.toggle_hide()
            if id is Elm.CLEAR:
                self.brush.noui_display.fill(colour["black"])
                self.undo.update()
            if id is Elm.ERASE:
                self.brush.toggle_erase()
                self.sidebar.toggle_elm_surf_by_id(Elm.ERASE)
            if id is Elm.WHITE:
                self.brush.colour = colour["white"]
                self.sidebar.set_elm_surf_by_id(Elm.ERASE, original=True) # non-erase
            if id is Elm.HUE:
                self.brush.colour = self.sidebar.slider.get_rgb()
        self.sidebar.clear_clicked()

    def update(self) -> None:
        """ custom calls (flip and sleep outside) """
        self.moveable.incr_size()
        self.brush.incr_size()
        self.brush.draw_texture()
        self.brush.reset_real_display()
        # "ui" side
        self.ui_update()
        self.moveable.show()
        if self.moveable.is_inactive():
            self.brush.draw_preview()
        self.moveable.is_size_incr = 0
        self.brush.is_size_incr = 0
        self.sidebar.draw()

    def mousewheel(self, event: pygame.Event) -> None:
        if event.touch: return
        if self.moveable.is_active():
            self.moveable.is_size_incr = event.y
        else: self.brush.is_size_incr = event.y

    def mousebuttondown(self, event: pygame.Event) -> None:
        if event.button in {4, 5}: # shouldnt be able to scroll on btns
            self.sidebar.clear_clicked(); return
        
        curr_click_ticks = pygame.time.get_ticks()
        if (
            self.last_click_ticks is not None 
            and (curr_click_ticks - self.last_click_ticks) < 400 # ms
        ):
            self.double_click(event)
            self.last_click_ticks = None
        else:
            self.last_click_ticks = curr_click_ticks

        if event.touch: return
        self.brush.is_drawing = self.moveable.is_inactive()
        # not when interacting with sidebar
        self.sidebar.mousebuttonup(event)
        if self.sidebar.clicked:
            self.brush.is_drawing = False
            self.sidebar.clear_clicked() # but reset until actual
        self.sidebar.mousebuttondown(event)

    def mousemotion(self, event: pygame.Event) -> None:
        if event.touch: return
        self.sidebar.mousemotion(event)

    def mousebuttonup(self, event: pygame.Event) -> None:
        if event.button in {4, 5}: return

        if self.moveable.is_active() and self.last_click_ticks is not None:
            self.brush.noui_display.blit(self.moveable.surf, event.pos)
            self.moveable.make_inactive()
            self.undo.update()
            self.brush.is_drawing = False
            return

        if event.touch: return
        # set to non-erase ("white")
        if self.sidebar.slider.is_sliding: 
            self.sidebar.set_elm_surf_by_id(Elm.ERASE, original=True)
        # dont interact just after drawing
        if self.brush.is_drawing is False:
            self.sidebar.mousebuttonup(event)
        else: # usually marks the end of a brush stroke
            self.undo.update()
        self.brush.is_drawing = False

    def dropfile(self, event: pygame.Event) -> None:
        self.moveable.update_surf(pygame.image.load(event.file))

    def double_click(self, _: pygame.Event) -> None:
        self.undo.undo() # undo single-click drawn texture
        self.moveable.accept_text()
        self.brush.is_drawing = False

    def keydown(self, event: pygame.Event) -> None:
        if not self.moveable.has_text():
            self.keypresses.keydown(event)
        elif event.key == pygame.K_BACKSPACE:
            self.moveable.pop_char()
        elif event.key == pygame.K_RETURN:
            self.moveable.push_char("\n")

    def textinput(self, event: pygame.Event) -> None:
        self.moveable.push_char(event.text)

    def fingerdown(self, event: pygame.Event) -> None:
        pass

    def fingermotion(self, event: pygame.Event) -> None:
        pass

    def multigesture(self, event: pygame.Event) -> None:
        pass

    def fingerup(self, event: pygame.Event) -> None:
        pass


class WebEventHandler(EventHandler):
    """ handle web events (from pygbag) """
    FPS = 60 # browser limit
    def __init__(self, display: pygame.Surface):
        super().__init__(display)

        with open(f"{root}/logic/javascript.js", "r") as f:
            window.eval(f.read())
        
        # ignore default for .DROPFILE
        window.addEventListener("dragover", self.ignore_dragover)
        window.addEventListener("drop", self.handle_drop)

    def _is_image(self, item) -> bool:
        return item.kind == "file" and item.type.startswith("image/")
    def _count_imgs(self, event) -> int:
        """ return a count of image files in event """
        return sum(self._is_image(x) for x in event.dataTransfer.items)
    
    def ignore_dragover(self, event) -> None:
        """ for drop event to fire, prevent default drop """
        if self._count_imgs(event):
            event.preventDefault()
    def handle_drop(self, event) -> None:
        """ call dropfile for drag-and-drop image importing feature """
        files = [x.getAsFile() for x in event.dataTransfer.items if self._is_image(x)]
        if not files: return
        event.preventDefault()
        create_task(self.dropfile(files))

    async def dropfile(self, event_files: list) -> None:
        for f in event_files:
            try:
                img = bytes(await jsiter(window.resolvePromise(f.bytes())))
            except Exception as exc:
                window.alert(repr(exc))
            with open("photo.bin", "wb") as f:
                f.write(img) # passing in a buf raises RuntimeError, 
            # so using a filename instead
            self.moveable.update_surf(pygame.image.load("photo.bin"))

    def keydown(self, event):
        super().keydown(event)
        self.keypresses.emscripten_keydown(event)        


class TouchscreenEventHandler(WebEventHandler):
    """ handle web and touchscreen events (from pygbag) """
    def __init__(self, display):
        super().__init__(display)
        # overwrite the ui
        self.sidebar = Sidebar(display)
        self.sidebar.add_elms(*init_elms(self.display.height // 20))
        self.sidebar.init_bottom(self.display.height - self.display.height // 14, self.display.height // 48)
        # dict[finger_id, tuple[dx, dy]] from fingermotion
        self.fingers: dict[int, tuple[int, int] | None] = {}
        self.gestures = GestureHandler(self)

    def update(self):
        self.brush.incr_size()
        self.brush.draw_texture()
        self.brush.reset_real_display()
        # "ui" side
        self.ui_update()
        if self.brush.is_size_incr: # when not drawing
            self.brush.draw_preview()
        self.sidebar.draw()

    def fingerdown(self, event: pygame.Event):
        self.fingers[event.finger_id] = None
        self.brush.is_drawing = len(self.fingers) == 1 # dot (single click)
        # not when interacting with sidebar
        self.sidebar.all_fingers_up(event)
        if self.sidebar.clicked:
            self.brush.is_drawing = False
            self.sidebar.clear_clicked()
        self.sidebar.fingerdown(event)
        if len(self.fingers) == 4:
            self.gestures.fingerdown_4(event)

    def fingermotion(self, event):
        self.fingers[event.finger_id] = event.dx, event.dy
        if len(self.fingers) == 3:
            self.gestures.fingermotion_3(event)
        self.sidebar.fingermotion(event)

    def multigesture(self, event):
        if event.pinched == 0.0: return
        self.brush.is_drawing = False # no multi-finger drawing
        if event.num_fingers == 2: 
            self.gestures.multigesture_2(event)

    def fingerup(self, event):
        if (len(self.fingers) == 2) and not (self.brush.is_size_incr): # undo/redo
            self.gestures.fingerup_2(event)
        elif len(self.fingers) == 3:
            self.gestures.fingerup_3(event)
        self.fingers.pop(event.finger_id, None)

        # at least one finger needed
        if len(self.fingers) > 0: return
        self.brush.is_size_incr = 0
        if self.sidebar.slider.is_sliding:
            self.sidebar.set_elm_surf_by_id(Elm.ERASE, original=True) # non-erase
        if self.brush.is_drawing is False:
            self.sidebar.all_fingers_up(event)
        else:
            self.undo.update()
        self.brush.is_drawing = False
