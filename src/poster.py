"""Draw the poster as matching PDF and SVG files, at 32 × 24 or 48 × 32 inches.

All subject matter lives in data/*.tsv. This file holds geometry, drawing and
the print-edition stamp. See docs/architecture.md for the source-to-output map.
"""
from collections import defaultdict
from hashlib import sha256
from html import escape
from math import atan2, cos, pi, sin
from os import environ
from pathlib import Path

from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from content import (LATEST_PDF_URL, PAGE_POINTS, REPOSITORY_URL, ROOT, SHEET_INCHES, SHEET_LABEL, SIZE, STEM, TITLE, UNLISTED,
                     Content,
                     joining, mark, named_plants, parse_sequence, split)
from facility import open_facility
from map_routing import HEAD_SPREAD, MAP_HEAD_SIZE, MAP_LINE_WIDTH, Router, check_arrivals, check_fan, head_length

SUBTITLE = 'How the plant evolved, was domesticated and became part of human life'
COVERAGE = 'Coverage through December 2026'
# The release tag belongs to this exact rendering of the chart. Leave both empty
# until the first print release. See CONTRIBUTING.md.
PRINT_RELEASE_TAG = 'print-2026-12-27-r2'
PRINT_RELEASE_ARTWORK_SHA256 = '80d1274c1c243382ad117591e88f8351764292c85f47d1c8014c016452319eca'

FACILITY = open_facility()
if FACILITY:
    STEM = f'{STEM}-{FACILITY.id}'
    SUBTITLE = FACILITY.about['subtitle']
    PRINT_RELEASE_TAG, PRINT_RELEASE_ARTWORK_SHA256 = (FACILITY.about.get(key, '') for key in ('print_tag', 'print_sha256'))

OUTPUT = Path(environ.get('POSTER_OUTPUT_DIR', ROOT / 'build'))
# Both sheets are drawn 3,456 units wide and scaled to the paper. The smaller sheet is
# taller for its width, so it gets taller lanes and larger map type in return.
W = 3456
SCALE = PAGE_POINTS[0]/W
H = round(PAGE_POINTS[1]/SCALE)
LEFT, RIGHT = 54, 3400
PAPER, WHITE = '#FAF6ED', '#FFFCF6'
INK, MUTED, LINE = '#192B2B', '#4B605D', '#D5D9CB'
TEAL, RUST, NAVY = '#245A55', '#A75437', '#245475'
RELATED_FILL = '#E5E9EF'
PARALLEL_COLOR, ROUTE_COLOR, HALO = '#80551F', '#426158', '#F6F5EA'

# Time grid. Every card edge and route sits on an 8-point lattice.
GRID_X, GRID_TOP, STEP, CARD_GAP = 304, 360, 8, 32
# Height of one row of cards, and of the card in it. lanes.tsv says how many rows a lane has.
ROW_H, CARD_H, CARD_MIN, CARD_MAX, PANEL_H = {
    '48x32': (40, 32, 112, 200, 188),
    '32x24': (56, 46, 136, 240, 164),
}[SIZE]
TYPE = CARD_H/36  # Map type grows with the card.
# The breeding lane holds small pedigree cards, up to three across: name, date and breeder, parents.
PEDIGREE_LANE = 'Breeding'
PEDIGREE_ROW, PEDIGREE_CARD, PEDIGREE_GAP, PEDIGREE_MAX = 48, 40, 24, 216
PEDIGREE_PLACED = {1: 168, 2: 176, 3: 144}  # Card width by columns, for bands placed by hand. Leaves room for arrows.
PANEL_W = 1106

# Descent is green, and its line gets lighter and more broken as support weakens.
# Every other link is blue or ochre, so a borrowed name never looks like a pedigree.
LINE_STYLES = {
    'Strong': (ROUTE_COLOR, 1.45, None),
    'Reported': (ROUTE_COLOR, 1, [9, 6]),
    'Disputed': (ROUTE_COLOR, .7, [1.5, 5]),
    'Influence': (NAVY, .9, [10, 4, 1.5, 4]),
    'Naming': (NAVY, .9, [1.5, 5]),
    'Parallel': (PARALLEL_COLOR, .9, [5, 4]),
}
# In the breeding lane, arrows that leave one plant share a color, so a line can be followed
# through a crossing. The pattern and arrowhead still say how strong the evidence is.
DESCENT_COLORS = (ROUTE_COLOR, '#9A4A2A', '#7A3E6B', '#6B6416')
LINE_KEY = (
    ('Strong', 'Descent shown by DNA, fossils or records'),
    ('Reported', 'Descent reported by growers or sellers'),
    ('Disputed', 'Descent disputed or unconfirmed'),
    ('Cross', 'The two parents of a cross'),
    ('Influence', 'One thing led to or informed another'),
    ('Naming', 'A name passed on, not ancestry'),
    ('Parallel', 'A resemblance, no link shown'),
)
BOX_KEY = (
    ('plain', 'Thin outline: event, finding or landrace'),
    ('cultivar', 'Dark outline: named cultivar'),
    ('related', 'Blue dashes: other organism or compound'),
    ('unlisted', 'Dotted: plant named only in an account'),
    ('start', 'Tinted fill: a good place to start'),
    ('lane', 'Left stripe: color of its lane'),
    ('turning', 'Numbered turning point, listed above dates'),
    ('tab', 'Go to this lineage card below'),
    ('letter', 'Link continues at the same letter'),
    ('sale', 'Green dot: on sale in our 2026 survey'),
    ('focus', FACILITY.mark_label() if FACILITY else ''),
    ('draft', 'Draft: source still to be read'),
    ('modern', 'Green columns: 1937 onward'),
)
# The table's CBD to THC limits of 0.5 and 3, in words.
TYPE_RATIOS = {'I': 'over twice as much THC as CBD', 'II': 'between the two', 'III': 'over three times as much CBD as THC'}
EVIDENCE_KEY = {'G': 'genetic', 'F': 'fossil or archaeological', 'C': 'chemical', 'D': 'documentary',
                'T': 'trial or experiment', 'R': 'reported by growers or sellers'}

FONT_DIR = Path(environ.get('POSTER_FONT_DIR', '/System/Library/Fonts/Supplemental'))
FONTS = {
    'body': ('Arial.ttf', 'Arial', 'normal'),
    'strong': ('Arial Bold.ttf', 'Arial', 'bold'),
    'headline': ('Georgia.ttf', 'Georgia', 'normal'),
    'cond': ('Arial Narrow Bold.ttf', 'Arial Narrow', 'bold'),
}
for role, (file, _, _) in FONTS.items():
    if not (FONT_DIR / file).is_file():
        raise SystemExit(f'Missing font {FONT_DIR / file}. Set POSTER_FONT_DIR. See README.md, Build details.')
    pdfmetrics.registerFont(TTFont(role, str(FONT_DIR / file)))


def width(text, font, size):
    return pdfmetrics.stringWidth(text, font, size)


def wrap(text, font, size, max_width):
    lines, line = [], ''
    for word in text.split():
        test = f'{line} {word}'.strip()
        if line and width(test, font, size) > max_width:
            lines.append(line)
            line = word
        else:
            line = test
    return [*lines, line]


