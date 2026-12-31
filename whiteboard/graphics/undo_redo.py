""" linear stacks for undo/redo feature """

from typing import TYPE_CHECKING

import pygame
from collections import deque
from functools import partial
from config import undo_max

class UndoStack:
    """ linear stacks for undo/redo feature """
    def __init__(self, noui_display: pygame.Surface):
        self.display = noui_display
        self._redo_stack: deque[partial[None]] = deque(maxlen=undo_max)
        self._undo_stack = self._redo_stack.copy()
        # empty canvas should be idx 0
        self._undo_stack: list[partial[None]] = deque(maxlen=undo_max)
        self.current = partial(self.do, surf=self.display.copy())

    def do(self, surf: pygame.Surface) -> None:
        """ blit surf onto .display (create partial of this) """
        self.display.blit(surf, (0, 0))

    def update(self) -> None:
        """ store current noui_display state """
        if self._redo_stack: self._redo_stack.clear()
        self._undo_stack.append(self.current)

        self.current = partial(self.do, surf=self.display.copy())

    def undo(self) -> None:
        """ redo append current; blit from undo """
        if not self._undo_stack: return # IndexError
        self._redo_stack.append(self.current)
        self.current = self._undo_stack.pop()
        self.current()

    def redo(self) -> None:
        """ undo append current; blit from redo """
        if not self._redo_stack: return # IndexError
        self._undo_stack.append(self.current)
        self.current = self._redo_stack.pop()
        self.current()
