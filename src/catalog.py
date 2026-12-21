# SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
"""Every piece of the game (game file): units, leaders, squadrons, Flags, diplomatic and track markers, event markers.

Counts are the force limits printed on each nation's Headquarters Display (src/data/nations.json, rule 2.2) and the
Flag counts of rule 2.2 (France 87 on the backs of the others' Flags). Pictures are the community module's
(art-gmt napoleonic-wars/art), named here by file.
"""
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
NATIONS = json.load(open(os.path.join(DATA, 'nations.json'), encoding='utf-8'))
LEADERS = json.load(open(os.path.join(DATA, 'leaders.json'), encoding='utf-8'))['leaders']
ORDER = NATIONS['order']                 # Movement Track order (5.1)
POWERS, MINORS = NATIONS['powers'], NATIONS['minors']

# picture names of each nation's pieces in the community module
CODE = {'France': 'fr', 'Britain': 'br', 'Austria': 'au', 'Russia': 'ru', 'Prussia': 'pr', 'Turkey': 'ot',
        'Spain': 'sp', 'Sweden': 'sw', 'Denmark': 'dk'}
UNIT_PREFIX = dict(CODE, Denmark='dksp')
ADJ = {'France': 'French', 'Britain': 'British', 'Austria': 'Austrian', 'Russia': 'Russian', 'Prussia': 'Prussian',
       'Turkey': 'Ottoman', 'Spain': 'Spanish', 'Sweden': 'Swedish', 'Denmark': 'Danish'}
LEADER_BACK = {'France': 'frldrb.PNG', 'Britain': 'brldrb.PNG', 'Austria': 'aldrb.PNG', 'Russia': 'rldrb.PNG',
               'Prussia': 'prldrb.PNG', 'Turkey': 'otldrb.PNG', 'Spain': 'spldrb.PNG', 'Sweden': 'swldrb.PNG',
               'Denmark': 'dkldrb.PNG'}
SQUADRON = {'France': ('frsqn.PNG', 'frsqnp.PNG'), 'Britain': ('brsqn.PNG', 'brsqnp.PNG'),
            'Russia': ('rsqn.PNG', 'rsqnp.PNG'), 'Turkey': ('otsqn.PNG', 'otsqnp.PNG'),
            'Spain': ('spsqn.PNG', 'spsqnp.PNG'), 'Sweden': ('swsqn.PNG', 'swsqns.PNG'),
            'Denmark': ('dksqn.PNG', 'dksqnp.PNG')}
# each nation's Flag, with the French Flag on its back (2.2): (own side, French side, count)
FLAGS = {'Britain': ('brflag.PNG', 'fflagb.PNG', 17), 'Russia': ('rflag.PNG', 'fflagr.PNG', 15),
         'Prussia': ('prflag.PNG', 'fflagp.PNG', 14), 'Austria': ('aflag.PNG', 'fflaga.PNG', 17),
         'Spain': ('spflag.PNG', 'fflagsp.PNG', 7), 'Denmark': ('dkflag.PNG', 'fflagd.PNG', 5),
         'Sweden': ('swflag.PNG', 'fflags.PNG', 5), 'Turkey': ('oflag.PNG', 'fflagt.PNG', 7)}
KEYS = {n: (f'{c}keys.PNG', f'{c}keys1.PNG') for n, c in CODE.items()}
KEYS['France'] = ('frkey.PNG', 'frkey1.PNG')
PEACE = {'France': ('fflagaMinus.PNG', 'fflagaPlus.PNG'), 'Britain': ('brflagMinus.PNG', 'brflagPlus.PNG'),
         'Austria': ('aflagMinus.PNG', 'aflagPlus.PNG'), 'Russia': ('rflagMinus.PNG', 'rflagPlus.PNG'),
         'Prussia': ('prflagMinus.PNG', 'prflagPlus.PNG')}
KIND_NAME = {'inf': 'infantry (1 Unit)', 'cav': 'cavalry (2 Units)', 'art': 'artillery (4 Units)'}
DENOM = {'inf': '1', 'cav': '2', 'art': '4'}


def unit_pics(nation, kind):
    p = UNIT_PREFIX[nation] + DENOM[kind]
    front = 'tnwrus1.PNG' if (nation, kind) == ('Russia', 'inf') else p + '.PNG'
    back = p + 'b.PNG'
    return [front, back] if nation != 'Britain' else [front]


