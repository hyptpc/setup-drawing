''' Liquid-hydrogen target: (a) vertical section through the beam axis
of the cell in the vacuum pipe, (b) horizontal section at the beam
height. Both views are to scale; the beam goes left to right in
both (the beam arrow of (b) is optional).

Source: assembly drawing E72-LH2T-210920-01 and part drawings -02 to
-06 (S. Ishimoto, KEK, 2021-09-19), confirmed as built by the author:
- Kapton cell ID 80 mm, t = 0.25 mm (5 x 0.05 mm), 100 mm between the
  flanges, 503 ml; (A-9) / (A-10) G10 flanges cut from 12 mm plate.
- (A-3) GFRP vacuum pipe OD 100, ID 94, t = 3 mm; thinned to 1.5 mm
  over 100 mm (W(cut) = 100) around the cell; Al-Mylar
  (0.05-0.1 mm) inside.
- (A-4) G10 bottom cap; pipe bottom 97 mm and cap 100 mm below the
  beam axis (assembly drawing, side view).
HypTPC target holder: drawing "E72 target holder version 2"
(Hayashi-Repic, 2022-09-16, HypTPC wiki): G10 pipe phi 107 / 113 mm;
section A-A with two windows of 116 deg (pipe kept over +-32 deg),
one upstream and one downstream; polyimide removed over 100 mm around
the beam center; beam center 121 mm from the closed end; eight nylon
lines of phi 0.5 mm across the windows (note of 2022-09-16). The E72
Geant4 geometry (DetSize_E72_0) agrees.
Not drawn: hydrogen lines, positioning plates (A-6, A-11), the upper
part of the pipe with the cryocooler, the nylon lines of the holder,
and the holder bottom (121 mm below the beam, outside the drawn
range).
'''

import math

from .. import config as cfg
from .. import psdraw as pd

CELL_R = 40.0          # mm, Kapton cell inner radius
CELL_H = 100.0         # mm, cell height between the flanges
KAPTON_T = 0.25        # mm
FLANGE_T = 12.0        # mm, G10 flanges of the cell
PIPE_RI = 47.0         # mm, GFRP pipe inner radius
PIPE_T = 3.0           # mm
WIN_T = 1.5            # mm, thinned wall around the cell
WIN_H = 100.0          # mm, height of the thinned part
PIPE_BOTTOM = -97.0    # mm, pipe end below the beam axis
CAP_BOTTOM = -100.0    # mm, outer face of the bottom cap
CAP_T = 12.0           # mm
VOLUME = '503 ml'
MYLAR_T = f'0.05{pd.HYPHEN}0.1'  # mm, as given in the drawing
MYLAR = f'Al{pd.HYPHEN}Mylar'
HOLDER_RI = 53.5       # mm, HypTPC target holder inner radius
HOLDER_T = 3.0         # mm
HOLDER_WIN_H = 100.0   # mm, window height centered on the beam
HOLDER_WIN_PHI = 116.0  # deg, window opening, up- and downstream

#______________________________________________________________________________
def _style():
  return dict(size=cfg.label_size, lw=cfg.dim_line_width,
              head=cfg.dim_head, tick=cfg.dim_tick, gap=cfg.dim_gap)

#______________________________________________________________________________
def _leader(x0, y0, x1, y1, label):
  ''' Leader from the object point (x0, y0) to a left-aligned label. '''
  pd.line(x0, y0, x1, y1, cfg.leader_line_width)
  pd.text(x1 + cfg.label_pad, y1, label, cfg.label_size, 'l')

#______________________________________________________________________________
def _lh2_label(x, y):
  ''' "LH2" with a subscript 2, centered at (x, y). '''
  pd.text(x, y, 'LH', cfg.label_size, 'r')
  pd.text(x, y - cfg.lh2_sub_drop, '2', cfg.label_size * cfg.lh2_sub_size,
          'l')

#______________________________________________________________________________
def _beam(x0, x1, y):
  pd.arrow(x0, y, x1, y, cfg.beam_line_width, cfg.beam_head,
           cfg.color_beam)
  pd.text(x0, y + cfg.label_pad * 2, 'Beam', cfg.label_size, 'l',
          color=cfg.color_beam)

