""" define an element (including rewritable text) that can be moved """

import pygame
from config import colour

class TextRenderer:
    """ convenience class for text rendering """
    FONT_SIZE_INCR = 2
    def __init__(self):
        self._char_lst: list[str] = []
        """ list of single-character strings """
        self.surf: pygame.Surface | None = None
        """ text surface that can actually get blit """
        self.is_size_incr = 0
        """ 0 False; 1 True; -1 decr for self.size """

    @property
    def font_size(self) -> int:
        return self._size
    @font_size.setter
    def font_size(self, new: int) -> None:
        self._size = new
        self._update_font()

    @property
    def text(self) -> str | None:
        """ joined text from _char_lst """
        return self._text
    @text.setter
    def text(self, new: str | None) -> None:
        self._text = new
        if self.text is None:
            self.surf = None
            self.reset_chars()
        else:
            self._update_surf()

    def reset_chars(self) -> None:
        self._char_lst = []

    def push_char(self, char: str) -> None:
        """ has to be a single character (for joining) """
        self._char_lst.append(char)
        self.text = "".join(self._char_lst)
    def pop_char(self) -> None:
        # TODO: detect calls when keys are held down
        if not self._char_lst: return
        self._char_lst.pop()
        self.text = "".join(self._char_lst)

    def incr_size(self, incr: int = 0) -> None:
        """ incr font size by TextRenderer.SIZE_INCR according
        to self.is_size_incr
        """
        if not self.is_size_incr:
            return

        incr = incr or TextRenderer.FONT_SIZE_INCR
        self.font_size += self.is_size_incr * (incr or TextRenderer.FONT_SIZE_INCR)
        self._update_surf()

    def _update_font(self) -> None:
        self.font = pygame.font.SysFont(None, self.font_size)

    def _update_surf(self) -> None:    
        self.surf = self.font.render(
            self.text, True, colour["white"]
        )


class Moveable(TextRenderer):
    DEFAULT_FONT_SIZE = 16

    def __init__(
        self, display: pygame.Surface, 
        surf: pygame.Surface | None = None
    ):
        super().__init__()
        pygame.key.stop_text_input()

        self.display = display
        self.surf = surf

        self._text = None
        self.font_size = Moveable.DEFAULT_FONT_SIZE

    def update_surf(self, new: pygame.Surface) -> None:
        self.surf = new
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
    def accept_text(self) -> None:
        self.text = ""
        pygame.key.start_text_input()
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_IBEAM)

    def has_text(self) -> bool:
        return self.text is not None
    def is_active(self) -> bool:
        return self.surf is not None or self.text is not None
    def is_inactive(self) -> bool:
        return self.surf is None and self.text is None
    def make_inactive(self) -> None:
        if self.has_text(): 
            pygame.key.stop_text_input()
        self.text = None
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

    def show(self) -> None:
        if self.is_inactive(): return # nothing to blit
        self.display.blit(self.surf, pygame.mouse.get_pos())