# game markers: (name, [pictures], [level names], group)
MARKERS = [
    ('Turn', ['mturn.PNG', 'mturnb.PNG'], ['', ' (Europe Exhausted +1)']),
    ('Impulse', ['mimp.PNG', 'mimpb.PNG'], ['', ' (never consecutive)']),
    ('Impulse Round', ['mimpr.PNG', 'mimprb.PNG'], ['', ' (Russian Winter only)']),
    ('Preemption', ['preempt.png', 'preemptb.png'], ['', ' (reverse)']),
    ('Naval Build', ['nvbld.PNG'], ['']),
    ('Refit', ['refit.PNG'], ['']),
    ('Neutral Builds Odd', ['nbld.PNG'], ['']),
    ('Coalition fives', ['mad5.PNG'], ['']), ('Coalition sixes', ['mad6.PNG'], ['']),
    ('French fives', ['mfd5.PNG'], ['']), ('French sixes', ['mfd6.PNG'], ['']),
    ('Battle or Failed Intercept', ['mbtlint.png', 'mbtlintb.png'], ['', ' (no further intercepts this impulse)']),
    ('Armistice', ['marm.PNG', 'marmb.PNG'], ['', ' (no entry of enemy or unaligned Duchies)']),
    ('General Staff', ['mgstf.PNG', 'mgstfb.PNG'], ['', ' (unled Units +1 intercept and evade)']),
    ('Palace Intrigue', ['mpint.PNG', 'mpintb.PNG'], ['', ' (play as 2 CPs)']),
    ('Overseas Allies', ['mosall.PNG', 'mosallb.PNG'], ['', ' (+1 to end war rolls)']),
    ('Anglo-Turkish War', ['atwar.PNG', 'matwarb.PNG'], ['', ' (reverse)']),
    ('Bey of Algiers', ['mbalg.PNG', 'mbalgb.PNG'], ['', ' (voids Admiralty)']),
    ('Persian War', ['mpwar.PNG', 'mpwarb.PNG'], ['', ' (voids Holy Mother Russia)']),
    ('Russo-Turkish War', ['mrtw.PNG', 'mrtwb.PNG'], ['', ' (reverse)']),
    ('Serbian Revolt', ['sbrev.PNG', 'msbrevb.PNG'], ['', ' (reverse)']),
    ('Burnt Earth', ['BurntEarth.png'], ['']), ('Early Snowfall', ['EarlySnowfall.png'], ['']),
    ('Mud', ['Mud.png'], ['']), ('Russian Winter', ['RussianWinter.png'], ['']),
]


def pieces():
    """[{name, nation, kind, pics, levels, count}] for every kind of piece; count is how many counters there are."""
    out = []
    for n in ORDER:
        d = NATIONS['nations'][n]
        lim = d['limits']
        for k in ('inf', 'cav', 'art'):
            pics = unit_pics(n, k)
            out.append(dict(name=f'{ADJ[n]} {KIND_NAME[k]}', nation=n, kind='unit', size=DENOM[k], pics=pics,
                            levels=['', ' (reverse)'][:len(pics)], count=lim[k]))
        for ld in LEADERS:
            if ld['nation'] == n:
                out.append(dict(name=ld['name'], nation=n, kind='leader', pics=[ld['image'], LEADER_BACK[n]],
                                levels=['', ' (as a Unit)'], count=1, leader=ld))
        if n in SQUADRON and lim['sq']:
            out.append(dict(name=f'{ADJ[n]} squadron', nation=n, kind='squadron', pics=list(SQUADRON[n]),
                            levels=['', ' (in Port)'], count=lim['sq']))
        if n in FLAGS:
            own, fr, c = FLAGS[n]
            out.append(dict(name=f'{ADJ[n]} Flag', nation=n, kind='flag', pics=[own, fr],
                            levels=['', ' (French side)'], count=c))
        out.append(dict(name=f'{ADJ[n]} Consul', nation=n, kind='consul', pics=[f'{CODE[n]}consul.PNG', f'{CODE[n]}consul1.PNG'],
                        levels=['', ' (+1)'], count=1))
        out.append(dict(name=f'{ADJ[n]} Keys', nation=n, kind='keys', pics=list(KEYS[n]), levels=['', ' (+1)'], count=1))
        out.append(dict(name=f'{ADJ[n]} Resource', nation=n, kind='resource', pics=[f'{CODE[n]}res.PNG', f'{CODE[n]}res+.PNG'],
                        levels=['', ' (reverse)'], count=1))
        if n in MINORS or n == 'Prussia':
            out.append(dict(name=f'{ADJ[n]} +1 CP', nation=n, kind='cp', pics=[f'{CODE[n]}cp1.PNG'], levels=[''], count=1))
            out.append(dict(name=f'{ADJ[n]} Draw One', nation=n, kind='draw',
                            pics=[f'{CODE[n]}draw.png' if n != 'Sweden' else 'swdraw.PNG'], levels=[''], count=1))
        if n in PEACE:
            out.append(dict(name=f'{ADJ[n]} Peace modifier', nation=n, kind='peace', pics=list(PEACE[n]),
                            levels=[' -1', ' +1'], count=1))
    for name, pics, levels in MARKERS:
        out.append(dict(name=name, nation='', kind='marker', pics=pics, levels=levels, count=1))
    return out


def art_sizes():
    """{picture: (width, height)} of the publisher art (src/data/art-sizes.tsv)"""
    out = {}
    for line in open(os.path.join(DATA, 'art-sizes.tsv'), encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            n, w, h = line.rstrip('\n').split('\t')
            out[n] = (int(w), int(h))
    return out


SIZES = art_sizes()


def size(p):
    """(width, height) of the piece's first picture"""
    return SIZES[p['pics'][0]]
