''' PostScript helpers in page millimetres for the detector figures.

Unlike pshelper (plan view in the K1.8BR frame, scaled by scale_factor
and rotated), these helpers draw in an unrotated page frame: x to the
right, y up, lengths in mm on the printed page. Text sizes are in pt,
so a figure included at its natural size prints labels at the size
given in the config (11 pt = PTEP body). Colors use the config
encoding (grayscale >= 0, or -(R*1000000 + G*1000 + B)).
'''

import datetime
import math
import os

from . import config as cfg

PT_PER_MM = 72 / 25.4
# Vertical offset of the text baseline that centers capitals on the
# anchor (cap height of Times ~ 0.66 em).
CAP_CENTER = 0.33
# Arrow head: length and half width relative to the head size.
HEAD_HALF_WIDTH = 0.35
# Characters outside ASCII mapped to ISOLatin1 octal codes.
# Box behind a text, relative to the font size: horizontal padding,
# depth below and height above the baseline.
BG_PAD = 0.15
BG_DESCENT = 0.25
BG_ASCENT = 0.85
# ISOLatin1Encoding puts the minus at '-'; HYPHEN gives a hyphen
HYPHEN = '\u00ad'
LATIN1 = {'×': '\\327', '±': '\\261', 'µ': '\\265',
          '°': '\\260', HYPHEN: '\\255'}

#______________________________________________________________________________
def _rgb(color):
  ''' PostScript color command for a config-encoded color. '''
  if color >= 0:
    return f'{color} setgray'
  v = int(abs(color))
  r, g, b = v // 1000000, v % 1000000 // 1000, v % 1000
  return f'{r / 255:.4f} {g / 255:.4f} {b / 255:.4f} setrgbcolor'

#______________________________________________________________________________
def _escape(text):
  out = text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
  for char, code in LATIN1.items():
    out = out.replace(char, code)
  return out

#______________________________________________________________________________
def initialize(description):
  ''' Write the header; the page is cfg.paper_width x paper_height. '''
  w = cfg.paper_width * PT_PER_MM
  h = cfg.paper_height * PT_PER_MM
  print('%!PS-Adobe-3.0 EPSF-3.0')
  print(f'%%Creator: {os.getlogin()}')
  print(f'%%CreationTime: {datetime.datetime.now()}')
  print(f'%%Description: {description}')
  print('%%Pages: 1')
  print(f'%%BoundingBox: 0 0 {math.ceil(w)} {math.ceil(h)}')
  print('%%EndComments')
  # Latin-1 re-encoding of the label font (for the multiplication sign)
  print(f'{cfg.font} findfont dup length dict begin')
  print('{ 1 index /FID ne { def } { pop pop } ifelse } forall')
  print('/Encoding ISOLatin1Encoding def currentdict end')
  print('/LabelFont exch definefont pop')
  print(f'/mm {{ {PT_PER_MM} mul }} def')
  print('%%EndProlog')
  print('1 setlinejoin')

#______________________________________________________________________________
def finalize():
  print('showpage')
  print('%%EOF')

#______________________________________________________________________________
def _path(points):
  x0, y0 = points[0]
  print(f'newpath {x0} mm {y0} mm moveto')
  for x, y in points[1:]:
    print(f'{x} mm {y} mm lineto')

#______________________________________________________________________________
def polygon(points, fill=None, lw=None, color=0):
  ''' Closed polygon; fill and/or stroke (lw in pt; None = no stroke). '''
  _path(points)
  print('closepath')
  if fill is not None:
    print(f'gsave {_rgb(fill)} fill grestore')
  if lw is not None:
    print(f'{_rgb(color)} {lw} setlinewidth stroke')
  else:
    print('newpath')

#______________________________________________________________________________
def rect(x, y, w, h, fill=None, lw=None, color=0):
  ''' Rectangle with its lower-left corner at (x, y). '''
  polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, lw,
          color)

#______________________________________________________________________________
def polyline(points, lw, color=0, dash=None):
  _path(points)
  dash_str = ' '.join(str(d) for d in (dash or []))
  print(f'[{dash_str}] 0 setdash {_rgb(color)} {lw} setlinewidth stroke')
  print('[] 0 setdash')

