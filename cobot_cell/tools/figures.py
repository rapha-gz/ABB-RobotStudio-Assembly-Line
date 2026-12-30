"""Plots of the report
python figures.py ../report/fig"""
import math
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
import simlog

OUT = sys.argv[1]
BLUE, ORANGE, GREY = '#1f4e96', '#c8581a', '#777777'
RED, YELLOW, GREEN = '#d6322e', '#f2b600', '#2f9e4f'
plt.rcParams.update({'font.family': 'STIXGeneral', 'mathtext.fontset': 'stix', 'font.size': 9, 'axes.linewidth': .6, 'lines.linewidth': 1.2,
                     'xtick.direction': 'in', 'ytick.direction': 'in', 'legend.frameon': False, 'savefig.bbox': 'tight', 'savefig.pad_inches': .03})


def save(f, name):
    f.savefig(os.path.join(OUT, name + '.pdf'))
    plt.close(f)


def layout():
    f, ax = plt.subplots(figsize=(4.6, 3.75))
    ax.set_aspect('equal')
    for r, c in ((M.R_YEL, YELLOW), (M.R_RED, RED)):
        ax.add_patch(Circle((0, 0), r, fc=c, alpha=.15, ec='none'))
        ax.add_patch(Circle((0, 0), r, fc='none', ec=c, lw=1.2))
    ax.add_patch(Circle((0, 0), .95, fc='none', ec='k', lw=.7, ls='--'))
    ax.add_patch(Rectangle((-.8, -.32), 1.65, 1.14, fc='#e2e4e6', ec='k', lw=.6))
    ax.add_patch(Rectangle((.40, -.21), .30, .42, fc='#5b6168', ec='none'))
    for i, c in enumerate(('#94d369', '#0080ff', '#e62828')):
        ax.add_patch(Rectangle((.42, (i - 1) * .14 - .025), .26, .05, fc=c, ec='none'))
    for a, n in ((60, 'S'), (108, 'M'), (156, 'L')):
        t = math.radians(a)
        x, y = .6 * math.cos(t), .6 * math.sin(t)
        p = [(x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t)) for u, v in ((-.14, -.14), (.14, -.14), (.14, .14), (-.14, .14))]
        ax.add_patch(Polygon(p, fc='#d3ad7c', ec='k', lw=.5))
        ax.text(x, y - .01, n, ha='center', va='center', fontsize=6)
    ax.add_patch(Circle((0, 0), .09, fc='k'))
    ax.add_patch(Rectangle((4.52, -.75), .65, 1.5, fc='#e8dcc0', ec='k', lw=.6))
    ax.add_patch(Rectangle((4.55, .975), .60, .95, fc='#e2e4e6', ec='k', lw=.6))
    ax.add_patch(Rectangle((4.65, -1.3), .4, .4, fc='#e7b0ae', ec='k', lw=.6))
    for x, y in ((.90, -.37), (-.85, .87)):
        ax.add_patch(Rectangle((x - .06, y - .06), .12, .12, fc='#f2c400', ec='k', lw=.6))
    ax.annotate('', xy=(1.12, 0), xytext=(4.2, 0), arrowprops=dict(arrowstyle='<->', lw=.8))
    ax.text(2.0, .1, '3.1 m', ha='center', fontsize=8)
    ax.plot(4.2, 0, 'o', ms=5, color=BLUE)

    def lab(t, xy, xt):
        ax.annotate(t, xy=xy, xytext=xt, fontsize=8, ha='center', va='center', arrowprops=dict(arrowstyle='-', lw=.5, shrinkA=1, shrinkB=0))
    lab('GoFa', (0, -.09), (-1.2, -1.0))
    lab('tray', (.55, -.21), (.45, -1.25))
    lab('boxes', (-.25, .72), (-.5, 1.65))
    lab('scanner', (-.85, .87), (-1.75, 1.3))
    lab('scanner', (.90, -.43), (1.65, -.95))
    lab('bench', (5.17, 0), (5.8, 0))
    lab('trolley', (5.15, 1.45), (5.8, 1.9))
    lab('rejects', (5.05, -1.1), (5.8, -1.5))
    lab('operator', (4.2, -.08), (4.0, -1.0))
    ax.text(0, -M.R_RED + .42, 'stop, 2.75 m', ha='center', fontsize=8)
    ax.text(0, -M.R_YEL + .42, '250 mm/s, 3.80 m', ha='center', fontsize=8)
    ax.set_xlim(-4, 6.3)
    ax.set_ylim(-4, 4)
    ax.set_xlabel('x (m)')
    ax.set_ylabel('y (m)')
    save(f, 'layout')


def load():
    f, ax = plt.subplots(figsize=(3.9, 2.9))
    for m, p in M.LD.items():
        ax.plot([a for a, _ in p], [b for _, b in p], color=BLUE if m == 1.5 else '#a9a9a9', lw=1.4 if m == 1.5 else .8)
        ax.text(.004, p[0][1] + .003, '%.1f kg' % m, fontsize=7, color='k' if m == 1.5 else GREY)
    for d, t, mk, dy in ((M.LOAD_EMPTY, 'gripper, %.2f kg', 'o', -.012), (M.LOAD_FULL, 'gripper + carton, %.2f kg', 's', .012)):
        ax.plot(d['L'] + .0015, d['z'], mk, ms=5, color=ORANGE, clip_on=False, zorder=5)
        ax.annotate(t % d['m'], xy=(d['L'] + .004, d['z']), xytext=(.135, d['z'] + dy), fontsize=8, va='center',
                    arrowprops=dict(arrowstyle='-', lw=.5), bbox=dict(fc='white', ec='none', pad=1), zorder=6)
    ax.set_xlim(0, .27)
    ax.set_ylim(0, .34)
    ax.set_xlabel('L (m)')
    ax.set_ylabel('Z (m)')
    save(f, 'load')