#______________________________________________________________________________
def draw_side(cx, cy):
  ''' Vertical section with the beam axis at (cx, cy). '''
  s = cfg.lh2_scale
  top = cfg.lh2_pipe_top
  X = lambda x: cx + x * s
  Y = lambda y: cy + y * s
  ro, rw = PIPE_RI + PIPE_T, PIPE_RI + WIN_T
  hw = WIN_H / 2
  for sg in (-1, 1):
    # pipe wall with the thinned window part
    wall = [(ro, PIPE_BOTTOM), (ro, -hw), (rw, -hw), (rw, hw), (ro, hw),
            (ro, top), (PIPE_RI, top), (PIPE_RI, PIPE_BOTTOM)]
    pd.polygon([(X(sg * x), Y(y)) for x, y in wall], fill=cfg.color_frp,
               lw=cfg.bar_line_width)
    pd.line(X(sg * (PIPE_RI - cfg.lh2_mylar_inset)), Y(CAP_BOTTOM + CAP_T),
            X(sg * (PIPE_RI - cfg.lh2_mylar_inset)), Y(top),
            cfg.lh2_mylar_width, cfg.color_mylar)
  # bottom cap: plug in the pipe and a lip below its end
  cap = [(-ro, CAP_BOTTOM), (ro, CAP_BOTTOM), (ro, PIPE_BOTTOM),
         (PIPE_RI, PIPE_BOTTOM), (PIPE_RI, CAP_BOTTOM + CAP_T),
         (-PIPE_RI, CAP_BOTTOM + CAP_T), (-PIPE_RI, PIPE_BOTTOM),
         (-ro, PIPE_BOTTOM)]
  pd.polygon([(X(x), Y(y)) for x, y in cap], fill=cfg.color_g10,
             lw=cfg.bar_line_width)
  # cell: liquid, flanges, Kapton wall over the flanges
  h = CELL_H / 2
  pd.rect(X(-CELL_R), Y(-h), 2 * CELL_R * s, CELL_H * s,
          fill=cfg.color_lh2)
  for y in (h, -h - FLANGE_T):
    pd.rect(X(-CELL_R), Y(y), 2 * CELL_R * s, FLANGE_T * s,
            fill=cfg.color_g10, lw=cfg.bar_line_width)
  for sg in (-1, 1):
    pd.line(X(sg * CELL_R), Y(-h - FLANGE_T), X(sg * CELL_R),
            Y(h + FLANGE_T), cfg.lh2_kapton_width, cfg.color_kapton)
  # holder walls, open at the windows on the beam axis
  hr = HOLDER_RI + HOLDER_T
  for x in (-hr, HOLDER_RI):
    for y0, y1 in ((cfg.lh2_holder_bottom, -HOLDER_WIN_H / 2),
                   (HOLDER_WIN_H / 2, top)):
      pd.rect(X(x), Y(y0), HOLDER_T * s, (y1 - y0) * s,
              fill=cfg.color_g10, lw=cfg.bar_line_width)
  st = _style()
  _lh2_label(X(cfg.lh2_lh2_dx), Y(cfg.lh2_lh2_dy))
  pd.text(X(cfg.lh2_lh2_dx), Y(-cfg.lh2_lh2_dy), VOLUME, cfg.label_size)
  pd.dim_v(X(-cfg.lh2_height_dim_x), Y(-h), Y(h), f'{CELL_H:g}', **st)
  pd.dim_h(X(-CELL_R), X(CELL_R), Y(h + FLANGE_T) + cfg.dim_offset,
           f'{2 * CELL_R:g}', **st)
  pd.dim_h(X(-ro), X(ro), Y(CAP_BOTTOM) - cfg.dim_offset,
           f'{2 * ro:g}', below=True, **st)
  _beam(X(-hr) - cfg.lh2_beam_length, X(-hr) - cfg.label_pad, cy)
  # leaders on the right
  xl = X(hr) + cfg.lh2_label_dx
  _leader(X(hr), Y(cfg.lh2_holder_label_y), xl, Y(cfg.lh2_holder_label_y),
          'Holder')
  _leader(X(CELL_R / 2), Y(h + FLANGE_T / 2), xl, Y(h + FLANGE_T / 2),
          'G10 flange')
  _leader(X(ro), Y(cfg.lh2_pipe_label_y), xl, Y(cfg.lh2_pipe_label_y),
          'GFRP')
  _leader(X(CELL_R), Y(-cfg.lh2_kapton_label_y), xl,
          Y(-cfg.lh2_kapton_label_y), 'Kapton')
  _leader(X(CELL_R / 2), Y(CAP_BOTTOM + CAP_T / 2), xl,
          Y(CAP_BOTTOM + CAP_T / 2), 'G10 cap')

