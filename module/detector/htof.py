''' HTOF (hyperon time-of-flight hodoscope): (a) plan view of the
octagonal array, (b) upstream face with the beam window seen along
the beam, (c) cross sections of a side slat and a corner slat.

Source: S. H. Kim, PhD thesis, Korea University (2021):
- Sec. 3.6.3: EJ-232 slats of 1000 mm forming an octagonal pipe with
  four slats on each side; 70 x 10 mm2 over the central 800 mm,
  tapered over 100 mm at both ends to 35 x 4 mm2 (top face only; the
  bottom face is flat); corner slats meet at 22.5 deg with 70 mm on
  the inner surface; beam window two slats wide and 112 mm high on the
  upstream side; 34 segments.
- Fig. 3.39 (a): side slat 70 / 35 / 10 / 4; corner slat 74.14 outer,
  70 inner, bevel 67.5 deg.
- Sec. 4 (HTOF installation): window slats 450 mm (upper, including
  the light guide) and 438 mm (lower); beam axis 62 mm below the top
  and 50 mm above the bottom of the window.
The readout at the window ends of the short slats is not drawn (its
geometry is not in the source).
Plan view: inner side 284 mm (thesis Fig. 3.39 (b)), i.e. 342.8 mm
from the axis, which the 2025 survey confirms (inner faces of the +x
and -x walls 342.8 and 345.0 mm from x0; HypTPC wiki
log:e72-position-survey, pos_info.pdf p2); the four slats of a side
are spaced evenly.
The corner bevel 10 tan(22.5 deg) = 4.14 mm reproduces the 74.14 mm of
Fig. 3.39 (a). The staggered window slats are not drawn.
Segment numbers (from 1) follow the E72 Geant4 geometry
(DetectorConstruction.cc, copy number + 1): 1-6 on the upstream side
from +x (left with the beam upward) to -x, 2-5 being the window slats,
then four per side toward the -x side.
These are E42 values; whether the HTOF is unchanged is to be
confirmed.
'''

import math

from .. import config as cfg
from .. import psdraw as pd

N_SIDE = 8
N_PER_SIDE = 4
SLAT_W = 70.0         # mm, inner-surface width
SLAT_T = 10.0         # mm, thickness
SLAT_L = 1000.0       # mm, length
TAPER_L = 100.0       # mm, tapered part at each end
END_W = 35.0          # mm, width at the end face
END_T = 4.0           # mm, thickness at the end face
CORNER_ANGLE = 22.5   # deg, half of the octagon exterior angle
BEVEL = SLAT_T * math.tan(math.radians(CORNER_ANGLE))   # 4.14 mm
CORNER_OUTER = SLAT_W + BEVEL                            # 74.14 mm
BEVEL_DEG = 90 - CORNER_ANGLE                            # 67.5 deg
WIN_UPPER = 450.0     # mm, upper window slat (with light guide)
WIN_GAP = 112.0       # mm, window height
WIN_LOWER = 438.0     # mm, lower window slat
BEAM_FROM_TOP = 62.0  # mm, beam axis below the top of the window
N_SEG = (N_SIDE * N_PER_SIDE - 2) + 4   # 34 segments
N_UPSTREAM = 6        # segments on the upstream side
WINDOW_SLATS = (1, 2)  # central slats of the upstream side
INNER_SIDE = 284.0    # mm, inner side of the octagon (Fig. 3.39 (b))
HALF_SIDE = INNER_SIDE / 2
SLAT_GAP = (INNER_SIDE - N_PER_SIDE * SLAT_W) / (N_PER_SIDE - 1)
APOTHEM = HALF_SIDE / math.tan(math.radians(CORNER_ANGLE))

#______________________________________________________________________________
def _style():
  return dict(size=cfg.label_size, lw=cfg.dim_line_width,
              head=cfg.dim_head, tick=cfg.dim_tick, gap=cfg.dim_gap)

#______________________________________________________________________________
def _slat_outline(k):
  ''' Slat k of a side in (t, n): t along the side, n outward from the
  center; the end slats are beveled toward the corners. '''
  t0 = -HALF_SIDE + k * (SLAT_W + SLAT_GAP)
  t1 = t0 + SLAT_W
  a, b = APOTHEM, APOTHEM + SLAT_T
  lo = t0 - BEVEL if k == 0 else t0
  hi = t1 + BEVEL if k == N_PER_SIDE - 1 else t1
  return [(t0, a), (t1, a), (hi, b), (lo, b)]

