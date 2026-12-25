"""Alternating whole-process comparisons with the third entry."""
import argparse
import os
from pathlib import Path

from bench import ROOT, run
from cases import SEEDS

SEEDS.update(tune=48263971, matched=3041927, last=75812063)

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('a', type=Path, nargs='?', default=ROOT / 'main.py')
    cli.add_argument('b', type=Path, nargs='?', default=ROOT / 'lab/third.py')
    cli.add_argument('--cpu', type=int, default=min(os.sched_getaffinity(0)))
    cli.add_argument('--data', choices=list(SEEDS), default='tune')
    cli.add_argument('-n', '--rounds', type=int, default=160)
    args = cli.parse_args()
    if args.rounds < 2:
        cli.error('Two or more rounds required')
    run(args)
