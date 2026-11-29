# Animated ASCII wallpaper

![Screen recording of the animated ASCII linux-triangles wallpaper on an XFCE desktop](animation.gif)

Commands here are run from the project folder. To download it, see [Use them](../README.md#use-them).

It takes two steps. `generate.py` makes a picture, and `animate.py` turns that picture into ASCII characters: an animated GIF, a still PNG, or live behind your windows.

## What you need

- XFCE on **X11** with a 24-bit display, running locally. It was developed and tested on Xfce 4.20 in a VirtualBox VM; other desktops and Wayland are untested
- Python 3, Pillow, PyGObject with GdkPixbuf and its SVG loader, and the DejaVu Sans Mono font
- `xprop`, `xwininfo` and `flock` for the launcher

On Ubuntu or Debian:

```sh
sudo apt install python3-pil python3-gi gir1.2-gdkpixbuf-2.0 librsvg2-common fonts-dejavu-mono x11-utils util-linux
```

## Make an animation

Make a picture you like, then animate it:

```sh
python3 generate.py -p linux-triangles --seed 42
python3 animate.py
```

With no picture named, it animates the newest one in `generated/`, skipping `-ascii` stills. The GIF goes in `generated/` too, as `linux-triangles-2508x1174-seed42-animated.gif`. You can also name a picture:

```sh
python3 animate.py backgrounds/04-circuit.png
python3 animate.py backgrounds/03-hex-grid.png --effect pulse --seconds 6
```

The template, seed, colors and layout all come from the picture, so choose those with `generate.py`. Animate the normal picture rather than its `-ascii` version.

For a still PNG instead, add `--ascii`. This saves `03-hex-grid-ascii.png`:

```sh
python3 animate.py backgrounds/03-hex-grid.png --ascii
```

## Run it on your desktop

Try it live for 10 seconds first:

```sh
python3 animate.py backgrounds/07-linux-triangles.png --live --cell 7 --white .95 --seconds 10
```

Then keep it running with the launcher:

```sh
xfce/ascii-wallpaper start     # keeps running; use a separate terminal, or add & at the end
xfce/ascii-wallpaper status
xfce/ascii-wallpaper stop
```

`start` takes a picture and any live options in place of its defaults:

```sh
xfce/ascii-wallpaper start backgrounds/08-digital-rain.png --cell 10
```

To change the defaults, edit the `DEFAULTS` line in `xfce/ascii-wallpaper`. Errors go to `~/.local/state/ascii-wallpaper.log`.

## Options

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

## Start it at login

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

## Good to know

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
cp backgrounds/07-linux-triangles.png ~/.local/share/backgrounds/lockscreen/
xfconf-query -c xfce4-screensaver -n -p /saver/mode -t int -s 2
xfconf-query -c xfce4-screensaver -n -p /saver/themes/list -a -t string -s screensavers-xfce-personal-slideshow
xfconf-query -c xfce4-screensaver -n -p /screensavers/xfce-personal-slideshow/arguments -t string -s "--location=$HOME/.local/share/backgrounds/lockscreen"
```

The password screen shows your regular XFCE wallpaper, so set that as described in the [main README](../README.md#use-them). To go back to the screensaver's defaults:

```sh
for p in /saver/mode /saver/themes/list /screensavers/xfce-personal-slideshow/arguments; do
    xfconf-query -c xfce4-screensaver -r -p $p
done
```
