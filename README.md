# Queens Game Solver

A Python/Pygame desktop app for playing and solving LinkedIn's Queens puzzles.
Play manually, step through logical deductions, or solve a board automatically.
Each solution has one queen per row, column, and colored region, with no queens
touching diagonally.

## Requirements

- Python 3 with `pip` and `venv` available.
- A desktop environment to display the Pygame window.
- Internet access to install dependencies and refresh the archive dataset.

The Python dependencies are listed in [`requirements.txt`](requirements.txt).

## Setup and run

Clone or download this repository, then open a terminal in its root directory
(the directory containing this README).

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python src/main.py
```

### Windows (PowerShell)

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe src/main.py
```

Use the **Puzzle** and **Color palette** dropdowns above the board to choose
what to play and how it looks. Press **S** to solve the current board.

Always run the app from the repository root: it loads puzzles using relative
paths such as `data/maps.json`.

For later runs on macOS/Linux, activate the environment with
`source venv/bin/activate`, then run `python src/main.py`. On Windows, run
`.\venv\Scripts\python.exe src/main.py` from the repository root.

## Choose a puzzle and palette

The **Puzzle** dropdown lists archive puzzles newest first, followed by the
original puzzles. Scroll with the mouse wheel or use **Up** and **Down**, then
press **Enter** to select. **Home** and **End** jump to the first and last
options. Press **Escape** or click outside to close the list.

Selecting a different puzzle starts a fresh board and clears undo history.
Use the **Color palette** dropdown to switch between Vibrant and Pastel
while keeping your moves and undo history.

To change the startup defaults, edit the settings near the top of
[`src/main.py`](src/main.py):

```python
MAPNUM = -3
ARCHIVE = True
COLOR_PALETTE = "VIBRANT"  # "VIBRANT" or "PASTEL"
```

- **Archive puzzles (`ARCHIVE = True`):** use a positive puzzle ID from
  `data/archivedqueens.json`. Use `0` for the highest available ID, `-1` for
  that ID minus one, and so on. The default `-3` selects the highest ID minus
  three.
- **Original puzzles (`ARCHIVE = False`):** set `MAPNUM` to a number from
  `data/maps.json`, such as `1` for `map1`.

If the configured puzzle is missing, the app opens the first puzzle in the
dropdown.

Archive mode checks for new puzzles at startup when the cached data is older
than today. A successful download updates `data/archivedqueens.json`. If the
download fails, the app uses the cached data. Set `ARCHIVE = False` to skip
the startup download and browse both datasets from the local files.

Thanks to the independent ArchivedQueens.com project for collecting past
LinkedIn Queens puzzles and sharing the data this app uses for its archive.
[Archive site](https://www.archivedqueens.com/) · [JSON feed](https://queensstorage.blob.core.windows.net/puzzles/linkedinPuzzles.json)

## Controls

Click the game window to give it keyboard focus.

| Input | Action |
| --- | --- |
| Left click | Toggle an X marker; clicking a queen replaces it with an X |
| Left click and drag | Paint or erase X markers |
| Right click | Place or remove a queen |
| Middle click | Place a queen and mark the cells it excludes |
| **D** | Apply one deduction step |
| **F** | Repeat deductions until no further progress is possible |
| **S** | Solve using deductions followed by brute force with optimal seed |
| **B** | Solve using standard brute force |
| **O** | Solve using brute force with optimal seed |
| **U** | Undo |
| **R** | Reset the board |
| **Q** / close window | Quit |

The grid turns green when the board is solved. Solver messages and timings
appear in the terminal. If solving reports an invalid board state, undo the
conflicting moves or press **R** to reset.

## Solving approaches

- **Deduction (D / F)** applies the puzzle rules to rule out cells and place
  forced queens. For example, if every candidate in a region rules out the same
  cell, the solver marks that cell with an X. **D** runs one pass and **F**
  repeats until the rules yield no more moves.
- **Brute force (B)** tries empty cells in board order as starting queen
  placements. Each placement rules out conflicting cells. If a branch reaches
  a dead end, the solver backtracks and tries another placement.
- **Brute force with optimal seed (O)** picks the region with the fewest empty
  cells, skipping regions that have none. It tries only those cells as starting
  placements (seeds), so there are fewer branches to explore at the start.
- **Combined solve (S)** runs full deduction first, then uses brute force with
  optimal seed if the board still needs solving. The search starts with the
  candidates that deduction left open.

## Run tests

After installing dependencies, run from the repository root:

```bash
python -m unittest discover -s tests -v
```

On Windows, replace `python` with `.\venv\Scripts\python.exe`.

The suite tests deduction plus brute force on the original puzzles and
deduction alone on archive puzzles. It also checks for archive updates when
loading, so a test run may download puzzles and modify
`data/archivedqueens.json`.

## Project layout

| Path | Purpose |
| --- | --- |
| `src/main.py` | App entry point and puzzle settings |
| `src/gui.py` | Pygame rendering and input handling |
| `src/dropdown.py` | Scrollable puzzle and palette dropdown controls |
| `src/fonts.py` | Text rendering with a FreeType fallback for source builds |
| `src/board.py` | Board state, queens, and X markers |
| `src/validation.py` | Rule checking and win detection |
| `src/deduce.py` | Logical deduction strategies |
| `src/solve.py` | Brute-force solvers |
| `src/update_maps.py` | Dataset loading and archive updates |
| `src/colors.py` | Board color palettes |
| `data/` | Original and cached archive puzzles |
| `tests/test_refactor.py` | Puzzle-based solver tests |

## Troubleshooting

- **`ModuleNotFoundError`:** install `requirements.txt` using the same Python
  environment used to launch the app. On macOS/Linux, activate `venv` first.
- **Data file not found:** change to the repository root before launching.
- **Startup stalls while checking the archive:** the current downloader has
  no request timeout. To avoid the request, set `ARCHIVE = False` and choose
  an original puzzle.
