""" initialize elements and 64x64 btns for the ui menu or sidebar. acts 
as a bridge between logic and graphics, almost 
"""

import pygame
from graphics import Button, Slider
from enum import IntEnum, auto
from os.path import isdir, exists
from glob import glob
from re import sub

class Elm(IntEnum):
    """ name elms for checks in order """
    HIDE = auto()
    CLEAR = auto()
    ERASE = auto() # toggle erase
    WHITE = auto()
    HUE = auto()

def get_dir() -> str:
    return "assets" if isdir("assets") else "whiteboard/assets"
def get_fns(dir: str) -> list[str]:
    return glob(f"{dir}/*.png")

def get_num(fn: str) -> int:
    return int(sub(r"\D", "", fn))
def resize_from_fn(fn: str, sidelength: int) -> pygame.Surface:
    return pygame.transform.scale(
        pygame.image.load(fn).convert_alpha(), (sidelength, sidelength)
    )

def init_elms(sidelength: int) -> list[Button | Slider]:
    """ resize square assets to sidelength and return btns + one slider """
    elms: list[Button | Slider] = []
    assets_dir = get_dir()
    idxes: set[int] = set()
    for fn in sorted(get_fns(assets_dir), key=get_num):
        idx = get_num(fn)
        if not idx: continue # only alpha instead of numeric
        if idx in idxes: continue # duplicate
        idxes.add(idx)
        # one-indexed id/fn, resized surf
        elms.append(Button(Elm(idx), resize_from_fn(fn, sidelength)))
        toggle_fn = f"{assets_dir}/{idx}_toggle.png" # Sidebar._toggleables
        if not exists(toggle_fn): continue
        elms[-1].init_surf_toggle(resize_from_fn(toggle_fn, sidelength))

    elms.append(Slider(Elm.HUE)) # slider at idx -1
    return elms
