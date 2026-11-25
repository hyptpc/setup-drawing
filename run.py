#!/usr/bin/env python3

import sys

from module import config as cfg
from module import pshelper as ps
from module.figure import k18br

# Drawing selected by the "figure" key of the preset.
FIGURES = {
  'k18br': k18br.draw,
}

#______________________________________________________________________________
def main():
  cfg.load(sys.argv[1] if len(sys.argv) > 1 else None)
  draw = FIGURES.get(cfg.figure)
  if draw is None:
    sys.exit(f'unknown figure "{cfg.figure}"; '
             f'supported: {", ".join(FIGURES)}')
  ps.initialize()
  draw()
  ps.finalize()

#______________________________________________________________________________
if __name__ == "__main__":
  main()
