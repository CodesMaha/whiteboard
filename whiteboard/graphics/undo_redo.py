""" linear stacks for undo/redo feature """

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from whiteboard.graphics.brush import Brush

import pygame
from collections import deque
from functools import partial
from config import undo_max

class UndoStack:
    """ linear stacks for undo/redo feature """
    def __init__(self, brush: 'Brush'):
        self.brush, self.display = brush, brush.display
        self._redo_stack: deque[partial[None]] = deque(maxlen=undo_max)
        self._undo_stack = self._redo_stack.copy()
        # empty canvas should be idx 0
        self._undo_stack: list[partial[None]] = deque(maxlen=undo_max)
        self.current = partial(self.do, surf=self.display.copy())
        self.is_removing_sidebar = False
        """ remove sidebar from canvas before storing """

    def do(self, surf: pygame.Surface) -> None:
        """ blit surf onto .display (create partial of this) """
        self.display.blit(surf, (0, 0))

    def on_sidebar_hide(self) -> None:
        """ if sidebar.hide == True """
        self.is_removing_sidebar = False
    def on_sidebar_unhide(self, before_hide, rect_base) -> None:
        """ if sidebar.hide == False """
        self.is_removing_sidebar = True
        self.before_sidebar_hide = before_hide
        self.sidebar_base_rect = rect_base

    def mousebuttonup(self, _: pygame.Event) -> None:
        """ store canvas state """
        if self._redo_stack: self._redo_stack.clear()
        self._undo_stack.append(self.current)

        surf = self.brush._pre_preview
        if self.is_removing_sidebar:
            surf.blit(self.before_sidebar_hide, self.sidebar_base_rect)
        self.current = partial(self.do, surf=surf)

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
