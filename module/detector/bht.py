''' BHT (beam hodoscope tracker): (a) front view seen along the beam,
(b) cross section in the horizontal plane (bars cut, beam upward).

Source: Z. Kang, master's thesis, Tohoku University (2024),
Sec. 3.1 (Fig. 3.1.3) and Sec. 3.3 (Fig. 3.3.1):
- 63 bars, W 7.5 x T 3 x H 150 mm; 31 upstream + 32 downstream,
  alternating (Sec. 3.1);
- 7.5 mm bar, 2.5 mm gap within a layer (Fig. 3.1.3), i.e. a 10 mm
  pitch; the frame drawing (Fig. 3.3.1) gives the same pitch (slot
  centers of the 32-bar layer 15 -> 325 mm = 31 x 10 mm) and 10 mm
  between the layer centers (9.5 / 10 / 10.5 mm across the 30 mm
  frame);
- the layers are offset by half a pitch, so neighboring bars of the
  two layers overlap by 7.5 - 5 = 2.5 mm; the 32-bar layer spans
  31 x 10 + 7.5 = 317.5 mm (derived);
- each bar end is read out by two 3 x 3 mm MPPCs (S13360-3050VE) in
  series (Sec. 3.3). The MPPCs are not drawn (package size not in the
  source); a label points at the bar ends.
'''

from .. import config as cfg
from .. import psdraw as pd

BAR_W = 7.5          # mm, bar width
BAR_T = 3.0          # mm, bar thickness (along the beam)
BAR_H = 150.0        # mm, bar length (vertical)
PITCH = 10.0         # mm, bar pitch within a layer
LAYER_DZ = 10.0      # mm, between the layer centers along the beam
N_UP = 31            # bars in the upstream layer
N_DOWN = 32          # bars in the downstream layer
UP_OFFSET = PITCH / 2   # upstream bar 0 center from downstream bar 0
WIDTH = (N_DOWN - 1) * PITCH + BAR_W   # 317.5 mm, overall width

# Bars drawn in the cross section: (layer, index) at the left and
# right ends; the bars between them are replaced by an ellipsis.
SECTION_LEFT = {'down': range(0, 3), 'up': range(0, 2)}
SECTION_RIGHT = {'down': range(N_DOWN - 2, N_DOWN),
                 'up': range(N_UP - 2, N_UP)}

#______________________________________________________________________________
def _center(layer, i):
  ''' Bar center along the detector width, from downstream bar 0. '''
  return i * PITCH + (UP_OFFSET if layer == 'up' else 0)

#______________________________________________________________________________
def _style():
  return dict(size=cfg.label_size, lw=cfg.dim_line_width,
              head=cfg.dim_head, tick=cfg.dim_tick, gap=cfg.dim_gap)

#______________________________________________________________________________
def draw_front(x0, y0):
  ''' Front view with the lower-left corner of the bars at (x0, y0). '''
  s = cfg.bht_front_scale
  st = _style()
  left = x0 + BAR_W / 2 * s       # center of downstream bar 0
  # downstream layer behind, upstream layer in front
  for layer, n, color in (('down', N_DOWN, cfg.color_scint_back),
                          ('up', N_UP, cfg.color_scint)):
    for i in range(n):
      xc = left + _center(layer, i) * s
      pd.rect(xc - BAR_W / 2 * s, y0, BAR_W * s, BAR_H * s, fill=color,
              lw=cfg.bar_line_width)
  w, h = WIDTH * s, BAR_H * s
  pd.beam_into(x0 + w / 2, y0 + h / 2, cfg.beam_mark_radius,
               cfg.beam_line_width, cfg.color_beam)
  pd.text(x0 + w / 2 - cfg.beam_mark_radius - cfg.label_pad,
          y0 + h / 2, 'Beam', cfg.label_size, 'r', color=cfg.color_beam,
          bg=cfg.color_white)
  pd.dim_h(x0, x0 + w, y0 - cfg.dim_offset, f'{WIDTH:g}', below=True,
           **st)
  pd.dim_v(x0 - cfg.dim_offset, y0, y0 + h, f'{BAR_H:g}', **st)
  # readout label with leaders to the top and bottom bar ends
  xl = x0 + w + cfg.bht_leader_dx
  xe = left + _center('down', N_DOWN - 1) * s
  for ye in (y0 + h, y0):
    pd.line(xe, ye, xl, y0 + h / 2, cfg.leader_line_width)
  pd.text(xl + cfg.label_pad, y0 + h / 2, 'MPPCs', cfg.label_size, 'l')
  return w, h

