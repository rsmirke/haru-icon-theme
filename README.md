# Haru

**The modernity of Yaru, with the spirit of Suru.** An icon theme for Ubuntu
and GNOME that gives every application icon the same rounded-square shape. It
starts from the Yaru icons you know, and where a squircle needs more than Yaru
alone, it brings its own drawings, some of them inspired by Suru, Ubuntu's
earlier icon theme (the Files folder on its warm grey plate, the Camera's fold
and red dot).

![Haru icon theme: app icons in squircles](docs/showcase.jpg)

![The same dock with Yaru and with Haru](docs/yaru-vs-haru.jpg)

- **Only app icons change.** Folders, file types, symbolic and status icons,
  and your GTK and Shell themes stay exactly as Yaru draws them.
- **Every app is covered,** including snaps, Flatpaks and AppImages, because
  the icons are built on your own computer from the apps you actually have.
- **Yaru's artwork, and some of our own.** Many core apps (Maps, Terminal,
  Text Editor, Backups…) use Yaru's original drawings, reshaped so they fill
  the squircle. Others are Haru's own drawings, built from Yaru's shapes or
  the apps' icons (Files, Resources, Bazaar…). The rest sit on a plate chosen
  to suit them.
- **Follows your accent colour** and light or dark style, and updates by
  itself whenever you install or remove an app.
- **No sudo, easy to undo.** Everything lives in your home folder.

## On a dark and a light desktop

![Preview on a dark and a light desktop](docs/preview.png)

## GNOME Circle apps

Haru also covers the apps of [GNOME Circle](https://circle.gnome.org/), each
one either reshaped to fill the squircle or set on a plate that suits it. A
few favourites:

![GNOME Circle apps on a dark and a light desktop](docs/gnome-circle.png)

## Install

You need Ubuntu (or another GNOME desktop with the Yaru icon theme installed).
On Ubuntu, the few required packages are usually already there:

```bash
sudo apt install python3-gi gir1.2-gdkpixbuf-2.0 gir1.2-rsvg-2.0 python3-cairo python3-pil yaru-theme-icon
```

Then download the [latest release](https://github.com/rsmirke/haru-icon-theme/releases/latest)
and unpack it, or clone the repository:

```bash
git clone https://github.com/rsmirke/haru-icon-theme.git
```

```bash
cd haru-icon-theme && ./install.sh
```

The installer asks one question: whether Haru should update itself once a
month. Say yes and you never have to think about it again (see below). The
first run takes about a minute while it draws your icons. If an icon in the
dock or app grid still looks old afterwards, log out and back in once.

To answer the question in advance, for example when you set up a computer for
someone else, add `--auto-update` (or `--no-auto-update`):

```bash
./install.sh --auto-update
```

## Updates

With monthly updates on, Haru checks GitHub a few minutes after you log in
and then once a day, but installs at most once a month: the first time it
finds the computer online in a new month, it downloads the latest version and
installs it if it has changed. Nothing pops up and nothing needs a password.
If there is no internet, your icons stay as they are and it tries again the
next day. If a new version fails to install, it is undone automatically and
skipped until a newer one comes out.

```bash
~/.local/share/haru/haru-update.sh status   # are updates on? which version?
~/.local/share/haru/haru-update.sh now      # update right away
~/.local/share/haru/haru-update.sh off      # stop updating by itself
~/.local/share/haru/haru-update.sh on       # start again
```

What it did is written to `~/.local/state/haru/update.log`. Without monthly
updates, update by hand: download the latest version as above and run
`./install.sh` again; your settings are kept.

## Uninstall

```bash
~/.local/share/haru/uninstall.sh
```

This removes the theme and its background helpers (monthly updates
included), undoes every launcher change it made and puts back the icon theme
you had before.

## How it works

1. It reads every application launcher on the system (system, `~/.local`,
   snap, Flatpak, AppImage) and finds each icon the way GNOME does, preferring
   the Yaru version.
2. Each icon becomes one of:
   - **art:** a finished drawing from `art/`: Yaru's or the app's own artwork
     reshaped so it fills the squircle, or one of Haru's own drawings;
   - **filled:** icons that are already a full square tile are clipped to the
     squircle;
   - **disc:** round icons (Steam, Discord, Zoom, OBS…) have their disc
     carried out so it fills the squircle;
   - **logo:** everything else sits whole on a plate: warm cream by default,
     or a colour that suits the icon (grey, dark, white, a light tint of the
     icon's own colour, even a wooden chessboard for Chess).
3. All plates share one superellipse shape (n = 5, 87.5 % of the icon) with a
   hairline rim lit from the top.
4. Launchers that point to an image file instead of an icon name (common for
   snaps and AppImages) get a small override in `~/.local/share/applications`
   so the theme can reach them.
5. Two small systemd user services rebuild the theme when apps change and
   when you pick another accent colour in Settings. If you chose monthly
   updates, a third one (a timer) keeps Haru itself up to date.

Brand logos (Firefox, Proton, and so on) are never shipped in this
repository: they are drawn on your machine from the icons the apps install.

## Make it yours

Your own settings live in `~/.config/haru/config.toml` and win over
the built-in look. For example:

```toml
[overrides]
"org.gnome.Maps" = "logo"          # Maps on a plate instead of filling the squircle

[overrides."firefox_firefox"]      # icon name or launcher name
style = "logo"
plate_top = "#FFFFFF"
plate_bottom = "#EAEAEC"
```

Then rebuild:

```bash
python3 ~/.local/share/haru/haru.py generate
```

`~/.local/share/haru/contact-sheet.png` shows all your icons at a
glance, and `report.txt` lists how each one was made.

## For designers

- `config.toml`: the built-in look (shape, colours, every per-app choice).
- `art/`: finished squircle drawings.
- `tools/make-art.py`: builds drawings from Yaru's original sources.
- `tools/own-art.py`: the same for apps that are not part of Yaru.
- `tools/libreoffice-art.py`: the LibreOffice squircles.
- `tools/showcase/make.py` and `tools/showcase/preview.py`: redraw the images
  on this page.
- `docs/validated-icons.md`: every approved icon and its look.

## Requests and problems

Want a hand-made squircle for an app, or something looks wrong? Open an
[issue](https://github.com/rsmirke/haru-icon-theme/issues/new/choose).

## Changes

See [CHANGELOG.md](CHANGELOG.md).

## Credits and licences

Built on the [Yaru](https://github.com/ubuntu/yaru) icon theme by the Ubuntu
community, with a nod to [Suru](https://github.com/snwh/suru-icon-theme), its
predecessor. The drawings in `art/` are derived from Yaru's artwork and from the
apps' own icons; none of Suru's artwork is copied.

- Artwork: [CC BY-SA 4.0](LICENSE_CCBYSA), like Yaru's icons.
- Code and scripts: [GPL-3.0](COPYING).
- `art/eclipse-logo-mactahoe.svg`: the Eclipse logo as drawn in
  [MacTahoe](https://github.com/vinceliuice/MacTahoe-icon-theme) by vinceliuice,
  [GPL-3.0](COPYING).
- `art/org.gnome.Resources.svg`: Yaru's gauge with the needle from
  [Resources](https://github.com/nokyan/resources)' own icon, [GPL-3.0](COPYING).

Not affiliated with Canonical, GNOME or Apple.
