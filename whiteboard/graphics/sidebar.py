""" ui menu for actions that are either not possible through 
key_gesture or are graphical equivalents to key_gesture. most
important for mobile or touchscreen input 
"""

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from whiteboard.logic.elms_init import Elm

import pygame

from config import colour, slider_sv
from colorsys import hsv_to_rgb

def get_gradient(w: int, h: int, *, top2bottom: bool = True) -> pygame.Surface:
    """ turn 1-by-6 (or 6-by-1) surface with 6 hues into target size """
    ar = pygame.Vector2((0, 1) if top2bottom else (1, 0))
    gradient = pygame.surface.Surface((1, 6) if top2bottom else (6, 1))
    for i in range(6):
        pygame.draw.line(gradient, pygame.Vector3( # six colours
            hsv_to_rgb(i/6, slider_sv["s"], slider_sv["v"])) * 255, 
            ar * i, ar * i # only one px
        )
    return pygame.transform.smoothscale(gradient, (w, h))


class Slider:
    """ slider with knob for hue adjustment """
    def __init__(self, id: 'Elm'):
        self.id = id
        self.rect = pygame.Rect(0, 0, 0, 0) # for behind knob
        self.is_sliding = False
        """ upon mousebuttondown, not mousemotion. """

    def init_right(self, width: int, y_gap: int) -> None:
        """ init slider on right-hand side, with a y_gap from bottom"""
        self.on_right = True
        self.surf = get_gradient(
            width, self.display.height - self.rect.y - y_gap
        ); self.rect.size = self.surf.size
        self.knob = pygame.surface.Surface((width, width // 3))
        self.knob.fill(colour["white"])
        self.rect_knob = pygame.Rect(self.rect.x, self.rect.y, *self.knob.size) 
        # decide the extremes of slider knob movement
        self.high = self.display.height - y_gap; self.low = self.rect.y
        self.y_gap = y_gap

    def init_bottom(self, height: int, x_gap: int) -> None:
        """ init slider on bottom, with an x_gap from right """
        self.on_right = False
        self.surf = get_gradient(
            self.display.width - self.rect.x - x_gap, height, top2bottom=False
        ); self.rect.size = self.surf.size
        self.knob = pygame.surface.Surface((height // 2, height))
        self.knob.fill(colour["white"])
        self.rect_knob = pygame.Rect(self.rect.x, self.rect.y, *self.knob.size)
        # won't change unless VIDEORESIZE
        self.high = self.display.width - x_gap; self.low = self.rect.x 
        self.x_gap = x_gap

    def get_rgb(self) -> tuple[int, int, int]:
        if self.on_right:
            hue = self.rect_knob.centery - self.low - self.y_gap
        else: hue = self.rect_knob.centerx - self.low - self.x_gap
        rgb = hsv_to_rgb(hue / (self.high - self.low), slider_sv["s"], slider_sv["v"])
        return tuple(int(min(max(x * 255, 0), 255)) for x in rgb)

    def _check(self, val: int) -> bool:
        """ check whether or not a value is inside the extremes """
        return self.low <= val <= self.high

    def collidepoint(self, p: tuple[int, int]) -> bool:
        if not self.rect_knob.collidepoint(p): return False
        return (self.on_right and self._check(p[1])) or (self._check(p[0]))

    def move_knob(self, p: tuple[int, int]) -> None:
        """ move knob to x, y if inside extremes """
        if self.on_right:
            self.rect_knob.centery = p[1]
            self.rect_knob.y = max(min(
                self.rect_knob.y, self.high - self.rect_knob.h
            ), self.low)
        else:
            self.rect_knob.centerx = p[0]
            self.rect_knob.x = max(min(
                self.rect_knob.x, self.high - self.rect_knob.w
            ), self.low)

    def set_display(self, display: pygame.Surface) -> None:
        self.display = display
    def draw(self) -> None:
        self.display.blit(self.surf, self.rect)
        self.display.blit(self.knob, self.rect_knob)

class Button:
    """ btn elm used in Sidebar before Slider """
    def __init__(self, id: 'Elm', surf: pygame.Surface):
        self.id, self.surf = id, surf
        self.rect = surf.get_rect()

    def collidepoint(self, p: tuple[int, int]) -> bool:
        return self.rect.collidepoint(p)

    def set_display(self, display: pygame.Surface) -> None:
        self.display = display
    def draw(self) -> None:
        self.display.blit(self.surf, self.rect)

    def init_surf_toggle(self, surf2: pygame.Surface) -> None:
        """ init other surf for toggle_surf """
        self.original = self.surf; self.other = surf2
        self.is_using_original = True
    def toggle_surf(self) -> None:
        self.is_using_original = not self.is_using_original
        self.surf = self.original if self.is_using_original else self.other
    def set_surf(self, *, original: bool) -> None:
        if (original) and (not self.is_using_original):
            self.surf = self.original
            self.is_using_original = True
        elif (not original) and (self.is_using_original):
            self.surf = self.other
            self.is_using_original = True


# TODO: allow multiple sliders at -1, -2, and so on
class Sidebar:
    """ show btn idx 0, btns inbetween, slider idx -1 """
    def __init__(self, display: pygame.Surface):
        self.display = display 
        self.elms: list[Button | Slider] = []
        self.elms_lookup: dict['Elm', Button | Slider] = {}
        self.clicked: tuple['Elm', ...] = ()
        """ iter over with conditions then clear or = () on update """
        self.hide = True; self.before_hide = self.display.copy()

    def get_finger_p(self, event: pygame.Event) -> tuple[float, float]:
        return self.display.width * event.x, self.display.height * event.y

    def toggle_hide(self) -> None:
        """ hide (or show) all elms, where idx 0 is still drawn """
        self.hide = not self.hide
        if not self.hide: 
            self.before_hide = self.display.subsurface(self.rect_base).copy()
        else:
            self.display.blit(self.before_hide, self.rect_base)
            # self.slider.is_sliding = False if allowing multi-finger

    def add_elm(self, elm: Button | Slider) -> None:
        elm.set_display(self.display)
        self.elms.append(elm); self.elms_lookup[elm.id] = elm
        if isinstance(self.elms[-1], Slider):
            self.slider = self.elms[-1]
    def add_elms(self, *elms: Button | Slider) -> None:
        for elm in elms: self.add_elm(elm)
    def make_btn(self, id: 'Elm', surf: pygame.Surface):
        self.add_elm(Button(id, surf))

    def get_elm_by_id(self, id: 'Elm') -> Button | Slider:
        return self.elms_lookup[id]
    def toggle_elm_surf_by_id(self, id: 'Elm') -> None:
        self.elms_lookup[id].toggle_surf()
    def set_elm_surf_by_id(self, id: 'Elm', *, original: bool) -> None:
        self.elms_lookup[id].set_surf(original=original)

    def init_right(self, x: int, y_gap: int) -> None:
        """ set all elms on the right with gap inbetween """
        self.base = pygame.surface.Surface(
            (self.display.width - x, self.display.height)
        ); self.base.fill(colour["gray"])
        self.rect_base = pygame.Rect(x, 0, *self.base.size)

        for i, elm in enumerate(self.elms):
            elm.rect.x = x + (self.rect_base.w - elm.rect.w) // 2
            elm.rect.y = i * ((elm.rect.h or self.elms[-2].rect.h) + y_gap)
        elm.rect.x = x; elm.init_right(self.display.width - x, y_gap)

    def init_bottom(self, y: int, x_gap: int) -> None:
        """ set all elms on btm with gap inbetween """
        self.base = pygame.surface.Surface(
            (self.display.width, self.display.height - y)
        ); self.base.fill(colour["gray"])
        self.rect_base = pygame.Rect(0, y, *self.base.size)
        
        for i, elm in enumerate(self.elms):
            elm.rect.y = y + (self.rect_base.h - elm.rect.h) // 2
            elm.rect.x = i * ((elm.rect.w or self.elms[-2].rect.w) + x_gap)
        elm.rect.y = y; elm.init_bottom(self.display.height - y, x_gap)

    def draw(self) -> None:
        if self.hide:
            self.elms[0].draw(); return
        self.display.blit(self.base, self.rect_base)
        for elm in self.elms: elm.draw()

    def clear_clicked(self) -> None:
        self.clicked = ()

    def mousebuttondown(self, event: pygame.Event) -> None:
        if self.hide: return
        self.slider.is_sliding = self.slider.collidepoint(event.pos)

    def mousebuttonup(self, event: pygame.Event) -> None:
        if event.button in {4, 5}: return # not when scrolling
        if (self.hide) and (self.elms[0].collidepoint(event.pos)):
            self.clicked = (self.elms[0].id,)
        elif self.hide: return # dont detect hidden elms
        if self.slider.is_sliding: # not the first one after sliding
            self.slider.is_sliding = False; return

        self.clicked = tuple(
            elm.id for elm in self.elms 
            if elm.collidepoint(event.pos)
        )

    def mousemotion(self, event: pygame.Event) -> None:
        if not self.slider.is_sliding: return
        self.clicked = self.clicked or (self.slider.id,)
        self.slider.move_knob(event.pos)

    def fingerdown(self, event: pygame.Event) -> None:
        if self.hide: return
        self.slider.is_sliding = self.slider.collidepoint(self.get_finger_p(event))

    def all_fingers_up(self, event: pygame.Event) -> None:
        """ trigger \"custom\" event when TouchscreenEventHandler_instance.fingers
        is empty, i.e., its len == 0. basically, only allow one finger click at a time
        """
        if (self.hide) and (self.elms[0].collidepoint(self.get_finger_p(event))):
            self.clicked = (self.elms[0].id,)
        elif self.hide: return
        if self.slider.is_sliding:
            self.slider.is_sliding = False; return

        self.clicked = tuple(
            elm.id for elm in self.elms 
            if elm.collidepoint(self.get_finger_p(event))
        )

    def fingermotion(self, event: pygame.Event) -> None:
        if not self.slider.is_sliding: return
        self.clicked = self.clicked or (self.slider.id,)
        self.slider.move_knob(self.get_finger_p(event))
