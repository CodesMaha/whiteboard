""" define an element that can be moved """

import pygame

class Moveable:
    def __init__(self, display: pygame.Surface, surf: pygame.Surface | None):
        self.display = display
        self._surf = surf

    def update_surf(self, new: pygame.Surface | None) -> None:
        self._surf = new

    def is_active(self) -> bool:
        return self._surf is not None
    def is_inactive(self) -> bool:
        return self._surf is None
    def make_inactive(self) -> None:
        self._surf = None

    def show(self) -> None:
        if self.is_inactive(): return # nothing to blit
        self.display.blit(self._surf, pygame.mouse.get_pos())
