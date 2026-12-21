#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
"""Generate The Napoleonic Wars module: art, buildFile.xml, moduledata, help, custom code, and the .vmod.

Usage: build.py <out dir>. This file is the module (game file): edit it and rebuild, never hand-edit buildFile.xml.
Data: src/data/map.json (165 duchies, 15 sea zones, ports and connections), board.json (the tracks and boxes of the
map picture), nations.json (Headquarters Displays: limits, set-up), leaders.json, cards.json (110 cards),
src/catalog.py (every piece).
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import art
import bevel  # noqa: E402
import catalog as K  # noqa: E402
import layout as L  # noqa: E402
import vmod as V  # noqa: E402
from seq import add_piece, enc, ks, layer, marker, report  # noqa: E402
import seq as S  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out')
CFG = json.load(open(os.path.join(ROOT, 'module.json'), encoding='utf-8'))
NAME, VERSION, PKG = CFG['name'], CFG['version'], CFG['package']
WORK = os.path.join(OUT, 'work')
IMG = os.path.join(WORK, 'images')
shutil.rmtree(WORK, ignore_errors=True)
os.makedirs(IMG)
DATA = os.path.join(HERE, 'data')
# The publisher's material (GMT art, rule books, card text) is never in this repo: build.sh fetches it from the
# private repo RiverWanderer-Vassal/art-gmt (napoleonic-wars/art) and sets ART_DIR. Without it (GitHub builds),
# stand-ins: plain pictures of the same size, cards without text.
ART_DIR = os.environ.get('ART_DIR') or None
if ART_DIR and not os.path.isdir(ART_DIR):
    ART_DIR = None


def load(n):
    return json.load(open(os.path.join(DATA, n), encoding='utf-8'))


MAP = load('map.json')
BOARD = load('board.json')
CARDS = load('cards.json')
NATIONS = K.NATIONS['nations']
DUCHY = {d['name']: d for d in MAP['duchies']}
SEA = {s['name']: s for s in MAP['seas']}
_text = os.path.join(ART_DIR, 'cards-text.json') if ART_DIR else None
CARD_TEXT = json.load(open(_text, encoding='utf-8')) if _text and os.path.isfile(_text) else {}


def check_map_data():
    """The map as data must agree with itself and the rules: fail the build if not."""
    assert len(SEA) == 15, 'rule 3 (Zone): 15 sea zones'
    assert len(MAP['duchies']) == len(DUCHY), 'a duchy named twice'
    for c in MAP['connections']:
        assert c['a'] in DUCHY and c['b'] in DUCHY and c['a'] != c['b'], f'connection {c}'
        assert c['type'] in ('normal', 'rough', 'pass', 'strait', 'marsh'), f'connection type {c}'
    pairs = [tuple(sorted((c['a'], c['b']))) for c in MAP['connections']]
    assert len(set(pairs)) == len(pairs), 'a connection listed twice'
    linked = {n for p in pairs for n in p}
    for d in MAP['duchies']:
        assert d['name'] in linked or d.get('port', []), f"{d['name']} is cut off"
        assert set(d.get('port', [])) <= set(SEA), f"{d['name']} port {d.get('port', [])}"
        assert d['nation'] in K.ORDER, d
    for a, b in MAP['sea_adjacent']:
        assert a in SEA and b in SEA
    for n, d in NATIONS.items():   # the Key Control Track's 1805 places match the Key duchies on the map (4.2)
        keys = sum(1 for x in MAP['duchies'] if x['key'] and (x['nation'] == n))
        assert keys == d['keys'], f'{n}: {keys} key duchies, {d["keys"]} on the Key Control Track'
    assert [c['n'] for c in CARDS] == list(range(1, 111)), 'rule 2.1: 110 cards'


check_map_data()
MAIN, TABLE, POOL = 'Europe', 'Cards', 'Force Pool'
KEY_FLIP, KEY_DEL = 70, 68          # Ctrl+F flip, Ctrl+D remove

_missing = art.main(IMG, ART_DIR, VERSION)
print(f'art: {len(_missing)} stand-ins' + (' (no ART_DIR: GitHub build)' if not ART_DIR else f': {", ".join(_missing[:5])}'))
# bevelled counters (core-rules "Art and files"; Mark, 2026-12-21: "bevelled counters will look better in games with
# cardboard counters"): every counter picture, both sides, in the build's copies only; cards, map and charts are not
_COUNTER_PICS = sorted({f for p in K.pieces() for f in p['pics']})
print(f"bevel: {len(bevel.bevel_images(IMG, [f for f in _COUNTER_PICS if os.path.exists(os.path.join(IMG, f))]))} counter pictures")

# ------------------------------------------------------------------ pieces
_gpid = [0]


def gpid():
    _gpid[0] += 1
    return str(_gpid[0])


def delete_trait():
    return ('delete;' + enc(['Remove', ks(KEY_DEL), ''], ';'), '')


CATALOG = {p['name']: p for p in K.pieces()}
_defs = {}


def piece(name, side=1):
    """(piece text, w, h) for a piece of the catalogue, showing its side'th picture (1: front)."""
    if (name, side) in _defs:
        return _defs[(name, side)]
    p = CATALOG[name]
    traits = [report([KEY_DEL], '$PlayerSide$ removes $oldPieceName$ from the game', 'Report removal')]
    if len(p['pics']) > 1:
        traits.insert(0, report([KEY_FLIP], '$PlayerSide$ flips $oldPieceName$ to $newPieceName$', 'Report flip'))
    traits.append(delete_trait())
    if len(p['pics']) > 1:
        levels = ['+' + lv if lv else '' for lv in p['levels']]
        traits.append(layer('Side', p['pics'], levels, flip_cmd='Flip', flip_key=KEY_FLIP, start=side))
    props = {'Kind': p['kind'], 'Nation': p['nation']}
    if p['kind'] == 'unit':
        props['Units'] = p['size']
    if p['kind'] == 'leader':
        props.update(Battle=p['leader']['battle'], Command=p['leader']['command'])
    if p['kind'] in ('flag', 'keys', 'consul', 'resource', 'cp', 'draw', 'peace'):
        props['Layer'] = 'Marker'      # under the units (LayeredPieceCollection)
    traits.append(marker(props))
    w, h = K.size(p)
    image = '' if len(p['pics']) > 1 else p['pics'][0]
    _defs[(name, side)] = (add_piece(traits, name, image, gpid()), w, h)
    return _defs[(name, side)]


