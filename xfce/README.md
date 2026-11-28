# XFCE and Linux guide

Every Linux command for this project: installing the wallpapers, generating new ones, and running the **animated ASCII wallpaper**.

## Get the files

```sh
git clone https://github.com/otisranson/geometric-wallpapers.git
cd geometric-wallpapers
```

The commands below are run from that folder.

## Set a still wallpaper

Copy the wallpapers somewhere permanent:

```sh
mkdir -p ~/.local/share/backgrounds/geometric
cp backgrounds/0*.png ~/.local/share/backgrounds/geometric/
```

Choose one in **Settings > Desktop**, or from a terminal:

```sh
# list your monitor/workspace properties
xfconf-query -c xfce4-desktop -l | grep last-image

# set the wallpaper, using a property from that list
xfconf-query -c xfce4-desktop -p <property> -s ~/.local/share/backgrounds/geometric/07-ubuntu-triangles.png
```

## Generate your own

```sh
# something new every time
python3 backgrounds/generate.py --random

# a properly different layout, not just a reshuffle
python3 backgrounds/generate.py -p ubuntu-triangles --wild

# plum code rain
python3 backgrounds/generate.py -p digital-rain --colors '#e0559a,#c04fb0,#8e4585' -o ~/Pictures

# a new 4K hex grid with bigger shapes
python3 backgrounds/generate.py -p hex-grid --size 3840x2160 --seed 42 --scale 1.5
```

| Option | What it does |
|---|---|
| `-p`, `--pattern NAME` | Pattern to draw. Repeat or comma-separate for several (default: all) |
| `-s`, `--size WxH` | Image size, 64 to 16384 per side (default: 2508x1174) |
| `-r`, `--random` | A different variation every run. The seed it picks is printed and put in the filename |
| `-w`, `--wild` | Also randomizes shape size, layout and color direction, for every pattern. Picks a random seed unless you give `--seed` |
| `--seed N` | A specific variation. The same seed and options draw the same image again |
| `--scale N` | Shape size multiplier, 0.25 to 20 |
| `--colors LIST` | One or more hex colors, comma-separated. Dark backgrounds mostly stay. `nord-peaks` needs at least two to show its layers |
| `-o`, `--out DIR` | Output folder (default: `./generated`) |
| `-f`, `--force` | Overwrite existing files |
| `-l`, `--list` | List the patterns |
| `-h`, `--help` | Show help |

**With no options**, it redraws the standard set and contact sheet in `backgrounds/`, overwriting them.

It needs Python 3 and PyGObject with GdkPixbuf and its SVG loader. The contact sheet also needs Pillow and the DejaVu Sans Mono font. Very large images with a small `--scale` can be slow.

To recreate one of the published images, use its seed from the [main README](../README.md#seeds-for-these-wallpapers):

```sh
python3 backgrounds/generate.py -p ubuntu-triangles --seed 7
```

## Animated ASCII wallpaper

![Screen recording of the animated ASCII ubuntu-triangles wallpaper on an XFCE desktop](animation.gif)

`xfce/animate.py` draws any of the nine patterns as moving ASCII characters, live behind your windows.

### What you need

- XFCE on **X11** with a 24-bit display, running locally. It was developed and tested on Xfce 4.20 in a VirtualBox VM; other desktops and Wayland are untested
- Python 3, Pillow, PyGObject with GdkPixbuf and its SVG loader, and the DejaVu Sans Mono font
- `xprop`, `xwininfo` and `flock` for the launcher

On Ubuntu or Debian:

```sh
sudo apt install python3-pil python3-gi gir1.2-gdkpixbuf-2.0 librsvg2-common fonts-dejavu-mono x11-utils util-linux
```

### Try it safely first

See it as a GIF, with nothing put on your desktop:

```sh
python3 xfce/animate.py --cell 10 --white .95 --gif preview.gif
```

Then run it live for 10 seconds:

```sh
python3 xfce/animate.py --seed 7 --cell 7 --white .95 --seconds 10
```

### Run it

```sh
xfce/ascii-wallpaper start     # keeps running; use a separate terminal, or add & at the end
xfce/ascii-wallpaper status
xfce/ascii-wallpaper stop
```

`start` takes any `animate.py` options in place of its defaults:

```sh
xfce/ascii-wallpaper start -p digital-rain --cell 10 --colors '#e0559a,#c04fb0,#8e4585'
```

To change the defaults, edit the `DEFAULTS` line in `xfce/ascii-wallpaper`. Errors go to `~/.local/state/ascii-wallpaper.log`.

### Options

| Option | What it does |
|---|---|
| `-p`, `--pattern NAME` | Which of the nine patterns (default: `ubuntu-triangles`) |
| `--effect NAME` | `rain`, `wave`, `shimmer`, `pulse`, or `auto` (the default) |
| `--cell N` | Character cell width in pixels, 6 to 64. The font is about 1.6 times this: 7 is about 8 pt and 10 is about 12 pt at 96 DPI (default: 10) |
| `--white N` | Fade the highlights to white, 0 (off) to 1 |
| `--colors LIST` | Your own hex colors, comma-separated |
| `--seed N`, `-r` | A specific variation, or a random one |
| `-w`, `--wild` | Randomize the layout too |
| `--scale N` | Shape size multiplier |
| `--fps N` | Frames per second (default: 10) |
| `--seconds N` | Stop after this long |
| `--gif FILE`, `--size WxH` | Save a GIF instead (they don't loop seamlessly) |

### Start it at login

Run this from the project folder, and don't move the folder afterwards:

```sh
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/ascii-wallpaper.desktop <<EOF
[Desktop Entry]
Type=Application
Name=ASCII wallpaper
Exec="$PWD/xfce/ascii-wallpaper" start
EOF
```

To undo it:

```sh
rm ~/.config/autostart/ascii-wallpaper.desktop
```

### Good to know

- **It hides desktop icons** while it runs. They come back when you stop it.
- **It stays below your windows.** It's a desktop-type window, checks its position about twice a second, and closes itself if it's ever above a normal window. If that happens, the launcher doesn't restart it.
- **Screen resizes** make it redraw at the new size.
- **CPU use depends on the text size.** On a software-rendered VM at 2508x1174 and 10 fps, `--cell 16` used about 13% of one core, `--cell 10` about 28% and `--cell 7` about 57%, plus the X server's own share. Use a larger `--cell` or a lower `--fps` to reduce it.
- **If you can't see your desktop,** switch to a text console (Ctrl+Alt+F3), log in, run `pkill -f animate.py`, and switch back (usually Ctrl+Alt+F7).

## Match the lock screen

For XFCE's own screensaver (`xfce4-screensaver`). These show a **still** wallpaper. Use absolute paths, as below:

```sh
# the idle screen: a slideshow of every image in one folder
mkdir -p ~/.local/share/backgrounds/lockscreen
cp backgrounds/07-ubuntu-triangles.png ~/.local/share/backgrounds/lockscreen/
xfconf-query -c xfce4-screensaver -n -p /saver/mode -t int -s 2
xfconf-query -c xfce4-screensaver -n -p /saver/themes/list -a -t string -s screensavers-xfce-personal-slideshow
xfconf-query -c xfce4-screensaver -n -p /screensavers/xfce-personal-slideshow/arguments -t string -s "--location=$HOME/.local/share/backgrounds/lockscreen"
```

The password screen shows your regular XFCE wallpaper, so set that as described above. To go back to the screensaver's defaults:

```sh
for p in /saver/mode /saver/themes/list /screensavers/xfce-personal-slideshow/arguments; do
    xfconf-query -c xfce4-screensaver -r -p $p
done
```
