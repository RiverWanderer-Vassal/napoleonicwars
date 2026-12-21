# SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
"""Sizes, places and names shared by art.py and build.py (game file)."""

MAP_IMAGE = 'board.png'                 # 4317 x 3521: the map with the nine Headquarters Displays and the Control Chart
ABOUT_IMAGE = 'about.png'               # the box cover's top square (art.py): Vassal's About and the Dock icon
MAP_W, MAP_H = 4317, 3521
# the printed map inside its frame: duchies and sea zones (the tracks and boxes inside it are zones of their own)
MAP_FRAME = (540, 690, 3795, 2800)
CARD_W, CARD_H = 200, 280

# each nation's Headquarters Display on the map picture (2.1, 4.1): x0, y0, x1, y1
HQ = {'Britain': (573, 90, 1392, 460), 'Austria': (2352, 90, 3171, 462), 'Russia': (3277, 92, 4096, 462),
      'Denmark': (86, 912, 500, 1576), 'Spain': (86, 1818, 500, 2482), 'Sweden': (3830, 938, 4244, 1602),
      'Turkey': (3830, 1820, 4244, 2484), 'France': (684, 3020, 1503, 3397), 'Prussia': (2763, 3020, 3582, 3397)}
# where the HQ Display's flag is printed: a Prussian Consul goes here in a five-player game (4.2)
HQ_FLAG = {'Prussia': (2958, 3060)}

# the card table: piles and their labels
CARDS_TABLE = 'cards_table.png'
CARDS_TABLE_W, CARDS_TABLE_H = 760, 480
PILES = [('Discard Pile', 190, 210, 'Discards (face up, 5.1)'),
         ('Removed From Game', 570, 210, 'Removed from the game')]

# the Force Pool: one row a nation, one cell a kind of piece, every counter not in play stacked in its cell (2.2)
POOL_IMAGE = 'forcepool.png'
POOL_COLS = [('unit1', 'Infantry'), ('unit2', 'Cavalry'), ('unit4', 'Artillery'), ('leader', 'Leaders'),
             ('squadron', 'Squadrons'), ('flag', 'Flags'), ('marker', 'Markers')]
POOL_LABEL_W, POOL_CELL_W, POOL_ROW_H, POOL_TOP = 230, 170, 150, 70
# Squadrons (wide counters, up to four stacks) and Markers (the minors' "Draw One" is 167 wide) get wider cells
POOL_WIDTHS = [POOL_CELL_W] * 4 + [210, POOL_CELL_W, 260]
POOL_W = POOL_LABEL_W + sum(POOL_WIDTHS) + 20


def pool_x(col):
    """left edge of a Force Pool column"""
    return POOL_LABEL_W + sum(POOL_WIDTHS[:col])
POOL_H = POOL_TOP + POOL_ROW_H * 9 + 20

ICONS = {'icon_d6.png': 'die', 'icon_notes.png': 'notes', 'icon_pool.png': 'pool', 'icon_deck.png': 'deck',
         'icon_pieces.png': 'pieces', 'icon_charts.png': 'charts'}
for _n in ('France', 'Britain', 'Austria', 'Russia', 'Prussia'):
    ICONS[f'icon_hand_{_n}.png'] = 'hand ' + _n


def pool_cell(row, col):
    """centre of a Force Pool cell (row: nation index, col: index in POOL_COLS)"""
    return pool_x(col) + POOL_WIDTHS[col] // 2, POOL_TOP + POOL_ROW_H * row + POOL_ROW_H // 2