def speed():
    f, ax = plt.subplots(2, 3, figsize=(6.7, 3.0), sharex='col', sharey='row', gridspec_kw=dict(hspace=.12, wspace=.07))
    for j, (name, title) in enumerate((('initial', '(a) initial version'), ('final', '(b) final version'), ('early', '(c) operator comes back early'))):
        r = simlog.read(name)
        x = [q['t'] for q in r]
        ax[0][j].plot(x, [q['sep'] for q in r], color=BLUE)
        ax[1][j].plot(x, [1000 * q['v'] for q in r], color=ORANGE, lw=.8)
        ax[0][j].set_title(title, fontsize=9)
        ax[0][j].set_xlim(0, min(x[-1], 60))
        ax[0][j].set_xticks(range(0, 60, 20))
        ax[1][j].set_xlabel('t (s)')
        red = [q['sep'] < M.R_RED for q in r]
        i = 0
        while i < len(r):
            k = i
            while k < len(r) and red[k]:
                k += 1
            if k > i:
                for a in ax[:, j]:
                    a.axvspan(x[i], x[k - 1], color=RED, alpha=.12, lw=0)
            i = max(k, i + 1)
        for v in (M.R_RED, M.R_YEL):
            ax[0][j].axhline(v, color='k', lw=.6, ls='--')
        ax[1][j].axhline(250, color='k', lw=.6, ls='--')
    ax[0][1].text(25, M.R_YEL - .08, '3.80 m', ha='center', va='top', fontsize=7)
    ax[0][1].text(25, M.R_RED - .08, '2.75 m', ha='center', va='top', fontsize=7)
    ax[0][0].set_ylim(0, 4.7)
    ax[1][0].set_ylim(0, 1100)
    ax[0][0].set_ylabel('distance (m)')
    ax[1][0].set_ylabel('TCP speed (mm/s)')
    save(f, 'speed')


def sequence():
    """who does what in the first minute of the final simulation"""
    r = simlog.read('final')
    T = 60
    walking = {id(q): abs(q['sep'] - p['sep']) > 1e-4 for p, q in zip([r[0]] + r[:-1], r)}
    idle = set()        # arm at rest for more than 1.2 s in the green zone: no cartons on the tray
    i = 0
    while i < len(r):
        k = i
        while k < len(r) and r[k]['v'] < .004 and not r[k]['yellow']:
            k += 1
        if k > i and r[k - 1]['t'] - r[i]['t'] > 1.2:
            idle.update(id(q) for q in r[i:k])
        i = max(k, i + 1)

    def bars(key):
        o = [[key(r[0]), r[0]['t'], 0]]
        for q in r:
            o[-1][2] = q['t']
            if key(q) != o[-1][0]:
                o.append([key(q), q['t'], q['t']])
        return o
    op = bars(lambda q: 'walk' if walking[id(q)] else 'load tray' if q['sep'] < 2 else 'inspect and fold')
    ro = bars(lambda q: 'stopped' if q['red'] else '250 mm/s' if q['yellow'] else 'waiting' if id(q) in idle else 'full speed')
    C = {'inspect and fold': '#e6eaf2', 'walk': '#9fb3d9', 'load tray': BLUE, 'full speed': GREEN, 'waiting': '#d6ead9', '250 mm/s': YELLOW, 'stopped': RED}
    f, ax = plt.subplots(figsize=(6.5, 1.35))
    for y, row in ((1, op), (0, ro)):
        for k, a, b in row:
            if a < T:
                ax.barh(y, min(b, T) - a, left=a, height=.6, color=C[k], ec='k', lw=.4)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(['GoFa', 'operator'])
    ax.set_xlim(0, T)
    ax.set_xlabel('t (s)')
    ax.legend([Rectangle((0, 0), 1, 1, fc=c, ec='k', lw=.4) for c in C.values()], list(C), ncol=7, loc='lower center', bbox_to_anchor=(.48, .98), fontsize=7.5, handlelength=1, columnspacing=.9, handletextpad=.4)
    save(f, 'sequence')


def payback():
    f, ax = plt.subplots(figsize=(3.9, 2.6))
    for s, st in ((1, ':'), (2, '-'), (3, '--')):
        r = M.roi(s)
        ax.plot(range(6), [(k * r['net'] - r['inv']) / 1000 for k in range(6)], st, color=BLUE, marker='o', ms=3, label='%d shift%s' % (s, 's' if s > 1 else ''))
    ax.axhline(0, color='k', lw=.6)
    ax.set_xlim(0, 5)
    ax.set_xlabel('years')
    ax.set_ylabel('thousand EUR')
    ax.legend(fontsize=8)
    save(f, 'payback')


for g in (layout, load, speed, sequence, payback):
    g()