#______________________________________________________________________________
def line(x0, y0, x1, y1, lw, color=0, dash=None):
  polyline([(x0, y0), (x1, y1)], lw, color, dash)

#______________________________________________________________________________
def circle(x, y, r, fill=None, lw=None, color=0):
  print(f'newpath {x} mm {y} mm {r} mm 0 360 arc closepath')
  if fill is not None:
    print(f'gsave {_rgb(fill)} fill grestore')
  if lw is not None:
    print(f'{_rgb(color)} {lw} setlinewidth stroke')
  else:
    print('newpath')

#______________________________________________________________________________
def _head(x, y, angle, size, color):
  ''' Filled arrow head with its tip at (x, y), pointing along angle. '''
  c, s = math.cos(angle), math.sin(angle)
  hw = HEAD_HALF_WIDTH * size
  bx, by = x - size * c, y - size * s
  polygon([(x, y), (bx - hw * s, by + hw * c), (bx + hw * s, by - hw * c)],
          fill=color)

#______________________________________________________________________________
def arrow(x0, y0, x1, y1, lw, head, color=0, both=False):
  ''' Line with a filled head at (x1, y1) (and at (x0, y0) if both);
  head is the head length in mm. '''
  angle = math.atan2(y1 - y0, x1 - x0)
  c, s = math.cos(angle), math.sin(angle)
  # stop the shaft inside the head so the tip stays sharp
  xs0, ys0 = (x0 + head * c / 2, y0 + head * s / 2) if both else (x0, y0)
  line(xs0, ys0, x1 - head * c / 2, y1 - head * s / 2, lw, color)
  _head(x1, y1, angle, head, color)
  if both:
    _head(x0, y0, angle + math.pi, head, color)

#______________________________________________________________________________
def text(x, y, string, size, align='c', angle=0, color=0, bg=None):
  ''' Text anchored at (x, y): align l/c/r horizontally; capitals are
  centered vertically on the anchor. size in pt, angle in degrees.
  bg: color of a box behind the text (None = transparent). '''
  shift = {'l': '0', 'c': 'dup stringwidth pop -2 div',
           'r': 'dup stringwidth pop neg'}[align]
  print(f'gsave /LabelFont findfont {size} scalefont setfont')
  print(f'{x} mm {y} mm translate {angle} rotate')
  print(f'({_escape(string)}) {shift} {-CAP_CENTER * size} moveto')
  if bg is not None:
    pad = BG_PAD * size
    print(f'gsave dup stringwidth pop {2 * pad} add '
          f'currentpoint exch {pad} sub exch {-BG_DESCENT * size} add '
          f'3 -1 roll {(BG_DESCENT + BG_ASCENT) * size} '
          f'{_rgb(bg)} rectfill grestore')
  print(f'{_rgb(color)} show grestore')

#______________________________________________________________________________
def dim_h(x0, x1, y, label, size, lw, head, tick, gap, below=False):
  ''' Horizontal dimension line between x0 and x1 at height y, with
  end ticks and the label above (or below) its middle. '''
  line(x0, y - tick, x0, y + tick, lw)
  line(x1, y - tick, x1, y + tick, lw)
  arrow(x0, y, x1, y, lw, head, both=True)
  dy = -gap if below else gap
  text((x0 + x1) / 2, y + dy, label, size)

#______________________________________________________________________________
def dim_v(x, y0, y1, label, size, lw, head, tick, gap, right=False):
  ''' Vertical dimension line between y0 and y1 at x, with end ticks
  and the label (rotated) on its left (or right). '''
  line(x - tick, y0, x + tick, y0, lw)
  line(x - tick, y1, x + tick, y1, lw)
  arrow(x, y0, x, y1, lw, head, both=True)
  dx = gap if right else -gap
  text(x + dx, (y0 + y1) / 2, label, size, angle=90)

#______________________________________________________________________________
def beam_into(x, y, r, lw, color):
  ''' Beam going into the page: a circle with a cross. '''
  circle(x, y, r, fill=1, lw=lw, color=color)
  d = r / math.sqrt(2)
  line(x - d, y - d, x + d, y + d, lw, color)
  line(x - d, y + d, x + d, y - d, lw, color)
