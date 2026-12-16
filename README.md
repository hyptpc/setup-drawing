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
  is absent), `trigger`, and `detector`. Further figures (e.g. `k18`,
  `daq`) are added to the `FIGURES` table in `run.py`, to
  `module/figure/`, and to `conf/figure/`.
- `experiment`: optional; reads `conf/experiment/<experiment>.yml`
  (`e72`, `e45`, `e104`) after the figure base and before the preset.
  It holds what differs between the experiments, e.g. the `counters`
  list.
- `counters`: counters to draw, in order (keys of `COUNTERS` in
  `module/counter.py`: `bac`, `bh2`, `kvc`, `bht`, `t1`, `t2`,
  `sch`). The base draws `[bac, bh2, kvc, bht]`; E45 and E104 add
  `t1`, `t2`, `sch` (April 2026 setup). The T1 and T2 sizes are
  placeholders (see the TODO in `module/counter.py`).
- `figure: trigger` writes a standalone TikZ document of the trigger
  logic defined by the `trigger` list of the experiment (format and
  layout rules in `module/figure/trigger.py`; style in
  `conf/figure/trigger.yml`: 11 pt Computer Modern, to be included at
  natural size). One experiment:
  `./run.py conf/e72-trigger.yml > tmp.tex; pdflatex tmp.tex`
  (also `e104-trigger.yml`, `e45-trigger.yml`).
- `trigger_experiments: [e72, e104, e45]` merges the trigger lists of
  several experiments into one figure (`conf/trigger-all.yml`): nodes
  of the same name are shared and must have the same type and inputs,
  each output arrow is labeled with the experiment, and
  `trigger_layout` sets per-node placement and labels. The merged
  figure uses Times (`trigger_packages: [mathptmx]`) like the
  PostScript figures; A-D label the E72 triggers only.
- `figure: detector` draws a construction figure of one detector,
  selected by `detector` (supported: `bht`, `htof`, `lh2`), in the style of the
  detector figures of the KURAMA paper (pytools/drawing): neutral
  scintillator, steel-blue beam, dimension lines in mm. It is drawn in
  page millimetres with `module/psdraw.py` (unrotated page frame, text
  in pt); include the PDF at its natural size so the labels print at
  `label_size` (11 pt). Style and per-detector layout are in
  `conf/figure/detector.yml`; geometry and its sources are in
  `module/detector/<detector>.py`. Example:
  `./run.py conf/bht.yml > tmp.ps; ps2pdf tmp.ps tmp.pdf;
  pdfcrop --margins 2 tmp.pdf bht.pdf`.
  `bht_views` lists the views stacked from the top: `front` (63 bars
  seen along the beam, upstream layer in front) and `section`
  (horizontal cross section of both layers, end bars only).
  `conf/htof.yml` draws the HTOF: `plan` (octagon of 34 segments,
  inner side 284 mm, window slats darker, segment numbers of the end
  slats), `window` (upstream side seen along the beam, 450 / 112 /
  438 mm), and `section` (side and corner slat cross sections with
  the end faces dashed); panel positions are set by
  `htof_layout` and `htof_panel_xy` (page mm).
  `conf/lh2.yml` draws the liquid-hydrogen target from the 2021
  assembly drawing: `side` (vertical section through the beam axis:
  Kapton cell with G10 flanges, GFRP vacuum pipe thinned around the
  cell, G10 bottom cap) and `top` (horizontal section at the beam
  height with the layer thicknesses), both with the HypTPC target
  holder from its 2022 drawing; see `lh2_*` in
  `conf/figure/detector.yml`.
- The base settings of each figure are in `conf/figure/<figure>.yml`
  and are read before the preset, so a preset states only its
  differences. `conf/figure/k18br.yml` is also loaded at import to fix
  the default font and line width used without `use_config_style`;
  editing a preset therefore does not change the other figures.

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

In the paper presets `e72-overview-noftof` and `e72-zoom` the magnet
is labeled "SHS magnet" (SHS denotes the whole Superconducting Hyperon
Spectrometer) and one beam track is drawn at 735 MeV/c
(`track_beam_moms: [735]`, the center of the E72 interest).
`e72-overview-noftof` also draws the SCH in the April 2026 geometry.

Modules
-------

- `run.py` -- entry point; draws the figure named by the `figure` key.
- `module/figure/k18br.py` -- K1.8BR setup plan view (all components).
- `module/figure/trigger.py` -- trigger logic diagram (TikZ).
- `module/config.py` -- loads a `conf/*.yml` preset over its figure
  base and experiment settings into module attributes.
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
