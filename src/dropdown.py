"""Small, scrollable dropdown control for the Pygame toolbar."""

import pygame


class Dropdown:
    ROW_HEIGHT = 32
    VISIBLE_ROWS = 8

    def __init__(self, rect, options, selected, font):
        self.rect = pygame.Rect(rect)
        self.options = list(options)  # (value, label) pairs
        self.selected = selected
        self.font = font
        self.is_open = False
        self.scroll = 0
        self.highlighted = self._selected_index()

    def _selected_index(self):
        return next((i for i, (value, _) in enumerate(self.options)
                     if value == self.selected), 0)

    @property
    def menu_rect(self):
        return pygame.Rect(self.rect.x, self.rect.bottom + 4, self.rect.width,
                           min(self.VISIBLE_ROWS, len(self.options)) * self.ROW_HEIGHT)

    def _reveal_highlight(self):
        self.scroll = max(0, min(self.scroll, self.highlighted))
        self.scroll = max(self.scroll, self.highlighted - self.VISIBLE_ROWS + 1)
        self.scroll = min(self.scroll, max(0, len(self.options) - self.VISIBLE_ROWS))

    def _choose(self, index):
        value = self.options[index][0]
        self.selected = value
        self.is_open = False
        return True, value

    def handle_event(self, event):
        """Return (consumed, selected value); None means no selection."""
        if not self.options:
            return False, None
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                self.is_open = not self.is_open
                if self.is_open:
                    self.highlighted = self._selected_index()
                    self._reveal_highlight()
                return True, None
            if self.is_open:
                if self.menu_rect.collidepoint(event.pos):
                    if event.button in (4, 5):
                        self._scroll(-1 if event.button == 4 else 1)
                    elif event.button == 1:
                        index = self.scroll + (event.pos[1] - self.menu_rect.y) // self.ROW_HEIGHT
                        return self._choose(index)
                    return True, None
                self.is_open = False
                return True, None

        if not self.is_open:
            return False, None

        if event.type == pygame.MOUSEWHEEL:
            self._scroll(-event.y)
            return True, None
        if event.type == pygame.MOUSEMOTION:
            if self.menu_rect.collidepoint(event.pos):
                self.highlighted = self.scroll + (event.pos[1] - self.menu_rect.y) // self.ROW_HEIGHT
            return True, None
        if event.type == pygame.MOUSEBUTTONUP:
            return True, None
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.is_open = False
            elif event.key in (pygame.K_DOWN, pygame.K_UP):
                step = 1 if event.key == pygame.K_DOWN else -1
                self.highlighted = max(0, min(len(self.options) - 1, self.highlighted + step))
                self._reveal_highlight()
            elif event.key in (pygame.K_HOME, pygame.K_END):
                self.highlighted = 0 if event.key == pygame.K_HOME else len(self.options) - 1
                self._reveal_highlight()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self._choose(self.highlighted)
            return True, None
        return False, None

    def _scroll(self, amount):
        self.scroll = max(0, min(max(0, len(self.options) - self.VISIBLE_ROWS),
                                 self.scroll + amount))
        self.highlighted = max(self.scroll, min(self.highlighted,
                                               self.scroll + self.VISIBLE_ROWS - 1))

    def _text(self, screen, label, rect, color):
        text = self.font.render(label, True, color)
        old_clip = screen.get_clip()
        screen.set_clip(rect)
        screen.blit(text, (rect.x, rect.centery - text.get_height() // 2))
        screen.set_clip(old_clip)

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 255, 255), self.rect, border_radius=6)
        pygame.draw.rect(screen, (141, 153, 171), self.rect, 1, border_radius=6)
        label = next((label for value, label in self.options if value == self.selected), "Select puzzle")
        text_rect = pygame.Rect(self.rect.x + 10, self.rect.y,
                                self.rect.width - 40, self.rect.height)
        self._text(screen, label, text_rect, (28, 38, 54))
        x, y = self.rect.right - 16, self.rect.centery
        pygame.draw.polygon(screen, (69, 83, 105), [(x - 4, y - 2), (x + 4, y - 2), (x, y + 3)])
        if not self.is_open:
            return
        menu = self.menu_rect
        pygame.draw.rect(screen, (255, 255, 255), menu)
        for index in range(self.scroll, min(len(self.options), self.scroll + self.VISIBLE_ROWS)):
            row = pygame.Rect(menu.x, menu.y + (index - self.scroll) * self.ROW_HEIGHT,
                              menu.width, self.ROW_HEIGHT)
            if index == self.highlighted:
                pygame.draw.rect(screen, (224, 234, 250), row)
            self._text(screen, self.options[index][1], row.inflate(-20, 0), (28, 38, 54))
        pygame.draw.rect(screen, (141, 153, 171), menu, 1)
        if len(self.options) > self.VISIBLE_ROWS:
            height = max(16, menu.height * self.VISIBLE_ROWS // len(self.options))
            y = menu.y + (menu.height - height) * self.scroll // (len(self.options) - self.VISIBLE_ROWS)
            pygame.draw.rect(screen, (141, 153, 171), (menu.right - 5, y, 4, height), border_radius=2)
