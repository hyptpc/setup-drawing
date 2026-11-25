''' Trigger logic diagram, written as a standalone TikZ document.

The logic is read from the "trigger" list of the settings (normally
conf/experiment/<experiment>.yml). Each node has
  name:     identifier used in "in" lists
  type:     input | box | and | or
  in:       source names (not for inputs); "~NAME" is a vetoed input
  label:    text in the node (input/box) or at the gate; default name
  label_pos: gate label above or inside the gate (default
            trigger_gate_label)
  tag:      extra text above an input/box (e.g. the trigger name)
  note:     small text left of an input (e.g. segment selection)
  out:      text of an output arrow drawn from the node to the right
            edge (e.g. "to DAQ"); without any, the last node gets
            trigger_output
  col, row: optional manual placement (column index, row in units of
            row_dy, counted downward from the first input)
Nodes are placed in columns by their depth from the inputs; within a
column, at the mean row of their sources, pushed apart to min_gap.
Columns are spaced by col_dx plus the room of the buses in front.

Several experiments in one figure: trigger_experiments lists them; their
trigger lists are merged in order. Nodes of the same name are shared and
must have the same type and inputs; the col/row of the experiment files
are dropped, and the "out" text becomes the experiment name
(trigger_experiment_labels). trigger_layout then sets per-node keys
(col, row, label, ...); a null value removes the key.
'''

import os

from .. import config as cfg

GATE_TYPES = ('and', 'or')
NODE_TYPES = ('input', 'box') + GATE_TYPES
LAYOUT_KEYS = ('col', 'row')
EPS = 1e-6
OR_FLAT = 0.25      # straight part of the OR gate sides / width
OR_BACK = 0.15      # depth of the concave OR back / width

#______________________________________________________________________________
def _check(nodes, node):
  if node['type'] not in NODE_TYPES:
    raise SystemExit(f'unknown trigger node type "{node["type"]}"')
  for src in node['in']:
    if src.lstrip('~') not in nodes:
      raise SystemExit(f'"{node["name"]}" uses "{src}" before it is '
                       'defined')

#______________________________________________________________________________
def _normalize(item):
  node = dict(item)
  node.setdefault('label', node['name'])
  node['in'] = [s.strip() for s in node.get('in', [])]
  return node

#______________________________________________________________________________
def _experiment_trigger(experiment):
  path = cfg.experiment_settings(experiment)
  if not os.path.exists(path):
    raise SystemExit(f'unknown experiment "{experiment}" (no {path})')
  trigger = cfg._read(path).get('trigger')
  if not trigger:
    raise SystemExit(f'no trigger list in {path}')
  return trigger

#______________________________________________________________________________
def _merged():
  ''' Trigger lists of trigger_experiments merged into one. '''
  labels = getattr(cfg, 'trigger_experiment_labels', None) or {}
  nodes = {}
  for experiment in cfg.trigger_experiments:
    for item in _experiment_trigger(experiment):
      node = _normalize(item)
      for key in LAYOUT_KEYS:
        node.pop(key, None)
      if 'out' in node:
        node['out'] = labels.get(experiment, experiment.upper())
      name = node['name']
      if name in nodes:
        old = nodes[name]
        if (old['type'], old['in']) != (node['type'], node['in']):
          raise SystemExit(f'"{name}" differs between experiments')
        continue
      _check(nodes, node)
      nodes[name] = node
  for name, keys in (getattr(cfg, 'trigger_layout', None) or {}).items():
    if name not in nodes:
      raise SystemExit(f'trigger_layout: unknown node "{name}"')
    for key, value in keys.items():
      if value is None:
        nodes[name].pop(key, None)
      else:
        nodes[name][key] = value
  return nodes

#______________________________________________________________________________
def _nodes():
  if getattr(cfg, 'trigger_experiments', None):
    nodes = _merged()
  else:
    nodes = {}
    for item in cfg.trigger:
      node = _normalize(item)
      _check(nodes, node)
      nodes[node['name']] = node
  if not any('out' in n for n in nodes.values()):
    list(nodes.values())[-1]['out'] = cfg.trigger_output
  return nodes