def card_mask():
    """Cards are hidden from everyone but their holder (Vassal's deck masks a drawn card for its drawer)."""
    t = [ks(KEY_FLIP), 'cback.JPG', 'Reveal or hide', 'G', 'Card', 'player:', 'Peek', '', 'false', '', '']
    return ('obs;' + enc(t, ';'), enc(['null', ''], ';'))


def card_title(c):
    return f"{c['n']} {c['title']}"


def card_piece(c):
    title = card_title(c)
    props = {'Kind': 'card', 'Number': c['n'], 'CP': c['cp'], 'Colour': c['colour'], 'CardType': c.get('type', 'event')}
    traits = [card_mask(), marker(props)]
    return title, add_piece(traits, title, c['image'], gpid())


# ------------------------------------------------------------------ the main map's zones
BOX_NAME = {n: f'Movement Track: {n}' for n in K.ORDER}
BOX_NAME.update({'InactiveEvents': 'Inactive Events', 'ActiveEvents': 'Active Events'})
REGROUP = {'Fr': 'France', 'Br': 'Britain', 'Au': 'Austria', 'Ru': 'Russia', 'Pr': 'Prussia', 'Tu': 'Turkey',
           'Sp': 'Spain', 'Sw': 'Sweden', 'De': 'Denmark'}
FREE = ('Holding Box', 'Offboard Fleets', 'Events')     # boxes that hold many pieces: placed where dropped
UNALIGNED_ROWS = ['French', 'Prussian', 'Russian', 'Austrian', 'British']


def path_of(pts):
    return ';'.join(f'{x},{y}' for x, y in pts)


def main_zones():
    zones = []
    for b in BOARD['boxes']:
        n = b['name']
        if 'Proxy Deck' in n:
            continue    # a deck sits there (the minor's proxy hand)
        name = BOX_NAME.get(n, n)
        if n.startswith('Regroup '):
            name = f'Regroup Box: {REGROUP[n[8:]]}'
        if n == 'Unaligned':
            ys = [2407, 2482, 2557, 2632, 2707]
            zones.append((name, path_of(b['path']), [[f'Unaligned ({r} row)', b['x'], y] for r, y in zip(UNALIGNED_ROWS, ys)], None))
            continue
        if any(f in name for f in FREE):
            zones.append((name, path_of(b['path']), [], None))
            continue
        zones.append((name, path_of(b['path']), [[name, b['x'], b['y']]], None))
    for n, (x0, y0, x1, y1) in L.HQ.items():
        zones.append((f'{n} Headquarters Display', V.rect(x0, y0, x1, y1), [], None))
    # every duchy and sea zone, last, over the printed map (Vassal takes the first zone holding a point)
    zones.append(('Europe', V.rect(*L.MAP_FRAME), [[d['name'], d['x'], d['y']] for d in MAP['duchies']]
                  + [[s['name'], s['x'], s['y']] for s in MAP['seas']], None))
    return zones


