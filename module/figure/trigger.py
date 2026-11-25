''' Trigger logic diagram, written as a standalone TikZ document.

The logic is read from the "trigger" list of the settings (normally
conf/experiment/<experiment>.yml). Each node has
  name:     identifier used in "in" lists
  type:     input | box | and | or
  in:       source names (not for inputs); "~NAME" is a vetoed input
  label:    text in the node (input/box) or above the gate; default name
  tag:      extra text above an input/box (e.g. the trigger name)
  note:     small text left of an input (e.g. segment selection)
  col, row: optional manual placement (column index, row in units of
            row_dy, counted downward from the first input)
Nodes are placed in columns by their depth from the inputs; within a
column, at the mean row of their sources, pushed apart to min_gap.
'''

from .. import config as cfg

GATE_TYPES = ('and', 'or')

#______________________________________________________________________________
def _nodes():
  nodes = {}
  for item in cfg.trigger:
    node = dict(item)
    node.setdefault('label', node['name'])
    node['in'] = [s.strip() for s in node.get('in', [])]
    if node['type'] not in ('input', 'box') + GATE_TYPES:
      raise SystemExit(f'unknown trigger node type "{node["type"]}"')
    for src in node['in']:
      if src.lstrip('~') not in nodes:
        raise SystemExit(f'"{node["name"]}" uses "{src}" before it is '
                         'defined')
    nodes[node['name']] = node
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
def _xy(node):
  return node['col'] * cfg.trigger_col_dx, -node['row'] * cfg.trigger_row_dy

#______________________________________________________________________________
def _anchor_out(node):
  return f'({node["name"]}.output)' if node['type'] in GATE_TYPES \
    else f'({node["name"]}.east)'

#______________________________________________________________________________
def _emit_nodes(nodes, out):
  for node in nodes.values():
    x, y = _xy(node)
    name, label = node['name'], node['label']
    if node['type'] in GATE_TYPES:
      inputs = ''.join('i' if s.startswith('~') else 'n'
                       for s in node['in'])
      height = max(cfg.trigger_gate_height,
                   10 * cfg.trigger_input_sep * (len(inputs) + 1))
      out.append(f'\\node[{node["type"]}gate,logic gate inputs={inputs},'
                 f'logic gate input sep={cfg.trigger_input_sep}cm,'
                 f'minimum height={height}mm] '
                 f'({name}) at ({x:.3f},{y:.3f}) {{}};')
      out.append(f'\\node[above=1pt] at ({name}.north) {{{label}}};')
    else:
      style = 'det' if node['type'] == 'input' else 'blk'
      out.append(f'\\node[{style}] ({name}) at ({x:.3f},{y:.3f}) '
                 f'{{{label}}};')
      if 'tag' in node:
        out.append(f'\\node[above=1pt] at ({name}.north) '
                   f'{{{node["tag"]}}};')
      if 'note' in node:
        out.append(f'\\node[note,left=1pt] at ({name}.west) '
                   f'{{{node["note"]}}};')

#______________________________________________________________________________
def _input_anchor(dst, k):
  if dst['type'] in GATE_TYPES:
    return f'({dst["name"]}.input {k + 1})'
  return f'({dst["name"]}.west)'

#______________________________________________________________________________
def _input_y(dst, k):
  ''' y [cm] of input k (0-based); gate inputs are spaced by the input
  separation around the gate center. '''
  _, y = _xy(dst)
  if dst['type'] not in GATE_TYPES:
    return y
  n = len(dst['in'])
  return y + ((n - 1) / 2 - k) * cfg.trigger_input_sep

#______________________________________________________________________________
def _dot(x, y, out):
  out.append(f'\\fill ({x:.3f},{y:.3f}) circle (1.1pt);')

#______________________________________________________________________________
def _emit_wires(nodes, out):
  ''' Bus routing. In front of each column, every source feeding that
  column gets its own vertical bus; the source runs horizontally to the
  bus, and short stubs run from the bus into the inputs. Dots mark the
  T junctions. '''
  eps = 1e-6
  buses = {}                          # src name -> [(x_bus, span ends)]
  for col in sorted({n['col'] for n in nodes.values()}):
    stubs = {}                        # src name -> [(y, anchor)]
    for dst in nodes.values():
      if dst['col'] != col:
        continue
      for k, src_name in enumerate(dst['in']):
        stubs.setdefault(src_name.lstrip('~'), []).append(
          (_input_y(dst, k), _input_anchor(dst, k)))
    # Buses ordered by source row: the lowest source nearest the gates.
    order = sorted(stubs, key=lambda n: nodes[n]['row'])
    x_col = col * cfg.trigger_col_dx
    for rank, src_name in enumerate(order):
      src = nodes[src_name]
      x_bus = x_col - cfg.trigger_bus_base \
        - cfg.trigger_bus_step * (len(order) - 1 - rank)
      _, y_src = _xy(src)
      ys = [y for y, _ in stubs[src_name]]
      lo, hi = min(ys + [y_src]), max(ys + [y_src])
      out.append(f'\\draw {_anchor_out(src)} -- ({x_bus:.3f},{y_src:.3f});')
      if hi - lo > eps:
        out.append(f'\\draw ({x_bus:.3f},{lo:.3f}) -- '
                   f'({x_bus:.3f},{hi:.3f});')
      for y, anchor in stubs[src_name]:
        out.append(f'\\draw ({x_bus:.3f},{y:.3f}) -- {anchor};')
      for y in set(ys + [y_src]):
        n_here = sum(abs(v - y) < eps for v in ys)
        inner = lo + eps < y < hi - eps
        # T junction inside the bus, or two stubs leaving one end point
        if inner or (n_here > 1 or (n_here and abs(y - y_src) < eps
                                     and hi - lo > eps)):
          _dot(x_bus, y, out)
      buses.setdefault(src_name, []).append(x_bus)
  # A source feeding buses in several columns branches on its own row.
  for src_name, xs in buses.items():
    _, y_src = _xy(nodes[src_name])
    for x_bus in sorted(xs)[:-1]:
      _dot(x_bus, y_src, out)

#______________________________________________________________________________
def _emit_output(nodes, out):
  last = list(nodes.values())[-1]
  out.append(f'\\draw[->] {_anchor_out(last)} -- ++(0.6,0) '
             f'node[right] {{{cfg.trigger_output}}};')

#______________________________________________________________________________
def run():
  ''' Write the TikZ document of the trigger logic to stdout. '''
  nodes = _nodes()
  _place(nodes)
  out = [
    f'% Trigger logic, variant {cfg.variant} (setup-drawing run.py)',
    '\\documentclass[border=4pt]{standalone}',
    '\\usepackage{times}',
    '\\usepackage{tikz}',
    '\\usetikzlibrary{shapes.gates.logic.US,positioning,calc}',
    '\\begin{document}',
    f'\\begin{{tikzpicture}}[font={cfg.trigger_font},>=latex,'
    f'line width={cfg.trigger_line_width},line cap=rect,',
    '  andgate/.style={draw,and gate US,minimum height=6mm},',
    '  orgate/.style={draw,or gate US,minimum height=6mm},',
    '  det/.style={draw,minimum height=5mm,minimum width=10mm,'
    'inner sep=1pt},',
    '  blk/.style={draw,minimum height=5mm,minimum width=10mm,'
    'inner sep=1pt},',
    '  note/.style={font=\\scriptsize,inner sep=1pt}]',
  ]
  _emit_nodes(nodes, out)
  _emit_wires(nodes, out)
  _emit_output(nodes, out)
  out += ['\\end{tikzpicture}', '\\end{document}']
  print('\n'.join(out))