#______________________________________________________________________________
def draw_top(cx, cy):
  ''' Horizontal section at the beam height, centered at (cx, cy). '''
  s = cfg.lh2_scale
  rw = PIPE_RI + WIN_T
  hr = HOLDER_RI + HOLDER_T
  n = cfg.lh2_arc_points
  for phi in (0, 180):
    a0 = math.radians(phi + HOLDER_WIN_PHI / 2)
    a1 = math.radians(phi + 180 - HOLDER_WIN_PHI / 2)
    arc = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    pts = ([(cx + hr * s * math.cos(a), cy + hr * s * math.sin(a))
            for a in arc] +
           [(cx + HOLDER_RI * s * math.cos(a),
             cy + HOLDER_RI * s * math.sin(a)) for a in reversed(arc)])
    pd.polygon(pts, fill=cfg.color_g10, lw=cfg.bar_line_width)
  pd.circle(cx, cy, rw * s, fill=cfg.color_frp, lw=cfg.bar_line_width)
  pd.circle(cx, cy, PIPE_RI * s, fill=1, lw=cfg.bar_line_width)
  pd.circle(cx, cy, (PIPE_RI - cfg.lh2_mylar_inset) * s,
            lw=cfg.lh2_mylar_width, color=cfg.color_mylar)
  pd.circle(cx, cy, CELL_R * s, fill=cfg.color_lh2,
            lw=cfg.lh2_kapton_width, color=cfg.color_kapton)
  st = _style()
  pd.dim_h(cx - CELL_R * s, cx + CELL_R * s, cy + cfg.lh2_top_dim_y,
           f'{2 * CELL_R:g}', **st)
  if cfg.lh2_top_beam:
    _beam(cx - hr * s - cfg.lh2_beam_length,
          cx - hr * s - cfg.label_pad, cy)
  # layer labels on the right; leaders at cfg.lh2_leader_deg (the
  # holder one clears the window)
  xl = cx + hr * s + cfg.lh2_label_dx
  layers = [(hr - HOLDER_T / 2, f'Holder, {HOLDER_T:g}'),
            (rw - WIN_T / 2, f'GFRP, {WIN_T:g}'),
            (PIPE_RI - cfg.lh2_mylar_inset, f'{MYLAR}, {MYLAR_T}'),
            (CELL_R, f'Kapton, {KAPTON_T:g}')]
  for k, ((r, label), deg) in enumerate(zip(layers, cfg.lh2_leader_deg)):
    yl = cy + cfg.lh2_top_label_y0 - k * cfg.lh2_top_label_dy
    a = math.radians(deg)
    _leader(cx + r * s * math.cos(a), cy + r * s * math.sin(a), xl, yl,
            label)

#______________________________________________________________________________
def draw():
  ''' Panels at the positions of cfg.lh2_layout {view: [x, y]}. '''
  views = {'side': draw_side, 'top': draw_top}
  for k, (view, xy) in enumerate(cfg.lh2_layout.items()):
    if view not in views:
      raise SystemExit(f'unknown LH2 view "{view}"; '
                       f'supported: {", ".join(views)}')
    views[view](*xy)
    if cfg.panel_labels:
      lx, ly = cfg.lh2_panel_xy[view]
      pd.text(lx, ly, f'({chr(ord("a") + k)})', cfg.label_size, 'l')