class TooLong(SystemExit):
    """Words that would be too small to read. No other place on the map helps."""


def fit(text, font, size, max_width, smallest, label):
    """Shrink text to fit, and stop the build when it would be too small to read."""
    size = min(size, size * max_width / max(width(text, font, size), 1))
    if size < smallest:
        raise TooLong(f'{label}: "{text}" needs shorter wording or a wider card')
    return round(size, 2)


class Artwork:
    """Mirror every mark to a PDF page and an SVG file."""

    def __init__(self):
        self.lines_used, self.boxes_used = set(), set()  # The key prints what was drawn.
        OUTPUT.mkdir(parents=True, exist_ok=True)
        self.pdf = canvas.Canvas(str(OUTPUT / f'{STEM}.pdf'), pagesize=PAGE_POINTS, pageCompression=1, invariant=1)
        self.pdf.scale(SCALE, SCALE)
        self.pdf.setTitle(TITLE)
        self.pdf.setSubject(f'{SHEET_LABEL} poster. {SUBTITLE}.')
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" '
                    f'width="{SHEET_INCHES[0]}in" height="{SHEET_INCHES[1]}in" viewBox="0 0 {W} {H}">',
                    f'<title>{escape(TITLE)}</title><desc>{escape(SUBTITLE)}.</desc>']

    def group(self, label):
        self.svg.append(f'<g id="{escape(label, quote=True)}">')

    def end(self):
        self.svg.append('</g>')

    def rect(self, x, y, w, h, fill=None, stroke=None, sw=1, radius=0, dash=None):
        c = self.pdf
        c.setLineWidth(sw)
        c.setDash(dash or [])
        if fill:
            c.setFillColor(colors.HexColor(fill))
        if stroke:
            c.setStrokeColor(colors.HexColor(stroke))
        if radius:
            c.roundRect(x, H-y-h, w, h, radius, stroke=bool(stroke), fill=bool(fill))
        else:
            c.rect(x, H-y-h, w, h, stroke=bool(stroke), fill=bool(fill))
        c.setDash([])
        dashes = f' stroke-dasharray="{" ".join(map(str, dash))}"' if dash else ''
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill or "none"}" '
                        f'stroke="{stroke or "none"}" stroke-width="{sw}"{dashes}/>')

    def path(self, points, stroke=INK, sw=1, dash=None, fill=None, close=False):
        c = self.pdf
        c.setStrokeColor(colors.HexColor(stroke))
        if fill:
            c.setFillColor(colors.HexColor(fill))
        c.setLineWidth(sw)
        c.setLineJoin(1)
        c.setLineCap(1)
        c.setDash(dash or [])
        p = c.beginPath()
        p.moveTo(points[0][0], H-points[0][1])
        for x, y in points[1:]:
            p.lineTo(x, H-y)
        if close:
            p.close()
        c.drawPath(p, stroke=1, fill=bool(fill))
        c.setDash([])
        data = 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in points) + (' Z' if close else '')
        dashes = f' stroke-dasharray="{" ".join(map(str, dash))}"' if dash else ''
        self.svg.append(f'<path d="{data}" fill="{fill or "none"}" stroke="{stroke}" stroke-width="{sw}" '
                        f'stroke-linecap="round" stroke-linejoin="round"{dashes}/>')

    def line(self, x, y, x2, y2, color=LINE, sw=1):
        self.path([(x, y), (x2, y2)], color, sw)

    def dot(self, x, y, radius, fill, stroke, sw=1):
        c = self.pdf
        c.setFillColor(colors.HexColor(fill))
        c.setStrokeColor(colors.HexColor(stroke))
        c.setLineWidth(sw)
        c.circle(x, H-y, radius, fill=1, stroke=1)
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, x, y, text, font='body', size=16, color=INK, align='left', target=None):
        c = self.pdf
        c.setFillColor(colors.HexColor(color))
        c.setFont(font, size)
        {'left': c.drawString, 'center': c.drawCentredString, 'right': c.drawRightString}[align](x, H-y, text)
        family, weight = FONTS[font][1:]
        anchor = {'left': 'start', 'center': 'middle', 'right': 'end'}[align]
        tag = (f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}, sans-serif" font-size="{size}" '
               f'font-weight="{weight}" text-anchor="{anchor}"'
               + (f' data-target="{escape(target, quote=True)}"' if target else '')
               + f'>{escape(text)}</text>')
        self.svg.append(tag)

    def paragraph(self, x, y, text, max_width, size, leading, color=MUTED, font='body'):
        for i, line in enumerate(wrap(text, font, size, max_width)):
            self.text(x, y+i*leading, line, font, size, color)

    def relationship(self, points, kind, sw=2.2, size=8, halo=None, *, head=True, color=None):
        """Draw one printed line. Solidity, width and arrowhead carry the meaning, not color alone."""
        usual, weight, dash = LINE_STYLES[kind]
        color = color or usual
        self.lines_used.add(kind)
        if halo:
            self.path(points, halo, sw+5)
        self.path(points, color, round(sw*weight, 2), dash)
        if head:
            self.relationship_head(points, kind, sw, size, color)

    def relationship_head(self, points, kind, sw, size, color=None):
        if kind == 'Parallel':
            return
        color = color or LINE_STYLES[kind][0]
        (px, py), (x, y) = points[-2:]
        angle = atan2(y-py, x-px)
        back = (x-size*cos(angle), y-size*sin(angle))
        offset = (-size*HEAD_SPREAD*sin(angle), size*HEAD_SPREAD*cos(angle))
        a, b = (back[0]+offset[0], back[1]+offset[1]), (back[0]-offset[0], back[1]-offset[1])
        if kind in ('Strong', 'Reported'):
            self.path([a, (x, y), b], color, .8, fill=color, close=True)
        elif kind == 'Disputed':
            self.path([a, (x, y), b], color, 1.2, fill=WHITE, close=True)
        elif kind == 'Influence':
            self.path([a, (x, y), b], color, sw*.9)
        else:
            length = head_length(kind, size)
            tail = (x-length*cos(angle), y-length*sin(angle))
            self.path([a, (x, y), b, tail], color, 1.4, fill=WHITE, close=True)

    def draft(self, x, y, radius=3.6):
        self.boxes_used.add('draft')
        self.dot(x, y, radius, WHITE, RUST, round(radius*.4, 2))

    def sale(self, x, y, radius=3.6):
        self.boxes_used.add('sale')
        self.dot(round(x, 2), y, radius, '#3E8E41', '#3E8E41', .5)

    def star(self, x, y, radius=5.4):
        """Marks a plant the facility stocks, grows or studies."""
        self.boxes_used.add('focus')
        points = [(x+r*sin(n*pi/5), y-r*cos(n*pi/5)) for n in range(10) for r in [radius if n % 2 == 0 else radius*.45]]
        self.path(points, INK, .7, fill='#E9A91C', close=True)

    def diamond(self, x, y, radius, number, target=None):
        self.boxes_used.add('turning')
        self.path([(x-radius, y), (x, y-radius), (x+radius, y), (x, y+radius)], WHITE, 1.2, fill=RUST, close=True)
        size = radius*(1.05 if len(str(number)) == 1 else .86)
        self.text(x, round(y+size*.35, 2), str(number), 'strong', round(size, 2), '#FFFFFF', 'center', target)

    def tab(self, x, y, w, h, panel):
        self.boxes_used.add('tab')
        self.rect(x, y, w, h, NAVY, None, 0, 2.5)
        self.text(x+w/2, round(y+h*.81, 2), f'P{panel}', 'strong', round(h*.88, 2), '#FFFFFF', 'center', f'p{panel}')

    def finish(self):
        self.pdf.showPage()
        self.pdf.save()
        self.svg.append('</svg>')
        (OUTPUT / f'{STEM}.svg').write_text('\n'.join(self.svg), encoding='utf-8')


