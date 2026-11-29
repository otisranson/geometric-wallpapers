# Live ASCII wallpaper for XFCE

![Screen recording of the animated ASCII linux-triangles wallpaper on an XFCE desktop](animation.gif)

*Recorded before the palettes were extended to five colors.*

This page is about running a picture as moving text characters on your desktop, behind your windows. To make pictures, animated GIFs or still ASCII pictures, see the [main README](../README.md): none of those need XFCE.

Commands here are run from the project folder. To download it, see [Use them](../README.md#use-them).

## What you need

- XFCE on **X11** with a 24-bit display, running locally. It was developed and tested on Xfce 4.20 in a VirtualBox VM; other desktops and Wayland are untested
- Python 3, Pillow and the DejaVu Sans Mono font
- `xprop`, `xwininfo` and `flock` for the launcher
- For pictures of your own, what `generate.py` needs too: see [Generate your own](../README.md#generate-your-own). The ready-made ones in `backgrounds/` work without it

On Ubuntu or Debian:

```sh
sudo apt install python3-pil fonts-dejavu-mono x11-utils util-linux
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

By default it runs `linux-triangles` with small text and white highlights. To run something else, give `start` a picture and any of `--effect`, `--cell`, `--white`, `--fps` and `--seconds`. They're explained in the [main README](../README.md#animatepy-options):

```sh
xfce/ascii-wallpaper start backgrounds/08-digital-rain.png --cell 10
```

**Name the picture whenever you give options.** Anything after `start` replaces all the defaults, including the picture. With only options, such as `start --cell 10`, it uses the newest picture in `generated/`, and stops with an error if there isn't one.

To change the defaults, edit the `DEFAULTS` line in `xfce/ascii-wallpaper`. Errors go to `~/.local/state/ascii-wallpaper.log`.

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