ZONES = main_zones()
POINT = {}
for _, _, regs, _ in ZONES:
    for n, x, y in regs:
        POINT[n] = (x, y)

# ------------------------------------------------------------------ scenarios (src/data/scenarios.json)
# Every counter starts in the Force Pool; a new game's Set-up window (java Setup) moves the chosen scenario's pieces
# out of it, by the lines written here to scenarios/<key>.txt:
#   L|text                         a line for the log
#   V|property|value               a global property
#   P|players|place|x|y|piece|side a piece from the Force Pool to a place on the map (players: "" or the counts it is for)
#   D|players|hand|count           cards dealt from the Draw Pile to a Power's hand window or a minor's deck
#   A|card                         a card from the Draw Pile face up in the Active Events box
SCEN = load('scenarios.json')['scenarios']
UNIT = {'inf': 'infantry (1 Unit)', 'cav': 'cavalry (2 Units)', 'art': 'artillery (4 Units)'}
UNALIGNED_PLACE = {'Prussia': 'Unaligned (Prussian row)', 'Turkey': 'Unaligned (Austrian row)'}
for n, pts in BOARD['void'].items():
    for i, pt in enumerate(pts):
        POINT[f'{n} Reserve {i + 1} Void'] = tuple(pt)
POINT['Prussian HQ flag'] = L.HQ_FLAG['Prussia']
for _b in BOARD['boxes']:   # boxes without places of their own (Active Events...): their centre
    POINT.setdefault(BOX_NAME.get(_b['name'], _b['name']), (_b['x'], _b['y']))
for n in K.ORDER:
    POINT[f'Regroup Box: {n}'] = POINT[f'Regroup Box: {n}']
# 1805 resources: one Resource per player, on one of the Powers that player commands (4.2); the player may move it
RESOURCE_SEATS = {5: K.POWERS, 4: ['France', 'Britain', 'Austria', 'Russia'], 3: ['France', 'Britain', 'Russia'],
                  2: ['France', 'Britain']}
FLAG_BACK = {}   # a French Flag is backed by the duchy's own nation where it can be (rules 7, Flags)


