from .. import beamline
from .. import config as cfg
from .. import counter
from .. import driftchamber as dc
from .. import misc
from .. import shs

#______________________________________________________________________________
def draw():
  ''' Plan view of the setup in the K1.8BR beam line. '''
  if cfg.draw_scale:
    misc.draw_scale()
  misc.draw_zaxis()
  # misc.draw_ff()
  shs.draw()
  counter.draw()
  beamline.draw()
  dc.draw()