CONTENT = Content(FACILITY)
ENTRIES, LINKS = CONTENT.entries, CONTENT.links
LANES = list(CONTENT.lanes.values())
LANE_INDEX = {lane['lane_id']: i for i, lane in enumerate(LANES)}
LANE_HEIGHTS = [int(lane['rows'])*(PEDIGREE_ROW if lane['lane_id'] == PEDIGREE_LANE else ROW_H) for lane in LANES]
LANE_TOPS = [GRID_TOP + sum(LANE_HEIGHTS[:i]) for i in range(len(LANES))]
GRID_BOTTOM = GRID_TOP + sum(LANE_HEIGHTS)
PANEL_TOP = H - 111 - 3*(PANEL_H+5)
FOOT = PANEL_TOP + 3*(PANEL_H+5)
if GRID_BOTTOM + 76 > PANEL_TOP:
    raise SystemExit(f'lanes.tsv: the lanes are {GRID_BOTTOM+76-PANEL_TOP} units too tall at {SIZE}. Use fewer rows.')
BOUNDS = [GRID_X]
for band in CONTENT.bands:
    BOUNDS.append(BOUNDS[-1] + int(band['width_pt']))
if BOUNDS[-1] != RIGHT:
    raise SystemExit(f'time-bands.tsv: widths must total {RIGHT-GRID_X} points, found {BOUNDS[-1]-GRID_X}')
if len(LANES) != 9:
    raise SystemExit('The page has room for nine lanes and nine lineage cards. Changing that needs a layout decision.')


def print_title(entry):
    return CONTENT.layout.get(entry, {}).get('print_title') or ENTRIES[entry]['title']


def print_place(entry):
    return CONTENT.printed_place(entry)