#______________________________________________________________________________
def _place(nodes):
  ''' Assign col and row (float) to every node, column by column. '''
  n_input = 0
  for node in nodes.values():
    srcs = [nodes[s.lstrip('~')] for s in node['in']]
    if 'col' not in node:
      node['col'] = 0 if not srcs else 1 + max(s['col'] for s in srcs)
    if node['type'] == 'input':
      node.setdefault('row', float(n_input))
      n_input += 1
  for col in sorted({n['col'] for n in nodes.values()}):
    members = [n for n in nodes.values() if n['col'] == col]
    fixed = [n['row'] for n in members if 'row' in n]
    free = [n for n in members if 'row' not in n]
    for node in free:
      # Mean row of the non-vetoed sources (vetoes join from the side).
      main = [nodes[s] for s in node['in'] if not s.startswith('~')] \
        or [nodes[s.lstrip('~')] for s in node['in']]
      node['want'] = sum(s['row'] for s in main) / len(main)
    for node in sorted(free, key=lambda n: n['want']):
      row = node.pop('want')
      for other in sorted(fixed):
        if abs(row - other) < cfg.trigger_min_gap:
          row = other + cfg.trigger_min_gap
      node['row'] = row
      fixed.append(row)

#______________________________________________________________________________
def _stubs(nodes, col):
  ''' {source name: [(destination, input index)]} of a column. '''
  stubs = {}
  for dst in nodes.values():
    if dst['col'] != col:
      continue
    for k, src_name in enumerate(dst['in']):
      stubs.setdefault(src_name.lstrip('~'), []).append((dst, k))
  return stubs

#______________________________________________________________________________
def _column_x(nodes):
  ''' x [cm] of every column: col_dx apart, plus bus_step for every bus
  beyond the first in front of the column. '''
  cols = sorted({n['col'] for n in nodes.values()})
  xs, x = {}, 0.
  for i, col in enumerate(cols):
    if i:
      n_bus = len(_stubs(nodes, col))
      x += cfg.trigger_col_dx * (col - cols[i - 1]) \
        + cfg.trigger_bus_step * max(0, n_bus - 1)
    xs[col] = x
  return xs

#______________________________________________________________________________
def _set_xy(nodes, xs):
  for node in nodes.values():
    node['xy'] = xs[node['col']], -node['row'] * cfg.trigger_row_dy

#______________________________________________________________________________
def _anchor_out(node):
  return f'({node["name"]}-out)' if node['type'] in GATE_TYPES \
    else f'({node["name"]}.east)'

#______________________________________________________________________________
def _gate_size(node):
  ''' Width and height [cm] of a gate; the height grows with the
  number of inputs, the width is fixed. '''
  n = len(node['in'])
  height = max(cfg.trigger_gate_height / 10,
               cfg.trigger_input_sep * (n + 1))
  return cfg.trigger_gate_width / 10, height

#______________________________________________________________________________
def _or_depth(node, y_in):
  ''' x depth [cm] of the concave back of an OR gate at y_in: the back
  is a quadratic Bezier bulging by OR_BACK of the width at the center.
  '''
  w, h = _gate_size(node)
  _, y = node['xy']
  t = (1 - (y_in - y) / (h / 2)) / 2
  return 4 * OR_BACK * w * t * (1 - t)