#______________________________________________________________________________
def _section_bars(x0, y0, s, bars, shift):
  ''' Draw the given bars of the cross section; shift moves a group
  along the width (to close the omitted bars). '''
  for layer, indices in bars.items():
    yc = y0 + (LAYER_DZ if layer == 'down' else 0) * s
    color = cfg.color_scint
    for i in indices:
      xc = x0 + (_center(layer, i) + BAR_W / 2 - shift) * s
      pd.rect(xc - BAR_W / 2 * s, yc - BAR_T / 2 * s, BAR_W * s,
              BAR_T * s, fill=color, lw=cfg.bar_line_width)

#______________________________________________________________________________
def draw_section(x0, y0):
  ''' Cross section; (x0, y0) is the left edge of downstream bar 0 at
  the height of the upstream layer center. The beam goes upward. '''
  s = cfg.bht_section_scale
  st = _style()
  _section_bars(x0, y0, s, SECTION_LEFT, 0)
  # right end group pulled in so that a gap of bht_section_break
  # (page mm) separates it from the left group
  left_end = _center('down', max(SECTION_LEFT['down'])) + BAR_W
  right_start = _center('up', min(SECTION_RIGHT['up']))
  shift = right_start - left_end - cfg.bht_section_break / s
  _section_bars(x0, y0, s, SECTION_RIGHT, shift)
  x_break = x0 + left_end * s + cfg.bht_section_break / 2
  # ellipsis midway between the drawn bars of each layer, raised so the
  # dots sit at the bar center
  dot_lift = pd.CAP_CENTER * cfg.label_size / pd.PT_PER_MM
  for layer, dz in (('up', 0), ('down', LAYER_DZ)):
    xa = _center(layer, max(SECTION_LEFT[layer])) + BAR_W
    xb = _center(layer, min(SECTION_RIGHT[layer])) - shift
    pd.text(x0 + (xa + xb) / 2 * s, y0 + dz * s + dot_lift, '. . .',
            cfg.label_size)
  right = x0 + (WIDTH - shift) * s
  y_up_bot = y0 - BAR_T / 2 * s
  y_dn_bot = y_up_bot + LAYER_DZ * s
  y_dn_top = y_dn_bot + BAR_T * s
  # bar width and in-layer gap on downstream bars 0 and 1
  yd = y_dn_top + cfg.dim_offset
  pd.dim_h(x0, x0 + BAR_W * s, yd, f'{BAR_W:g}', **st)
  pd.dim_h(x0 + BAR_W * s, x0 + PITCH * s, yd,
           f'{PITCH - BAR_W:g}', **st)
  # thickness and layer distance on the left
  xd = x0 - cfg.dim_offset
  pd.dim_v(xd, y_dn_bot, y_dn_top, f'{BAR_T:g}', **st)
  pd.dim_v(xd - cfg.dim_offset - cfg.dim_gap, y_up_bot, y_dn_bot,
           f'{LAYER_DZ:g}', **st)
  # layer labels at the right end of each row
  xl = right + cfg.label_pad * 2
  pd.text(xl, y0 + LAYER_DZ * s, f'Downstream ({N_DOWN})',
          cfg.label_size, 'l')
  pd.text(xl, y0, f'Upstream ({N_UP})', cfg.label_size, 'l')
  # beam arrow under the section
  xb = x_break
  pd.arrow(xb, y_up_bot - cfg.bht_beam_length - cfg.label_pad,
           xb, y_up_bot - cfg.label_pad, cfg.beam_line_width,
           cfg.beam_head, cfg.color_beam)
  pd.text(xb + cfg.label_pad, y_up_bot - cfg.label_pad
          - cfg.bht_beam_length / 2, 'Beam', cfg.label_size, 'l',
          color=cfg.color_beam)
  return right - x0

#______________________________________________________________________________
def draw():
  ''' Draw the views listed in cfg.bht_views, stacked from the top. '''
  x0 = cfg.margin_left
  y = cfg.paper_height - cfg.margin_top
  for k, view in enumerate(cfg.bht_views):
    letter = f'({chr(ord("a") + k)})'
    if view == 'front':
      h = BAR_H * cfg.bht_front_scale
      y -= h
      draw_front(x0, y)
      top = y + h
      y -= cfg.view_gap
    elif view == 'section':
      s = cfg.bht_section_scale
      top_off = (LAYER_DZ + BAR_T / 2) * s + cfg.dim_offset
      y -= top_off
      draw_section(x0, y)
      top = y + top_off
      y -= cfg.view_gap
    else:
      raise SystemExit(f'unknown BHT view "{view}"; '
                       'supported: front, section')
    if cfg.panel_labels:
      pd.text(x0 - cfg.panel_dx, top + cfg.panel_dy, letter,
              cfg.label_size, 'l')