#______________________________________________________________________________
def _segment(j, k):
  ''' Segment number (from 1) of slat k on side j, window slats
  excluded. '''
  if j == 0:
    return 1 if k == 0 else N_UPSTREAM
  return N_UPSTREAM + (j - 1) * N_PER_SIDE + k + 1

#______________________________________________________________________________
def draw_plan(cx, cy):
  ''' Plan view centered at (cx, cy); side 0 is upstream (bottom) and
  the beam goes upward. '''
  s = cfg.htof_plan_scale
  for j in range(N_SIDE):
    theta = math.radians(-90 + 360 / N_SIDE * j)
    nx, ny = math.cos(theta), math.sin(theta)
    tx, ty = -ny, nx
    for k in range(N_PER_SIDE):
      pts = [(cx + (n * nx + t * tx) * s, cy + (n * ny + t * ty) * s)
             for t, n in _slat_outline(k)]
      window = j == 0 and k in WINDOW_SLATS
      pd.polygon(pts, fill=cfg.color_htof_window if window
                 else cfg.color_scint, lw=cfg.bar_line_width)
    # segment numbers of the end slats, outside the octagon
    rn = (APOTHEM + SLAT_T) * s + cfg.htof_number_gap
    for k in (0, N_PER_SIDE - 1):
      t = (-HALF_SIDE + k * (SLAT_W + SLAT_GAP) + SLAT_W / 2) * s
      pd.text(cx + rn * nx + t * tx, cy + rn * ny + t * ty,
              str(_segment(j, k)), cfg.label_size)
  r_out = (APOTHEM + SLAT_T) * s
  # beam from below into the window
  y0 = cy - r_out - cfg.htof_beam_length
  pd.arrow(cx, y0, cx, cy - APOTHEM * s * cfg.htof_beam_stop,
           cfg.beam_line_width, cfg.beam_head, cfg.color_beam)
  pd.text(cx + cfg.label_pad, y0 + cfg.label_pad * 2, 'Beam',
          cfg.label_size, 'l', color=cfg.color_beam)
  # window label with a leader to the window slats
  xw = cx - SLAT_W * s
  yw = cy - (APOTHEM + SLAT_T) * s
  xl = cx - r_out - cfg.htof_label_dx
  yl = yw - cfg.htof_label_dy
  pd.line(xw, yw, xl + cfg.label_pad, yl, cfg.leader_line_width)
  pd.text(xl, yl, 'Beam window', cfg.label_size, 'r')
  pd.text(cx, cy, f'{N_SEG} segments', cfg.label_size)
  # inner side of the downstream face
  yd = cy + APOTHEM * s - cfg.dim_offset
  pd.dim_h(cx - HALF_SIDE * s, cx + HALF_SIDE * s, yd, f'{INNER_SIDE:g}',
           below=True, **_style())
  return r_out

#______________________________________________________________________________
def _taper_column(x, y_bot, length, s, top=True, bottom=True, fill=None):
  ''' Front view of one slat column of the given length (mm) from
  y_bot (page): 70 mm wide, narrowing to 35 mm over the tapered ends
  that carry the readout. '''
  w, e, tl = SLAT_W * s, END_W * s, TAPER_L * s
  y_top = y_bot + length * s
  xc = x + w / 2
  pts = []
  if bottom:
    pts += [(xc - e / 2, y_bot), (xc + e / 2, y_bot),
            (x + w, y_bot + tl)]
  else:
    pts += [(x, y_bot), (x + w, y_bot)]
  if top:
    pts += [(x + w, y_top - tl), (xc + e / 2, y_top),
            (xc - e / 2, y_top), (x, y_top - tl)]
  else:
    pts += [(x + w, y_top), (x, y_top)]
  if bottom:
    pts += [(x, y_bot + tl)]
  pd.polygon(pts, fill=fill, lw=cfg.bar_line_width)

