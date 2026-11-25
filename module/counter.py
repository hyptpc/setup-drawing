import math

from . import beamline
from . import config as cfg
from . import geomhelper as geom
from . import pshelper as ps

#______________________________________________________________________________
def draw():
  ''' Draw the counters listed in cfg.counters (in that order) and, with
  draw_ftof, the forward arm. '''
  ps.comment('Counter')
  for name in cfg.counters:
    if name not in COUNTERS:
      raise SystemExit(f'unknown counter "{name}"; '
                       f'supported: {", ".join(COUNTERS)}')
    COUNTERS[name]()
  if cfg.draw_ftof:
    draw_cvc()
    draw_sac3()
    draw_sfv()

#______________________________________________________________________________
def draw_bac():
  ps.comment('BAC')
  # x, y = geom.ff_to_xy(-603)
  # with ps.transform(x, y, geom.ff_angle):
  #   w = 147 / 2
  #   t = 120 / 2 # real thickness is 5
  #   ps.draw_box(w, t, cfg.color_light_gray)
  x, y = geom.ff_to_xy(-648)
  with ps.transform(x, y, geom.ff_angle):
    w = 115 / 2
    t = 30 / 2 # real thickness is 5
    ps.draw_box(w, t, cfg.color_white)
    ps.draw_tag('BAC', 0, 60, -5, 3)

#______________________________________________________________________________
def draw_bh2():
  ps.comment('BH2')
  x, y = geom.ff_to_xy(-746)
  n_seg = 15
  w = 14 / 2
  t = 5 / 2
  with ps.transform(x, y, geom.ff_angle):
    ps.translate_xy(-(n_seg-1)*w, 0)
    with ps.transform():
      for i in range(n_seg):
        ps.draw_box(w, t, cfg.color_white)
        ps.translate_xy(2*w, 0)
    ps.draw_tag('BH2', 0, 110, -10, 7)

#______________________________________________________________________________
def draw_bht():
  ps.comment('BHT')
  # Beam hodoscope just downstream of D3, 1470 mm upstream of the D4
  # entrance-face crossing (refs overview probe).
  l_bht = 1470
  w = 200 / 2
  t = 20 / 2
  with beamline.d4_upstream_frame() as phi_e:
    ps.translate_xy(0, l_bht)
    ps.draw_box(w, t, cfg.color_white)
    ps.draw_tag('BHT', 4 * phi_e - 180, w + 20, 0, 5)

#______________________________________________________________________________
def _ftof_shift():
  if getattr(cfg, 'ftof_compress', True):
    return getattr(cfg, 'ftof_shift', 0)
  return 0

#______________________________________________________________________________
def draw_cvc():
  # ps.comment('CVC')
  ps.comment('FTOF')
  s = _ftof_shift()
  x, y = geom.ff_to_xy(13918 - s)
  n_seg = 34
  w = 100 / 2
  t = 30 / 2
  r_pmt = 2 * 25.4 / 2
  with ps.transform(x, y, geom.ff_angle):
    ps.translate_xy(-(n_seg-1)*w, 0)
    with ps.transform():
      for i in range(n_seg):
        ps.draw_box(w, t, cfg.color_white)
        if cfg.draw_pmt:
          ps.draw_circle(r_pmt, cfg.color_light_gray)
        ps.translate_xy(2*w, 0)
    # ps.draw_tag('CVC', 0, 500, 0, 200)
    ps.draw_tag('FTOF', 0, 350, 0, 200)

#______________________________________________________________________________
def draw_kvc():
  ps.comment('KVC')
  x, y = geom.ff_to_xy(460)
  w = 210 / 2
  t = 20 / 2
  with ps.transform(x, y, geom.ff_angle):
    ps.translate_xy(-216, 0)
    ps.draw_box(w, t, cfg.color_white)
    ps.draw_tag('KVC', 0, 110, 10, -6)

