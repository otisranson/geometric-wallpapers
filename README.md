# Geometric Wallpapers

**A procedural wallpaper generator for the Linux desktop.** Every picture is code: a template lays out the design, and small modeled parts such as triangles, cubes, wires and logic gates fill it. Any part can go in any template, stacked in up to three layers of depth. Save it as a picture or an animated GIF, draw it in text characters, play it in a terminal or [run it live on your desktop](xfce/README.md).

![XFCE desktop using the linux-triangles wallpaper](screenshot.png)

![Four wallpapers built from parts in layers](examples.png)

*Built from parts, in layers: cubes over stars over hexagons, triangles over hexagons over circles, hexagons over cubes over triangles, and logic gates over hexagons over stars. The commands are in [Layers](#layers).*

## Contents

- [How it works](#how-it-works)
- [Templates](#templates)
- [Use the ready-made pictures](#use-them)
- [Generate your own](#generate-your-own)
- [Build from parts](#build-from-parts): [layers](#layers), [cymatics](#cymatics), [proportional](#proportional), [moving and text](#moving-and-in-text), [all the options](#options-for-parts)
- [Recipes](#recipes)
- [Turn a picture into text](#turn-it-into-text)
- [What's inside](#whats-inside)
- [License](#license)

## How it works

There are no source images, and no image model draws the pictures. The scripts work out where every triangle, wire or glyph goes and draw it at the size you ask for. The randomness comes from a seed, so a picture is a recipe rather than a file: the same template, seed and options give the same wallpaper again.

There are two ways to draw a template:

- **Flat**, the original way. Each template draws its own shapes as SVG. This makes the ready-made pictures, and `--wild` belongs to it.
- **From parts.** A wallpaper is put together from a background, a template and parts:
  - The **template** gives the background and says where things go, how big they are, what color they are and how they move.
  - The **parts** are small models, one Python file each. They know what they look like, and nothing about the template they're in.
  - **Layers** stack up to three of these arrangements for depth.

The project started as a set of still wallpapers for an XFCE desktop. The scripts were made with Claude Code.

## Templates

![All fourteen templates](backgrounds/contact-sheet.png)

There are fourteen, and you choose one with `-t`. The pictures above are the flat versions. Ready-made 2508×1174 copies are in [`backgrounds/`](backgrounds/), and the last column redraws each one exactly:

| Template | Look | Redraw the published picture |
|---|---|---|
| [`lowpoly-neon`](backgrounds/01-lowpoly-neon.png) | Low-poly facets running from near black through purple to pink, with a blue corner | `-t lowpoly-neon --seed 2` |
| [`iso-cubes`](backgrounds/02-iso-cubes.png) | A wall of dark cubes, a few lit violet, cyan, amber or green | `-t iso-cubes --seed 4` |
| [`hex-grid`](backgrounds/03-hex-grid.png) | Hexagons fading from dark into teal, green and yellow | `-t hex-grid --seed 9` |
| [`circuit`](backgrounds/04-circuit.png) | Raised logic gates wired together, some glowing in five colors, with deeper layers behind | `-t circuit --seed 21` |
| [`nord-peaks`](backgrounds/05-nord-peaks.png) | Straight rows of zigzags in Nord-style blue-grays | `-t nord-peaks` (no seed) |
| [`gruvbox-truchet`](backgrounds/06-gruvbox-truchet.png) | Looping Truchet lines in Gruvbox-style colors | `-t gruvbox-truchet --seed 33` |
| [`linux-triangles`](backgrounds/07-linux-triangles.png) | Triangles from amber and orange to aubergine | `-t linux-triangles --seed 7` |
| [`digital-rain`](backgrounds/08-digital-rain.png) | Columns of made-up glyphs raining in teal to lime | `-t digital-rain --seed 17` |
| [`circuit-traces`](backgrounds/09-circuit-traces.png) | Circuit-board traces and vias with depth, some glowing in five colors | `-t circuit-traces --seed 21` |
| [`spirals`](backgrounds/10-spirals.png) | Fibonacci spirals that line up from the edges to the middle, from gold through pink to indigo | `-t spirals --seed 13` |
| [`sunflower`](backgrounds/11-sunflower.png) | Diamonds packed like the seeds of a sunflower, in the colors of `spirals` | `-t sunflower --seed 13` |
| [`cymatics`](backgrounds/12-cymatics.png) | Grains settled on the still lines of a vibrating surface, from gold through teal to blue. Each seed is a different sound | `-t cymatics --seed 5` |
| [`lightning`](backgrounds/13-lightning.png) | Branching bolts from the clouds to the ground, white through blue to violet, lighting the sky around them | `-t lightning --seed 41` |
| [`silicon-wafer`](backgrounds/14-silicon-wafer.png) | A wafer covered in chip dies, shining in bands of color under a stripe of lamplight, with a few rejects inked | `-t silicon-wafer --seed 61` |

## Use them

To use the ready-made pictures, download the project and copy them somewhere permanent:

```sh
git clone https://github.com/otisranson/geometric-wallpapers.git
cd geometric-wallpapers
mkdir -p ~/.local/share/backgrounds/geometric
cp backgrounds/[01]*.png ~/.local/share/backgrounds/geometric/
```

Then choose one in your desktop's wallpaper settings. On XFCE you can also do it from a terminal:

```sh
# list your monitor/workspace properties
xfconf-query -c xfce4-desktop -l | grep last-image

# set the wallpaper, using a property from that list
xfconf-query -c xfce4-desktop -p <property> -s ~/.local/share/backgrounds/geometric/07-linux-triangles.png
```

## Generate your own

You need Python 3 and PyGObject with GdkPixbuf and its SVG loader. Building from parts and the contact sheet also need Pillow and the DejaVu Sans Mono font. On Ubuntu or Debian:

```sh
sudo apt install python3-gi gir1.2-gdkpixbuf-2.0 librsvg2-common python3-pil fonts-dejavu-mono
```

Run these from the project folder. Pictures are saved in its `generated/` folder:

```sh
# one template, standard version
python3 generate.py -t linux-triangles

# one template, variation 42
python3 generate.py -t linux-triangles --seed 42

# a new variation of all fourteen
python3 generate.py --random

# a properly different layout, not just a reshuffle
python3 generate.py -t linux-triangles --wild

# the same template, but made of hexagons
python3 generate.py -t linux-triangles --layer hexagon

# plum code rain, saved somewhere else
python3 generate.py -t digital-rain --colors '#e0559a,#c04fb0,#8e4585' -o ~/Pictures

# a 4K hex grid with bigger shapes
python3 generate.py -t hex-grid --size 3840x2160 --seed 42 --scale 1.5
```

**Careful:** with no options at all, the script redraws the standard set and contact sheet in `backgrounds/`, overwriting them.

### `generate.py` options

These are for both ways of drawing, except `--wild`, which is flat only. The rest are in [Build from parts](#build-from-parts).

**What to draw**

| Option | What it does |
|---|---|
| `-t`, `--template NAME` | Template to draw. Repeat it or separate names with commas for several. Without it, every other option applies to all fourteen |
| `-l`, `--list` | List the templates |

**How it varies**

| Option | What it does |
|---|---|
| `--seed N` | Whole number that picks which variation to draw. Nearby numbers are unrelated: `43` is not a small change from `42`. Can't be combined with `--random` |
| `-r`, `--random` | Pick a new seed every run. It's printed and put in the filename |
| `-w`, `--wild` | Also randomize shape size, layout and color direction. Picks a random seed unless you give `--seed` |

Without `--seed`, `--random` or `--wild`, each template draws its standard version.

**How it looks**

| Option | What it does |
|---|---|
| `--colors LIST` | One or more hex colors, comma-separated and in quotes. Dark backgrounds mostly stay. `hex-grid` keeps its fade and gives each color an equal share of what is lit. `nord-peaks` needs at least two to show its layers |
| `-s`, `--size WxH` | Image size, 64 to 16384 per side (default: 2508x1174) |
| `--scale N` | Shape size multiplier, 0.25 to 20 (default: 1). Very large images with a small scale can be slow |

**Where it goes**

| Option | What it does |
|---|---|
| `-o`, `--out DIR` | Output folder (default: the project's `generated/`, wherever you run it from) |
| `-f`, `--force` | Overwrite a picture that already exists, instead of stopping |
| `-h`, `--help` | Show help |

### Get a picture back

The filename is most of the recipe. This one is `linux-triangles` at the default size, seed 42, wild:

```
linux-triangles-2508x1174-seed42-wild.png
```

So this draws it again:

```sh
python3 generate.py -t linux-triangles --seed 42 --wild
```

Filenames list only the first four colors, so keep a note of longer `--colors` lists. Pictures built from parts end in `-model`, and their names list the parts and layers. Other versions of the SVG renderer, Pillow or these scripts may give small differences.

## Build from parts

Add any of the options in this section and the template is built from parts:

```sh
# the template's own parts, as solid objects
python3 generate.py -t hex-grid --model

# a circuit board with hexagons in place of its gates
python3 generate.py -t circuit -a hexagon

# a mix of parts
python3 generate.py -t iso-cubes -a star,cube,octagon

# swap one role: stars for the vias
python3 generate.py -t circuit-traces -a via=star
```

### Parts

| Kind | Names |
|---|---|
| Polygons | `triangle`, `square`, `diamond`, `pentagon`, `hexagon`, `octagon`, `star`, `circle` |
| Logic gates | `and-gate`, `nand-gate`, `or-gate`, `nor-gate`, `xor-gate`, `not-gate` |
| Circuit | `circuit` (a small circuit of gates, wires and vias), `via` |
| Solids | `cube`, `slab`, `spiral` (a coil that turns in the `spirals` and `sunflower` templates), `die` (a chip with a core and bond pads) |
| Paths | `wire`, `arc`, `bolt` (a glowing, jagged line that thins toward its end) |
| Text | `glyph` |

`circuit` is also the name of a template. `-a circuit` and `--layer circuit` mean the part, a little circuit in every place. `-t circuit` means the template, one big board wired together.

### Roles

A role is one kind of place in a template. A part named on its own goes in `main`, or in `wire` for `circuit-traces`, which has no `main`. To fill another role, write `ROLE=PART`. `python3 generate.py --parts` lists them all.

| Template | Roles |
|---|---|
| `circuit` | `main` (the gates), `wire`, `leg` (the wires that reach a gate), `via` |
| `circuit-traces` | `wire`, `via` |
| `gruvbox-truchet` | `main` (the thick lines), `thin` |
| `nord-peaks` | `main` (the peaks), `ground` |
| `cymatics` | `main` (the grains), `plate` (the surface under them) |
| `lightning` | `main` (the bolts), `branch` |
| `silicon-wafer` | `main` (the whole dies), `edge` (the dies the rim cuts off) |
| the other seven | `main` |

A part that isn't a path, put in a path's place, is strung along it like beads.

### Layers

One `--layer` builds the template from that part, drawn flat:

```sh
python3 generate.py -t linux-triangles --layer hexagon
python3 generate.py -t spirals --layer star
```

Give it up to three times for depth, naming the part for each layer from the back to the front:

```sh
python3 generate.py -t iso-cubes --layer hexagon --layer star --layer cube
python3 generate.py -t linux-triangles --layer circle --layer hexagon --layer triangle
python3 generate.py -t hex-grid --layer triangle --layer cube --layer hexagon
python3 generate.py -t circuit --layer star --layer hexagon --layer own
```

A layer can be one part, a mix such as `circle,square`, or `own` for the template's usual parts. All the layers use the template you chose with `-t`. Shapes in layers are drawn flat, without raised sides. The back ones are dimmer and out of focus, and in most templates smaller too. Templates that cover the whole picture get openings in their upper layers, so you can see down through them.

The two circuit templates already have three layers, and naming fewer keeps the nearest ones. `nord-peaks` shares its rows out between the layers. They are one landscape, so they fade evenly from back to front, with no shadow or change in brightness where one layer meets the next.

### Cymatics

![Templates vibrating with --cymatics](examples-cymatics.png)

In cymatics, sound makes a surface vibrate, and sand on it collects along the lines that stay still. There are two ways to use it.

**The `cymatics` template** simulates that. Grains slide until they reach a still line, and each seed is a different sound:

```sh
python3 generate.py -t cymatics                    # the standard one, a round dish of water
python3 generate.py -t cymatics --seed 8           # a square metal plate
python3 generate.py -t cymatics --seed 8 -a cube   # cubes for sand
```

**The `--cymatics` option** makes any template vibrate. Parts on the still lines light up and rise, the rest dims, and in a GIF it pulses:

```sh
python3 generate.py -t hex-grid --cymatics                 # the standard sound
python3 generate.py -t linux-triangles --cymatics 8        # another sound
python3 generate.py -t iso-cubes --cymatics 2 --layer hexagon --layer cube
python3 generate.py -t hex-grid --cymatics 8 --proportional --gif
```

The number picks the sound and nothing else: `--seed` still picks the picture. With `-t cymatics` it does the same as the seed. Templates with big parts get slower waves, so their parts can show the figure.

### Proportional

```sh
python3 generate.py -t linux-triangles --proportional
python3 generate.py -t iso-cubes --proportional -a star,hexagon,cube
python3 generate.py -t hex-grid --proportional --layer star --layer cube --layer own
```

`--proportional` divides the picture into x equal shares. Each is exactly 1/x of the picture, and together they add up to 1. The command prints x for each template. Change it with `--scale`: bigger shapes mean fewer shares.

- A shape cut off by one edge has its missing piece at the opposite edge, so the two make one whole share.
- A part that can't fill its cell, such as a star, stands on a tile that does. The tile and the part together are the share.
- With layers, each share goes to one layer, so all the layers together still add up to 1.
- Tilting and lifting are off, so nothing covers its neighbor's share. `lowpoly-neon`, `spirals`, `sunflower`, `cymatics` and the circuits get new layouts.

| Template | One share is |
|---|---|
| `linux-triangles`, `lowpoly-neon` | a triangle |
| `iso-cubes` | a cube |
| `hex-grid`, `cymatics` | a hexagon |
| `nord-peaks` | a row |
| `gruvbox-truchet` | a square tile |
| `digital-rain` | a glyph's cell, with faint glyphs between the streams |
| `circuit` | a gate's cell; the wires run between cells |
| `circuit-traces` | a cell with one trace |
| `spirals`, `sunflower` | a cell with a coil, along one square spiral |
| `lightning` | a cell with one short bolt |
| `silicon-wafer` | a die; the dies off the wafer are dark |

The shares are exact in the layout. A picture is made of whole pixels, so very small shares can differ slightly once drawn.

### Moving and in text

```sh
# an 8-second GIF that loops
python3 generate.py -t iso-cubes --layer hexagon --layer cube --gif

# a still drawn with characters
python3 generate.py -t linux-triangles --ascii

# play it in the terminal; Ctrl+C stops
python3 generate.py -t iso-cubes --terminal
```

### Options for parts

| Option | What it does |
|---|---|
| `-a`, `--asset PART` | Build from this part: `NAME`, a mix `NAME,NAME`, or `ROLE=NAME` to swap one role. Repeat it for several roles |
| `--layer PART` | Add a layer built from this part, back to front, up to three. With it, `--asset` only swaps other roles |
| `--model` | Build from the template's own parts |
| `--cymatics [SOUND]` | Make the template vibrate. `SOUND` is a whole number that picks the wave (default: 5). |
| `--proportional` | Divide the picture into x equal shares: 1/x each, adding up to 1 |
| `--ascii` | Draw with text characters |
| `--gif` | Save the 8-second loop (default size: 960x450) |
| `--terminal` | Play one template in the terminal, in 24-bit color |
| `--time SEC` | Draw this moment of the 8-second loop |
| `--parts` | List the parts, and the roles in each template |

These work with `--seed`, `--random`, `--colors`, `--size`, `--scale`, `--out` and `--force`, but not yet with `--wild`. The size of the shapes follows the picture, so a 4K wallpaper shows the same amount as a small one; use `--scale` to change that.

Any of these builds from parts, so `--model` is only needed by itself. They can be combined, except `--gif` with `--terminal`.

### Filenames

A picture's name lists what made it, in this order: the template, `--asset`, size, seed, scale, colors, time, layers, cymatics, proportional and ascii. This is three layers of `iso-cubes` with sound 2:

```
iso-cubes-2508x1174-layer-hexagon-layer-star-layer-cube-cymatics2-model.png
```

### Known limits

Building from parts is new and still being worked on:

- The `circuit` part takes the room of several places, so it's spaced out. With `--proportional` it has to fit one share, so it's small: try `--scale 3`.
- In templates that cover the picture, a part that doesn't fill its cell, such as a star, stands on a dimmer tile of the cell. `sunflower` has no cells, so other parts leave gaps there.
- In the terminal, the first seconds are choppy while the loop's frames are drawn, longest with `cymatics`.
- `--cymatics` shows best on `hex-grid`, `iso-cubes`, `linux-triangles` and `sunflower`. It's faint on `digital-rain` and `gruvbox-truchet`, muddled on `spirals`, and fine figures need small parts: try `--scale .5`.
- With `--proportional`, `nord-peaks` looks flat with other parts, `circuit-traces` is sparse, and `spirals` and `sunflower` look like nested rectangles.
- Characters can't blur, so layers show less depth in text.

### Add your own

- **A part:** put a file in `assets/` with a class based on `Asset`, `Block` (a raised shape), `Run` (a path) or `Gate` from `assets/base.py`, and give it a `name`. It's found automatically. `assets/hexagon.py` is a short one to copy.
- **A template:** put a file in `templates/` with a class based on `Template`, whose `layout()` yields the places. It also needs an entry in `PATTERNS` in `generate.py` before `-t` accepts its name, which today means a flat version too.

## Recipes

| I want | Command |
|---|---|
| A new wallpaper every time | `python3 generate.py -t cymatics --random` |
| My screen's size | add `-s 3840x2160` |
| Smaller and more shapes | add `--scale .5` |
| My own colors | add `--colors '#0f2027,#2c5364,#39ff88'` |
| Depth | `python3 generate.py -t lowpoly-neon --layer star --layer triangle` |
| A different shape in a layout | `python3 generate.py -t spirals -a circle` |
| A mix of shapes | `python3 generate.py -t hex-grid -a hexagon,cube,star` |
| Little circuits | `python3 generate.py -t iso-cubes -a circuit` |
| A vibrating template | `python3 generate.py -t sunflower --cymatics 3` |
| Equal shares | `python3 generate.py -t linux-triangles --proportional` |
| A looping GIF | `python3 generate.py -t spirals -a spiral --gif` |
| Text art | `python3 generate.py -t linux-triangles --ascii` |
| A show in the terminal | `python3 generate.py -t iso-cubes --cymatics --terminal` |
| A whole new layout | `python3 generate.py -t spirals --wild` |
| All the templates at once | leave out `-t` |
| What's available | `--list` for templates, `--parts` for parts and roles, `--help` for everything |

## Turn it into text

`animate.py` turns a finished picture into text characters, moving or still. That's different from `generate.py --ascii`, which draws the model itself in characters. It needs Python 3, Pillow and the DejaVu Sans Mono font:

```sh
sudo apt install python3-pil fonts-dejavu-mono
```

Make a picture with `generate.py`, then transform it. Both save to `generated/`:

```sh
python3 generate.py -t linux-triangles --seed 42

# an animated GIF: linux-triangles-2508x1174-seed42-animated.gif
python3 animate.py

# a still PNG: linux-triangles-2508x1174-seed42-ascii.png
python3 animate.py --ascii
```

With no picture named, it uses the newest one in `generated/`, skipping `-ascii` stills. You can also name one:

```sh
python3 animate.py backgrounds/04-circuit.png
python3 animate.py backgrounds/03-hex-grid.png --effect pulse --seconds 6
```

The template, seed, colors and layout all come from the picture, so choose those with `generate.py`. Give it the normal picture rather than an `-ascii` one.

### `animate.py` options

| Option | What it does |
|---|---|
| `PICTURE` | The picture to use (default: the newest one in the project's `generated/`) |
| `--ascii` | Save a still PNG made of text characters instead of a GIF. Can't be combined with `--live`, `--effect`, `--white`, `--fps` or `--seconds` |
| `--effect NAME` | How it moves: `rain`, `wave`, `shimmer`, `pulse`, or `auto` (the default), which uses rain for `digital-rain` pictures and wave for the rest |
| `--cell N` | Character cell width in pixels, 6 to 64. The font is about 1.6 times this: 7 is about 8 pt and 10 is about 12 pt at 96 DPI (default: 7 for a GIF, 10 for a still or live) |
| `--white N` | Fade the highlights to white, 0 (off, the default) to 1 |
| `--fps N` | Frames per second (default: 10) |
| `--seconds N` | How long it lasts (default: 4 for a GIF, until you stop it when live) |
| `--live` | Run it on the desktop instead of saving a GIF |
| `-s`, `--size WxH` | Output size (default: the same as the picture for a still; 1280 wide, in its shape, for a GIF). The picture is cropped to fill it |
| `-o`, `--out DIR` | Output folder (default: the project's `generated/`) |
| `-f`, `--force` | Overwrite an existing file |

GIFs don't loop seamlessly, and can have at most 600 frames and 4096 pixels per side.

### Live on your desktop

It can also run behind your windows on XFCE. See the [`xfce` folder](xfce/README.md) for what that needs, a launcher, starting it at login and matching the lock screen.

## What's inside

| Path | What it is |
|---|---|
| [`generate.py`](generate.py) | The generator: the flat templates, and building from parts |
| [`assets/`](assets/) | The parts, one file each |
| [`templates/`](templates/) | The fourteen layouts that parts go into, one file each |
| [`animate.py`](animate.py) | Turns a finished picture into text characters, moving, still or live |
| [`backgrounds/`](backgrounds/) | The ready-made wallpapers and contact sheet |
| [`xfce/`](xfce/) | The live desktop guide, its launcher and the recording |
| [`CLAUDE.md`](CLAUDE.md) | Notes for working on the project with Claude Code |
| [`.claude/skills/art-director/`](.claude/skills/art-director/) | A Claude Code skill for writing image prompts, by vibeeval |

## Credits

Original patterns generated by the included scripts, which were made with Claude Code. The names only describe color inspiration: this project isn't affiliated with Linux, Ubuntu, Nord or Gruvbox.

The `art-director` skill is from [vibecosystem](https://github.com/vibeeval/vibecosystem/blob/6172d4ac24fc6a3e2a4eab5cc1dfd087c830fb3c/skills/art-director/SKILL.md) by vibeeval, with small changes: a new description, a different place to save images, and no Integration section.

## License

- **Scripts** (`generate.py`, `animate.py` and everything in `assets/`, `templates/` and `xfce/`): [MIT](LICENSE)
- **Wallpapers and contact sheet** (the PNGs in `backgrounds/`): [CC0 1.0](backgrounds/LICENSE-CC0.txt), free to use for anything, no credit needed
- **`art-director` skill**: [MIT](.claude/skills/art-director/LICENSE), copyright vibeeval

`screenshot.png`, `examples.png` and `examples-cymatics.png` are just for illustration. The desktop icons in the screenshot belong to their own projects and aren't covered by CC0.
