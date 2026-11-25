import os

import yaml

CONF_DIR = os.path.join(os.path.dirname(__file__), '..', 'conf')
BASE_PRESET = os.path.join(CONF_DIR, 'k18br.yml')
DEFAULT_PRESET = os.path.join(CONF_DIR, 'e72.yml')
DEFAULT_FIGURE = 'k18br'

#______________________________________________________________________________
def read(path, seen=()):
  ''' Read a YAML preset and merge it over the preset named by its
  "extends" key (a path relative to the preset), recursively. '''
  path = os.path.abspath(path)
  if path in seen:
    raise ValueError(f'circular "extends" at {path}')
  with open(path) as f:
    settings = yaml.safe_load(f) or {}
  parent = settings.pop('extends', None)
  if parent is None:
    return settings
  merged = read(os.path.join(os.path.dirname(path), parent),
                seen + (path,))
  merged.update(settings)
  return merged

#______________________________________________________________________________
def load(path=None):
  ''' Load drawing settings from a YAML file into module attributes.
  [R, G, B] color lists are encoded into the negative integer form used
  by pshelper.set_color; font_size is scaled by scale_factor. The
  "figure" key selects the drawing (default: k18br). '''
  settings = read(DEFAULT_PRESET if path is None else path)
  settings.setdefault('figure', DEFAULT_FIGURE)
  for key, value in settings.items():
    if key.startswith('color') and isinstance(value, list):
      r, g, b = value
      value = -(r * 1000000 + g * 1000 + b)
    globals()[key] = value
  globals()['font_size'] = font_size * scale_factor

# Import-time defaults (font and line width kept by pshelper) come from
# the base preset, independent of the preset drawn.
load(BASE_PRESET)
