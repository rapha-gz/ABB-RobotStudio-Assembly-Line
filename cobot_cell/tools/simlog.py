"""Reads the simulation logs in tools/logs"""
import csv
import os
import statistics

LOGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')


def read(name):
    with open(os.path.join(LOGS, name + '.csv')) as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    # the logged TCP speed has isolated spikes, a median of 5 samples removes them
    v = [r['v'] for r in rows]
    for i, r in enumerate(rows):
        r['v'] = statistics.median(v[max(0, i - 2):i + 3])
    return rows
