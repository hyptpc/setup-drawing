#!/usr/bin/env python3

import sys

from module import config as cfg
from module.figure import detector
from module.figure import k18br
from module.figure import trigger

# Drawing selected by the "figure" key of the preset; each writes its
# output (PostScript or TikZ) to stdout.
FIGURES = {
  'k18br': k18br.run,
  'trigger': trigger.run,
  'detector': detector.run,
}

#______________________________________________________________________________
def main():
  cfg.load(sys.argv[1] if len(sys.argv) > 1 else None)
  run = FIGURES.get(cfg.figure)
  if run is None:
    sys.exit(f'unknown figure "{cfg.figure}"; '
             f'supported: {", ".join(FIGURES)}')
  run()

#______________________________________________________________________________
if __name__ == "__main__":
  main()