#______________________________________________________________________________
def _emit_gate(node, out):
  ''' AND/OR gate drawn as a path with fixed width; inputs and the
  output are coordinates NAME-in<k> and NAME-out. Vetoed inputs get a
  bubble. '''
  name = node['name']
  (x, y), (w, h) = node['xy'], _gate_size(node)
  x0, yt, yb = x - w / 2, y + h / 2, y - h / 2
  if node['type'] == 'and':
    xm = x0 + w - h / 2 if w > h else x0 + w / 2
    rx = x0 + w - xm
    out.append(f'\\draw ({x0:.3f},{yb:.3f}) -- ({x0:.3f},{yt:.3f}) -- '
               f'({xm:.3f},{yt:.3f}) arc[start angle=90,end angle=-90,'
               f'x radius={rx:.3f},y radius={h / 2:.3f}] -- cycle;')
  else:
    xm, xe = x0 + OR_FLAT * w, x0 + w
    xb = x0 + 2 * OR_BACK * w
    out.append(f'\\draw ({x0:.3f},{yt:.3f}) -- ({xm:.3f},{yt:.3f}) '
               f'.. controls ({xe - 0.15 * w:.3f},{yt:.3f}) .. '
               f'({xe:.3f},{y:.3f}) '
               f'.. controls ({xe - 0.15 * w:.3f},{yb:.3f}) .. '
               f'({xm:.3f},{yb:.3f}) -- ({x0:.3f},{yb:.3f}) '
               f'.. controls ({xb:.3f},{y:.3f}) .. ({x0:.3f},{yt:.3f});')
  out.append(f'\\coordinate ({name}-out) at ({x0 + w:.3f},{y:.3f});')
  r = cfg.trigger_bubble_radius
  for k, src in enumerate(node['in']):
    y_in = _input_y(node, k)
    x_in = x0 + (_or_depth(node, y_in) if node['type'] == 'or' else 0)
    if src.startswith('~'):
      out.append(f'\\draw[fill=white] ({x_in - r:.3f},{y_in:.3f}) '
                 f'circle ({r}cm);')
      x_in -= 2 * r
    out.append(f'\\coordinate ({name}-in{k + 1}) at '
               f'({x_in:.3f},{y_in:.3f});')
  label = node['label']
  if not label:
    return
  if node.get('label_pos', cfg.trigger_gate_label) == 'inside':
    out.append(f'\\node at ({x0 + 0.4 * w:.3f},{y:.3f}) {{{label}}};')
  else:
    out.append(f'\\node[above=1pt] at ({x:.3f},{yt:.3f}) {{{label}}};')

#______________________________________________________________________________
def _emit_nodes(nodes, out):
  for node in nodes.values():
    if node['type'] in GATE_TYPES:
      _emit_gate(node, out)
      continue
    x, y = node['xy']
    name, label = node['name'], node['label']
    style = 'det' if node['type'] == 'input' else 'blk'
    out.append(f'\\node[{style}] ({name}) at ({x:.3f},{y:.3f}) '
               f'{{{label}}};')
    if node.get('tag'):
      out.append(f'\\node[above=1pt] at ({name}.north) '
                 f'{{{node["tag"]}}};')
    if node.get('note'):
      out.append(f'\\node[note,left=1pt] at ({name}.west) '
                 f'{{{node["note"]}}};')

#______________________________________________________________________________
def _input_anchor(dst, k):
  if dst['type'] in GATE_TYPES:
    return f'({dst["name"]}-in{k + 1})'
  return f'({dst["name"]}.west)'

#______________________________________________________________________________
def _input_y(dst, k):
  ''' y [cm] of input k (0-based); gate inputs are spaced by the input
  separation around the gate center. '''
  _, y = dst['xy']
  if dst['type'] not in GATE_TYPES:
    return y
  n = len(dst['in'])
  return y + ((n - 1) / 2 - k) * cfg.trigger_input_sep

#______________________________________________________________________________
def _dot(x, y, out):
  out.append(f'\\fill ({x:.3f},{y:.3f}) circle (1.1pt);')

#______________________________________________________________________________
def _crossings(order, wires):
  ''' Number of wire crossings in front of a column for a bus order
  (left to right). wires: {src: (y_src, [y_stub], through)}; a source
  that continues to a later column crosses every bus anyway. '''
  spans = {n: (min(ys + [y]), max(ys + [y])) for n, (y, ys, _) in
           wires.items()}
  def cut(n, y):
    lo, hi = spans[n]
    return lo + EPS < y < hi - EPS
  count = 0
  for i, name in enumerate(order):
    y_src, ys, through = wires[name]
    if not through:
      count += sum(cut(other, y_src) for other in order[:i])
    count += sum(cut(other, y) for other in order[i + 1:] for y in ys)
  return count

#______________________________________________________________________________
def _order_buses(wires, order):
  ''' Bus order with few crossings: adjacent swaps from the given and
  the reversed order, kept while they reduce the crossings. '''
  best = None
  for start in (list(order), list(reversed(order))):
    cur, n_cur = start, _crossings(start, wires)
    improved = True
    while improved:
      improved = False
      for i in range(len(cur) - 1):
        trial = cur[:i] + [cur[i + 1], cur[i]] + cur[i + 2:]
        n_trial = _crossings(trial, wires)
        if n_trial < n_cur:
          cur, n_cur, improved = trial, n_trial, True
    if best is None or n_cur < best[1]:
      best = cur, n_cur
  return best[0]

