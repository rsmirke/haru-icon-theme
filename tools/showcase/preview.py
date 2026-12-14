"""README preview grids: python3 tools/showcase/preview.py (writes docs/preview.png and docs/gnome-circle.png).
Icons with their names, on a dark and on a light desktop background: 32 core apps, then 32 GNOME Circle apps."""
from pathlib import Path
import hicon
from PIL import Image, ImageDraw, ImageFont
FD = '/usr/share/fonts/truetype/ubuntu/'
ICONS = [('org.gnome.Nautilus', 'Files'), ('org.gnome.Settings', 'Settings'), ('org.gnome.Ptyxis', 'Terminal'),
         ('org.gnome.TextEditor', 'Text Editor'), ('org.gnome.Papers', 'Document Viewer'), ('org.gnome.Loupe', 'Image Viewer'),
         ('org.gnome.Maps', 'Maps'), ('org.gnome.Showtime', 'Video Player'),
         ('org.gnome.Calculator', 'Calculator'), ('org.gnome.Characters', 'Characters'), ('org.gnome.font-viewer', 'Fonts'),
         ('org.gnome.clocks', 'Clocks'), ('org.gnome.Snapshot', 'Camera'), ('org.gnome.Contacts', 'Contacts'),
         ('org.gnome.DiskUtility', 'Disks'), ('org.gnome.Logs', 'Logs'),
         ('system-software-update', 'Software Updater'), ('haru-snap-store_snap-store', 'App Centre'), ('org.gnome.Yelp', 'Help'),
         ('preferences-desktop-locale', 'Language Support'), ('org.gnome.DejaDup', 'Backups'), ('org.gnome.Resources', 'Resources'),
         ('org.gnome.SimpleScan', 'Document Scanner'), ('org.gnome.Boxes', 'Boxes'),
         ('org.gnome.Chess', 'Chess'), ('org.gnome.Decibels', 'Audio Player'), ('org.gnome.Adwaita1.Demo', 'Adwaita Demo'),
         ('com.mattjakeman.ExtensionManager', 'Extension Manager'), ('org.gnome.design.AppIconPreview', 'App Icon Preview'),
         ('io.gitlab.metadatacleaner.metadatacleaner', 'Metadata Cleaner'), ('org.gnome.baobab', 'Disk Usage'),
         ('org.gnome.seahorse.Application', 'Passwords')]
# a selection of GNOME Circle apps, alphabetical: 4 rows of 8
CIRCLE = [('io.bassi.Amberol', 'Amberol'), ('app.drey.Biblioteca', 'Biblioteca'),
          ('io.github.fizzyizzy05.binary', 'Binary'), ('com.rafaelmardojai.Blanket', 'Blanket'),
          ('eu.fortysixandtwo.chessclock', 'Chess Clock'), ('dev.geopjr.Collision', 'Collision'),
          ('re.sonny.Commit', 'Commit'), ('io.github.ronniedroid.concessio', 'Concessio'),
          ('com.belmoussaoui.Decoder', 'Decoder'), ('io.github.revisto.drum-machine', 'Drum Machine'),
          ('app.drey.Elastic', 'Elastic'), ('org.gnome.design.Emblem', 'Emblem'),
          ('io.github.mrvladus.List', 'Errands'), ('com.github.finefindus.eyedropper', 'Eyedropper'),
          ('com.github.ADBeveridge.Raider', 'File Shredder'), ('com.mardojai.ForgeSparks', 'Forge Sparks'),
          ('de.haeckerfelix.Fragments', 'Fragments'), ('dev.bragefuglseth.Fretboard', 'Fretboard'),
          ('be.alexandervanhee.gradia', 'Gradia'), ('se.sjoerd.Graphs', 'Graphs'),
          ('io.github.finefindus.Hieroglyphic', 'Hieroglyphic'), ('org.gnome.World.Iotas', 'Iotas'),
          ('info.febvre.Komikku', 'Komikku'), ('com.belmoussaoui.Obfuscate', 'Obfuscate'),
          ('org.gnome.Podcasts', 'Podcasts'), ('org.gnome.World.Secrets', 'Secrets'),
          ('com.rafaelmardojai.SharePreview', 'Share Preview'), ('io.github.sepehr_rs.Sudoku', 'Sudoku'),
          ('re.sonny.Tangram', 'Tangram'), ('app.drey.Warp', 'Warp'),
          ('com.rafaelmardojai.WebfontKitGenerator', 'Webfont Bundler'), ('dev.mufeed.Wordbook', 'Wordbook')]
INSTALLED = Path.home() / '.local/share/icons/Haru/256x256/apps'

def icon(key, size):
    try:
        return hicon.haru(key, size)
    except Exception:
        pass
    # apps whose own icon is not in Yaru: the installed Haru icon, if this machine has the app ...
    p = INSTALLED / f'{key}.png'
    if p.exists():
        return Image.open(p).convert('RGBA').resize((size, size), Image.LANCZOS)
    # ... or the app's icon from Flathub's catalogue, drawn with the repo's settings
    src = sorted(Path.home().glob(f'.local/share/flatpak/appstream/*/*/*/icons/128x128/{key}*.png'))[0]
    return hicon.haru(key, size, src=src)

def preview(out, items=ICONS, W=1260):
    rows = -(-len(items) // 8)
    half = 60 + rows * 156
    im = Image.new('RGB', (W, 2 * half))
    font = ImageFont.truetype(FD + 'Ubuntu-R.ttf', 15)
    icons = [icon(k, 104) for k, _ in items]
    for h, (bg, fg) in enumerate((((36, 36, 36), (235, 235, 235)), ((246, 245, 244), (46, 46, 46)))):
        part = Image.new('RGBA', (W, half), bg + (255,)); d = ImageDraw.Draw(part)
        for i, ((k, name), ic) in enumerate(zip(items, icons)):
            cx, cy = 105 + (i % 8) * 150, 82 + (i // 8) * 156
            part.alpha_composite(ic, (cx - 52, cy - 52))
            d.text((cx, cy + 72), name, font=font, fill=fg, anchor='mm')
        im.paste(part.convert('RGB'), (0, h * half))
    im.save(out, optimize=True)

if __name__ == '__main__':
    docs = Path(__file__).resolve().parents[2] / 'docs'
    preview(docs / 'preview.png')
    preview(docs / 'gnome-circle.png', CIRCLE)