def scenario_lines(sc):
    out, used = [], {}

    def put(place, name, side=1, players=''):
        assert place in POINT, f"{sc['key']}: no place {place}"
        x0, y0 = POINT[place]
        used[name] = used.get(name, 0) + 1
        out.append(f'P|{players}|{place}|{x0}|{y0}|{name}|{side}')

    out.append(f"L|Scenario: {sc['title']}.")
    out.append(f"V|Scenario|{sc['key']}")
    out.append(f"V|Turn|{sc['turn']}")
    setup = sc.get('setup')
    if sc.get('units') == 'hq':
        setup = {n: NATIONS[n]['setup'] for n in K.ORDER}
    for n, places in setup.items():
        adj = K.ADJ[n]
        for place, items in places.items():
            where = f'Regroup Box: {n}' if place == 'Regroup' else place
            assert where in DUCHY or where in SEA or where.startswith('Regroup'), f"{sc['key']} {n}: {place}"
            for it in items:
                if it in UNIT:
                    put(where, f'{adj} {UNIT[it]}')
                elif it in ('sq', 'sqb'):
                    # a Squadron in a duchy is in its Port, back side up (2.2); "with Build marker" on the HQ Display
                    put(where, f'{adj} squadron', 2 if where in DUCHY else 1)
                    if it == 'sqb':
                        out.append(f"P||{where}|{POINT[where][0]}|{POINT[where][1]}|Naval Build|1")
                else:
                    assert CATALOG[it]['kind'] == 'leader' and CATALOG[it]['nation'] == n, (sc['key'], it)
                    put(where, it)
    keys = {n: NATIONS[n]['keys'] for n in K.ORDER} if sc['keys'] == 'hq' else sc['keys']
    for n, k in keys.items():
        assert 0 <= k <= 20, f'{sc["key"]}: {n} Keys {k} off the Key Control Track (0-20)'
        put(f'Key {k}', f'{K.ADJ[n]} Keys')
    if sc['key'] == '1812':
        # 1812 rule 5 (Playbook 3): victory subtracts 34 for the Imperials and 19 for the Coalition
        imp = sum(keys[n] for n in ('France', 'Austria', 'Prussia', 'Denmark'))
        coa = sum(keys[n] for n in ('Britain', 'Russia', 'Spain', 'Sweden'))
        assert (imp, coa) == (34, 19), ('1812 camp Keys', imp, coa)
    for camp, names in sc['camps'].items():
        for nm in names:
            put(camp, nm)
    for place, nm in sc.get('consuls', {}).items():
        put(place, nm)
    if sc['key'] == '1805':
        # the Prussian Consul: on its Headquarters Display with five players, Unaligned with four or fewer (4.2)
        put('Prussian HQ flag', 'Prussian Consul', players='5')
        used['Prussian Consul'] -= 1
        put('Unaligned (Prussian row)', 'Prussian Consul', players='2,3,4')
        for count, seats in RESOURCE_SEATS.items():
            for n in seats:
                put('Resource 1', f'{K.ADJ[n]} Resource', players=str(count))
                used[f'{K.ADJ[n]} Resource'] -= 1
    else:
        for n in sc['resources']:
            put('Resource 1', f'{K.ADJ[n]} Resource')
    put(f"Turn {sc['turn']} ({ {1: '1805-06', 2: '1807-08', 3: '1809-10', 4: '1811-12', 5: '1813-14', 6: '1815'}[sc['turn']] })", 'Turn')
    put(f"Movement Track: {sc['impulse']}", 'Impulse')
    put('Key 1', 'Impulse Round')
    # Flags: a Flag of the nation on each Reserve's Void box (4.1); France's on the French side of Austrian Flags
    voids = [(n, i + 1) for n, pts in BOARD['void'].items() for i in range(len(pts))] if sc['void'] == 'all' else [tuple(v) for v in sc['void']]
    for n, i in voids:
        put(f'{n} Reserve {i} Void', 'Austrian Flag' if n == 'France' else f'{K.ADJ[n]} Flag', 2 if n == 'France' else 1)
    for n, places in sc.get('flags', {}).items():
        for place in places:
            owner = DUCHY[place]['nation']
            if n == 'France':   # the French side of a Flag of the duchy's own nation (rules 7)
                back = owner if owner in K.FLAGS and used.get(f'{K.ADJ[owner]} Flag', 0) < K.FLAGS[owner][2] else 'Austria'
                put(place, f'{K.ADJ[back]} Flag', 2)
            else:
                put(place, f'{K.ADJ[n]} Flag')
    for c in sc.get('active', []):
        out.append(f'A|{c}')
    for n, k in sc['hands'].items():
        out.append(f"D||{n} hand|{k}")
    for note in sc.get('notes', []):
        out.append(f'L|{note}')
    for name, k in used.items():
        assert k <= CATALOG[name]['count'], f"{sc['key']}: {k} x {name}, {CATALOG[name]['count']} counters"
    return out


SCENARIO_FILES = {sc['key']: scenario_lines(sc) for sc in SCEN}
# every counter starts in the Force Pool, by nation and kind (2.2); the scenario's Set-up takes its pieces out
POOL_AT = {}     # region name -> [(piece name, count)]
POOL_POINT = {}
for r, n in enumerate(K.ORDER):
    for c, (key, title) in enumerate(L.POOL_COLS):
        reg = f'{n} pool: {title}'
        POOL_POINT[reg] = L.pool_cell(r, c)
        POOL_AT[reg] = []
for p in K.pieces():
    if not p['nation']:
        continue
    col = {'unit': 'Infantry' if p.get('size') == '1' else 'Cavalry' if p.get('size') == '2' else 'Artillery',
           'leader': 'Leaders', 'squadron': 'Squadrons', 'flag': 'Flags'}.get(p['kind'], 'Markers')
    POOL_AT[f"{p['nation']} pool: {col}"].append((p['name'], p['count']))

# ------------------------------------------------------------------ buildFile
custom = os.path.isdir(os.path.join(OUT, 'modcode', PKG))
x = V.XML()
NOTICE = CFG.get('notice') or []
x.open('VASSAL.launch.BasicModule', ModuleOther1=NOTICE[0] if NOTICE else '', ModuleOther2='<br>'.join(NOTICE[1:]),
       VassalVersion=CFG['vassalVersion'], description=CFG['description'], name=NAME, nextPieceSlotId=100000,
       version=VERSION)
