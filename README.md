# Geometric Wallpapers

**A procedural wallpaper generator for the Linux desktop.** Pick a template, give it a seed, and a Python script draws the wallpaper from scratch: as a crisp picture, as text characters, or as an ASCII animation you can save or run live on your desktop.

[![Screen recording of the animated ASCII linux-triangles wallpaper on an XFCE desktop](xfce/animation.gif)](xfce/README.md)

*The [animated ASCII version](xfce/README.md) of `linux-triangles`, recorded before the palettes were extended to five colors. Below, the still it's drawn from.*

![XFCE desktop using the linux-triangles wallpaper](screenshot.png)

## Background

Geometric Wallpapers started as a set of still wallpapers for an XFCE desktop. The script that drew them became the project: it gained options, more templates, and a text-character mode that can move.

There are no source images, and no image model draws the pictures. Each template is a short piece of Python that works out where every triangle, wire or glyph goes, writes the result as SVG, and renders it to a PNG at the size you ask for.

The randomness comes from a seed, so a picture is a recipe rather than a file. Run the same template, seed and options again and you get the same wallpaper. Change the seed and you get a new one. The scripts were made with Claude Code.

## Templates

![All nine templates](backgrounds/contact-sheet.png)

There are nine. The options call them *patterns*, and you choose one with `-p`. Ready-made 2508×1174 copies are in [`backgrounds/`](backgrounds/), and the last column redraws each one exactly:

| Template | Look | Redraw the published picture |
|---|---|---|
| [`lowpoly-neon`](backgrounds/01-lowpoly-neon.png) | Low-poly facets running from near black through purple to pink, with a blue corner | `-p lowpoly-neon --seed 2` |
| [`iso-cubes`](backgrounds/02-iso-cubes.png) | A wall of dark cubes, a few lit violet, cyan, amber or green | `-p iso-cubes --seed 4` |
| [`hex-grid`](backgrounds/03-hex-grid.png) | Hexagons fading from dark into teal, green and yellow | `-p hex-grid --seed 9` |
| [`circuit`](backgrounds/04-circuit.png) | Raised logic gates wired together, some glowing in five colors, with deeper layers behind | `-p circuit --seed 21` |
| [`nord-peaks`](backgrounds/05-nord-peaks.png) | Straight rows of zigzags in Nord-style blue-grays | `-p nord-peaks` (no seed) |
| [`gruvbox-truchet`](backgrounds/06-gruvbox-truchet.png) | Looping Truchet lines in Gruvbox-style colors | `-p gruvbox-truchet --seed 33` |
| [`linux-triangles`](backgrounds/07-linux-triangles.png) | Triangles from amber and orange to aubergine | `-p linux-triangles --seed 7` |
| [`digital-rain`](backgrounds/08-digital-rain.png) | Columns of made-up glyphs raining in teal to lime | `-p digital-rain --seed 17` |
| [`circuit-traces`](backgrounds/09-circuit-traces.png) | Circuit-board traces and vias with depth, some glowing in five colors | `-p circuit-traces --seed 21` |

## Use them

To use the ready-made pictures, download the project and copy them somewhere permanent:

```sh
git clone https://github.com/otisranson/geometric-wallpapers.git
cd geometric-wallpapers
mkdir -p ~/.local/share/backgrounds/geometric
cp backgrounds/0*.png ~/.local/share/backgrounds/geometric/
```

Then choose one in your desktop's wallpaper settings. On XFCE you can also do it from a terminal:

```sh
# list your monitor/workspace properties
xfconf-query -c xfce4-desktop -l | grep last-image

# set the wallpaper, using a property from that list
xfconf-query -c xfce4-desktop -p <property> -s ~/.local/share/backgrounds/geometric/07-linux-triangles.png
```

## Generate your own

You need Python 3 and PyGObject with GdkPixbuf and its SVG loader. The contact sheet also needs Pillow and the DejaVu Sans Mono font. On Ubuntu or Debian:

```sh
sudo apt install python3-gi gir1.2-gdkpixbuf-2.0 librsvg2-common python3-pil fonts-dejavu-mono
```

Run these from the project folder. Pictures are saved in its `generated/` folder:

