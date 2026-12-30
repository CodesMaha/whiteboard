""" configure actions for keypresses """

from typing import TYPE_CHECKING
if TYPE_CHECKING: 
    from logic.event_handler import EventHandler, TouchscreenEventHandler

import pygame
from config import colour
from logic.elms_init import Elm

class KeypressHandler:
    """ handle actions for keydown events """
    def __init__(self, event_handler: 'EventHandler'):
        self.events = event_handler

    def _on_canvas_update(self) -> None:
        self.events.brush.set_reset_preview()

    def keydown(self, event: pygame.Event) -> None:
        mods = pygame.key.get_mods()
        if (
            mods & pygame.KMOD_CTRL 
            and mods & pygame.KMOD_SHIFT 
            and event.key == pygame.K_z
        ): # redo
            self.events.undo.redo()
            self._on_canvas_update()
        elif (
            mods & pygame.KMOD_CTRL
            and event.key == pygame.K_z
        ): # undo
            self.events.undo.undo()
            self._on_canvas_update()
        if event.key in (pygame.K_BACKSPACE, pygame.K_DELETE): # clear
            self.events.display.fill(colour["black"])
            self._on_canvas_update()
            # TODO: cleared not added to undo/redo stack (neither from sidebar)
        if event.key == pygame.K_e: # toggle erase
            self.events.brush.toggle_erase()
            self.events.sidebar.toggle_elm_surf_by_id(Elm.ERASE)

    def emscripten_keydown(self, event: pygame.Event) -> None:
        """ called with regular/native keydown in WebEventHandler """
        if event.key == pygame.K_F5: # refresh
            self.events.window.location.reload()

class GestureHandler:
    """ handle some equivalents to KeypressHandler but
    for mobile/touchscreen. exceptions can be handled graphically
    """
    def __init__(self, mobile_event_handler: 'TouchscreenEventHandler'):
        self.events = mobile_event_handler
        self.fingers: dict[int, tuple[int, int] | None] = self.events.fingers

    def _on_canvas_update(self) -> None:
        self.events.brush.set_reset_preview()

    def multigesture_2(self, event: pygame.Event) -> None:
        """ incr brush size """
        self.events.brush.is_size_incr = 2 * (event.pinched > 0) - 1

    def fingermotion_3(self, _: pygame.Event) -> None:
        """ clear canvas if swiping down """
        dy_positive = []
        for dxy in self.fingers.values():
            if dxy is None: return
            dy_positive.append(dxy[1] > 0)
        if all(dy_positive): 
            self.events.display.fill(colour["black"])
            self._on_canvas_update()

    def fingerdown_4(self, _: pygame.Event) -> None:
        """ toggle erase """
        self.events.brush.toggle_erase()
        self.events.sidebar.toggle_elm_surf_by_id(Elm.ERASE)

    def fingerup_2(self, _: pygame.Event) -> None:
        """ undo """
        self.events.undo.undo(); self._on_canvas_update()

    def fingerup_3(self, _: pygame.Event) -> None:
        """ redo """
        self.events.undo.redo(); self._on_canvas_update()