x.leaf('VASSAL.build.module.BasicCommandEncoder')
V.documentation(x, about_image=L.ABOUT_IMAGE, title=f'About {NAME}')
x.open('VASSAL.build.module.Documentation')
x.leaf('VASSAL.build.module.documentation.BrowserHelpFile', contents='help', startingPage='rules.html',
       title='Rules (GMT Games website)')
x.close()
V.roster(x, CFG['sides'])
V.global_options(x, centerOnMove='Never')
x.leaf('VASSAL.build.module.Chatter')
x.leaf('VASSAL.build.module.KeyNamer')
# dice: the Roll dice button of the custom code (java Dice: Fair Play dice); a plain build keeps Vassal's own
if not custom:
    V.dice(x, 'Roll d6', hotkey='68,520', icon='icon_d6.png', tooltip='Roll one six-sided die (Alt+D)')
x.leaf(V.P + 'PrototypesContainer')
V.global_properties(x, [('Scenario', '', 'The scenario set up: 1805, 1812 or 1813 (rules 4; Playbook 3)'),
                        ('Players', '', 'The number of players (4.3)'),
                        ('Turn', '', 'The Turn (5)')])

# ---- main map: the map, the Control Chart tracks and the nine Headquarters Displays
V.open_map(x, MAIN)
V.board(x, MAIN, L.MAP_IMAGE, ZONES)
V.map_furniture(x, zoom_levels='0.15,0.2,0.25,0.33,0.4,0.5,0.6,0.75,1.0,1.25', zoom_start=6)
x.leaf('VASSAL.build.module.map.LayeredPieceCollection', description='Flags and markers under the units',
       layerOrder='Marker', property='Layer')


def deck(name, px, py, owning, cards=(), face_down=True, shuffle=True):
    x.open(V.MAPP + 'DrawPile', allowMultiple='true', allowSelect='false', canSave='false', color='0,0,0',
           countExpressions='', deckOwners='', deckRestrictAccess='false', draw='true', drawFaceUp='false',
           drawMultipleMessage='Draw several cards', drawSpecificMessage='Choose a card', emptyHotkey='',
           expressionCounting='false', faceDown='Always' if face_down else 'Never', faceDownFormat='',
           faceDownHotkey='', faceDownMessage='Face down', faceFlipHotkey='', faceUpHotkey='', faceUpMessage='Face up',
           faceUpReportFormat='', height=L.CARD_H, hotkeyOnEmpty='false', loadHotkey='', loadMessage='',
           loadReportFormat='', maxStack=10, name=name, owningBoard=owning, reshufflable='false',
           reshuffleCommand='', reshuffleHotkey='', reshuffleMessage='', reshuffleTarget='', restrictExpression='',
           restrictOption='false', reverseCommand='', reverseFormat='', reverseHotkey='', reversible='false',
           saveHotkey='', saveMessage='', saveReportFormat='', selectDisplayProperty='$BasicName$',
           selectSortProperty='Number', shuffle='Always' if shuffle else 'Never', shuffleCommand='Shuffle',
           shuffleFormat='The $deckName$ is shuffled', shuffleHotkey='', width=L.CARD_W, x=px, y=py)
    for c in cards:
        t, txt = card_piece(c)
        x.leaf('VASSAL.build.widget.CardSlot', txt, entryName=t, gpid=x.slot_gpid(S.GPIDS.get(txt)), height=L.CARD_H,
               width=L.CARD_W)
    x.close()


# the Draw Pile on the map's Draw Pile box (4.4: the players deal their hands from it); each minor's proxy hand on
# its Headquarters Display, face down
deck('Draw Pile', *BOARD['draw_pile'], MAIN, CARDS)
for b in BOARD['boxes']:
    if 'Proxy Deck' in b['name']:
        nation = {'PR': 'Prussia', 'OT': 'Turkey', 'SP': 'Spain', 'SW': 'Sweden', 'DK': 'Denmark'}[b['name'][:2]]
        deck(f'{nation} hand', b['x'], b['y'], MAIN, shuffle=False)
x.close('VASSAL.build.module.Map')

# ---- the card table: discards and cards out of the game
V.open_map(x, TABLE, button='', icon='icon_deck.png', launch='false')
V.board(x, TABLE, L.CARDS_TABLE, [('Card table', V.rect(0, 0, L.CARDS_TABLE_W, L.CARDS_TABLE_H),
                                   [[n, px, py] for n, px, py, _ in L.PILES], None)])
