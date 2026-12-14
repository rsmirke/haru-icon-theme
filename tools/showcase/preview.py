"""README preview grids: python3 tools/showcase/preview.py (writes docs/preview.png and docs/gnome-circle.png).
Icons with their names, on a dark and on a light desktop background: 32 core apps, then 64 GNOME Circle apps."""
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
# GNOME Circle apps, alphabetical: 8 rows of 8
CIRCLE = [('io.bassi.Amberol', 'Amberol'), ('de.haeckerfelix.AudioSharing', 'Audio Sharing'),
          ('com.belmoussaoui.Authenticator', 'Authenticator'), ('app.drey.Biblioteca', 'Biblioteca'),
          ('io.github.fizzyizzy05.binary', 'Binary'), ('com.rafaelmardojai.Blanket', 'Blanket'),
          ('com.feaneron.Boatswain', 'Boatswain'), ('studio.planetpeanut.Bobby', 'Bobby'),
          ('eu.fortysixandtwo.chessclock', 'Chess Clock'), ('org.gnome.World.Citations', 'Citations'),
          ('com.cassidyjames.clairvoyant', 'Clairvoyant'), ('dev.geopjr.Collision', 'Collision'),
          ('re.sonny.Commit', 'Commit'), ('io.github.ronniedroid.concessio', 'Concessio'),
          ('com.github.huluti.Curtail', 'Curtail'), ('com.belmoussaoui.Decoder', 'Decoder'), ('app.drey.Dialect', 'Dialect'),
          ('io.github.revisto.drum-machine', 'Drum Machine'), ('app.drey.Elastic', 'Elastic'),
          ('org.gnome.design.Emblem', 'Emblem'), ('io.github.mrvladus.List', 'Errands'),
          ('xyz.safeworlds.hiit', 'Exercise Timer'), ('com.github.finefindus.eyedropper', 'Eyedropper'),
          ('com.github.ADBeveridge.Raider', 'File Shredder'), ('com.mardojai.ForgeSparks', 'Forge Sparks'),
          ('de.haeckerfelix.Fragments', 'Fragments'), ('dev.bragefuglseth.Fretboard', 'Fretboard'),
          ('org.gaphor.Gaphor', 'Gaphor'), ('be.alexandervanhee.gradia', 'Gradia'), ('se.sjoerd.Graphs', 'Graphs'),
          ('io.github.finefindus.Hieroglyphic', 'Hieroglyphic'), ('org.gnome.gitlab.YaLTeR.Identity', 'Identity'),
          ('io.gitlab.adhami3310.Impression', 'Impression'), ('org.gnome.World.Iotas', 'Iotas'),
          ('re.sonny.Junction', 'Junction'), ('no.bragefuglseth.Keypunch', 'Keypunch'),
          ('info.febvre.Komikku', 'Komikku'), ('org.gnome.design.Lorem', 'Lorem'), ('org.gnome.Manuals', 'Manuals'),
          ('io.github.seadve.Mousai', 'Mousai'), ('io.gitlab.news_flash.NewsFlash', 'NewsFlash'),
          ('com.belmoussaoui.Obfuscate', 'Obfuscate'), ('io.github.diegoivan.pdf_metadata_editor', 'Paper Clip'),
          ('org.gnome.World.PikaBackup', 'Pika Backup'), ('org.gnome.Podcasts', 'Podcasts'),
          ('de.schmidhuberj.DieBahn', 'Railway'), ('org.gnome.World.Secrets', 'Secrets'),
          ('com.pojtinger.felicitas.Sessions', 'Sessions'), ('com.rafaelmardojai.SharePreview', 'Share Preview'),
          ('de.haeckerfelix.Shortwave', 'Shortwave'), ('org.gnome.Solanum', 'Solanum'),
          ('io.github.sepehr_rs.Sudoku', 'Sudoku'), ('io.gitlab.adhami3310.Converter', 'Switcheroo'),
          ('ca.vlacroix.Tally', 'Tally'), ('re.sonny.Tangram', 'Tangram'),
          ('io.gitlab.liferooter.TextPieces', 'Text Pieces'), ('dev.geopjr.Tuba', 'Tuba'),
          ('io.github.idevecore.Valuta', 'Valuta'), ('org.gnome.gitlab.YaLTeR.VideoTrimmer', 'Video Trimmer'),
          ('app.drey.Warp', 'Warp'), ('com.rafaelmardojai.WebfontKitGenerator', 'Webfont Bundler'),
          ('com.github.hugolabe.Wike', 'Wike'), ('dev.mufeed.Wordbook', 'Wordbook'),
          ('re.sonny.Workbench', 'Workbench')]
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