#______________________________________________________________________________
def _emit_wires(nodes, xs, out):
  ''' Bus routing. In front of each column, every source feeding that
  column gets its own vertical bus; the source runs horizontally to the
  bus, and short stubs run from the bus into the inputs. Dots mark the
  T junctions. The bus order minimizes the crossings locally. '''
  buses = {}                          # src name -> [x_bus]
  # The horizontal from a source is drawn once, to its farthest bus.
  for col in sorted(xs):
    stubs = {src: [(_input_y(dst, k), _input_anchor(dst, k))
                   for dst, k in pairs]
             for src, pairs in _stubs(nodes, col).items()}
    # Start from the source rows (the lowest source nearest the gates)
    # and reduce the crossings.
    last_col = {n: max(d['col'] for d in nodes.values()
                       if n in [s.lstrip('~') for s in d['in']])
                for n in stubs}
    wires = {n: (nodes[n]['xy'][1], [y for y, _ in stubs[n]],
                 last_col[n] > col) for n in stubs}
    order = _order_buses(wires, sorted(stubs, key=lambda n: nodes[n]['row']))
    for rank, src_name in enumerate(order):
      src = nodes[src_name]
      x_bus = xs[col] - cfg.trigger_bus_base \
        - cfg.trigger_bus_step * (len(order) - 1 - rank)
      _, y_src = src['xy']
      ys = [y for y, _ in stubs[src_name]]
      lo, hi = min(ys + [y_src]), max(ys + [y_src])
      if hi - lo > EPS:
        out.append(f'\\draw ({x_bus:.3f},{lo:.3f}) -- '
                   f'({x_bus:.3f},{hi:.3f});')
      for y, anchor in stubs[src_name]:
        out.append(f'\\draw ({x_bus:.3f},{y:.3f}) -- {anchor};')
      for y in set(ys + [y_src]):
        n_here = sum(abs(v - y) < EPS for v in ys)
        inner = lo + EPS < y < hi - EPS
        # T junction inside the bus, or two stubs leaving one end point
        if inner or (n_here > 1 or (n_here and abs(y - y_src) < EPS
                                     and hi - lo > EPS)):
          _dot(x_bus, y, out)
      buses.setdefault(src_name, []).append(x_bus)
  # A source feeding buses in several columns branches on its own row.
  for src_name, xs_bus in buses.items():
    _, y_src = nodes[src_name]['xy']
    out.append(f'\\draw {_anchor_out(nodes[src_name])} -- '
               f'({max(xs_bus):.3f},{y_src:.3f});')
    for x_bus in sorted(xs_bus)[:-1]:
      _dot(x_bus, y_src, out)

#______________________________________________________________________________
def _emit_outputs(nodes, xs, out):
  ''' Arrows from the nodes with "out" to a common right edge. '''
  x_end = max(xs.values()) + cfg.trigger_out_length
  for node in nodes.values():
    if 'out' not in node:
      continue
    _, y = node['xy']
    out.append(f'\\draw[->] {_anchor_out(node)} -- ({x_end:.3f},{y:.3f}) '
               f'node[right] {{{node["out"]}}};')

#______________________________________________________________________________
def run():
  ''' Write the TikZ document of the trigger logic to stdout. '''
  nodes = _nodes()
  _place(nodes)
  xs = _column_x(nodes)
  _set_xy(nodes, xs)
  options = cfg.trigger_class_options
  out = [
    f'% Trigger logic, variant {cfg.variant} (setup-drawing run.py)',
    f'\\documentclass[{options},border=4pt]{{standalone}}',
  ]
  out += [f'\\usepackage{{{p}}}' for p in cfg.trigger_packages or []]
  out += [
    '\\usepackage{tikz}',
    '\\usetikzlibrary{positioning}',
    '\\begin{document}',
    f'\\begin{{tikzpicture}}[font={cfg.trigger_font},>=latex,'
    f'line width={cfg.trigger_line_width},line cap=rect,',
    '  det/.style={draw,minimum height=5mm,minimum width=10mm,'
    'inner sep=1pt},',
    '  blk/.style={draw,minimum height=5mm,minimum width=10mm,'
    'inner sep=1pt},',
    f'  note/.style={{font={cfg.trigger_note_font},inner sep=1pt}}]',
  ]
  _emit_nodes(nodes, out)
  _emit_wires(nodes, xs, out)
  _emit_outputs(nodes, xs, out)
  out += ['\\end{tikzpicture}', '\\end{document}']
  print('\n'.join(out))