V.map_furniture(x, zoom_levels='0.5,0.7,1.0', zoom_start=3)
for pile, px, py, _ in L.PILES:
    deck(pile, px, py, TABLE, face_down=False, shuffle=False)
x.close('VASSAL.build.module.Map')

# ---- the Force Pool: every counter not in play, stacked by nation and kind so it can be counted (2.2)
V.open_map(x, POOL, button='', icon='icon_pool.png', launch='false')
V.board(x, POOL, L.POOL_IMAGE, [('Force Pool', V.rect(0, 0, L.POOL_W, L.POOL_H),
                                 [[n, px, py] for n, (px, py) in POOL_POINT.items()], None)])
V.map_furniture(x, zoom_levels='0.4,0.5,0.7,1.0', zoom_start=3)
# small stacks with a small offset, so each cell stays inside its row and every counter's edge shows (Mark,
# 2026-12-21: tall stacks spilled into the next row and the Flags merged into one block): up to four stacks a cell,
# in a square, at most a few counters high
_i = max(k for k, line in enumerate(x.lines) if line.startswith(f'<{V.MAPP}StackMetrics '))
x.lines[_i] = (f'<{V.MAPP}StackMetrics bottom="40" color="" disabled="false" downDistance="-6" exSepX="10" '
               f'exSepY="16" top="38" unexSepX="3" unexSepY="3"/>')
