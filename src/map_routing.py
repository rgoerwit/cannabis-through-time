"""Route map links and preserve room for their destination marks."""
from collections import Counter, defaultdict
from heapq import heappop, heappush


MAP_LINE_WIDTH, MAP_HEAD_SIZE, HEAD_SPREAD = 2.2, 9, .48
TIP_GAP = 3
MARKER_GAP = 1.5
HEAD_SEPARATION = 2 * (MAP_HEAD_SIZE * HEAD_SPREAD + 1)


def head_length(kind, size):
    return size * (2 if kind == 'Naming' else 1)


def minimum_approach(kind):
    return head_length(kind, MAP_HEAD_SIZE) + 4


def head_clearance(tip, kind):
    """Keep neighboring shaft centerlines outside the mark and its stroke."""
    if kind == 'Parallel':
        return None
    x, y = tip
    # Include both strokes and a small gap. The shafts use at most 3.2 units
    # and the outline around a head uses at most 2 units.
    half_height = MAP_HEAD_SIZE * HEAD_SPREAD + 3
    return x - head_length(kind, MAP_HEAD_SIZE) - 3, y - half_height, x + 3, y + half_height


def intersects(rect, a, b):
    """Test an axis-aligned segment against a rectangle."""
    left, top, right, bottom = rect
    return (min(a[0], b[0]) <= right and max(a[0], b[0]) >= left
            and min(a[1], b[1]) <= bottom and max(a[1], b[1]) >= top)


def touches_marker(marker, a, b):
    """Test an axis-aligned segment against a numbered diamond, with room for the line's stroke."""
    x, y, radius = marker
    near_x = min(max(x, min(a[0], b[0])), max(a[0], b[0]))
    near_y = min(max(y, min(a[1], b[1])), max(a[1], b[1]))
    return abs(x-near_x) + abs(y-near_y) < radius + MARKER_GAP


def check_fan(label, ends, center, height, size):
    """Keep arrowheads that share a lineage-card box apart and within its edge."""
    half = size*HEAD_SPREAD
    ends = sorted(ends)
    if any(b-a < 2*half for a, b in zip(ends, ends[1:])):
        raise SystemExit(f'{label}: arrowheads overlap. Split the row or use fewer parents.')
    if ends and (ends[0] < center-height/2 or ends[-1] > center+height/2):
        raise SystemExit(f'{label}: an arrow misses its box. Split the row or use fewer parents.')


def check_arrivals(paths, cards, markers=()):
    """Reject short, obstructed or wrongly oriented destinations, and lines that run into a number."""
    for source, target, _, points in paths:
        for marker in markers:
            if any(touches_marker(marker, a, b) for a, b in zip(points, points[1:])):
                raise SystemExit(f'Map route {source} → {target}: the line runs into a turning-point number.')
    for source, target, kind, points in paths:
        label = f'Map route {source} → {target}'
        (before_x, before_y), (tip_x, tip_y) = points[-2:]
        x, y, _, h, *_ = cards[target]
        if tip_x != x - TIP_GAP or not y+5 <= tip_y <= y+h-5:
            raise SystemExit(f'{label}: the path must end at the left edge of the target card.')
        if before_y != tip_y or tip_x - before_x < minimum_approach(kind):
            raise SystemExit(f'{label}: the final segment needs a longer rightward approach.')

        area = head_clearance((tip_x, tip_y), kind)
        if area is None:
            continue
        if any(intersects(area, a, b) for a, b in zip(points[:-2], points[1:-1])):
            raise SystemExit(f'{label}: the route bends into its own arrowhead.')
        for other_source, other_target, other_kind, other_points in paths:
            if (source, target) == (other_source, other_target):
                continue
            if other_target == target and other_kind != 'Parallel' and abs(tip_y-other_points[-1][1]) < HEAD_SEPARATION:
                raise SystemExit(f'{label}: the head overlaps the head of {other_source} → {other_target}.')
            if any(intersects(area, a, b) for a, b in zip(other_points, other_points[1:])):
                raise SystemExit(f'{label}: the head needs clearance from {other_source} → {other_target}.')


class NoPath(SystemExit):
    """No room for one arrow. Keeps the pair, so a facility can try another arrangement."""

    def __init__(self, source, target):
        self.pair = source, target
        super().__init__(f'No clear path for {source} → {target}. '
                         'Move a card in map-layout.tsv or use a letter in map-connectors.tsv.')


