"""Text rendering for Pygame builds with SDL_ttf or FreeType support."""

try:
    from pygame.font import Font, init
except ImportError:
    # Some source builds omit SDL_ttf. Use the same FreeType backend as
    # pygame.ftfont, without its dependency on the unavailable font module.
    from pygame import _freetype

    init = _freetype.init

    class Font:
        def __init__(self, path, size):
            self.font = _freetype.Font(path, size=size, resolution=49)

        def render(self, text, antialias, color):
            self.font.antialiased = antialias
            return self.font.render(text, color)[0]


def create_font(size):
    init()
    return Font(None, size)
