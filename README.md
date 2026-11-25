setup-drawing
=============

Generates a publication-quality overview figure of the J-PARC E72
experimental setup in the K1.8BR beam line, output as PDF via PostScript.

![Example](example.png)

(the `bac_nim` variant; the default `./run.py` draws the full `e72`
figure including the forward arm)

The beam flight length from BHT to BH2, along the central orbit through
D4 and D5, is about 8 m.

Setup
-----

Create a virtual environment and install the dependencies (PyYAML):

```sh
$ python3 -m venv .venv
$ .venv/bin/pip install pyyaml
```

Usage
-----

```sh
$ source .venv/bin/activate
$ ./run.py > tmp.ps                 # default: conf/e72.yml
$ ps2pdf tmp.ps tmp.pdf
$ pdfcrop --margins 10 tmp.pdf tmp.pdf
```

`pdfcrop` (TeX Live) trims the output to the drawn content. As an
alternative, set `bbox: [x0, y0, x1, y1]` (page mm) in the config and
use `ps2pdf -dEPSCrop`.

Drawing settings (paper size, scale, fonts, colors, tracks, which
labels to show) live in `conf/*.yml`. The default is `conf/e72.yml`;
pass another preset as the first argument, e.g.
`./run.py conf/bac_nim.yml > tmp.ps` for the BAC NIM figure. Each
preset is named by its `variant` key, which also goes into the
PostScript `%%Description`.

Presets and figures
-------------------

- `figure`: which drawing `run.py` makes. Supported: `k18br` (plan
  view of the setup in the K1.8BR beam line; the default when the key
  is absent). Further figures (e.g. `k18`, `daq`, `trigger`) are added
  to the `FIGURES` table in `run.py` and to `module/figure/`.
- `extends`: path of a parent preset, relative to the preset. The
  parent is read first (recursively) and the preset's keys override
  it, so a preset states only its differences.
- `conf/k18br.yml` holds the full set of base settings. Every preset
  extends it, and it is also loaded at import to fix the default font
  and line width used without `use_config_style`; editing another
  preset therefore no longer changes the other figures.

North-up variant
----------------

`conf/e72-north.yml` rotates the figure so that north is up, as in the
J-PARC CAD drawings, and compresses the forward arm:

```sh
$ ./run.py conf/e72-north.yml > tmp.ps
$ ps2pdf -dAutoRotatePages=/None tmp.ps tmp.pdf
$ pdfcrop --margins 10 tmp.pdf tmp.pdf
```

Use `-dAutoRotatePages=/None`; otherwise ps2pdf turns the page by
180 degrees according to the text direction. Related options:

- `text_rotation_offset` (0 or 180): extra rotation of all labels; 180
  keeps labels upright for `global_rotation_angle: -90`. The
  alignment is mirrored so labels stay on the same side.
- `label_overrides`: per-label `dx`, `dy`, `type` (leader style), and
  `len` (leader length), keyed by the label text without `|` markup.
- `ftof_break_z`, `ftof_break_label_pos`: drawn FF z of the wavy break
  line and the position of its distance label along the line.

All options default to the previous behavior.

Zoomed SHS view
---------------

`conf/e72-zoom.yml` draws the same setup as `e72-org` at 4x scale
around the SHS, cropped with `bbox`:

```sh
$ ./run.py conf/e72-zoom.yml > tmp.ps
$ ps2pdf -dEPSCrop tmp.ps tmp.pdf
```

Related options (defaults keep the previous behavior):

- `use_config_style`: use the preset's own `font`, `font_size`, and
  `line_width` for default strokes and text. Without it, the values of
  the default preset (`conf/e72.yml`) loaded at import are used.
- `tag_line_scale`: factor applied to the label leader lengths.
- `label_overrides` also accepts `text` to replace a label's text;
  a newline in it draws the label on several lines.
- `use_config_font`: use the preset's font and font size only (line
  widths unchanged).
- `scale_position`: [x, y] of the scale bar in drawing mm; the bar's
  ticks, gap, and width keep their page size for scale_factor other
  than 0.01.

`conf/e72-overview.yml` is e72-org with the scale bar and without the
labels of the detectors around the target (shown in e72-zoom).

Modules
-------

- `run.py` -- entry point; draws the figure named by the `figure` key.
- `module/figure/k18br.py` -- K1.8BR setup plan view (all components).
- `module/config.py` -- loads a `conf/*.yml` preset (following
  `extends`) into module attributes.
- `module/pshelper.py` -- PostScript drawing primitives (paths, arcs,
  text tags).
- `module/geomhelper.py` -- FF-coordinate helpers (`ff_angle`,
  `ff_to_xy`).
- `module/shs.py` -- SHS magnet, HypTPC, target, tracks from the target.
- `module/counter.py` -- counters (BAC, BH2, BHT, KVC, FTOF, ...).
- `module/driftchamber.py` -- BLC1a/b and BLC2a/b drift chambers.
- `module/beamline.py` -- K1.8BR beam line elements (D3/D4/D5 bending
  magnets, Q7/Q8 quadrupoles, S3 slit).

The element geometries are taken from the CAD drawings (kept locally;
excluded from this repository) and reference documents; details are
documented as comments in each module.