class Router:
    """Find right-angle paths through the gaps between cards."""

    def __init__(self, cards, bounds, step, arrivals=(), markers=()):
        self.cards, self.bounds, self.step, self.markers = cards, bounds, step, markers
        self.blocked = set()
        for x, y, w, h, *_ in cards.values():
            for gx in range((x-2)//step+1, -(-(x+w+2)//step)):
                for gy in range((y-2)//step+1, -(-(y+h+2)//step)):
                    self.blocked.add((gx, gy))
        self.used_steps, self.used_points = set(), set()
        # Routes that leave one card with the same line style may share a trunk and then branch.
        self.trunks = defaultdict(lambda: (set(), set()))
        for x, y, radius in markers:
            reach = int(radius+MARKER_GAP)//step + 1
            for gx in range(int(x)//step-reach, int(x)//step+reach+2):
                for gy in range(int(y)//step-reach, int(y)//step+reach+2):
                    here = gx*step, gy*step
                    if touches_marker((x, y, radius), here, here):
                        self.blocked.add((gx, gy))
                    for following in ((gx+1, gy), (gx, gy+1)):
                        if touches_marker((x, y, radius), here, (following[0]*step, following[1]*step)):
                            self.used_steps.add(((gx, gy), following))
        self.terminal_points = set()
        self.paths = []
        # Leave room for later arrivals when there is space to go around.
        self.shoulders = set()
        self.arrivals = Counter()
        self.head_rows = defaultdict(list)
        for target, kind in arrivals:
            if kind != 'Parallel':
                self.arrivals[target] += 1
            x, y, _, h, *_ = cards[target]
            start = (x - TIP_GAP - minimum_approach(kind))//step
            self.shoulders.update((gx, gy) for gx in range(start, x//step) for gy in self.ports(y, h))

    def ports(self, y, h, down=False):
        """Lattice rows that meet the side of a card, the middle one first. Ties go toward the other card."""
        step = self.step
        rows = [gy for gy in range(y//step+1, (y+h)//step+1) if y+5 <= gy*step <= y+h-5]
        return sorted(rows, key=lambda gy: (abs(gy*step-(y+h/2)), -gy if down else gy))

    @staticmethod
    def no_path(source, target):
        raise NoPath(source, target)

    def route(self, source, target, kind):
        step = self.step
        trunk_steps, trunk_points = self.trunks[source, kind]
        ax, ay, aw, ah, *_ = self.cards[source]
        bx, by, _, bh, *_ = self.cards[target]
        tip_x = bx - TIP_GAP
        start_x = (ax+aw)//step+1
        stop_x = int((tip_x-minimum_approach(kind))//step)
        goals, channels = {}, set()
        ports = self.ports(by, bh)
        if kind != 'Parallel' and self.arrivals[target] > 1:
            # Occupy outer ports first so a centered head cannot block both.
            ports.sort(key=lambda gy: (-abs(gy*step-(by+bh/2)), abs(gy*step-(ay+ah/2))))
        for i, gy in enumerate(ports):
            if kind != 'Parallel' and any(abs(gy*step-row) < HEAD_SEPARATION for row in self.head_rows[target]):
                continue
            channel = {(gx, gy) for gx in range(stop_x, bx//step)}
            if channel & self.blocked or channel & self.used_points:
                continue
            if any(touches_marker(marker, (stop_x*step, gy*step), (tip_x, gy*step)) for marker in self.markers):
                continue
            area = head_clearance((tip_x, gy*step), kind)
            if area and any(intersects(area, a, b) for path in self.paths for a, b in zip(path, path[1:])):
                continue
            goals[stop_x, gy] = i*6
            channels.update(channel - {(stop_x, gy)})
        if not goals:
            self.no_path(source, target)
        left, top, right, bottom = self.bounds
        low_x, high_x = left//step+1, right//step-1
        low_y, high_y = top//step, bottom//step
        moves = ((1, 0), (0, -1), (0, 1), (-1, 0))
        middle = (by+bh/2)/step

        def estimate(point):
            return abs(stop_x-point[0]) + max(0, abs(middle-point[1])-bh/2/step)

        heap, best, parent = [], {}, {}
        for i, gy in enumerate(self.ports(ay, ah, by > ay)):
            state = (start_x, gy, 0)
            if state[:2] in self.used_points - trunk_points or state[:2] in channels or state[:2] in self.blocked:
                continue
            best[state] = i*6
            heappush(heap, (i*6+estimate(state), i*6, state))
        while heap:
            _, cost, state = heappop(heap)
            if best.get(state) != cost:
                continue
            x, y, direction = state
            if direction == 4:
                break
            if (x, y) in goals and direction != 3:
                done = (x, y, 4)
                total = cost + goals[x, y] + (0 if direction == 0 else 4)
                if total < best.get(done, float('inf')):
                    best[done], parent[done] = total, state
                    heappush(heap, (total, total, done))
            for turn, (dx, dy) in enumerate(moves):
                point = (x+dx, y+dy)
                if turn == 3-direction and {turn, direction} in ({0, 3}, {1, 2}):
                    continue
                if not (low_x <= point[0] <= high_x and low_y <= point[1] <= high_y) or point in self.blocked:
                    continue
                if point in channels or point in self.terminal_points:
                    continue
                move = tuple(sorted(((x, y), point)))
                shared = move in trunk_steps
                if move in self.used_steps and not shared:
                    continue
                crossing = not shared and point in self.used_points - trunk_points or (point in self.shoulders and point not in goals)
                total = cost + 1 + (5 if turn != direction else 0) + (20 if crossing else 0)
                following = (*point, turn)
                if total < best.get(following, float('inf')):
                    best[following], parent[following] = total, state
                    heappush(heap, (total+estimate(point), total, following))
        else:
            self.no_path(source, target)
        lattice = []
        while state in parent:
            state = parent[state]
            lattice.append(state[:2])
        lattice.reverse()
        steps = {tuple(sorted(step)) for step in zip(lattice, lattice[1:])}
        trunk_steps.update(steps)
        trunk_points.update(lattice)
        self.used_steps.update(steps)
        self.used_points.update(lattice)
        arrival = {(gx, lattice[-1][1]) for gx in range(stop_x, bx//step)}
        self.used_points.update(arrival)
        self.terminal_points.update(arrival)
        points = [(ax+aw+1, lattice[0][1]*step), *((x*step, y*step) for x, y in lattice), (tip_x, lattice[-1][1]*step)]
        corners = [points[0]]
        for a, b, c in zip(points, points[1:], points[2:]):
            if not (a[0] == b[0] == c[0] or a[1] == b[1] == c[1]):
                corners.append(b)
        points = [*corners, points[-1]]
        self.paths.append(points)
        if kind != 'Parallel':
            self.head_rows[target].append(points[-1][1])
        return points
