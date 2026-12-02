"""Exercise toolbar input without a desktop window or archive downloads."""

import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pygame

import main as app
from board import Board
from colors import colors
from deduce import Deducer
from gui import GUI
from main import get_puzzle_board, get_puzzle_options
from solve import Solver
from validation import Validator


class TestPuzzleMenus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.environment = patch.dict(os.environ, {"SDL_VIDEODRIVER": "dummy"})
        cls.environment.start()
        pygame.display.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()
        cls.environment.stop()

    def setUp(self):
        self.options = [(("archive", i), f"Archive #{i}") for i in range(30, 0, -1)]
        self.options.append((("original", 151), "Original #151"))
        self.gui = GUI("Test", 6, 60, "VIBRANT", self.options, ("archive", 30))
        self.board = Board("Test", 6, [[r] * 6 for r in range(6)])
        self.validator = Validator()
        self.solver = Solver()
        self.deducer = Deducer()
        pygame.event.clear()

    def handle(self, *events, win=False):
        for event in events:
            pygame.event.post(event)
        return self.gui.handle_events(self.board, self.validator, self.solver,
                                      self.deducer, win)

    def click(self, pos, button=1):
        return self.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                              pos=pos, button=button))

    def key(self, key):
        return pygame.event.Event(pygame.KEYDOWN, key=key)

    def test_palette_change_preserves_pieces_and_undo(self):
        self.board.place_queen(0, 0)
        self.board.place_marker(1, 2)
        self.gui.history.append((set(), set()))
        self.click(self.gui.palette_dropdown.rect.center)
        self.click(self.gui.palette_dropdown.menu_rect.topleft)
        self.assertEqual(self.gui.color_palette, colors["REGION_COLORS"]["PASTEL"])
        self.assertEqual(self.board.queens, {(0, 0)})
        self.assertEqual(self.board.markers, {(1, 2)})
        self.assertEqual(len(self.gui.history), 1)
        self.assertIsNone(self.gui.requested_puzzle)

    def test_puzzle_click_is_consumed_and_requests_a_fresh_board(self):
        self.click(self.gui.puzzle_dropdown.rect.center)
        menu = self.gui.puzzle_dropdown.menu_rect
        self.assertEqual(self.click((menu.x + 10, menu.y + 40), button=1), (True, False))
        self.assertEqual(self.gui.requested_puzzle, ("archive", 29))
        self.assertEqual(self.board.copy_pieces(), (set(), set()))
        self.assertEqual(self.gui.history, [])

    def test_switching_board_resets_history_drag_and_geometry(self):
        self.board.place_queen(0, 0)
        self.gui.history.append(self.board.copy_pieces())
        self.gui.drag = True
        self.gui.drag_place = True
        new_board = Board("Small puzzle", 4, [[r] * 4 for r in range(4)])
        self.gui.set_puzzle(new_board, ("original", 151))
        self.assertEqual(self.gui.GRID_SIZE, 4)
        self.assertEqual(self.gui.CELL_SIZE, 150)
        self.assertEqual(self.gui.history, [])
        self.assertFalse(self.gui.drag)
        self.assertFalse(self.gui.drag_place)
        self.assertIsNone(self.gui.requested_puzzle)
        self.assertEqual(self.gui.puzzle_dropdown.selected, ("original", 151))
        self.gui.draw(new_board, False)
        self.assertIn("Small puzzle", pygame.display.get_caption()[0])

    def test_scroll_and_keyboard_can_reach_last_puzzle(self):
        self.click(self.gui.puzzle_dropdown.rect.center)
        self.handle(pygame.event.Event(pygame.MOUSEWHEEL, y=-5, x=0))
        self.assertGreater(self.gui.puzzle_dropdown.scroll, 0)
        self.handle(self.key(pygame.K_END), self.key(pygame.K_RETURN))
        self.assertEqual(self.gui.requested_puzzle, ("original", 151))

    def test_selected_puzzle_is_visible_when_reopening_menu(self):
        self.gui.puzzle_dropdown.selected = ("original", 151)
        self.click(self.gui.puzzle_dropdown.rect.center)
        self.assertEqual(self.gui.puzzle_dropdown.scroll, len(self.options) - 8)

    def test_outside_click_closes_menu_without_editing_board(self):
        self.click(self.gui.palette_dropdown.rect.center)
        self.click((20, self.gui.TOOLBAR_HEIGHT + 400), button=2)
        self.assertFalse(self.gui.palette_dropdown.is_open)
        self.assertEqual(self.board.copy_pieces(), (set(), set()))
        self.assertEqual(self.gui.history, [])

    def test_escape_closes_menu_without_invoking_game_shortcuts(self):
        self.click(self.gui.puzzle_dropdown.rect.center)
        self.handle(self.key(pygame.K_s), self.key(pygame.K_ESCAPE))
        self.assertFalse(self.gui.puzzle_dropdown.is_open)
        self.assertEqual(self.board.copy_pieces(), (set(), set()))
        self.assertEqual(self.gui.history, [])

    def test_switch_between_dropdowns_with_one_click(self):
        self.click(self.gui.puzzle_dropdown.rect.center)
        self.click(self.gui.palette_dropdown.rect.center)
        self.assertFalse(self.gui.puzzle_dropdown.is_open)
        self.assertTrue(self.gui.palette_dropdown.is_open)

    def test_board_clicks_account_for_toolbar_and_undo_still_works(self):
        self.click((10, self.gui.TOOLBAR_HEIGHT + 10), button=3)
        self.assertEqual(self.board.queens, {(0, 0)})
        self.handle(self.key(pygame.K_u))
        self.assertEqual(self.board.queens, set())
        self.click((10, 10), button=2)
        self.assertEqual(self.board.copy_pieces(), (set(), set()))
        self.assertEqual(self.gui.history, [])

    def test_same_puzzle_selection_preserves_win_and_history(self):
        self.click(self.gui.puzzle_dropdown.rect.center)
        menu = self.gui.puzzle_dropdown.menu_rect
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(menu.x + 10, menu.y + 10), button=1)
        self.assertEqual(self.handle(event, win=True), (True, True))
        self.assertIsNone(self.gui.requested_puzzle)

    def test_menu_selection_and_rendering_after_resize(self):
        self.gui.update_window_size(7)
        self.gui.draw(Board("Seven", 7, [[r] * 7 for r in range(7)]), False)
        self.click((599, self.gui.TOOLBAR_HEIGHT + 10), button=2)
        self.assertEqual(self.board.copy_pieces(), (set(), set()))
        self.click(self.gui.puzzle_dropdown.rect.center)
        self.gui.draw(Board("Seven", 7, [[r] * 7 for r in range(7)]), False)

    def test_main_applies_puzzle_selection_and_preserves_palette(self):
        datasets = {
            "original": {"map151": {"name": "Bonus", "caseNumber": 4,
                                     "colorGrid": [[r] * 4 for r in range(4)]}},
            "archive": [{"id": 30, "grid": [[0] * 6 for _ in range(6)],
                         "regions": [[r] * 6 for r in range(6)]}],
        }
        calls = []
        real_handle = GUI.handle_events

        def handle(gui, board, validator, solver, deducer, win):
            pygame.event.clear()
            calls.append(board.name)
            if len(calls) == 1:
                board.place_queen(0, 0)
                gui.history.append(board.copy_pieces())
                events = [
                    pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                       pos=gui.palette_dropdown.rect.center),
                    pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                       pos=gui.palette_dropdown.menu_rect.topleft),
                    pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                       pos=gui.puzzle_dropdown.rect.center),
                    self.key(pygame.K_END), self.key(pygame.K_RETURN),
                ]
                for event in events:
                    pygame.event.post(event)
            else:
                self.assertEqual(board.name, "Bonus")
                self.assertEqual(board.copy_pieces(), (set(), set()))
                self.assertEqual(gui.history, [])
                self.assertEqual(gui.GRID_SIZE, 4)
                self.assertFalse(win)
                self.assertEqual(gui.color_palette, colors["REGION_COLORS"]["PASTEL"])
                pygame.event.post(self.key(pygame.K_q))
            return real_handle(gui, board, validator, solver, deducer, win)

        def map_data(is_archive):
            return SimpleNamespace(data=datasets["archive" if is_archive else "original"])

        with patch.object(app, "MapData", side_effect=map_data), \
                patch.object(app, "MAPNUM", 30), patch.object(app, "ARCHIVE", True), \
                patch.object(GUI, "handle_events", new=handle):
            app.main()
        self.assertEqual(calls, ["Map No 30", "Bonus"])


class TestPuzzleCatalog(unittest.TestCase):
    def setUp(self):
        self.datasets = {
            "original": {"map151": {"name": "Bonus", "caseNumber": 4,
                                     "colorGrid": [[r] * 4 for r in range(4)]}},
            "archive": [{"id": i, "date": "2025/03/26", "grid": [[0] * 6 for _ in range(6)],
                         "regions": [[r] * 6 for r in range(6)]} for i in (77, 330)],
        }

    def test_catalog_includes_sparse_ids_and_labels_sources(self):
        options = get_puzzle_options(self.datasets)
        self.assertEqual([value for value, _ in options],
                         [("archive", 330), ("archive", 77), ("original", 151)])
        self.assertIn("2025/03/26", options[0][1])
        self.assertEqual(options[-1][1], "Original #151")

    def test_loading_another_puzzle_creates_independent_board_state(self):
        first = get_puzzle_board(self.datasets, ("archive", 77))
        first.place_queen(0, 0)
        second = get_puzzle_board(self.datasets, ("archive", 77))
        original = get_puzzle_board(self.datasets, ("original", 151))
        self.assertEqual(second.copy_pieces(), (set(), set()))
        self.assertEqual(original.size, 4)


if __name__ == "__main__":
    unittest.main()
