"""Cycle times, stop times and shirts per hour from the logs. Writes measured.json, which model.py reads.

python measure.py
"""
import csv
import json
import math
import os

import simlog

HERE = os.path.dirname(os.path.abspath(__file__))
RED, YELLOW = 2.75, 3.80
ROBOT_X = 10.8          # position of the GoFa in the station (m)


def edges(log, key, rising):
    """times at which a signal changes"""
    return [q['t'] for p, q in zip(log, log[1:]) if p[key] != q[key] and (p[key] < .5 < q[key]) == rising]


def packed(log, until):
    # the gripper opens once during the first 2 s, that is not a carton
    return sum(1 for t in edges(log, 'gripped', False) if 2 < t <= until)


def cycles(log):
    """(release, grip, next release) for the cycles done completely in the green zone and without waiting"""
    grips, releases = edges(log, 'gripped', True), edges(log, 'gripped', False)
    out = []
    for start, end in zip(releases, releases[1:]):
        grip = next((t for t in grips if start < t < end), None)
        part = [q for q in log if start <= q['t'] <= end]
        if grip is None or min(q['sep'] for q in part) < YELLOW:
            continue
        still = longest = 0
        for p, q in zip(part, part[1:]):
            still = still + q['t'] - p['t'] if q['v'] < .004 else 0
            longest = max(longest, still)
        if longest <= 1.2:
            out.append((start, grip, end))
    return out


def phases(log, start, grip, end):
    moving = [q['t'] for q in log if start <= q['t'] <= end and q['v'] > .02]
    leaves_box = moving[0]
    at_tray = max(t for t in moving if t < grip)
    leaves_tray = min(t for t in moving if t > grip)
    at_box = moving[-1]
    return at_tray - leaves_box, leaves_tray - at_tray, at_box - leaves_tray, end - at_box + leaves_box - start


def cobot(m):
    initial, final, early, long = (simlog.read(n) for n in ('initial', 'final', 'early', 'long'))
    T = min(initial[-1]['t'], final[-1]['t'])

    found = [(log, c) for log in (initial, final) for c in cycles(log)]
    parts = [phases(log, *c) for log, c in found]
    m['robot_cycle'] = sum(c[2] - c[0] for _, c in found) / len(found)
    m['robot_cycles_n'] = len(found)
    names = ('Move from the box to the tray and descend', 'Close the gripper and check the grip',
             'Lift, transfer and descend into the box', 'Open the gripper and release')
    m['phases'] = [[n, sum(p[i] for p in parts) / len(parts)] for i, n in enumerate(names)]

    for name, log in (('init', initial), ('fin', final)):
        part = [q for q in log if 1 < q['t'] <= T]
        red = [q for q in part if q['sep'] < RED]
        m[name + '_vmax_red'] = 1000 * max(q['v'] for q in red)
        m[name + '_vmax_load'] = 1000 * max(q['v'] for q in part if q['sep'] < 1.6)
        m[name + '_move_pct'] = 100 * sum(q['v'] > .004 for q in red) / len(red)
        m[name + '_packed'] = packed(log, T)
    m['cmp_T'] = T
    m['long_packed'] = packed(long, long[-1]['t'])

    # reaction to the zones, including the test in which the operator comes back early
    m['fin_vmax_red'] = 1000 * max(q['v'] for log in (final, early) for q in log if q['sep'] < RED and q['t'] > 1)
    stop, slow = [], []
    for log in (final, early):
        for t in edges(log, 'red', True):
            after = [q for q in log if q['t'] >= t]
            if after[0]['v'] > .1:
                stop.append(next(q['t'] for q in after[1:] if q['v'] <= .004) - t)
        for t in edges(log, 'yellow', True):
            after = [q for q in log if t <= q['t'] <= t + 1.5]
            if after[0]['v'] > .6:
                slow.append(max(q['t'] for q in after if q['v'] > .27) - t)
    m['t_stop'], m['t_slow'] = max(stop), max(slow)
    visits = list(zip(edges(final, 'yellow', True), edges(final, 'yellow', False)))
    m['zone_time'] = sum(b - a for a, b in visits) / len(visits)

    both = [q for q in initial + final if q['t'] > 5]
    m['j5_min'] = min(abs(q['j5']) for q in both)
    m['j5_max'] = max(abs(q['j5']) for q in both)
    m['r_max'] = max(math.hypot(q['x'] - ROBOT_X, q['y']) for q in both)


def line(name):
    """cycle of each IRB 1300 (shirt arrives - shirt in the basket) and time between shirts"""
    with open(os.path.join(simlog.LOGS, 'line_%s.csv' % name)) as f:
        rows = [(float(r['t']), r['signal'], int(r['value'])) for r in csv.DictReader(f)]
    at = lambda signal, value: [t for t, s, v in rows if s == signal and v == value]
    cycle, arrivals, stacked = {}, [], 0
    for size in 'LMS':
        ready, vacuum = at('ready_' + size, 1), at('vac_' + size, 1)
        drops = [t for t in at('vac_' + size, 0) if t > 1]
        times = []
        for t in drops:
            on = [x for x in vacuum if x < t]
            came = [x for x in ready if x < t and (not on or x <= on[-1])] or [x for x in ready if x < t]
            if came:
                times.append(t - came[-1])
        cycle[size] = sum(times) / len(times)
        arrivals += ready
        stacked += len(drops)
    arrivals.sort()
    return cycle, (arrivals[-1] - arrivals[0]) / (len(arrivals) - 1), stacked, rows[-1][0]


def main():
    m = {}
    before, after = line('original'), line('improved')
    m['line_cycles'] = [[s, before[0][s], after[0][s]] for s in 'LMS']
    m['line_takt_orig'], m['line_takt_final'] = before[1], after[1]
    m['line_rate_orig'], m['line_rate_final'] = 3600 / before[1], 3600 / after[1]
    m['line_n'], m['line_T'] = [before[2], after[2]], [before[3], after[3]]
    cobot(m)
    with open(os.path.join(HERE, 'measured.json'), 'w') as f:
        json.dump(m, f, indent=1)
    for k, v in m.items():
        print(k, v)


if __name__ == '__main__':
    main()
