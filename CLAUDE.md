# Geometric Wallpapers

Procedural wallpapers. The design: a template gives a base background and a list of places, and atomic parts fill those places. Any part can go in any template.

## Layout

- `generate.py`: the generator. Holds the original flat SVG patterns and the code that builds pictures from parts.
- `assets/`: 24 atomic parts, one file each: eight polygons, six logic gates, circuit (a small wired-up circuit made of the other parts), cube, spiral, die, wire, arc, bolt, via, glyph, slab. Shared code in `base.py` (Slot, Pose, Asset, Block, Run, Gate).
- `templates/`: fourteen layouts, one file each. Shared code in `base.py`, and in `board.py` for the two circuit templates.
- `animate.py`: turns a finished picture into ASCII art, a GIF or the live desktop. Independent of `generate.py`.
- `backgrounds/`: the published PNGs. Running `generate.py` with no options redraws them, overwriting the files.
- `generated/`: default output folder, ignored by git.
- `examples.png`, `examples-cymatics.png`: the layers and cymatics pictures in the README.
- `xfce/`: the live desktop launcher and its README.

A new part file is picked up automatically. A new template also needs an entry in `PATTERNS` in `generate.py`, because `-t` only accepts those names.

## Commands

```sh
python3 generate.py -t circuit -a hexagon                        # build from a part
python3 generate.py -t iso-cubes -a and-gate,xor-gate,not-gate   # a mix
python3 generate.py -t circuit-traces -a via=star                # swap one role
python3 generate.py -t hex-grid --model                          # its own parts, as solids
python3 generate.py -t iso-cubes --gif                           # the 8-second loop
python3 generate.py -t iso-cubes --ascii                         # drawn with characters
python3 generate.py -t linux-triangles --terminal                # play it; Ctrl+C stops
python3 generate.py -t iso-cubes --layer hexagon --layer star --layer cube   # depth, back to front
python3 generate.py -t iso-cubes --proportional                  # x equal shares that add up to 1
python3 generate.py -t hex-grid --cymatics 8                     # any template, vibrating
python3 generate.py --parts                                      # list parts and roles
```

`circuit` is both a part (`--layer circuit`) and a template (`-t circuit`, the board-wide layout).

A *role* is one kind of place in a template. An asset that is not a path, put in a path role, is strung along the path.

## How it works

