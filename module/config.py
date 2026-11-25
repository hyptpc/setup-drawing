import os

import yaml

CONF_DIR = os.path.join(os.path.dirname(__file__), '..', 'conf')
DEFAULT_PRESET = os.path.join(CONF_DIR, 'e72.yml')
DEFAULT_FIGURE = 'k18br'

#______________________________________________________________________________
def _read(path):
  with open(path) as f:
    return yaml.safe_load(f) or {}

#______________________________________________________________________________
def figure_base(figure):
  ''' Path of the base settings of a figure: conf/figure/<figure>.yml. '''
  return os.path.join(CONF_DIR, 'figure', f'{figure}.yml')

#______________________________________________________________________________
def experiment_settings(experiment):
  ''' Path of the settings of an experiment:
  conf/experiment/<experiment>.yml. '''
  return os.path.join(CONF_DIR, 'experiment', f'{experiment}.yml')

#______________________________________________________________________________
def read(path):
  ''' Read a preset over the base settings of its figure and, if the
  preset names an experiment, over the settings of the experiment. '''
  preset = _read(path)
  figure = preset.get('figure', DEFAULT_FIGURE)
  base = figure_base(figure)
  if not os.path.exists(base):
    raise SystemExit(f'unknown figure "{figure}" (no {base})')
  settings = _read(base)
  experiment = preset.get('experiment')
  if experiment is not None:
    path_exp = experiment_settings(experiment)
    if not os.path.exists(path_exp):
      raise SystemExit(f'unknown experiment "{experiment}" '
                       f'(no {path_exp})')
    settings.update(_read(path_exp))
  settings.update(preset)
  settings['figure'] = figure
  return settings

#______________________________________________________________________________
def load(path=None):
  ''' Load drawing settings from a YAML file into module attributes.
  [R, G, B] color lists are encoded into the negative integer form used
  by pshelper.set_color; font_size is scaled by scale_factor. '''
  settings = read(DEFAULT_PRESET if path is None else path)
  for key, value in settings.items():
    if key.startswith('color') and isinstance(value, list):
      r, g, b = value
      value = -(r * 1000000 + g * 1000 + b)
    globals()[key] = value
  if 'font_size' in settings:
    globals()['font_size'] = font_size * scale_factor

# Import-time defaults (font and line width kept by pshelper) come from
# the k18br base, independent of the preset drawn.
load(figure_base(DEFAULT_FIGURE))
