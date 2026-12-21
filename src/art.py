#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
"""The module's pictures (game file).

The game's art (map with Headquarters Displays, counters, cards, charts: GMT's, from the community module TNW2E 1.1.1,
docs/copyright.md) lives in the private repo RiverWanderer-Vassal/art-gmt (napoleonic-wars/art), never in this repo.
build.sh fetches it (tools/get-art.sh) and points ART_DIR at it; each file is copied unchanged. Without it (GitHub
builds) a plain stand-in of the same size is drawn for each picture in src/data/art-sizes.tsv. This file also draws
what the game has no picture for: the Force Pool, the card table, the About
picture and Dock icon (from the box cover) and the toolbar icons.
"""
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import catalog as K  # noqa: E402
import layout as L  # noqa: E402

NATION_RGB = {'France': (40, 90, 170), 'Britain': (190, 30, 40), 'Austria': (150, 150, 150), 'Russia': (70, 140, 60),
              'Prussia': (30, 30, 30), 'Turkey': (220, 190, 40), 'Spain': (140, 100, 50), 'Sweden': (110, 180, 230),
              'Denmark': (235, 130, 30)}


def font(size, bold=True):
    for f in (('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'arialbd.ttf'):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def wrap(d, text, f, width):
    """Lines of text no wider than width (never cut: rule "wrap, never truncate")."""
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def icon(path, glyph):
    n = 96
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (43, 58, 85, 255)
    if glyph == 'die':
        d.rounded_rectangle([10, 10, 86, 86], radius=14, fill=(250, 250, 245, 255), outline=ink, width=7)
        for px, py in ((30, 30), (48, 48), (66, 66)):
            d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=ink)
    elif glyph == 'notes':
        d.rectangle([20, 8, 76, 88], fill=(250, 250, 245, 255), outline=ink, width=6)
        for y in (30, 48, 66):
            d.line([32, y, 64, y], fill=ink, width=6)
    elif glyph == 'turn':
        d.arc([12, 12, 84, 84], 30, 330, fill=ink, width=10)
        d.polygon([(76, 20), (92, 44), (64, 44)], fill=ink)
    elif glyph == 'pool':         # the Force Pool: a stack of unit counters
        for k in range(4):
            y0 = 62 - k * 14
            d.rounded_rectangle([18 + k * 3, y0, 78 + k * 3, y0 + 26], radius=4, fill=(250, 250, 245, 255), outline=ink, width=5)
        d.text((40, 24), '2', fill=ink)
    elif glyph == 'deck':         # the card table: a deck and a card beside it
        for k in range(3):
            d.rounded_rectangle([12 + k * 4, 14 + k * 4, 52 + k * 4, 74 + k * 4], radius=6, fill=(170, 40, 40, 255), outline=ink, width=4)
        d.rounded_rectangle([54, 24, 90, 84], radius=6, fill=(250, 250, 245, 255), outline=ink, width=4)
    elif glyph == 'pieces':       # the piece palette: a grid of counters
        for gx in range(3):
            for gy in range(3):
                d.rectangle([10 + gx * 27, 10 + gy * 27, 32 + gx * 27, 32 + gy * 27], fill=(250, 250, 245, 255), outline=ink, width=4)
    elif glyph == 'charts':       # the player aids: a table
        d.rectangle([8, 14, 88, 82], fill=(250, 250, 245, 255), outline=ink, width=6)
        for y in (36, 58):
            d.line([8, y, 88, y], fill=ink, width=4)
        for xx in (36, 62):
            d.line([xx, 14, xx, 82], fill=ink, width=4)
    elif glyph.startswith('hand '):   # a nation's hand: three fanned cards in its colour
        col = NATION_RGB[glyph[5:]]
        for k in range(3):
            x0 = 14 + k * 16
            d.rounded_rectangle([x0, 16 + abs(k - 1) * 6, x0 + 40, 84 + abs(k - 1) * 6], radius=6, fill=col + (255,),
                                outline=ink, width=4)
    im.resize((24, 24), Image.LANCZOS).save(path)




def force_pool(path):
    """The Force Pool board: a row per nation (Movement Track order), a cell per kind of piece."""
    im = Image.new('RGB', (L.POOL_W, L.POOL_H), (236, 228, 204))
    d = ImageDraw.Draw(im)
    f, fs = font(26), font(20, bold=False)
    for c, (_, title) in enumerate(L.POOL_COLS):
        x, _ = L.pool_cell(0, c)
        d.text((x - d.textlength(title, font=fs) / 2, 24), title, font=fs, fill=(60, 50, 40))
    for r, n in enumerate(K.ORDER):
        y0 = L.POOL_TOP + L.POOL_ROW_H * r
        d.rectangle([10, y0 + 4, L.POOL_LABEL_W - 10, y0 + L.POOL_ROW_H - 4], fill=NATION_RGB[n])
        lines = wrap(d, n, f, L.POOL_LABEL_W - 40)
        ty = y0 + L.POOL_ROW_H / 2 - len(lines) * 16
        ink = (0, 0, 0) if n in ('Turkey', 'Sweden', 'Austria', 'Denmark') else (255, 255, 255)
        for ln in lines:
            d.text((24, ty), ln, font=f, fill=ink)
            ty += 32
        for c in range(len(L.POOL_COLS)):
            x0 = L.pool_x(c)
            d.rectangle([x0 + 4, y0 + 4, x0 + L.POOL_WIDTHS[c] - 4, y0 + L.POOL_ROW_H - 4], outline=(150, 140, 110), width=2)
    im.save(path)


def cards_table(path):
    im = Image.new('RGB', (L.CARDS_TABLE_W, L.CARDS_TABLE_H), (64, 92, 70))
    d = ImageDraw.Draw(im)
    f = font(20)
    for _, x, y, label in L.PILES:
        w, h = L.CARD_W + 30, L.CARD_H + 30
        d.rounded_rectangle([x - w // 2, y - h // 2, x + w // 2, y + h // 2], radius=14, outline=(230, 214, 160), width=3)
        ty = y + h // 2 + 8
        for ln in wrap(d, label, f, w + 100):
            d.text((x - d.textlength(ln, font=f) / 2, ty), ln, font=f, fill=(246, 239, 220))
            ty += 26
    im.save(path)


COVER = 'TNW_cover_2nd.jpg'               # the 2nd edition box cover (BGG pic1445591, 666 x 882 original), art-gmt
ABOUT_WINDOW = 'about-window.png'
DOCK_CROP = (0, 0, 666, 666)              # the cover's top square: the title and Napoleon's portrait


def about(out):
    """The Dock icon picture (core's Vassal fix draws the Mac Dock icon from Vassal's About picture): the top square
    of the 2nd edition box cover at the cover's own pixels, never resized (Mark, 2026-12-21: "What happenned to using
    the box art ??"). Without the publisher art the cover is a same-size stand-in."""
    Image.open(os.path.join(out, COVER)).convert('RGB').crop(DOCK_CROP).save(os.path.join(out, L.ABOUT_IMAGE))


def about_window(out, title, version):
    """The About window's picture (core-rules "About"): the box cover at its own pixels and a panel beside it with
    the module's title and version, and no other words."""
    cover = Image.open(os.path.join(out, COVER)).convert('RGB')
    w, h = cover.size
    pw = h * 3 // 5
    im = Image.new('RGB', (w + pw, h), (34, 50, 90))
    im.paste(cover, (0, 0))
    d = ImageDraw.Draw(im)
    big, small = h // 12, h // 26
    lines = wrap(d, title, font(big), pw - pw // 5)
    lh = big * 6 // 5
    y = h // 2 - (len(lines) * lh + small * 2) // 2
    for ln in lines:
        d.text((w + (pw - d.textlength(ln, font=font(big))) / 2, y), ln, font=font(big), fill=(246, 239, 220))
        y += lh
    y += small
    v = 'Version ' + version
    d.text((w + (pw - d.textlength(v, font=font(small, False))) / 2, y), v, font=font(small, False), fill=(210, 220, 235))
    im.save(os.path.join(out, ABOUT_WINDOW))


def sizes():
    """The art the build expects: {file name: (width, height)} (src/data/art-sizes.tsv)."""
    out = {}
    for line in open(os.path.join(os.path.dirname(__file__), 'data', 'art-sizes.tsv'), encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            n, w, h = line.rstrip('\n').split('\t')
            out[n] = (int(w), int(h))
    return out


def stand_in(path, w, h):
    """A plain picture of the same size as the publisher's, named, for builds without the art."""
    name = os.path.basename(path)
    if name.lower().endswith('.svg'):
        fs = max(6, min(w, h) // 8)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                    f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="#e8e2d0" stroke="#555" stroke-width="2"/>'
                    f'<text x="{w / 2}" y="{h / 2}" font-family="sans-serif" font-size="{fs}" text-anchor="middle" '
                    f'fill="#333">{os.path.splitext(name)[0]}</text></svg>\n')
        return
    im = Image.new('RGB', (w, h), (232, 226, 208))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=(85, 85, 85), width=max(1, min(w, h) // 50))
    f = font(max(8, min(w, h) // 10))
    lines = wrap(d, os.path.splitext(name)[0], f, w - 8)
    y = h / 2 - len(lines) * f.size / 2
    for ln in lines:
        d.text((w / 2 - d.textlength(ln, font=f) / 2, y), ln, font=f, fill=(51, 51, 51))
        y += f.size
    im.save(path)


def main(out, art_dir=None, version='0'):
    """Copy the publisher art from art_dir unchanged; draw a stand-in for any picture it lacks. Returns the
    names drawn as stand-ins."""
    os.makedirs(out, exist_ok=True)
    missing = []
    for f, (w, h) in sizes().items():
        src = os.path.join(art_dir, f) if art_dir else None
        if src and os.path.isfile(src):
            shutil.copy(src, os.path.join(out, f))   # unchanged: no loss of quality
        else:
            stand_in(os.path.join(out, f), w, h)
            missing.append(f)
    cards_table(os.path.join(out, L.CARDS_TABLE))
    force_pool(os.path.join(out, L.POOL_IMAGE))
    about(out)
    about_window(out, 'The Napoleonic Wars', version)
    for f, g in L.ICONS.items():
        icon(os.path.join(out, f), g)
    return missing


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