- There are two drawing methods. Plain `generate.py` uses the original flat code. Parts are used only with `--asset`, `--model`, `--ascii`, `--gif`, `--terminal`, `--layer`, `--cymatics`, `--proportional` or `--time`.
- Plain commands must keep drawing the same pictures: the same template, seed and options always give the same wallpaper. Compare output before and after changing `generate.py`.
- `hex-grid` with `--colors`: the palette is spread so each color gets an equal share of the light the fade lets through, and lit hexagons are stronger. `even_light()` in `generate.py` (flat) and `HexGrid.spread()` repeat the same math. Without `--colors`, the template's own coloring.
- Template layouts follow the random stream of the flat patterns, so the order of random calls matters.
- Plain pictures must work without Pillow, `assets/` or `templates/`. `load_parts()` imports those only when needed.
- `--ascii` exists in both scripts and works differently: `generate.py` draws the model, `animate.py` converts a finished picture.
- `--layer` builds the template from a part, drawn flat; it replaced `--shape`, which built the flat patterns from a shape with `--wild`. Up to three, back to front, give each depth layer its own part. `Template.layers(n)` makes the slots: smaller, hazier copies with their own seeds, and openings in templates that cover the canvas. `slot.layer` 0 is the front. `Template.flatten()` then makes every part flat (no height, lean, tilt or lift; `slot.edge`, set only by `hex-grid`, is the outline). Without `--layer`, parts stay 3D. The circuits keep their own three layers, and `nord-peaks` shares out its rows. Its rows are one landscape, so its haze fades row by row, it casts no shadow between layers (`deep` is 0; it showed as dark notches through the gaps between peaks), and it brightens back rows to undo the 15% blend into the ground that `picture()` gives each back layer, so no row stands out where layers meet.
- `--proportional` divides the picture into x equal shares, 1/x each, adding up to 1. Each template's `even()` yields slots with a `cell` id and exact `corners`; a cell cut by an edge has its other piece, same id, at the opposite edge. Lean, pitch and lift are off, so a part covers only its own cell. A part that does not fit the cell's shape stands on a tile that does (`fit()` in `generate.py`). With layers, each cell goes to exactly one layer (`share_out`), in equal numbers. In `nord-peaks` a share is a row, in `circuit` a gate's cell.
- Gaps: a template that hands out exact cells (`corners`) covers the picture. A part that does not fill its cell (`fills()` in `generate.py`) stands on a dimmer tile of the cell, made by `tile()`, so the cells still cover the picture. Without `--proportional` the part keeps its size and may overlap its neighbors. With it, `fit()` also shrinks the part into the cell. `iso-cubes` gives its honeycomb cells for this; the cube itself ignores them. `sunflower`, `gruvbox-truchet`, `digital-rain`, `cymatics` grains and the circuits have no cells, and their gaps are part of the look.
- An asset with a `span` (the `circuit` part) is too big for one place: `spread()` in `generate.py` keeps the most colorful places that have room and drops the rest, except with `--proportional`. A gate slot with `data='board'` (the `circuit` template) keeps the dark body; elsewhere gates are as bright as other parts.
- `spirals`: part k is turned k golden angles and is a constant factor farther out than part k-1. Two neighboring Fibonacci numbers (21 and 34) give two families of spirals, and `weave()` picks the growth at which they cross at 90 degrees, so the cells share corners all the way in. The flat version repeats the same math. `sunflower` is the earlier version, with parts closer to one size; it inherits `even()` and `pose()` from `Spirals`.
- `cymatics`: `sound()` makes a standing wave, as a sum of cosines, for a square Chladni plate or a round water dish. Grains start on a shaken grid, take seven Newton steps to the nearest still line (where the wave is 0), and are dropped if too close to another. With layers, only the deepest keeps the `plate` hexagons. The flat version repeats the same math, in the same random order.
- `--cymatics [SOUND]`: `Template.vibrate(n)` lays the wave from `sound()` over the finished slots (after `--layer`), recolors them by their distance to a still line, and sets `slot.move`, which swings their light over time. Long paths are cut into pieces so one wire can change along its length. With `-p cymatics` the number is used as the seed instead.
- Speed: a raised face's color is `(color, points)`, and `tone()` shades it only if it is drawn. `Scene.kept` reuses parts whose pose has not changed. `grid()` picks characters only for shapes that show. `play()` draws each of the loop's 96 frames once, in forked helper processes, and then repeats them. `by_channel()` filters and resizes one color channel per thread. All of it must leave the output identical.
- `lightning`: `strike()` walks a bolt down in jagged steps, and branches split off and die out; branches come first, so the bolt lies on top. Each strike's slots share `spark`, so they flicker together. `casts = False` (in `templates/base.py`, read by `picture()`): with `shadows`, parts spill their glow but cast no shadow. The flat version repeats the same math, in the same random order. The `bolt` part draws a colored line with a white core, thinning along the path, and works in any template's path roles.
- `silicon-wafer`: `dies()` lays a grid of dies over a round wafer; dies the rim cuts off are blank slabs in the `edge` role, clipped to the rim by `clip()`. `tint()` colors the thin films in bands around the middle, with a stripe of lamplight that `pose()` sweeps across. The wafer itself is painted by `paint()`, so its own `layers()` shares out patches of the one wafer instead of copying it smaller. The `die` part draws its core, bond pads and ink dot on its top face, between its four corners. The flat version repeats the same math, in the same random order. Its GIF takes about a minute.
- `--help` lists the template names under `-t`, taken from `NAMES`. The `Help` formatter in `generate.py` keeps names such as `hex-grid` from being split across lines.

## Where things stand