#______________________________________________________________________________
def draw_window(x0, y0):
  ''' Upstream face seen along the beam; (x0, y0) is the lower-left
  corner of the slats (bottom end of the left column). '''
  s = cfg.htof_window_scale
  st = _style()
  w = SLAT_W * s
  for k in range(N_PER_SIDE):
    x = x0 + k * w
    if k in WINDOW_SLATS:
      _taper_column(x, y0, WIN_LOWER, s, top=False,
                    fill=cfg.color_htof_window)
      _taper_column(x, y0 + (WIN_LOWER + WIN_GAP) * s, WIN_UPPER, s,
                    bottom=False, fill=cfg.color_htof_window)
    else:
      _taper_column(x, y0, SLAT_L, s, fill=cfg.color_scint)
  h = SLAT_L * s
  y_beam = y0 + (SLAT_L - WIN_UPPER - BEAM_FROM_TOP) * s
  pd.beam_into(x0 + 2 * w, y_beam, cfg.beam_mark_radius,
               cfg.beam_line_width, cfg.color_beam)
  pd.text(x0 - cfg.label_pad, y_beam, 'Beam', cfg.label_size, 'r',
          color=cfg.color_beam)
  # dimensions: overall length on the left (outside the beam label),
  # window slats on the right, one slat width below
  xl = x0 - cfg.htof_window_dim_dx
  pd.dim_v(xl, y0, y0 + h, f'{SLAT_L:g}', **st)
  xr = x0 + N_PER_SIDE * w + cfg.dim_offset
  ya = y0 + WIN_LOWER * s
  yb = ya + WIN_GAP * s
  for lo, hi, val in ((y0, ya, WIN_LOWER), (ya, yb, WIN_GAP),
                      (yb, y0 + h, WIN_UPPER)):
    pd.dim_v(xr, lo, hi, f'{val:g}', right=True, **st)
  pd.dim_h(x0, x0 + w, y0 - cfg.dim_offset, f'{SLAT_W:g}', below=True,
           **st)
  return N_PER_SIDE * w

#______________________________________________________________________________
def _section(x0, y0, s, corner):
  ''' Cross section at the center (solid) and the end face (dashed).
  The lower face is the inner one (70 mm); the end face is flush with
  the outer (upper) face, as in thesis Fig. 3.39 (a), so the thickness
  taper is on the inner side. corner: bevel on the right end. '''
  st = _style()
  w, t = SLAT_W * s, SLAT_T * s
  right = (CORNER_OUTER if corner else SLAT_W) * s
  pd.polygon([(x0, y0), (x0 + w, y0), (x0 + right, y0 + t),
              (x0, y0 + t)], fill=cfg.color_scint, lw=cfg.bar_line_width)
  xe = x0 + (SLAT_W - END_W) / 2 * s
  ye = y0 + t - END_T * s
  pd.polyline([(xe, y0 + t), (xe, ye), (xe + END_W * s, ye),
               (xe + END_W * s, y0 + t)],
              cfg.dim_line_width, dash=cfg.htof_dash)
  pd.dim_h(x0, x0 + w, y0 - cfg.dim_offset, f'{SLAT_W:g}', below=True,
           **st)
  top = f'{CORNER_OUTER:.2f}' if corner else ''
  if corner:
    pd.dim_h(x0, x0 + right, y0 + t + cfg.dim_offset, top, **st)
  pd.dim_h(xe, xe + END_W * s, y0 + t + cfg.dim_offset
           + (cfg.dim_offset + cfg.dim_gap if corner else 0),
           f'{END_W:g}', **st)
  pd.dim_v(x0 - cfg.dim_offset, y0, y0 + t, f'{SLAT_T:g}', **st)
  if not corner:
    pd.dim_v(x0 + w + cfg.dim_offset, ye, y0 + t, f'{END_T:g}',
             right=True, **st)
  else:
    pd.text(x0 + w + cfg.label_pad * 2, y0 + t / 2, f'{BEVEL_DEG:g}°',
            cfg.label_size, 'l')
  return right

#______________________________________________________________________________
def draw_sections(x0, y0):
  ''' Side slat at (x0, y0) and corner slat to its right. '''
  s = cfg.htof_section_scale
  w = _section(x0, y0, s, corner=False)
  _section(x0 + w + cfg.htof_section_gap, y0, s, corner=True)

#______________________________________________________________________________
def draw():
  ''' Panels at the positions of cfg.htof_layout {view: [x, y]}. '''
  views = {'plan': draw_plan, 'window': draw_window,
           'section': draw_sections}
  for k, (view, xy) in enumerate(cfg.htof_layout.items()):
    if view not in views:
      raise SystemExit(f'unknown HTOF view "{view}"; '
                       f'supported: {", ".join(views)}')
    views[view](*xy)
    if cfg.panel_labels:
      lx, ly = cfg.htof_panel_xy[view]
      pd.text(lx, ly, f'({chr(ord("a") + k)})', cfg.label_size, 'l')