#______________________________________________________________________________
def draw_sac3():
  ps.comment('SAC3')
  s = _ftof_shift()
  x, y = geom.ff_to_xy(14100 - s)
  w = 400 / 2
  t = 120 / 2
  n_pmt = 8
  r_pmt = 2 * 25.4 / 2
  dy = 40
  x_margin = 10
  with ps.transform(x, y, geom.ff_angle):
    ps.draw_box(w, t, cfg.color_white)
    ps.translate_xy(-w+r_pmt+x_margin, dy/2)
    # if cfg.draw_pmt:
    #   for i in range(n_pmt):
    #     ps.draw_circle(r_pmt, cfg.color_light_gray)
    #     ps.translate_xy((w-r_pmt-x_margin)/(n_pmt-1)*2,
    #                     -dy if i%2 == 0 else dy)
    # ps.draw_tag('SAC', 0, 300, 0, 200)

#______________________________________________________________________________
def draw_sfv():
  ps.comment('SFV')
  s = _ftof_shift()
  x, y = geom.ff_to_xy(14200 - s)
  n_seg = 6
  w = 70 / 2
  t = 10 / 2
  r_pmt = 1 * 25.4 / 2
  dy = 3 * t
  with ps.transform(x, y, geom.ff_angle):
    ps.translate_xy(-(n_seg-1)*w, dy)
    with ps.transform():
      for i in range(n_seg):
        ps.draw_box(w+2, t, cfg.color_white)
        if cfg.draw_pmt:
          ps.draw_circle(r_pmt, cfg.color_light_gray)
        ps.translate_xy(2*w, -dy if i%2 == 0 else dy)
    ps.draw_tag('SAC/SFV', 0, 200, 200, 200)

#______________________________________________________________________________
# Counters added for E45/E104 (April 2026). Positions: FF frame of
# DCGeomParam_e72_20260413 (lines 3007, 3011, 3012); its x is positive
# to the beam left and is drawn as -x here, as for the KVC.
# TODO: T1 and T2 sizes are placeholders until the detector notes are
# available; the T2 side (+x in the geometry file, -x in the April 2026
# shift log) is to be confirmed.
T1_Z, T1_X = 549.2, 1.5
T1_W, T1_T = 60, 5                   # placeholder size [mm]
T2_Z, T2_X = 200.0, 84.0
T2_W, T2_T = 60, 5                   # placeholder size [mm]
# SCH: identical to the J-PARC E07 SCH; 64 EJ-212 bars of 11.5 mm
# overlapping by 1 mm (sensitive width 673 mm), 2 mm thick (drawn
# thicker for visibility, as for the other counters).
SCH_Z, SCH_X = 1572.0, 400.0
SCH_W, SCH_T = 673, 20

#______________________________________________________________________________
def draw_t1():
  ps.comment('T1')
  x, y = geom.ff_to_xy(T1_Z)
  with ps.transform(x, y, geom.ff_angle):
    ps.translate_xy(-T1_X, 0)
    ps.draw_box(T1_W / 2, T1_T / 2, cfg.color_white)
    ps.draw_tag('T1', 0, T1_W / 2 + 10, 0, -4)

#______________________________________________________________________________
def draw_t2():
  ps.comment('T2')
  x, y = geom.ff_to_xy(T2_Z)
  with ps.transform(x, y, geom.ff_angle):
    ps.translate_xy(-T2_X, 0)
    ps.draw_box(T2_W / 2, T2_T / 2, cfg.color_white)
    ps.draw_tag('T2', 0, T2_W / 2 + 10, 0, 4)

#______________________________________________________________________________
def draw_sch():
  ps.comment('SCH')
  x, y = geom.ff_to_xy(SCH_Z)
  with ps.transform(x, y, geom.ff_angle):
    ps.translate_xy(-SCH_X, 0)
    ps.draw_box(SCH_W / 2, SCH_T / 2, cfg.color_white)
    ps.draw_tag('SCH', 0, SCH_W / 2 + 10, 0, 4)

#______________________________________________________________________________
# Counters selectable with the counters key of a preset.
COUNTERS = {
  'bac': draw_bac,
  'bh2': draw_bh2,
  'kvc': draw_kvc,
  'bht': draw_bht,
  't1': draw_t1,
  't2': draw_t2,
  'sch': draw_sch,
}
