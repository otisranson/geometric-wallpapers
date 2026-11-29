# Animated ASCII wallpaper

![Screen recording of the animated ASCII ubuntu-triangles wallpaper on an XFCE desktop](animation.gif)

Commands here are run from the project folder. To download it, see [Use them](../README.md#use-them).

`xfce/animate.py` draws any of the nine patterns as moving ASCII characters, live behind your windows.

## What you need

- XFCE on **X11** with a 24-bit display, running locally. It was developed and tested on Xfce 4.20 in a VirtualBox VM; other desktops and Wayland are untested
- Python 3, Pillow, PyGObject with GdkPixbuf and its SVG loader, and the DejaVu Sans Mono font
- `xprop`, `xwininfo` and `flock` for the launcher

On Ubuntu or Debian:

```sh
sudo apt install python3-pil python3-gi gir1.2-gdkpixbuf-2.0 librsvg2-common fonts-dejavu-mono x11-utils util-linux
```

## Try it safely first

See it as a GIF, with nothing put on your desktop:

```sh
python3 xfce/animate.py --cell 10 --white .95 --gif preview.gif
```

Then run it live for 10 seconds:

```sh
python3 xfce/animate.py --seed 7 --cell 7 --white .95 --seconds 10
```

## Run it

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

## Options

| Option | What it does |
|---|---|
| `-p`, `--pattern NAME` | Which of the nine patterns (default: `ubuntu-triangles`) |
| `--effect NAME` | `rain`, `wave`, `shimmer`, `pulse`, or `auto` (the default) |
| `--cell N` | Character cell width in pixels, 6 to 64. The font is about 1.6 times this: 7 is about 8 pt and 10 is about 12 pt at 96 DPI (default: 10) |
| `--white N` | Fade the highlights to white, 0 (off) to 1 |
| `--colors LIST` | Your own hex colors, comma-separated |
| `--seed N` | Whole number, such as `42`, that picks which variation to animate, and how its characters move. Without it, `--random` or `--wild`, draws the standard version. The same seed and options give the same animation again |
| `-r`, `--random` | A new variation every run. The seed it picks is printed, so you can reuse it with `--seed`. Can't be combined with `--seed` |
| `-w`, `--wild` | Randomize the layout too |
| `--scale N` | Shape size multiplier |
| `--fps N` | Frames per second (default: 10) |
| `--seconds N` | Stop after this long |
| `--gif FILE`, `--size WxH` | Save a GIF instead (they don't loop seamlessly) |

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
cp backgrounds/07-ubuntu-triangles.png ~/.local/share/backgrounds/lockscreen/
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
