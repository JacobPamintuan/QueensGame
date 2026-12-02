import pygame
import json


from board import Board
from validation import Validator
from gui import GUI
from solve import Solver
from deduce import Deducer
from update_maps import MapData

# Testing Internal_overlap: 287
# Testing row_col_overlap: 179, 203, 180, 269

MAPNUM = -3
ARCHIVE = True
COLOR_PALETTE = "VIBRANT"
# COLOR_PALETTE = "PASTEL"

MAPS_FILE_ORIGINAL = "data/maps.json"
MAPS_FILE_ARCHIVE = "data/archivedqueens.json"


def get_original_board_data(data, mapNum):
    
    key = f"map{mapNum}"

    
    if key not in data:
        raise ValueError(f"Map {mapNum} not found in {MAPS_FILE_ORIGINAL}.")

    mapData = data[key]
    
    return Board(mapData['name'], mapData['caseNumber'], mapData['colorGrid'])

def get_archive_board_data(data, mapNum: int):

    
    formatted_dict = {entry['id']: entry for entry in data}
    
    if mapNum <= 0:
        mapNum = max(formatted_dict.keys()) + mapNum
        print(f"Loading map: {mapNum}")

    if mapNum not in formatted_dict:
        raise ValueError(f"Map {mapNum} not found in the dataset.") 

    mapData = formatted_dict[mapNum]

    name = f"Map No {mapData['id']}"
    
    date = mapData.get('date', None)
    if date:
        name = f"Map {mapData['id']} - {mapData['date']}"

    size = len(mapData['grid'][0])
    region_map = mapData['regions']
    
    return Board(name, size, region_map)

def load_board(board_data: Board, gui: GUI):
    gui.update_window_size(board_data.size)


def get_puzzle_options(datasets):
    """List actual puzzle IDs from both datasets, without assuming contiguous IDs."""
    options = []
    for entry in sorted(datasets["archive"], key=lambda entry: entry["id"], reverse=True):
        label = f"Archive #{entry['id']}"
        if entry.get("date"):
            label += f" - {entry['date']}"
        options.append((("archive", entry["id"]), label))
    original_ids = sorted(int(key[3:]) for key in datasets["original"]
                          if key.startswith("map") and key[3:].isdigit())
    options.extend((("original", map_id), f"Original #{map_id}") for map_id in original_ids)
    return options


def get_puzzle_board(datasets, puzzle_key):
    source, map_id = puzzle_key
    loader = get_archive_board_data if source == "archive" else get_original_board_data
    return loader(datasets[source], map_id)


def main():
    datasets = {"original": MapData(False).data}
    if ARCHIVE:
        datasets["archive"] = MapData(True).data
    else:
        # Original mode skips the network refresh but still offers cached archives.
        with open(MAPS_FILE_ARCHIVE) as archive_file:
            datasets["archive"] = json.load(archive_file)

    puzzle_options = get_puzzle_options(datasets)
    map_id = MAPNUM
    if ARCHIVE and map_id <= 0:
        map_id += max(entry["id"] for entry in datasets["archive"])
    selected_puzzle = ("archive" if ARCHIVE else "original", map_id)
    if selected_puzzle not in dict(puzzle_options):
        selected_puzzle = puzzle_options[0][0]
    board_data = get_puzzle_board(datasets, selected_puzzle)
    validator = Validator()
    solver = Solver()
    deducer = Deducer()

    caption = f"Queen's Game: {board_data.name}"
    gui = GUI(caption, grid_size=board_data.size, cell_size=60,
              color_palette_name=COLOR_PALETTE, puzzle_options=puzzle_options,
              selected_puzzle=selected_puzzle)


    print(f"{board_data.name}")
    win = False
    running = True
    clock = pygame.time.Clock()
    while running:
        gui.draw(board_data, win)
        running, win = gui.handle_events(board_data, validator,solver,deducer, win)

        if gui.requested_puzzle is not None:
            selected_puzzle = gui.requested_puzzle
            board_data = get_puzzle_board(datasets, selected_puzzle)
            gui.set_puzzle(board_data, selected_puzzle)
            win = False
            print(board_data.name)

        clock.tick(60)
        if not running:
            break


    pygame.quit()

if __name__ == "__main__":
    main()
