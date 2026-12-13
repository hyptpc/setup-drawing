from .. import config as cfg
from .. import psdraw as pd
from ..detector import bht
from ..detector import htof
from ..detector import lh2

# Detector drawings selected by the "detector" key of the preset.
DETECTORS = {
  'bht': bht.draw,
  'htof': htof.draw,
  'lh2': lh2.draw,
}

#______________________________________________________________________________
def run():
  ''' Write the PostScript of the detector figure to stdout. '''
  name = getattr(cfg, 'detector', None)
  draw = DETECTORS.get(name)
  if draw is None:
    raise SystemExit(f'unknown detector "{name}"; '
                     f'supported: {", ".join(DETECTORS)}')
  pd.initialize(f'{name} detector figure ({cfg.variant})')
  draw()
  pd.finalize()