_TITLES = [t for _, t in L.POOL_COLS]
for reg, items in POOL_AT.items():
    if items:
        px, py = POOL_POINT[reg]
        _q = L.POOL_WIDTHS[_TITLES.index(reg.split(': ')[1])] // 4 - 4
        _QUAD = [(-_q, -30), (_q, -30), (-_q, 32), (_q, 32)]
        pcs = [(nm,) + piece(nm) for nm, k in items for _ in range(k)]
        if reg.endswith(': Markers'):
            # one stack per kind of marker, so each shows: the small ones along the top, the wide ones (Peace
            # modifier, Draw One) below
            small = [(nm, k) for nm, k in items if K.size(CATALOG[nm])[0] <= 60]
            wide = [(nm, k) for nm, k in items if K.size(CATALOG[nm])[0] > 60]
            for i, (nm, k) in enumerate(small):
                V.setup_stack(x, POOL, f'{reg} {nm}', px - 90 + 60 * i, py - 34, [(nm,) + piece(nm)] * k)
            for i, (nm, k) in enumerate(sorted(wide, key=lambda t: K.size(CATALOG[t[0]])[0])):
                V.setup_stack(x, POOL, f'{reg} {nm}', px + (0 if len(wide) == 1 else -80 if i == 0 else 46), py + 34, [(nm,) + piece(nm)] * k)
            continue
        if len(pcs) <= 5:
            V.setup_stack(x, POOL, reg, px, py, pcs)
            continue
        per = max(5, -(-len(pcs) // 4))
        for i in range(0, len(pcs), per):
            dx, dy = _QUAD[i // per]
            V.setup_stack(x, POOL, f'{reg} {i // per + 1}', px + dx, py + dy, pcs[i:i + per])
x.close('VASSAL.build.module.Map')


def hand_detail(x):
    """A card read at full size when the mouse rests on it."""
    x.leaf(V.MAPP + 'CounterDetailViewer', borderWidth=0, centerAll='false', centerText='false',
           combineCounterSummary='false', counterReportFormat='', delay=400, description='Card zoom',
           display='from top-most layer only', emptyHexReportForma='', enableHTML='true', extraTextPadding=0,
           fgColor='0,0,0', fontSize=11, graphicsZoom=1.0, hotkey='', layerList='', minDisplayPieces=1,
           propertyFilter='', showDeck='false', showMoveSelected='false', showNoStack='false',
           showNonMovable='true', showOverlap='false', showgraph='true', showtext='false', showtextsingle='false',
           stretchWidthSummary='false', summaryReportFormat='', unrotatePieces='false', version=4,
           verticalOffset=0, verticalTopText=5, zoomlevel=1.6)


# ---- each Power's hand, seen only by its player (4.4) or a player holding it with others (4.31)
# the combined sides (4.31; Playbook 3): one person holds several Major Powers' hands. Keep in step with module.json
# sides and Setup.seats.
COMBINED = {'Coalition (1805, two players)': ('Britain', 'Russia', 'Austria'),
            'Russia and Austria (1805)': ('Russia', 'Austria'),
            'Imperial (1812)': ('France', 'Austria', 'Prussia'),
            'Coalition (1812, two players)': ('Britain', 'Russia'),
            'Coalition (1813, two players)': ('Britain', 'Russia', 'Prussia', 'Austria'),
            'Britain and Austria (1813)': ('Britain', 'Austria'),
            'Russia and Prussia (1813)': ('Russia', 'Prussia')}
missing = [k for k in COMBINED if k not in CFG['sides']]
assert not missing, f'module.json sides lacks {missing}'
for pw in K.POWERS:
    hand = f'{pw} hand'
    sides = [pw] + [k for k, v in COMBINED.items() if pw in v]
    x.open(V.P + 'PlayerHand', allowMultiple='false', backgroundcolor='255,255,255', buttonName='', changeFormat='$message$',
           color='0,0,0', createFormat='', description=f'{pw} cards', edgeHeight=0, edgeWidth=0, hideKey='', hotkey='',
           icon=f'icon_hand_{pw}.png', launch='false', mapName=hand, markMoved='Never', markUnmovedHotkey='',
           markUnmovedIcon='', markUnmovedReport='', markUnmovedText='', markUnmovedTooltip='', moveKey='',
           moveToFormat='$pieceName$ moves $previousLocation$ -> $location$ *',
           moveWithinFormat='$pieceName$ moves from $previousLocation$ to $location$ *',
           onlyReportChangedLocation='true', showKey='', side=','.join(sides), thickness=3,
           tooltip=f'The {pw} hand of cards', visible='false')
    x.open(V.MAPP + 'BoardPicker', addColumnText='Add column', addRowText='Add row', boardPrompt='Select board',
           slotHeight=125, slotScale=0.2, slotWidth=350, title='Choose Boards')
    x.open(V.BP + 'Board', color='58,90,64', height=400, name=hand, reversible='false', width=2000)
    x.open(V.BP + 'board.RegionGrid', fontsize=9, snapto='false', visible='false')
    x.leaf(V.BP + 'board.Region', name=hand, originx=150, originy=200)
    x.close()
    x.close()
    x.close()
    x.leaf(V.MAPP + 'HandMetrics', bottom='40,0', disabled='false', down='37,0', exSepX=12, exSepY=0, top='38,0',
           unexSepX=12, unexSepY=0, up='39,0')
    for cls in ('ForwardToKeyBuffer', 'Scroller', 'ForwardToChatter', 'MenuDisplayer', 'MapCenterer', 'PieceMover',
                'KeyBufferer', 'SelectionHighlighters'):
        x.leaf(V.MAPP + cls)
    hand_detail(x)
    x.leaf(V.MAPP + 'Zoomer', inButtonText='+', inIconName='', inTooltip='Zoom in', outButtonText='-', outIconName='',
           outTooltip='Zoom out', pickButtonText='Zoom', pickIconName='', pickTooltip='Select zoom', zoomInKey='',
           zoomLevels='0.5,0.75,1.0,1.25', zoomOutKey='', zoomPickKey='', zoomStart=3)
    x.close()

# ---- markers: the game markers, any number (the nations' pieces are counted in the Force Pool)
x.open(V.P + 'PieceWindow', hidden='false', hotkey='', icon='icon_pieces.png', name='Markers', scale=1.0, text='',
       tooltip='Game markers: turn, impulse, events, builds')
x.open('VASSAL.build.widget.PanelWidget', entryName='Markers', fixed='false', nColumns=6, vert='false')
for name, _, _ in K.MARKERS:
    txt, w, h = piece(name)
    x.leaf('VASSAL.build.widget.PieceSlot', txt, entryName=name, gpid=x.slot_gpid(S.GPIDS.get(txt)), height=h, width=w)
x.close()
x.close()

# ---- player aids: the Battleground Chart, the Control Chart and the Sequence of Play
x.open(V.P + 'ChartWindow', description='Player aids', hotkey='', icon='icon_charts.png', name='Charts', text='',
       tooltip='Battleground Chart, Control Chart, Sequence of Play')
x.open('VASSAL.build.widget.TabWidget', entryName='Charts')
for f, t in (('btgrd.gif', 'Battleground Chart'), ('cchart.gif', 'Control Chart'), ('sop.gif', 'Sequence of Play')):
    x.leaf('VASSAL.build.widget.Chart', chartName=t, description='', fileName=f, zoomLevels='0.75,1.0,1.25', zoomStart=2)
x.close()
x.close()

V.notes(x, icon='icon_notes.png')
if custom:
    x.leaf(f'{PKG}.Welcome')
    # every map's mover records each drop for Undo (java TnwMover)
    x.lines = [f'<{PKG}.TnwMover/>' if line == f'<{V.MAPP}PieceMover/>' else line for line in x.lines]
x.close('VASSAL.launch.BasicModule')

with open(os.path.join(WORK, 'buildFile.xml'), 'w', encoding='utf-8') as f:
    f.write(x.text())
with open(os.path.join(WORK, 'moduledata'), 'w', encoding='utf-8') as f:
    f.write(V.moduledata(NAME, VERSION, CFG['description'], CFG['vassalVersion']))

# ------------------------------------------------------------------ help, map data, licence, custom code
shutil.copytree(os.path.join(ROOT, 'help'), os.path.join(WORK, 'help'))
for h in os.listdir(os.path.join(WORK, 'help')):
    p = os.path.join(WORK, 'help', h)
    if h.endswith('.html'):
        html = open(p, encoding='utf-8').read().replace('@NAME@', NAME).replace('@VERSION@', VERSION)
        open(p, 'w', encoding='utf-8').write(html)
# the scenarios' set-ups, for the Set-up window (java Setup)
os.makedirs(os.path.join(WORK, 'scenarios'))
os.makedirs(os.path.join(WORK, 'data'))
for key, lines in SCENARIO_FILES.items():
    with open(os.path.join(WORK, 'scenarios', f'{key}.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
with open(os.path.join(WORK, 'scenarios', 'index.txt'), 'w', encoding='utf-8') as f:
    f.write(''.join(f"{sc['key']}|{sc['title']}|{','.join(map(str, sc['players']))}\n" for sc in SCEN))
# the map and cards as data, for the rules code (v0.2 on)
with open(os.path.join(WORK, 'data', 'places.txt'), 'w', encoding='utf-8') as f:
    f.write(''.join(f'{n}|{x}|{y}\n' for n, (x, y) in POINT.items()))
with open(os.path.join(WORK, 'data', 'map.txt'), 'w', encoding='utf-8') as f:
    for d in MAP['duchies']:
        f.write(f"D|{d['name']}|{d['x']}|{d['y']}|{d['nation']}|{d['kind']}|{d.get('also', '')}|{d['shape']}|"
                f"{'K' if d['key'] else ''}|{'C' if d.get('capital') else ''}|{d.get('siege', '')}|{','.join(d.get('port', []))}\n")
    for s in MAP['seas']:
        f.write(f"Z|{s['name']}|{s['x']}|{s['y']}\n")
    for c in MAP['connections']:
        f.write(f"C|{c['a']}|{c['b']}|{c['type']}\n")
    for a, b in MAP['sea_adjacent']:
        f.write(f'A|{a}|{b}\n')
with open(os.path.join(WORK, 'data', 'cards.txt'), 'w', encoding='utf-8') as f:
    for c in CARDS:
        t = CARD_TEXT.get(str(c['n']), {})
        text = ' '.join((t.get('text', '')).replace('|', '/').split())
        f.write(f"K|{card_title(c)}|{c['n']}|{c['cp']}|{c['colour']}|{c.get('type', '')}|{c.get('discard', '')}|"
                f"{'T' if c.get('timed') else ''}|{'N' if c.get('no1805') else ''}|{text}\n")
for f in ('LICENSE.txt', 'CREDITS.txt', 'CHANGELOG.txt', 'PRIVACY.txt'):
    p = os.path.join(ROOT, 'module', f)
    if os.path.exists(p):
        shutil.copy(p, os.path.join(WORK, f))
for f in ('LICENSE-FAN-MODULE.md', 'LICENSE-LGPL-2.1.txt'):
    if os.path.exists(os.path.join(ROOT, f)):
        shutil.copy(os.path.join(ROOT, f), os.path.join(WORK, f))
if custom:
    V.custom_code(OUT, WORK, PKG)

vmod_name = f"{NAME.replace(' ', '')}_v{VERSION}.vmod"
dist = os.path.join(ROOT, 'dist', vmod_name)
V.pack(WORK, dist)
with open(os.path.join(OUT, 'vmod.txt'), 'w') as f:
    f.write(dist)
print(f'wrote {dist}: {len(SCENARIO_FILES)} scenarios, '
      f'{sum(k for v in POOL_AT.values() for _, k in v)} in the Force Pool, {len(CARDS)} cards, '
      f'{len(MAP["duchies"])} duchies, custom code {"in" if custom else "none"}')