```sh
# one template, standard version
python3 generate.py -p linux-triangles

# one template, variation 42
python3 generate.py -p linux-triangles --seed 42

# a new variation of all nine
python3 generate.py --random

# a properly different layout, not just a reshuffle
python3 generate.py -p linux-triangles --wild

# the same idea, but made of hexagons
python3 generate.py -p linux-triangles --wild --shape hexagon

# plum code rain, saved somewhere else
python3 generate.py -p digital-rain --colors '#e0559a,#c04fb0,#8e4585' -o ~/Pictures

# a 4K hex grid with bigger shapes
python3 generate.py -p hex-grid --size 3840x2160 --seed 42 --scale 1.5
```

**Careful:** with no options at all, the script redraws the standard set and contact sheet in `backgrounds/`, overwriting them.

### `generate.py` options

**What to draw**

| Option | What it does |
|---|---|
| `-p`, `--pattern NAME` | Template to draw. Repeat it or separate names with commas for several. Without it, every other option applies to all nine |
| `-l`, `--list` | List the templates |

**How it varies**

| Option | What it does |
|---|---|
| `--seed N` | Whole number that picks which variation to draw. Nearby numbers are unrelated: `43` is not a small change from `42`. Can't be combined with `--random` |
| `-r`, `--random` | Pick a new seed every run. It's printed and put in the filename |
| `-w`, `--wild` | Also randomize shape size, layout and color direction. Picks a random seed unless you give `--seed` |
| `--shape SHAPE` | With `--wild`, build the template from `triangle`, `square`, `diamond`, `pentagon`, `hexagon`, `octagon`, `star` or `circle` |

Without `--seed`, `--random` or `--wild`, each template draws its standard version.

**How it looks**

| Option | What it does |
|---|---|
| `--colors LIST` | One or more hex colors, comma-separated and in quotes. Dark backgrounds mostly stay. `nord-peaks` needs at least two to show its layers |
| `-s`, `--size WxH` | Image size, 64 to 16384 per side (default: 2508x1174) |
| `--scale N` | Shape size multiplier, 0.25 to 20 (default: 1). Very large images with a small scale can be slow |

**Where it goes**

| Option | What it does |
|---|---|
| `-o`, `--out DIR` | Output folder (default: the project's `generated/`, wherever you run it from) |
| `-f`, `--force` | Overwrite a picture that already exists, instead of stopping |
| `-h`, `--help` | Show help |

### Get a picture back

The filename is most of the recipe. This one is `linux-triangles` at the default size, seed 42, wild, in hexagons:

```
linux-triangles-2508x1174-seed42-wild-hexagon.png
```

So this draws it again:

```sh
python3 generate.py -p linux-triangles --seed 42 --wild --shape hexagon
```

Filenames list only the first four colors, so keep a note of longer `--colors` lists. Other versions of the SVG renderer or of these scripts may give small differences.

## Turn it into text

`animate.py` turns a picture into text characters, moving or still. It needs Python 3, Pillow and the DejaVu Sans Mono font:

```sh
sudo apt install python3-pil fonts-dejavu-mono
```

Make a picture with `generate.py`, then transform it. Both save to `generated/`:

```sh
python3 generate.py -p linux-triangles --seed 42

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
| [`generate.py`](generate.py) | The generator and all nine templates |
| [`animate.py`](animate.py) | Turns a picture into text characters, moving or still |
| [`backgrounds/`](backgrounds/) | The ready-made wallpapers and contact sheet |
| [`xfce/`](xfce/) | The live desktop guide, its launcher and the recording |

## Credits

Original patterns generated by the included scripts, which were made with Claude Code. The names only describe color inspiration: this project isn't affiliated with Linux, Ubuntu, Nord or Gruvbox.

## License

- **Scripts** (`generate.py`, `animate.py` and everything in `xfce/`): [MIT](LICENSE)
- **Wallpapers and contact sheet** (the PNGs in `backgrounds/`): [CC0 1.0](backgrounds/LICENSE-CC0.txt), free to use for anything, no credit needed

`screenshot.png` is just for illustration. The desktop icons in it belong to their own projects and aren't covered by CC0.
