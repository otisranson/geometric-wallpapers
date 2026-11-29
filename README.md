# Geometric Wallpapers

**A procedural wallpaper generator for the Linux desktop.** Pick a template, give it a seed, and a Python script draws the wallpaper from scratch: as a crisp picture, as text characters, or as an ASCII animation you can save or run live on your desktop.

[![Screen recording of the animated ASCII linux-triangles wallpaper on an XFCE desktop](xfce/animation.gif)](xfce/README.md#animated-ascii-wallpaper)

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

You need Python 3 and PyGObject with GdkPixbuf and its SVG loader. `--ascii` and the contact sheet also need Pillow and the DejaVu Sans Mono font. On Ubuntu or Debian:

```sh
sudo apt install python3-gi gir1.2-gdkpixbuf-2.0 librsvg2-common python3-pil fonts-dejavu-mono
```

Run these from the project folder. Pictures are saved in `generated/`:

```sh
# one template, standard version
python3 backgrounds/generate.py -p linux-triangles

# one template, variation 42
python3 backgrounds/generate.py -p linux-triangles --seed 42

# a new variation of all nine
python3 backgrounds/generate.py --random

# a properly different layout, not just a reshuffle
python3 backgrounds/generate.py -p linux-triangles --wild

# the same idea, but made of hexagons
python3 backgrounds/generate.py -p linux-triangles --wild --shape hexagon

# drawn in text characters
python3 backgrounds/generate.py -p hex-grid --ascii

# plum code rain, saved somewhere else
python3 backgrounds/generate.py -p digital-rain --colors '#e0559a,#c04fb0,#8e4585' -o ~/Pictures

# a 4K hex grid with bigger shapes
python3 backgrounds/generate.py -p hex-grid --size 3840x2160 --seed 42 --scale 1.5
```

**Careful:** with no options at all, the script redraws the standard set and contact sheet in `backgrounds/`, overwriting them.

### Options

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
| `--ascii` | Draw the picture out of text characters, as a still PNG |
| `-s`, `--size WxH` | Image size, 64 to 16384 per side (default: 2508x1174) |
| `--scale N` | Shape size multiplier, 0.25 to 20 (default: 1). Very large images with a small scale can be slow |

**Where it goes**

| Option | What it does |
|---|---|
| `-o`, `--out DIR` | Output folder (default: `generated` in the folder you run it from) |
| `-f`, `--force` | Overwrite a picture that already exists, instead of stopping |
| `-h`, `--help` | Show help |

### Get a picture back

The filename is most of the recipe. This one is `linux-triangles` at the default size, seed 42, wild, in hexagons, as text:

```
linux-triangles-2508x1174-seed42-wild-hexagon-ascii.png
```

So this draws it again:

```sh
python3 backgrounds/generate.py -p linux-triangles --seed 42 --wild --shape hexagon --ascii
```

Filenames list only the first four colors, so keep a note of longer `--colors` lists. Other versions of the SVG renderer or of these scripts may give small differences.

## Animated ASCII wallpaper

Make a picture with `generate.py`, then bring it to life with `animate.py`. It saves a GIF next to the picture in `generated/`:

```sh
python3 backgrounds/generate.py -p linux-triangles --seed 42
python3 xfce/animate.py
```

It can also run live behind your windows on XFCE. Setup, options and a launcher are in the [`xfce` folder](xfce/README.md).

## What's inside

| Path | What it is |
|---|---|
| [`backgrounds/generate.py`](backgrounds/generate.py) | The generator and all nine templates |
| [`backgrounds/asciiart.py`](backgrounds/asciiart.py) | Turns a picture into text characters, for `--ascii` and the animation |
| [`backgrounds/`](backgrounds/) | The ready-made wallpapers and contact sheet |
| [`xfce/`](xfce/) | The animated wallpaper, its launcher and its guide |

## Credits

Original patterns generated by the included scripts, which were made with Claude Code. The names only describe color inspiration: this project isn't affiliated with Linux, Ubuntu, Nord or Gruvbox.

## License

- **Scripts** (`backgrounds/generate.py`, `backgrounds/asciiart.py` and everything in `xfce/`): [MIT](LICENSE)
- **Wallpapers and contact sheet** (the PNGs in `backgrounds/`): [CC0 1.0](backgrounds/LICENSE-CC0.txt), free to use for anything, no credit needed

`screenshot.png` is just for illustration. The desktop icons in it belong to their own projects and aren't covered by CC0.