Stopped here on 2026-11-29. Every planned feature is in: parts, layers, proportional, cymatics, spirals and sunflower. Done from the bug list: dim gates, the `circuit` part's size, speed, and the `glyph` crash. After that fix, 1,474 combinations drew without errors: every part in every role of every template, and every part with layers, proportional, both, or `--cymatics`. Drawing without errors does not mean looking good. The `old/` folder of earlier versions was removed; commit `ae69888` is the last one that has it. What is left is listed below.

On 2026-12-03, fixed `--layer` on `nord-peaks` (the first item of the list): no dark notches between peaks, and no row standing out where layers meet.

On 2026-12-06, added the `lightning` and `silicon-wafer` templates with the `bolt` and `die` parts, and took the ASCII GIF off the top of the README. Then renamed `-p, --pattern` to `-t, --template` (no alias kept) and removed `--shape`: a single `--layer PART` builds a template from a part instead. Plain and `--wild` pictures stayed byte-identical.

## To check

Check all twelve templates, by looking at the pictures, not only for errors. Noted 2026-11-30, after `290462d`:

- `--colors`: does every color passed show up, flat, with `--model` and with `--layer`? Only `hex-grid` has been checked and fixed. The rule: if `--colors` is passed, use that palette and keep the template's fade; if not, use the template's default colors.
- `--layer`, now flat: all twelve were viewed once, small, with `own` parts and default colors. Not yet judged: other parts, `--proportional`, `--cymatics`, `--ascii`, `--gif` and `--terminal` with layers.
- Seen so far with flat layers: the deepest layer nearly disappears on the dark side of `hex-grid`, and behind cubes over stars on `iso-cubes`. Dark shadow shows around middle-layer parts that do not fill their cells. Only `hex-grid` sets outlines (`slot.edge`).

## Left to fix

In order of work, next one first:

1. `--proportional` on `nord-peaks` looks flat with other parts. On `spirals` and `sunflower` it looks like nested rectangles, because `even()` is a square spiral.
2. `--layer`: back layers barely show on `digital-rain` and `circuit-traces`.
3. `--proportional` on `circuit-traces` is sparse.
4. `--ascii` on `circuit` is cluttered, because the back layers are drawn too.
5. `--cymatics` is faint on `digital-rain` and `gruvbox-truchet`, muddled on `spirals`, rough on coarse templates such as `lowpoly-neon`, and leaves small seams where it cuts wires.
6. The `circuit` part is small with `--proportional`, crowded on the `circuit` template, cut into by the next row on `nord-peaks`, too spread out to show the figure on `cymatics`, and overlaps the other parts in a mix.
7. On `cymatics`, `--proportional` cells are too coarse for fine figures.
8. `--wild` does not work when building from parts.
9. `-t` accepts only the names in `PATTERNS`, so a new template file is not picked up by itself.
10. `--layer` makes long file names.
11. `nord-peaks` barely changes with the seed.
12. `circuit` wire paths do not match the flat version one for one, though its vias do. The redrawn gate legs probably explain it; not confirmed.

## Limits to leave alone

- Terminal playback is choppy for the first seconds (up to about 25 for `cymatics`), until every frame of the loop is drawn. On one core, or where processes cannot be forked, the first loop plays at drawing speed.
- `cymatics` takes about 2.5 seconds to lay out. The `circuit` part on the `circuit` template takes about 5.6 seconds at 2508x1174, mostly Pillow's work on the big canvas and the PNG.
- `--proportional` is exact in the layout, but drawn shares round to whole pixels (up to 5.9% off for the tiny `digital-rain` cells at 1300x608). Seams are drawn under the faces to hide hairline cracks.
- `--layer` with `--ascii`: no blur, so depth comes only from size and dimming.

## Working here

- Commit and push only when asked. The repo is public. Leave session links out of commits.
- Do not add New York or other city building data.
- Do not copy code from sapozhkov/ascii-lab-public. It inspired the design but has no license.
- Test the live desktop mode only with a time limit, with windows visible, and after warning first: an early version covered every window.
- Use literal paths with `rm`, not shell variables.