def pedigree_cards(members, lane, band, rows):
    """Place a band by slot and x so families follow rows. Without those, fill down and then across, oldest first."""
    low, high = BOUNDS[band]+16, BOUNDS[band+1]-16
    placed = {entry: CONTENT.layout.get(entry, {}) for entry in members}
    if any(row.get('slot') for row in placed.values()):
        cards, columns = {}, len({row.get('x') for row in placed.values()})
        if columns not in PEDIGREE_PLACED:
            raise SystemExit(f"map-layout.tsv: use at most {max(PEDIGREE_PLACED)} different x values in {CONTENT.bands[band]['label']}")
        w = PEDIGREE_PLACED[columns]
        for entry, row in placed.items():
            if not (row.get('slot') and row.get('x')) or int(row['slot']) >= rows:
                raise SystemExit(f'map-layout.tsv: {entry} needs a slot from 0 to {rows-1} and an x, like the rest of its band')
            x = round((low+float(row['x'])*(high-low-w))/STEP)*STEP
            y = LANE_TOPS[lane]+int(row['slot'])*PEDIGREE_ROW+4
            for other, (left, top, *_) in cards.items():
                if top == y and abs(left-x) < w+PEDIGREE_GAP:
                    raise SystemExit(f'map-layout.tsv: {entry} and {other} collide')
            cards[entry] = (x, y, w, PEDIGREE_CARD, lane, band)
        return cards
    columns = -(-len(members)//rows)
    w = int(min(PEDIGREE_MAX, (high-low-PEDIGREE_GAP*(columns-1))/columns)//STEP*STEP)
    if w < CARD_MIN:
        raise SystemExit(f"{LANES[lane]['printed_name']}, {CONTENT.bands[band]['label']}: {len(members)} cards need "
                         f'{columns} columns and will not fit. Move some to a lineage card or the register.')
    spread = (high-low-w)/max(1, columns-1) if columns > 1 else 0
    cards = {}
    for i, entry in enumerate(members):
        column, row = divmod(i, rows)
        x = -(-round(low+column*spread)//STEP)*STEP
        in_column = min(rows, len(members)-column*rows)
        y = LANE_TOPS[lane]+(row+(rows-in_column)//2)*PEDIGREE_ROW+4
        cards[entry] = (min(x, (high-w)//STEP*STEP), y, w, PEDIGREE_CARD, lane, band)
    return cards


def plan_cards():
    """Place map entries by lane, time band and row. map-layout.tsv can override either axis."""
    cells = defaultdict(list)
    for entry in CONTENT.on_map():
        row = ENTRIES[entry]
        cells[LANE_INDEX[row['lane']], CONTENT.band_index(int(row['year']))].append(entry)
    cards = {}
    for (lane, band), members in cells.items():
        members.sort(key=lambda entry: (int(ENTRIES[entry]['year']), entry))
        count = int(LANES[lane]['rows'])
        if LANES[lane]['lane_id'] == PEDIGREE_LANE:
            cards.update(pedigree_cards(members, lane, band, count))
            continue
        first, last = (int(CONTENT.bands[band][field]) for field in ('first_year', 'last_year'))
        low, high = BOUNDS[band]+16, BOUNDS[band+1]-24
        default_slots = {1: [count//2], 2: [0, count-1]}.get(len(members), list(range(count)))
        rows = defaultdict(list)
        for i, entry in enumerate(members):
            slot = CONTENT.layout.get(entry, {}).get('slot', '')
            rows[int(slot) if slot else default_slots[i % len(default_slots)]].append(entry)
        for slot, row in rows.items():
            if slot >= count:
                raise SystemExit(f"map-layout.tsv: {LANES[lane]['printed_name']} has {count} rows, numbered from 0")
            free = high-low-CARD_GAP*(len(row)-1)
            w = int(min(CARD_MAX, free/len(row))//STEP*STEP)
            if w < CARD_MIN:
                raise SystemExit(f"{LANES[lane]['printed_name']}, {CONTENT.bands[band]['label']}: "
                                 f'{len(row)} cards do not fit in one row at {SIZE}. '
                                 'Change a slot, move one to a lineage card, or use the larger sheet.')
            position = {}
            for entry in row:
                x = CONTENT.layout.get(entry, {}).get('x', '')
                position[entry] = float(x) if x else (int(ENTRIES[entry]['year'])-first)/max(1, last-first)
            row.sort(key=lambda entry: position[entry])
            previous = low-CARD_GAP
            for n, entry in enumerate(row):
                remaining = len(row)-n-1
                x = round((low+position[entry]*(high-low-w))/STEP)*STEP
                x = min(max(x, previous+CARD_GAP), high-w-remaining*(w+CARD_GAP))
                x = -(-x//STEP)*STEP
                y = LANE_TOPS[lane]+slot*ROW_H+(4 if ROW_H == 40 else 6)
                cards[entry] = (int(x), y, w, CARD_H, lane, band)
                previous = x+w
    return cards


def arrange(content):
    """Place one set of tables on the page. Fitting a facility calls this again for each arrangement it tries."""
    global CONTENT, ENTRIES, LINKS, ON_SALE, CARDS, TURNING, JUMPS
    CONTENT, ENTRIES, LINKS = content, content.entries, content.links
    ON_SALE = content.on_sale() - content.marked
    CARDS, TURNING, JUMPS = plan_cards(), content.turning_points(), defaultdict(list)
    for connector in content.connectors:
        if connector['style'] != 'Route':
            a, b = connector['source_id'], connector['target_id']
            letter, kind = connector['style'][-1], mark(LINKS[a, b])
            joined = ('≈', '≈') if kind == 'Parallel' else ('to', 'from')
            JUMPS[a].append((f'{letter} {joined[0]} {print_title(b)}', b, kind))
            JUMPS[b].append((f'{letter} {joined[1]} {print_title(a)}', a, kind))


arrange(CONTENT)


def entry_box(d, x, y, w, h, lane, box='Cannabis', highlighted=False):
    d.boxes_used.update({'lane', {'Cannabis': 'plain', 'Cultivar': 'cultivar', 'Related': 'related'}[box]})
    fill = lane['fill'] if highlighted else WHITE
    if highlighted:
        d.boxes_used.add('start')
    if box == 'Related':
        d.rect(x, y, w, h, RELATED_FILL, NAVY, 1.5, 4, [4, 3])
    elif box == 'Cultivar':
        d.rect(x, y, w, h, fill, INK, 1.9, 6)
    else:
        d.rect(x, y, w, h, fill, '#AEB6A6', .9, 6)
    inset = min(6, h*.2)
    d.rect(x+2, y+inset, 3, h-2*inset, lane['stripe'], None, 0, 1)


def masthead(d):
    d.group('Masthead')
    d.rect(0, 0, W, H, PAPER)
    d.rect(54, 52, 14, 135, TEAL)
    d.text(95, 131, TITLE, 'headline', 90)
    d.text(99, 176, SUBTITLE, 'body', fit(SUBTITLE, 'body', 27, 970, 19, 'subtitle'), MUTED)
    d.line(LEFT, 213, RIGHT, 213, INK, 2)
    for i, band in enumerate(CONTENT.bands):
        x, w = BOUNDS[i], BOUNDS[i+1]-BOUNDS[i]
        d.rect(x, GRID_TOP-41, w, 40, '#DCEBE3' if band['era'] == 'Modern' else '#E9E9DD')
        d.text(x+14, GRID_TOP-15, band['label'], 'strong', 20)
        if i:
            d.line(x, GRID_TOP-41, x, GRID_TOP-1, WHITE, 1.2)
    d.end()


def year_x(year):
    """Position of a year on the banded time axis."""
    i = CONTENT.band_index(year)
    first, last = (int(CONTENT.bands[i][key]) for key in ('first_year', 'last_year'))
    return BOUNDS[i] + (year-first)/(last-first)*(BOUNDS[i+1]-BOUNDS[i])


def periods(d):
    """Named periods above the date bands. They overlap, and broken ends mark loose boundaries."""
    d.group('Periods')
    d.text(LEFT+4, 318, 'TIME RUNS LEFT TO RIGHT', 'strong', 13, TEAL)
    d.text(LEFT+4, 334, 'Within a time band, go by the card’s date.', 'body', 12, MUTED)
    d.text(LEFT+4, 350, 'Periods overlap. Broken ends: approximate.', 'body', 12, MUTED)
    for row in CONTENT.periods:
        y, color = 264+int(row['row'])*18, CONTENT.lanes[row['lane']]['stripe']
        loose = [row[key] == 'Loose' for key in ('start_edge', 'end_edge')]
        left = round(year_x(int(row['first_year'])) + 24*loose[0], 1)
        right = round(year_x(int(row['last_year'])) - 24*loose[1], 1)
        d.rect(left, y, round(right-left, 1), 15, color)
        for offset, size in ((4, 8), (15, 4), (22, 2)):
            if loose[0]:
                d.rect(round(left-offset-size, 1), y, size, 15, color)
            if loose[1]:
                d.rect(round(right+offset, 1), y, size, 15, color)
        d.text(round(left+9, 1), y+11.6, row['label'], 'strong', fit(row['label'], 'strong', 12.6, right-left-16, 9, 'period'), '#FFFFFF')
    d.end()


def before_chart(d):
    """Plant history older than the first time band."""
    d.group('Before the chart')
    d.text(LEFT+4, 230, 'BEFORE THE CHART', 'strong', 13, TEAL)
    y = 247
    for row in CONTENT.before_chart:
        d.text(LEFT+4, y, row['label'], 'strong', 13, INK)
        d.text(LEFT+4, y+13, row['date_label'], 'body', 12, MUTED)
        if row['status'] == 'draft':
            d.draft(LEFT+230, y-4)
        y += 30
    d.end()


def turning_points(d):
    """A numbered index of key events above the time bands. Each number repeats on its card."""
    cells = defaultdict(list)
    for entry in TURNING:
        cells[CONTENT.band_index(int(ENTRIES[entry]['year']))].append(entry)
    for band, members in cells.items():
        room = BOUNDS[band+1]-BOUNDS[band]
        following = min((other for other in cells if other > band), default=len(BOUNDS)-1)
        spare = [0]*(len(members)-1)+[BOUNDS[following]-BOUNDS[band+1]]  # The last label can run on over an empty band.
        labels = [CONTENT.layout[entry]['turning_point'] for entry in members]
        shares, taken = [room/len(members)]*len(members), 42  # The number and the gap after the label.
        if any(width(label, 'strong', 15) > shares[0]-taken+extra for label, extra in zip(labels, spare)):
            # Equal shares would squeeze a label, so divide the band by the length of the text.
            needs = [max(width(label, 'strong', 15), width(ENTRIES[entry]['date_label'], 'body', 13))
                     for entry, label in zip(members, labels)]
            taken = 38
            shares = [taken+need*(room-taken*len(members))/sum(needs) for need in needs]
        for i, (entry, label, share) in enumerate(zip(members, labels, shares)):
            x = BOUNDS[band]+sum(shares[:i])
            d.group(f'turning-{entry}')
            d.diamond(round(x+17, 2), 240, 13, TURNING[entry], target=f'entry-{entry}')
            d.text(round(x+35, 2), 237, label, 'strong', fit(label, 'strong', 15, share-taken+spare[i], 11, f'turning point {entry}'),
                   INK, target=f'entry-{entry}')
            d.text(round(x+35, 2), 253, ENTRIES[entry]['date_label'], 'body', 13, MUTED)
            if ENTRIES[entry]['status'] == 'draft':
                d.draft(round(x+42+width(ENTRIES[entry]['date_label'], 'body', 13), 2), 249)
            d.end()


def key(d):
    """Explain every box, badge and line on the poster. Drawn last, from the marks actually used."""
    left, second, top, step = 1130, 2170, 100, 20.5
    d.boxes_used.add('modern')
    if JUMPS:
        d.boxes_used.add('letter')
    boxes, lines = set(d.boxes_used), set(d.lines_used)
    d.group('Key')
    d.line(left-30, 57, left-30, 204, LINE, 1.4)
    d.line(second-24, 57, second-24, 204, LINE, 1.4)
    d.text(left, 76, 'How to read the boxes', 'headline', 26)
    d.text(second, 76, 'How to read the lines', 'headline', 26)
    lane = LANES[0]
    for i, (kind, label) in enumerate(item for item in BOX_KEY if item[0] in boxes):
        x, y = left+(i//6)*510, round(top+(i % 6)*step, 2)
        d.group(f'key-box/{kind}')
        if kind in ('plain', 'cultivar', 'related', 'start'):
            entry_box(d, x, y-13, 44, 17, lane, {'cultivar': 'Cultivar', 'related': 'Related'}.get(kind, 'Cannabis'), kind == 'start')
        elif kind == 'unlisted':
            d.rect(x, y-13, 44, 17, None, MUTED, 1, 3, [1.5, 3])
        elif kind == 'lane':
            for n, stripe in enumerate(LANES):
                d.rect(x+n*5, y-13, 4, 17, stripe['stripe'])
        elif kind == 'turning':
            d.diamond(x+22, y-5, 10, 1)
        elif kind == 'tab':
            d.tab(x+8, y-12, 28, 14, 1)
        elif kind == 'letter':
            d.text(x+22, y, 'A', 'strong', 15, NAVY, 'center')
        elif kind == 'draft':
            d.draft(x+22, y-5, 5)
        elif kind == 'sale':
            d.sale(x+22, y-5, 5)
        elif kind == 'focus':
            d.star(x+22, y-5, 7)
        elif kind == 'modern':
            d.rect(x, y-13, 44, 17, '#DCEBE3', None)
            d.rect(x, y-13, 3.2, 17, '#6E9B8F')
        d.text(x+56, y, label, 'body', 15.5)
        d.end()
    for i, (kind, label) in enumerate(item for item in LINE_KEY if item[0] in lines):
        x, y = second+(i//4)*640, round(top+(i % 4)*step, 2)
        d.group(f'key-edge/{kind}')
        if kind == 'Cross':
            d.text(x+40, y+3, '×', 'strong', 22, ROUTE_COLOR, 'center')
        else:
            d.relationship([(x, y-5), (x+80, y-5)], kind)
        d.text(x+94, y, label, 'body', 15.5)
        d.end()
    x, y = second+640, round(top+3*step, 2)
    d.group('key-line-colors')
    for n, color in enumerate(DESCENT_COLORS):
        d.path([(x+n*21, y-5), (x+n*21+15, y-5)], color, MAP_LINE_WIDTH)
    d.text(x+94, y, 'Cultivars: arrows of one color leave one plant', 'body', 15.5)
    d.end()
    x, y = second, round(top+4*step+3, 2)
    d.text(x, y, 'Letter on the date line, the kind of evidence:', 'strong', 14)
    x, y = second, round(y+step-2, 2)
    printed = {ENTRIES[entry]['evidence_code'] for entry in CARDS}
    for code, meaning in EVIDENCE_KEY.items():
        if code in printed:
            d.group(f'evidence-{code}')
            d.text(round(x, 2), y, code, 'strong', 14)
            d.text(round(x+14, 2), y, meaning, 'body', 14, MUTED)
            d.end()
            x += 34+width(meaning, 'body', 14)
    d.text(second+300, round(y-step+2, 2), 'Read forward in time, or start with something familiar and trace it back.', 'body', 14, MUTED)
    d.end()


def grid(d):
    d.group('Time bands and lanes')
    modern = [i for i, band in enumerate(CONTENT.bands) if band['era'] == 'Modern']
    for k, lane in enumerate(LANES):
        y, tall = LANE_TOPS[k], LANE_HEIGHTS[k]
        d.rect(LEFT, y, RIGHT-LEFT, tall, '#F5F1E5' if k % 2 == 0 else '#F8F4EA')
        if modern:
            d.rect(BOUNDS[modern[0]], y, RIGHT-BOUNDS[modern[0]], tall, '#EEF3EA' if k % 2 == 0 else '#F3F5EC')
        d.rect(LEFT, y, GRID_X-LEFT-6, tall, lane['fill'])
        d.rect(LEFT, y, 5, tall, lane['stripe'])
        d.line(LEFT, y, RIGHT, y, '#D5D9CC', 1.1)
        large = 30 if tall >= 100 else 25
        d.text(77, y+tall/2-(18 if tall >= 100 else 13), lane['printed_name'], 'cond',
               fit(lane['printed_name'], 'cond', large, 212, 18, 'Lane'), lane['stripe'])
        d.paragraph(78, y+tall/2+(10 if tall >= 100 else 8), lane['description'], 208, 16 if tall >= 100 else 14.5, 20 if tall >= 100 else 17)
    for j, x in enumerate(BOUNDS):
        start = bool(modern) and j == modern[0]
        d.line(x, GRID_TOP, x, GRID_BOTTOM, '#6E9B8F' if start else '#D7DCD0', 3.2 if start else .9)
    d.line(LEFT, GRID_BOTTOM, RIGHT, GRID_BOTTOM, LINE, 1.2)
    d.end()


def turning_mark(entry):
    """Center and radius of the numbered diamond on a card."""
    x, y, _, _, lane, _ = CARDS[entry]
    return x-1, y+1, 9.5 if LANES[lane]['lane_id'] == PEDIGREE_LANE else 8.5*TYPE


def family_colors(paths):
    """Give each plant's outgoing arrows a color that differs from the lines they cross or run beside."""
    lines = defaultdict(list)
    for a, b, kind, points in paths:
        if kind in ('Strong', 'Reported', 'Disputed') and LANES[CARDS[a][4]]['lane_id'] == PEDIGREE_LANE:
            lines[a] += zip(points, points[1:])

    def near(first, second):
        return any(min(max(p[0], q[0]), max(r[0], s[0])) - max(min(p[0], q[0]), min(r[0], s[0])) >= -2*STEP
                   and min(max(p[1], q[1]), max(r[1], s[1])) - max(min(p[1], q[1]), min(r[1], s[1])) >= -2*STEP
                   for p, q in lines[first] for r, s in lines[second])

    chosen = {}
    for plant in sorted(lines, key=lambda entry: (CARDS[entry][0], CARDS[entry][1])):
        taken = [chosen[other] for other in chosen if near(plant, other)]
        chosen[plant] = min(DESCENT_COLORS, key=lambda color: (taken.count(color), list(chosen.values()).count(color)))
    return chosen


def map_routes():
    """Find every arrow's path, or stop with the first one that has no room."""
    pairs = [(row['source_id'], row['target_id']) for row in CONTENT.connectors if row['style'] == 'Route']
    # Short routes claim their direct paths before long ones look for a way around.
    pairs.sort(key=lambda pair: (abs(CARDS[pair[0]][0]-CARDS[pair[1]][0]) + abs(CARDS[pair[0]][1]-CARDS[pair[1]][1]), pair))
    routes = [(a, b, mark(LINKS[a, b])) for a, b in pairs]
    markers = [turning_mark(entry) for entry in TURNING]
    router = Router(CARDS, (GRID_X, GRID_TOP, RIGHT, GRID_BOTTOM), STEP, ((b, kind) for _, b, kind in routes), markers)
    paths = [(a, b, kind, router.route(a, b, kind)) for a, b, kind in routes]
    check_arrivals(paths, CARDS, markers)
    return paths


def network(d):
    d.group('Map routes')
    paths = map_routes()
    tint = family_colors(paths)
    for a, b, kind, points in paths:
        d.group(f'edge-{a}-{b}')
        d.relationship(points, kind, MAP_LINE_WIDTH, MAP_HEAD_SIZE, HALO, head=False, color=tint.get(a))
        if LINKS[a, b]['status'] == 'draft':
            d.draft(points[0][0]+7, points[0][1])
        d.end()
    # The halos separate crossing shafts. Draw the endpoints above all of them.
    d.group('Map route heads')
    for a, b, kind, points in paths:
        if kind != 'Parallel':
            d.group(f'head-{a}-{b}')
            d.relationship_head(points, kind, MAP_LINE_WIDTH, MAP_HEAD_SIZE, tint.get(a))
            d.end()
    d.end()
    d.end()
    return len(paths)


def pedigree(entry):
    """Printed parents of a plant, or its older ancestors when the immediate cross is not known."""
    row = CONTENT.cultivars.get(entry)
    if not row:
        return ''
    parents, ancestors = named_plants(row['parents']), named_plants(row['ancestors'])
    def name(plant, label):
        known = CONTENT.cultivars.get(plant)
        if '×' in label:
            return f'({label})'  # A parent that is itself a cross.
        return label or (known['short_name'] or known['name'] if known else print_title(plant))
    if parents:
        text = ' × '.join(name(*plant) for plant in parents)
        if row['pedigree_basis'] == 'Disputed':
            text += '?'
        return f'Selected from {text}' if len(parents) == 1 else text
    if ancestors:
        text = 'From ' + ', '.join(name(*plant) for plant in ancestors)
        return text + '?' if row['pedigree_basis'] == 'Disputed' else text
    return 'Parents not known'


def pedigree_text(d, entry, x, y, w):
    """Name, date and breeder, then parents, with the chemical type at the lower right."""
    row, layout, inner = ENTRIES[entry], CONTENT.layout.get(entry, {}), w-16
    label, right = f'entry {entry}', x+w-4
    stripe = CONTENT.lanes[row['lane']]['stripe']
    if row['lineage']:
        d.tab(right-20, y+16.2, 20, 9.4, row['lineage'])
    if entry in CONTENT.marked:
        d.star(right-5, y+9.5)
        right -= 14
    elif entry in ON_SALE:
        d.sale(right-4, y+9, 3.6)
        right -= 12
    if row['status'] == 'draft':
        d.draft(right-4, y+9, 3.4)
        right -= 12
    name = print_title(entry)
    d.text(x+9, y+14, name, 'strong', fit(name, 'strong', 13.6, right-x-11, 10, label))
    date = f"{row['date_label']} · {row['evidence_code']}"
    size = fit(date, 'strong', 8.8, inner, 7.4, label)
    d.text(x+9, y+24.5, date, 'strong', size, stripe)
    if row['breeder'] and row['breeder'] != 'Not named':
        left = x+9+width(date+'  ', 'strong', size)
        space = x+w-(28 if row['lineage'] else 6)-left
        d.text(round(left, 2), y+24.5, row['breeder'], 'body', fit(row['breeder'], 'body', 8.8, space, 6.6, f'{label} breeder'), MUTED)
    if row['chem_type']:
        d.rect(x+w-19, y+27.5, 15, 10, RUST, None, 0, 2)
        d.text(x+w-11.5, y+35.6, row['chem_type'][0] if row['chem_type'].startswith('+') else row['chem_type'], 'strong', 8.4, '#FFFFFF', 'center')
        inner -= 16
    jumps = JUMPS.get(entry)
    if jumps:
        text, other, kind = sorted(jumps)[0]
        if layout.get('print_note'):
            text = f"{text.split(' ', 1)[0]} {layout['print_note']}"
        color, weight, dash = LINE_STYLES[kind]
        d.lines_used.add(kind)
        d.path([(x+9, y+32.6), (x+18, y+32.6)], color, 1.6*weight, dash)
        d.text(x+21, y+35.8, text, 'strong', fit(text, 'strong', 8.8, inner-12, 6.6, label), NAVY, target=f'entry-{other}')
        return
    text = layout.get('print_note') or pedigree(entry)
    if text:
        d.text(x+9, y+35.8, text, 'body', fit(text, 'body', 8.8, inner, 7.4, f'{label} parents'), INK)
    if entry in TURNING:
        d.diamond(*turning_mark(entry), TURNING[entry])


def map_entries(d):
    d.group('Entries')
    for entry, (x, y, w, h, lane_index, _) in sorted(CARDS.items(), key=lambda item: (item[1][4], item[1][0], item[1][1])):
        row, lane = ENTRIES[entry], LANES[lane_index]
        label, inner = f'entry {entry}', w-18
        d.group(f'entry-{entry}')
        layout = CONTENT.layout.get(entry, {})
        entry_box(d, x, y, w, h, lane, row['box'], highlighted=layout.get('highlight') == 'yes')
        if lane['lane_id'] == PEDIGREE_LANE:
            pedigree_text(d, entry, x, y, w)
            d.end()
            continue
        k = TYPE
        jumps = JUMPS.get(entry)
        place = '' if jumps else print_place(entry)  # A letter needs the room beside the date.
        date = ' · '.join(part for part in (row['date_label'], place, row['evidence_code']) if part)
        marked = entry in CONTENT.marked or entry in ON_SALE
        badge = row['lineage'] or marked or row['status'] == 'draft'
        date_size = fit(date, 'strong', 9.6*k, w-(9+44*k if badge else 18), 7.4*k, label)
        d.text(x+9, y+(9.5 if CARD_H < 40 else 8.6)*k, date, 'strong', date_size, lane['stripe'])
        if row['status'] == 'draft':
            d.draft(x+w-37*k, y+6.5*k, 3.6*k)
        if row['lineage']:
            d.tab(x+w-29*k, y+1.5*k, 26*k, 9.5*k, row['lineage'])
        if marked:
            show = d.star if entry in CONTENT.marked else d.sale
            show(x+w-(46 if row['status'] == 'draft' else 37)*k, y+6.5*k, (4.8 if entry in CONTENT.marked else 3.4)*k)
        name = print_title(entry)
        if layout.get('print_note'):
            note = layout['print_note']
        elif row['box'] == 'Cultivar':
            credit = pedigree(entry) if row['breeder'] == 'Not named' else row['breeder']
            note = ' · '.join(part for part in (row['chem_type'] and f"Type {row['chem_type']}", credit) if part)
        elif row['also_lane']:
            note = f"Also: {CONTENT.lanes[row['also_lane']]['printed_name']}"
        else:
            note = ''
        second = bool(jumps or note)
        # The smaller sheet has narrower cards for its type, but taller ones, so a long note takes two lines.
        lines = wrap(note, 'body', 8*k, inner) if CARD_H >= 40 and width(note, 'body', 7.4*k) > inner else [note]
        stacked = len(lines) == 2 and (not jumps or len(jumps) == 1)
        size = fit(name, 'strong', (12 if stacked else 14.6 if second else 15.4)*k, inner, (9 if CARD_H >= 40 else 10.4)*k, label)
        d.text(x+9, y+(18.2 if stacked else 22.5 if second else 26)*k, name, 'strong', size)
        beside = bool(note and jumps and len(jumps) == 1)
        if beside:
            # One letter fits beside the date, so the note keeps its own line.
            text, other, kind = jumps[0]
            start = x+9+width(date+'   ', 'strong', date_size)
            space = x+w-(46 if marked else 32 if row['lineage'] else 6)*k-start-12
            if width(text, 'strong', 6.6*k) > space:
                text = ' '.join(text.split(' ')[:4])  # A narrow card shortens the title, or names the date instead.
            if width(text, 'strong', 6.6*k) > space:
                text = ' '.join(text.split(' ')[:2]+[ENTRIES[other]['date_label']])
            color, weight, dash = LINE_STYLES[kind]
            d.lines_used.add(kind)
            d.path([(start, y+6.5*k), (start+9, y+6.5*k)], color, 1.6*weight, dash and [1.5, 2] if kind != 'Reported' else [3, 2])
            d.text(start+12, y+9.5*k, text, 'strong', fit(text, 'strong', 8.8*k, space, 6.6*k, f'{label} letter'), NAVY, target=f'entry-{other}')
        if jumps and not beside:
            texts = [text for text, _, _ in jumps]
            size = fit('   '.join(texts), 'strong', 9.6*k, inner-13*len(texts), 6.6*k, f'{label} letters')
            offset = x+9
            for text, other, kind in sorted(jumps):
                color, weight, dash = LINE_STYLES[kind]
                d.lines_used.add(kind)
                d.path([(offset, y+29.8*k), (offset+9, y+29.8*k)], color, 1.6*weight, dash and [1.5, 2] if kind != 'Reported' else [3, 2])
                d.text(offset+12, y+32.8*k, text, 'strong', size, NAVY, target=f'entry-{other}')
                offset += 13 + width(text+'   ', 'strong', size)
        elif stacked:
            for n, line in enumerate(lines):
                d.text(x+9, y+(26.6+7.6*n)*k, line, 'body', round(8*k, 2), MUTED)
        elif note:
            d.text(x+9, y+32.8*k, note, 'body', fit(note, 'body', 9.4*k, inner, 7.4*k, label), MUTED)
        if entry in TURNING:
            d.diamond(*turning_mark(entry), TURNING[entry])
        d.end()
    d.end()


SEQUENCE_W, CAPTION_X = 640, 822


def strand_weight(row):
    """Rows with side-by-side parents need more height than a plain chain."""
    return {1: 1, 2: 1.6}.get(max(len(column) for column in parse_sequence(row['sequence'])), 2.2)


def draw_strand(d, panel, x, y, stride, row):
    d.line(x+17, y, x+PANEL_W-25, y, '#DDDCCF', .8)
    label = f"P{panel} row {row['row']}"
    middle = y+stride/2
    d.text(x+17, middle+3.5, row['strand'], 'strong', fit(row['strand'], 'strong', 10.6, 142, 8, label), MUTED)
    joins = joining(row['sequence'])
    columns = [[(entry, name or ENTRIES[entry]['title']) for entry, name in column] for column in parse_sequence(row['sequence'])]
    widths = [max(width(name, 'strong', 14) for _, name in column)+12 for column in columns]
    steps = max(1, len(columns)-1)
    scale = min(1, (SEQUENCE_W-30*steps)/sum(widths))
    gap = min(76, (SEQUENCE_W-sum(widths)*scale)/steps)  # Long enough to tell the line styles apart.
    if scale < .6:
        raise SystemExit(f'{label}: the sequence is too long. Shorten labels or split the row.')
    left, drawn = x+164, []
    for column, full in zip(columns, widths):
        w, placed = full*scale, []
        for i, (entry, name) in enumerate(column):
            h = min(20, stride/len(column)-4)
            center = y+stride*(i+.5)/len(column)
            size = min(14*scale, h-2)
            if entry == UNLISTED:
                d.boxes_used.add('unlisted')
                d.rect(left, center-h/2, w, h, None, MUTED, .9, 3, [1.5, 3])
                d.text(left+5, center+size*.34, name, 'body', size, MUTED)
                placed.append((entry, left, center, w))
                continue
            box = ENTRIES[entry]['box']
            d.boxes_used.add({'Cannabis': 'plain', 'Cultivar': 'cultivar', 'Related': 'related'}[box])
            if box == 'Related':
                d.rect(left, center-h/2, w, h, RELATED_FILL, NAVY, .75, 3, [3, 2])
            elif box == 'Cultivar':
                d.rect(left, center-h/2, w, h, WHITE, INK, 1.4, 3)
            else:
                d.rect(left, center-h/2, w, h, WHITE, '#AEB6A6', .8, 3)
            d.text(left+5, center+size*.34, name, 'strong', size)
            if ENTRIES[entry]['status'] == 'draft':
                d.draft(left+w, center-h/2, 3)
            if entry in CONTENT.marked:
                d.star(left+w, center-h/2+1, 5)
            placed.append((entry, left, center, w))
        drawn.append(placed)
        left += w+gap
    for n, ((first, second), column) in enumerate(zip(zip(drawn, drawn[1:]), columns)):
        second = [target for i, target in enumerate(second) if i not in joins[n+1]]
        if any(CONTENT.is_cross(column, target[0]) for target in second):
            d.lines_used.add('Cross')
            right = max(ax+aw for _, ax, _, aw in first)
            d.text(right+7, middle+5, '×', 'strong', 15, ROUTE_COLOR, 'center')
        for target, _, by, _ in second:
            tall = min(20, stride/len(second)-4)
            check_fan(f'{label}, {target}', [by+(i-(len(first)-1)/2)*7 for i in range(len(first))], by, tall, 6)
        for i, (source, ax, ay, aw) in enumerate(first):
            for target, bx, by, _ in second:
                end = by+(i-(len(first)-1)/2)*7
                points = [(ax+aw+2, ay), (bx-3, end)]
                if source == UNLISTED:
                    d.relationship(points, 'Disputed', 1.8, 6)
                    continue
                link = LINKS[source, target]
                d.group(f'panel-edge/{panel}/{source}/{target}')
                d.relationship(points, mark(link), 1.8, 6)
                if link['status'] == 'draft':
                    d.draft(ax+aw+8, ay, 3)
                d.end()
    size = min(13, stride*.5)
    lines = wrap(row['caption'], 'body', size, PANEL_W-CAPTION_X-14)
    if len(lines)*size*1.05 > stride:
        size = max(10, stride/len(lines)/1.05)
        lines = wrap(row['caption'], 'body', size, PANEL_W-CAPTION_X-14)
    if len(lines)*size*1.05 > stride:
        raise SystemExit(f'{label}: the caption needs fewer words')
    for i, line in enumerate(lines):
        d.text(x+CAPTION_X, middle+size*.3+size*1.08*(i-(len(lines)-1)/2), line, 'body', size)


def type_badges(d, x, y, main, also):
    """Types I to V in a row, so nine cards can be compared at a glance."""
    for i, name in enumerate(key for key in CONTENT.chemical_types if key in CONTENT.main_types()):
        solid, outlined = name in main, name in also
        d.rect(x+i*27, y, 24, 20, RUST if solid else None, RUST if solid or outlined else LINE, 1.5 if outlined else 1, 3)
        d.text(x+i*27+12, y+15, name, 'strong', 13, '#FFFFFF' if solid else RUST if outlined else '#B9BEB1', 'center')


def chemical_types(d):
    y = PANEL_TOP-66
    d.group('Chemical types')
    d.text(55, y+16, 'Chemical types', 'headline', 23)
    d.text(55, y+32, 'Cards: filled = main, outlined = also.', 'body', 12, MUTED)
    d.text(55, y+46, 'Plants make THCA and CBDA.', 'body', 12, MUTED)
    d.text(55, y+60, 'Heat turns them into THC and CBD.', 'body', 12, MUTED)
    each = (RIGHT-270)/len(CONTENT.chemical_types)
    for i, (name, row) in enumerate(CONTENT.chemical_types.items()):
        x = round(270+i*each, 2)
        if name in CONTENT.main_types():
            d.rect(x, y, 32, 24, RUST, None, 0, 3)
            d.text(x+16, y+18, name, 'strong', 16, '#FFFFFF', 'center')
        else:
            d.text(x+16, y+18, '+', 'strong', 22, RUST, 'center')
        d.text(x+42, y+18, row['label'], 'strong', 17)
        note = TYPE_RATIOS.get(name, '')
        if note:
            d.text(x+50+width(row['label'], 'strong', 17), y+17, note, 'body', 13, MUTED)
        lines = wrap(row['description'], 'body', 13, each-16)
        if len(lines) > 2:
            raise SystemExit(f'Chemical type {name}: the description needs fewer words')
        for n, line in enumerate(lines):
            d.text(x, y+38+n*14, line, 'body', 13)
        if row['status'] == 'draft':
            d.draft(x+34, y)
    d.end()


def lineage_cards(d):
    d.group('Lineage cards')
    for number, panel in CONTENT.panels.items():
        i = int(number)-1
        x, y = LEFT+(i % 3)*1120, PANEL_TOP+(i//3)*(PANEL_H+5)
        d.group(f'p{number}')
        d.rect(x, y, PANEL_W, PANEL_H, '#FDFBF4', LINE, 1.1, 9)
        d.rect(x+17, y+10, 35, 22, NAVY, None, 0, 4)
        d.text(x+34.5, y+26, f'P{number}', 'strong', 13, WHITE, 'center')
        d.text(x+62, y+30, panel['title'], 'headline', 24)
        type_badges(d, x+511, y+11, split(panel['main_types']), split(panel['also_types']))
        lines = wrap(panel['type_note'], 'body', 13, 424)
        if len(lines) > 2:
            raise SystemExit(f'Lineage card {number}: the type note needs fewer words')
        for n, line in enumerate(lines):
            d.text(x+660, y+(26 if len(lines) == 1 else 19+n*15), line, 'body', 13, MUTED)
        if panel['status'] == 'draft':
            d.draft(x+650, y+21)
        rows = sorted((row for row in CONTENT.panel_rows if row['panel'] == number), key=lambda row: int(row['row']))
        if not rows:
            d.text(x+17, y+80, 'No sourced lineage yet. See data/candidates.tsv for open leads.', 'body', 14, MUTED)
        unit, top = (PANEL_H-46)/max(sum(map(strand_weight, rows)), 2), y+42
        for row in rows:
            draw_strand(d, number, x, top, unit*strand_weight(row), row)
            top += unit*strand_weight(row)
        d.end()
    d.end()


def footer(d):
    d.group('Sources and scope')
    d.line(LEFT, FOOT, RIGHT, FOOT, INK, 1.5)
    d.text(55, FOOT+27, 'Dates: “c.” means about. “By 2012” means known by then, perhaps much older. “Undated” means nobody knows. Each time band has its own scale.', 'body', 16, MUTED)
    d.text(55, FOOT+55, 'Doubts: a “?” follows parents or dates that accounts dispute. “Disputed” beside a date means the breeder is disputed. The project lists every source. Not medical or legal advice.', 'body', 16, MUTED)
    d.end()


def version_stamp(d, fingerprint, printed):
    if printed:
        edition, label = f'Print edition {PRINT_RELEASE_TAG}', 'Original PDF'
    else:
        edition, label = f'Working proof {fingerprint[:12]}', 'Project'
        if PRINT_RELEASE_TAG:
            edition, label = f'{edition} · Based on {PRINT_RELEASE_TAG}', 'Base edition PDF'
    url = f'{REPOSITORY_URL}/releases/download/{PRINT_RELEASE_TAG}/{STEM}.pdf' if PRINT_RELEASE_TAG else REPOSITORY_URL
    if FACILITY:
        label, url = 'Main poster', LATEST_PDF_URL  # A facility poster is never published, so point to the one that is.
    d.group('version-label')
    d.text(99, 204, edition, 'strong', 17, NAVY)
    d.text(115+width(edition, 'strong', 17), 204, COVERAGE, 'body', 15, MUTED)
    d.end()
    d.group('print-provenance')
    d.text(55, FOOT+86, edition, 'strong', 16, NAVY)
    d.text(77+width(edition, 'strong', 16), FOOT+86, f'{label} · {url}', 'body', 16, TEAL)
    d.end()


def draw():
    art = Artwork()
    masthead(art)
    before_chart(art)
    periods(art)
    turning_points(art)
    grid(art)
    routes = network(art)
    map_entries(art)
    chemical_types(art)
    lineage_cards(art)
    key(art)
    footer(art)
    # The version label and tag-specific URLs are derived from the artwork identity.
    fingerprint = sha256('\n'.join([*art.svg, COVERAGE]).encode('utf-8')).hexdigest()
    print(f'Artwork SHA-256: {fingerprint}')
    printed = bool(PRINT_RELEASE_TAG and fingerprint == PRINT_RELEASE_ARTWORK_SHA256)
    if printed:
        drafts = CONTENT.drafts()
        if drafts:
            raise SystemExit(f'A print edition cannot contain drafts: {", ".join(drafts)}')
    version_stamp(art, fingerprint, printed)
    art.finish()
    print(f'Drew {len(CARDS)} map entries and {routes} routes.')


if __name__ == '__main__':
    draw()
