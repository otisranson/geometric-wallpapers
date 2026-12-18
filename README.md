# Geometric Wallpapers

**Make your own geometric wallpapers from a menu in the terminal.** Pick a design, pick the shapes, press Draw, and you get a PNG at your screen's size. There are no source images: every picture is drawn from code, so you can make endless variations.

![XFCE desktop using the linux-triangles wallpaper](screenshot.png)

![Four wallpapers built from parts in layers](examples.png)

*Four wallpapers made with layers of shapes. You'll make one yourself in [Quick start](#quick-start).*

## Contents

- [Quick start](#quick-start): install, run, and make your first wallpaper
- [Using the menu](#using-the-menu): what's on screen and which keys to press
- [Things to try](#things-to-try): step by step
- [Templates](#templates): the fifteen designs
- [Use the ready-made pictures](#use-them) without running anything
- [Every menu row](#every-menu-row), explained
- [Build from parts](#build-from-parts): [parts](#parts), [layers](#layers), [cymatics](#cymatics), [proportional](#proportional), [text characters](#text-characters)
- [Get a picture back](#get-a-picture-back)
- [How it works](#how-it-works)
- [What's inside](#whats-inside) and [license](#license)

## Quick start

**1. Install what it needs** (Ubuntu or Debian):

```sh
sudo apt install python3-gi gir1.2-gdkpixbuf-2.0 librsvg2-common python3-pil fonts-dejavu-mono
```

**2. Download it and start the menu:**

```sh
git clone https://github.com/otisranson/geometric-wallpapers.git
cd geometric-wallpapers
python3 generate.py
```

**3. Make your first wallpaper**, the cubes over stars over hexagons at the top of this page:

1. On **Templates**, press Enter. Move to `iso-cubes`, press Space to tick it, then Enter.
2. On **Drawing**, press Enter. It changes from `flat` to `from parts`, and more rows appear.
3. On **Layers**, press Enter, then choose **Add a layer**. Tick `hexagon` with Space and press Enter. Do the same for `star`, then `cube`. Choose **Done**.
4. Move down to **Draw** and press Enter.

The picture is saved in the `generated/` folder, and its full path is shown on screen. Press Esc to go back to the menu, or `q` to quit.

## Using the menu

This is what you see when it starts:

```
  Geometric Wallpapers

  > Templates         all 15
    Drawing           flat
    Size              2508x1174
    Seed              standard
    Wild layout       off
    Shape scale       1
    Colors            the template's own
    Output folder     generated/
    Draw
    Redraw the standard set
    Quit

  Which templates to draw
  up/down move   Enter change   q quit
```

Each row is a setting, and its current value is on the right. The line near the bottom says what the highlighted row does, and shows a message in red if something can't be done.

**Keys**

| Where | Key | What it does |
|---|---|---|
| The main menu | ↑ ↓ | Move between rows |
| | Enter | Change the highlighted row, or run it (Draw, Quit) |
| | `q` | Quit. The files you made are listed in the terminal |
| A list to tick | Space | Tick or untick the highlighted item |
| | `a` | Untick everything |
| | Enter | Accept what's ticked |
| | Esc | Cancel, changing nothing |
| A list to choose from | Enter | Choose the highlighted item |
| | Esc | Cancel |
| Typing a value | Backspace | Delete the last character |
| | Enter | Accept. Leave it empty to go back to the default |
| | Esc | Cancel |
| The results screen, after Draw | ↑ ↓ | Scroll |
| | Esc | Go back to the menu |

Changing a row never draws anything. Nothing is drawn until you choose **Draw**. If a picture with the same name already exists, it asks before overwriting it.

## Things to try

Each one starts from the menu as it opens.

| I want | Do this |
|---|---|
| A different version of a design | **Seed** → *random*. Each Draw gives a new one, and its seed goes in the filename |
| A wallpaper the size of my screen | **Size** → type `3840x2160`, or your screen's size |
| Smaller shapes, and more of them | **Shape scale** → type `0.5` |
| My own colors | **Colors** → type `#0f2027 #2c5364 #39ff88` |
| A completely new layout | **Wild layout** → on, then **Seed** → *random* |
| Two magnetic poles in a shimmering moiré | **Templates** → `moire`. Try **Colors** → `#ffd23f #7b2cbf #240046` too |
| A moiré with ripples of sound | **Templates** → `moire`, **Drawing** → from parts, **Cymatics** → leave it at `5` |
| Every design at once | Leave **Templates** with nothing ticked |
| Circles in place of spirals | **Templates** → `spirals`, **Drawing** → from parts, **Parts** → tick `circle` |
| A mix of shapes | **Templates** → `hex-grid`, **Drawing** → from parts, **Parts** → tick `hexagon`, `cube` and `star` |
| Depth | **Templates** → `lowpoly-neon`, **Drawing** → from parts, **Layers** → add `star`, then `triangle` |
| Little circuits | **Templates** → `iso-cubes`, **Drawing** → from parts, **Parts** → tick `circuit` |
| A design that ripples like sound | **Templates** → `sunflower`, **Drawing** → from parts, **Cymatics** → change the number to `3` |
| Equal-sized pieces | **Templates** → `linux-triangles`, **Drawing** → from parts, **Proportional** → on |
| Text art | **Templates** → `linux-triangles`, **Drawing** → from parts, **Text characters** → on |

## Templates

![The first fourteen templates](backgrounds/contact-sheet.png)

There are fifteen designs. The pictures above are the flat versions of the first fourteen, and ready-made 2508×1174 copies are in [`backgrounds/`](backgrounds/). The newest, `moire`, isn't in the ready-made set yet. To draw one of them exactly, choose it in **Templates**, leave everything else as it is, and set **Seed** to the number in the last column:

| Template | Look | Seed |
|---|---|---|
| [`lowpoly-neon`](backgrounds/01-lowpoly-neon.png) | Low-poly facets running from near black through purple to pink, with a blue corner | 2 |
| [`iso-cubes`](backgrounds/02-iso-cubes.png) | A wall of dark cubes, a few lit violet, cyan, amber or green | 4 |
| [`hex-grid`](backgrounds/03-hex-grid.png) | Hexagons fading from dark into teal, green and yellow | 9 |
| [`circuit`](backgrounds/04-circuit.png) | Raised logic gates wired together, some glowing in five colors, with deeper layers behind | 21 |
| [`nord-peaks`](backgrounds/05-nord-peaks.png) | Straight rows of zigzags in Nord-style blue-grays | standard |
| [`gruvbox-truchet`](backgrounds/06-gruvbox-truchet.png) | Looping Truchet lines in Gruvbox-style colors | 33 |
| [`linux-triangles`](backgrounds/07-linux-triangles.png) | Triangles from amber and orange to aubergine | 7 |
| [`digital-rain`](backgrounds/08-digital-rain.png) | Columns of made-up glyphs raining in teal to lime | 17 |
| [`circuit-traces`](backgrounds/09-circuit-traces.png) | Circuit-board traces and vias with depth, some glowing in five colors | 21 |
| [`spirals`](backgrounds/10-spirals.png) | Fibonacci spirals that line up from the edges to the middle, from gold through pink to indigo | 13 |
| [`sunflower`](backgrounds/11-sunflower.png) | Diamonds packed like the seeds of a sunflower, in the colors of `spirals` | 13 |
| [`cymatics`](backgrounds/12-cymatics.png) | Grains settled on the still lines of a vibrating surface, from gold through teal to blue. Each seed is a different sound | 5 |
| [`lightning`](backgrounds/13-lightning.png) | Branching bolts from the clouds to the ground, white through blue to violet, lighting the sky around them | 41 |
| [`silicon-wafer`](backgrounds/14-silicon-wafer.png) | A wafer covered in chip dies, shining in bands of color under a stripe of lamplight, with a few rejects inked | 61 |
| `moire` | Two magnetic poles, each sending out a fan of straight rays. Only where one pole's rays cross the other's gaps is lit, so the crossings shimmer into diamonds and ripples, hot pink to the north and teal fading to blue to the south. Each seed tilts the poles, moves them apart and changes the number of rays. With your own colors: north, then south fading into the third | standard |

## Use them

To use the ready-made pictures without running anything, download the project (step 2 of [Quick start](#quick-start)) and copy them somewhere permanent:

```sh
mkdir -p ~/.local/share/backgrounds/geometric
cp backgrounds/[01]*.png ~/.local/share/backgrounds/geometric/
```

Then choose one in your desktop's wallpaper settings, the same as any picture you make. On XFCE you can also do it from a terminal:

```sh
# list your monitor/workspace properties
xfconf-query -c xfce4-desktop -l | grep last-image

# set the wallpaper, using a property from that list
xfconf-query -c xfce4-desktop -p <property> -s ~/.local/share/backgrounds/geometric/07-linux-triangles.png
```

## Every menu row

These are always there:

| Row | What it does |
|---|---|
| Templates | Which designs to draw. Tick one or several; nothing ticked draws all fifteen |
| Drawing | **flat** is the original look. **from parts** builds the design out of small shapes you choose, and adds the rows in [Build from parts](#build-from-parts) |
| Size | Picture size in pixels, such as `3840x2160`. 64 to 16384 per side (default: 2508x1174) |
| Seed | Which version of the design to draw. **standard** is each template's usual picture. **random** picks a new one every time. **a number of your own** gives the same picture every time you use it. Nearby numbers are unrelated: 43 is not a small change from 42 |
| Wild layout | Flat only. Also changes shape size, layout and the direction of the colors |
| Shape scale | Makes shapes bigger (more than 1) or smaller (less than 1), from 0.25 to 20. Very large pictures with a small scale can be slow |
| Colors | Your own hex colors, such as `#0f2027 #2c5364 #39ff88`. Dark backgrounds mostly stay. `nord-peaks` needs at least two to show its layers |
| Output folder | Where pictures are saved (default: `generated/` in the project folder) |
| Draw | Draws the pictures |
| Redraw the standard set | Redraws the ready-made pictures in `backgrounds/` and the contact sheet. It overwrites them, so it asks first |
| Quit | Leaves, like `q` |

The menu needs a terminal window. There are no command-line options.

## Build from parts

Set **Drawing** to **from parts** and these rows appear. You choose which shapes fill the design, and how:

| Row | What it does |
|---|---|
| Parts | The parts that fill the template. Tick several to mix them. None ticked uses the template's own parts, as solid objects |
| Swap a role | Puts other parts in one kind of place, such as stars in place of the vias in `circuit-traces` |
| Layers | Up to three layers of depth, back to front. With layers, the Parts row is set by them |
| Cymatics | Makes the template vibrate. The number picks the wave |
| Proportional | Divides the picture into equal shares |
| Text characters | Draws the picture with text characters |
| Parts and roles | Shows every part, and the kinds of place in each template. Esc goes back |

Seed, size, scale and colors work the same as in flat drawing. Wild layout doesn't work with parts yet. The size of the shapes follows the picture, so a 4K wallpaper shows the same amount as a small one; use Shape scale to change that.

### Parts

| Kind | Names |
|---|---|
| Polygons | `triangle`, `square`, `diamond`, `pentagon`, `hexagon`, `octagon`, `star`, `circle` |
| Logic gates | `and-gate`, `nand-gate`, `or-gate`, `nor-gate`, `xor-gate`, `not-gate` |
| Circuit | `circuit` (a small circuit of gates, wires and vias), `via` |
| Solids | `cube`, `slab`, `spiral` (a coil that turns in the `spirals` and `sunflower` templates), `die` (a chip with a core and bond pads) |
| Paths | `wire`, `arc`, `bolt` (a glowing, jagged line that thins toward its end) |
| Text | `glyph` |

`circuit` is also the name of a template. As a part, it puts a little circuit in every place. As a template, it's one big board wired together.

### Roles

A role is one kind of place in a template. The Parts row fills `main`, or `wire` for `circuit-traces`, which has no `main`. Swap a role fills the others, and Parts and roles lists them all.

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

On **Layers**, choose **Add a layer** and tick the parts for it. The first layer you add is at the back, and each new one goes in front, up to three. **Remove the front layer** takes the last one off. These are the four in the picture at the top:

| Template | Back | Middle | Front |
|---|---|---|---|
| `iso-cubes` | hexagon | star | cube |
| `linux-triangles` | circle | hexagon | triangle |
| `hex-grid` | triangle | cube | hexagon |
| `circuit` | star | hexagon | own |

A layer can be one part, a mix such as circle and square, or `own` for the template's usual parts. All the layers use the same template. Shapes in layers are drawn flat, without raised sides. The back ones are dimmer and out of focus, and in most templates smaller too. Templates that cover the whole picture get openings in their upper layers, so you can see down through them.

The two circuit templates already have three layers, and naming fewer keeps the nearest ones. `nord-peaks` shares its rows out between the layers. They are one landscape, so they fade evenly from back to front, with no shadow or change in brightness where one layer meets the next.

### Cymatics

![Templates vibrating with cymatics](examples-cymatics.png)

In cymatics, sound makes a surface vibrate, and sand on it collects along the lines that stay still. There are two ways to use it.

**The `cymatics` template** simulates that. Grains slide until they reach a still line, and each seed is a different sound. The standard one is a round dish of water; seed 8 is a square metal plate. Put cubes in Parts for sand made of cubes.

**The Cymatics row** makes any template vibrate. Parts on the still lines light up and rise, and the rest dims. It shows best on `hex-grid`, `linux-triangles`, `iso-cubes` with layers, and with Proportional on.

The number picks the sound and nothing else: the seed still picks the picture. On the `cymatics` template it does the same as the seed. Templates with big parts get slower waves, so their parts can show the figure.

### Proportional

Proportional divides the picture into x equal shares. Each is exactly 1/x of the picture, and together they add up to 1. The menu shows x for each template when it draws. Change it with Shape scale: bigger shapes mean fewer shares.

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

### Text characters

Text characters draws the model itself with characters, such as `/`, `|` and `#`, colored like the parts they stand for, and saves it as a picture.

### Known limits

Building from parts is new and still being worked on:

- The `circuit` part takes the room of several places, so it's spaced out. With Proportional on it has to fit one share, so it's small: try a shape scale of 3.
- In templates that cover the picture, a part that doesn't fill its cell, such as a star, stands on a dimmer tile of the cell. `sunflower` has no cells, so other parts leave gaps there.
- Cymatics shows best on `hex-grid`, `iso-cubes`, `linux-triangles` and `sunflower`. It's faint on `digital-rain` and `gruvbox-truchet`, muddled on `spirals`, and fine figures need small parts: try a shape scale of 0.5.
- With Proportional on, `nord-peaks` looks flat with other parts, `circuit-traces` is sparse, and `spirals` and `sunflower` look like nested rectangles.
- Characters can't blur, so layers show less depth in text.
- `moire` can't be divided into equal shares yet, so Proportional doesn't work on it. In text characters it comes out dim.

### Add your own

- **A part:** put a file in `assets/` with a class based on `Asset`, `Block` (a raised shape), `Run` (a path) or `Gate` from `assets/base.py`, and give it a `name`. It's found automatically. `assets/hexagon.py` is a short one to copy.
- **A template:** put a file in `templates/` with a class based on `Template`, whose `layout()` yields the places. It also needs an entry in `PATTERNS` in `generate.py` before the menu lists it, which today means a flat version too.

## Get a picture back

A picture's filename is its recipe. This one is `linux-triangles` at the default size, seed 42, with a wild layout:

```
linux-triangles-2508x1174-seed42-wild.png
```

To draw it again, choose that template, set **Seed** to 42 and turn **Wild layout** on. Pictures built from parts end in `-model`, and their names also list the parts, layers and other settings, in this order: template, parts and swapped roles, size, seed, scale, colors, layers, cymatics, proportional and ascii.

Filenames list only the first four colors, so keep a note of longer color lists. Other versions of the SVG renderer, Pillow or this script may give small differences.

## How it works

There are no source images, and no image model draws the pictures. The script works out where every triangle, wire or glyph goes and draws it at the size you ask for. The randomness comes from the seed, so a picture is a recipe rather than a file: the same template, seed and settings give the same wallpaper again.

There are two ways to draw a template:

- **Flat**, the original way. Each template draws its own shapes as SVG. This makes the ready-made pictures, and the wild layout belongs to it.
- **From parts.** A wallpaper is put together from a background, a template and parts:
  - The **template** gives the background and says where things go, how big they are and what color they are.
  - The **parts** are small models, one Python file each. They know what they look like, and nothing about the template they're in.
  - **Layers** stack up to three of these arrangements for depth.

The project started as a set of still wallpapers for an XFCE desktop. The script was made with Claude Code.

## What's inside

| Path | What it is |
|---|---|
| [`generate.py`](generate.py) | The generator and its menu: the flat templates, and building from parts |
| [`assets/`](assets/) | The parts, one file each |
| [`templates/`](templates/) | The fifteen layouts that parts go into, one file each |
| [`backgrounds/`](backgrounds/) | The ready-made wallpapers and contact sheet |
| [`CLAUDE.md`](CLAUDE.md) | Notes for working on the project with Claude Code |
| [`.claude/skills/art-director/`](.claude/skills/art-director/) | A Claude Code skill for writing image prompts, by vibeeval |

## Credits

Original patterns generated by the included script, which was made with Claude Code. The names only describe color inspiration: this project isn't affiliated with Linux, Ubuntu, Nord or Gruvbox.

The `art-director` skill is from [vibecosystem](https://github.com/vibeeval/vibecosystem/blob/6172d4ac24fc6a3e2a4eab5cc1dfd087c830fb3c/skills/art-director/SKILL.md) by vibeeval, with small changes: a new description, a different place to save images, and no Integration section.

## License

- **Scripts** (`generate.py` and everything in `assets/` and `templates/`): [MIT](LICENSE)
- **Wallpapers and contact sheet** (the PNGs in `backgrounds/`): [CC0 1.0](backgrounds/LICENSE-CC0.txt), free to use for anything, no credit needed
- **`art-director` skill**: [MIT](.claude/skills/art-director/LICENSE), copyright vibeeval

`screenshot.png`, `examples.png` and `examples-cymatics.png` are just for illustration. The desktop icons in the screenshot belong to their own projects and aren't covered by CC0.
