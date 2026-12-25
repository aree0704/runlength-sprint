"""Run the usual distributions with the variant seed for a controlled comparison."""
import os
import sys
from argparse import Namespace

from bench import ROOT, run
from cases import SEEDS

if __name__ == '__main__':
    SEEDS['matched'] = SEEDS['variant']
    cpu = int(sys.argv[1]) if len(sys.argv) > 1 else min(os.sched_getaffinity(0))
    run(Namespace(a=ROOT / 'main.py', b=ROOT / 'lab/second.py',
                  cpu=cpu, rounds=240, data='matched'))
