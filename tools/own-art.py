"""Squircle versions of non-Yaru app icons (the app's own SVG).

Same idea as make-art.py, for icons that do not come from Yaru: every
top-level element of the app's SVG is either
  stretch  - background, reshaped so the tile covers the squircle,
  uniform  - pictogram, exact proportions, about the tile centre,
  fill     - replaced by a rectangle of its own fill reaching the tile edge,
  drop     - left out (e.g. the tile's own shadow or housing).
Optional: plate = (top, bottom) colours drawn behind everything, and
fill_from = the y (in the app's drawing) where a fill element starts, so it
fills the squircle only from that edge down.
inner = dict(box=(x0, y0, x1, y1), items={...}, fill=colour): an opening inside
the tile (Bazaar's drawer) shaped as a smaller squircle in the output's
128 px frame, filled with fill, with those elements drawn inside it (stretched,
or uniform for the ones also in behind=, which the frame then covers).
Elements are addressed by their index among the drawable top-level children
(of the first <g> when the drawing is wrapped in one).

Usage: python3 tools/own-art.py [--out DIR] [name ...]
"""
import copy
import importlib.util
import json
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ma", HERE / "make-art.py")
ma = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ma)
SVG, SQ, render_bbox = ma.SVG, ma.SQ, ma.render_bbox

MANIFEST = Path.home() / ".local/share/haru/manifest.json"
NONDRAW = {"defs", "metadata", "namedview", "title", "linearGradient", "radialGradient", "mask",
           "clipPath", "filter", "style"}

# tile = the app's own tile/base in its 128 px drawing (x0, y0, x1, y1)
ICONS = {
    # the keyboard's white body fills the squircle (its old bottom lip is dropped); keys unchanged
    "org.gnome.gitlab.somas.Apostrophe": dict(tile=(8, 28, 120, 112), fill={1}, drop={0}, scale=0.9),
    # the stall's wood fills the squircle, the awning runs across the top; the drawer runs down to the
    # bottom inside a light wood frame, its corners following the squircle (front plank dropped);
    # fruit unchanged and inside the drawer, so the frame passes in front of the triangle's corner
    "io.github.kolunmi.Bazaar": dict(tile=(4, 12, 124, 112), fill={3}, drop={0, 1, 13, 14},
                                     stretch={2, 4, 5, 6, 7, 15, 16, 17, 18, 19, 20},
                                     scale=0.86, offset=(0, 6),
                                     inner=dict(box=(21.5, 18, 106.5, 106.5), items={4, 5, 6, 7, 8, 9, 10, 11, 12},
                                                behind={8, 9, 10, 11, 12}, fill="#986a44")),
    # Binary: the dark green screen fills the squircle (light green frame dropped); digits centred
    "io.github.fizzyizzy05.binary": dict(tile=(16, 12, 112, 108), fill={2}, drop={0, 1}, scale=0.9, offset=(0.8, -2.2)),
    # Decoder: the white card fills the squircle, so the code is no longer clipped
    "com.belmoussaoui.Decoder": dict(tile=(12, 12, 116, 116), fill={1}, drop={0}, stretch={13, 14, 15}, scale=0.85),
    # Drum Machine: the purple pad fills the squircle
    "io.github.revisto.drum-machine": dict(tile=(12, 12, 116, 112), fill={1}, drop={0}, scale=0.9),
    # Gradia: the gradient fills the squircle, corner marks centred. NOTE: art/be.alexandervanhee.gradia.svg then has
    # the white card moved up 2.75 by hand so it is centred too; regenerating undoes it.
    "be.alexandervanhee.gradia": dict(tile=(12, 12, 116, 116), fill={1}, drop={0}, scale=0.9, offset=(0.3, 3.05)),
    # Lorem: the page fills the squircle, its red corners (without their dark sides) fully inside. NOTE:
    # art/org.gnome.design.Lorem.svg then has the corners moved down 1.75 and the text up 1.75 by hand,
    # so both are centred; regenerating undoes it.
    "org.gnome.design.Lorem": dict(tile=(12, 12, 116, 116), fill={0}, drop={1, 4, 6, 8}, scale=0.8),
    # Collision: its yellow block fills the squircle on a top-lit yellow
    "dev.geopjr.Collision": dict(tile=(8, 28, 120, 100), drop={0, 1}, plate=("#F8E45C", "#F5C211"), scale=0.85),
    # Tangram: the pieces and their dark lines are stretched so the puzzle fills the squircle
    "re.sonny.Tangram": dict(tile=(12, 12, 116, 116), stretch={1, 2, 3, 4, 5, 6, 7, 8}, drop={0, 9}),
    # Boatswain: its dark deck fills the squircle, keys larger
    "com.feaneron.Boatswain": dict(tile=(8, 28, 120, 100), fill={2}, drop={0, 1}, scale=0.95),
    # Obfuscate: the squircle is the card's own blue, so the card fills it; the cyan line runs top to bottom
    "com.belmoussaoui.Obfuscate": dict(tile=(8, 28, 120, 116), drop={0, 12}, stretch={8, 9, 10},
                                       plate=("#3584E4", "#3584E4"), scale=0.9),
    # Fretboard: the wooden neck fills the squircle, frets across the full width
    "dev.bragefuglseth.Fretboard": dict(tile=(16, 4, 112, 108), fill={1}, drop={0}, stretch={2, 3, 4, 5}, scale=0.9),
    # Identity: the white window fills the squircle, tabs and picture centred
    "org.gnome.gitlab.YaLTeR.Identity": dict(tile=(12, 12, 116, 116), fill={0}, drop={4}, scale=0.85, offset=(0, 1.76)),
    # Mousai: the disc's gradient fills the squircle, note centred. NOTE: art/io.github.seadve.Mousai.svg then has
    # the red overlay (gradient e) added by hand as a full rect over the fill; regenerating loses it.
    "io.github.seadve.Mousai": dict(tile=(10, 9, 117, 117), fill={3}, drop={0, 1, 2, 4, 5}, scale=0.9, offset=(3.06, 2.5)),
    # File Shredder: the dark bin is the squircle; paper and shreds centred
    "com.github.ADBeveridge.Raider": dict(tile=(20, 8, 108, 116), drop={0, 4, 5, 14, 15, 16}, plate=("#3D3846", "#241F31"),
                                          scale=0.85, offset=(0.294, 6.47)),
    # Valuta: the top banknote fills the squircle, coins in the lower left
    "io.github.idevecore.Valuta": dict(tile=(16, 28, 112, 90), fill={9}, drop={0, 1, 2, 3, 4, 5, 6, 7, 8, 13},
                                       stretch={10, 11, 12, 14, 15}, scale=0.85),
    # Share Preview: the link card fills the squircle. NOTE: art/com.rafaelmardojai.SharePreview.svg then has the
    # picture's stretch changed by hand (bottom at y 84) and the two text lines moved down 6; regenerating undoes it.
    "com.rafaelmardojai.SharePreview": dict(tile=(8, 28, 120, 112), fill={1}, drop={0}, stretch={2, 3}, scale=0.9),
    # Tally: the red counter is the squircle, screen and buttons centred
    "ca.vlacroix.Tally": dict(tile=(8, 28, 120, 104), fill={1}, drop={0}, scale=0.85, offset=(0.294, -3.53)),
    # Secrets: the purple safe is the squircle, door and hinges inside, centred on the dial
    "org.gnome.World.Secrets": dict(tile=(12, 12, 116, 108), fill={1}, drop={0}, scale=0.85, offset=(0.294, 0.294)),
    # Podcasts: the red cassette is the squircle, lit from the top, its tape guard on the bottom edge
    "org.gnome.Podcasts": dict(tile=(8, 28, 120, 116), drop={0, 1}, stretch={2, 3}, plate=("#F66151", "#E01B24"),
                               scale=0.95),
    # Webfont Bundler: the gift box is the squircle. NOTE: art/com.rafaelmardojai.WebfontKitGenerator.svg then has a
    # lid rect and a ribbon rect added by hand so both reach the squircle's top; regenerating loses them.
    "com.rafaelmardojai.WebfontKitGenerator": dict(tile=(20, 4, 108, 124), fill={0}, stretch={1, 2, 4, 5}, scale=0.85),
    # Elastic: the blueprint is the squircle; folded corner and page edges dropped, spring centred
    "app.drey.Elastic": dict(tile=(8, 28, 120, 112), fill={1}, drop={0, 2, 18, 19, 20, 21, 22}, scale=0.8,
                             offset=(0.3125, 2.8125)),
    # Commit: the white tile is the squircle, branch and pencil centred
    "re.sonny.Commit": dict(tile=(8, 8, 120, 120), fill={0}, drop={7}, scale=0.85, offset=(-17.65, -4.12)),
    # Workbench: the wooden board is the squircle, lit from the top; tools centred
    "re.sonny.Workbench": dict(tile=(8, 28, 120, 112), drop={0, 1}, plate=("#A27A55", "#865E3C"), scale=0.75,
                               offset=(1, 7.333)),
    # Warp: the swirl fills the squircle
    "app.drey.Warp": dict(tile=(4, 4, 124, 124), fill={0}, scale=1.0),
    # Switcheroo: the colourful picture is the squircle, card stack dropped
    "io.gitlab.adhami3310.Converter": dict(tile=(20, 20, 108, 108), drop={0, 1, 2, 3, 4, 5, 6}, stretch={7, 8, 9},
                                           scale=0.9),
    # Fragments: art/de.haeckerfelix.Fragments.svg is hand-made, not listed here: every element of the
    # app icon is wrapped in rotate(45 64 64) first, then composed with tile=(21, 21, 107, 107) and all
    # elements stretched, so the diamond becomes an upright mosaic. Re-running would need that rotation.
    # Eyedropper: the grey palette is the squircle, lit from the top
    "com.github.finefindus.eyedropper": dict(tile=(16, 28, 120, 108), drop={0, 1}, plate=("#6A6870", "#45434B"),
                                             scale=0.72, offset=(0.347, 2.083)),
    # Concessio: the green badge is the squircle, the cards behind it dropped, strap kept
    "io.github.ronniedroid.concessio": dict(tile=(24.7, 10.4, 104.9, 120), drop=set(range(14)),
                                            plate=("#57E389", "#33D17A"), scale=0.85, offset=(0, 3.82)),
    # Bobby: the white sheet is the squircle, the blue sheet behind it dropped
    "studio.planetpeanut.Bobby": dict(tile=(32, 32, 120, 112), fill={11}, drop=set(range(11)), scale=0.9),
    # Solanum: the tomato is a top-lit red plate, leaf and hand on it
    "org.gnome.Solanum": dict(tile=(4, 4, 124, 124), drop={0, 1}, plate=("#F66151", "#C01C28"), scale=0.9),
    # Hieroglyphic: the papyrus is the squircle (rolls and shade dropped), lit from the top, eye centred
    "io.github.finefindus.Hieroglyphic": dict(tile=(20, 28, 112, 116), drop={0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14},
                                              plate=("#F9F06B", "#F5C211"), scale=0.85, offset=(-5.29, 1.765)),
    # Hand-made, not listed here (re-running own-art would not reproduce them):
    #   io.github.mrvladus.List (Errands): Yaru To Do's layout redrawn in Errands' yellow and purple.
    #   org.gnome.World.PikaBackup: purple plate, the stack's layers as bands along the bottom, clock centred.
    #   org.gnome.design.Emblem: the four circles as four quarters, symbols at 0.85 in each quarter.
    #   xyz.safeworlds.hiit (Exercise Timer): flat top view, dial sectors and ticks on a grey plate.
    #   com.rafaelmardojai.Blanket: vector redraw of the embedded picture, the checked blanket filling the
    #     squircle with its dark blue roll on the left.
    #   eu.fortysixandtwo.chessclock (Chess Clock): composed with tile=(4, 36, 124, 108), stretch={4, 5},
    #     drop={0, 1, 2, 3}, scale 0.95, then the two wood fills swapped for top-lit gradients by hand.
    #   com.pojtinger.felicitas.Sessions: flat top view, the app's ring, ticks, red sectors and display on a
    #     white plate (metal rim, shadow and white face dropped), scale 0.92 about (64, 61).
    #   info.febvre.Komikku: drawn new from the app's panels: red spine plate, the page a squircle shifted left so
    #     its right corners follow the squircle, panels inside an inset squircle, fold in the top-left corner.
    #   org.gnome.gitlab.YaLTeR.VideoTrimmer: drawn new in the app's colours: film strip filling the squircle,
    #     yellow sides from its trim brackets.
    #   org.gnome.World.Iotas: drawn new after MacTahoe's notebook, Yaru-faceted: orange cover squircle (darker
    #     spine strip, lower-half facet, red band) over a page stack that follows the squircle, dark orange back
    #     cover showing under and left of the pages, blue bookmark.
    #   dev.mufeed.Wordbook: drawn new the same way: blue cover with the "Wr" title band centred, page stack,
    #     dark blue hardcover under and left of the pages, red bookmark; "Wr" is the app's own glyph.
    #   com.github.hugolabe.Wike: a serif W (the glyph from Wordbook's icon) on a white plate, like MacTahoe.
    #   io.github.diegoivan.pdf_metadata_editor (Paper Clip): white page fills the squircle with grey lines drawn
    #     inset 20 px; the app's orange sheet moved left 16 and its clip at 0.6, composed at scale 0.8.
    #   se.sjoerd.Graphs: rings, punch holes and fold removed from the app icon, then composed with
    #     tile=(16, 28, 120, 96), white plate, scale 0.9, offset (-1.667, -2.778).
    # Biblioteca: the page fills the squircle, its orange spine down the left edge. NOTE: art/app.drey.Biblioteca.svg
    # then has the spine's stretch changed by hand so it runs the full height, and its rounded-fold gradient
    # replaced by a plain top-lit orange (#ff7800 -> #e66100); regenerating undoes both.
    "app.drey.Biblioteca": dict(tile=(12, 12, 116, 124), drop={0, 2, 5, 6, 7, 8, 9, 10}, stretch={1},
                                plate=("#FBFAF9", "#EAE8E4"), scale=0.95, offset=(6, 4)),
    # Amberol: white disc on a blue gradient (body and rings dropped), centred. NOTE: art/io.bassi.Amberol.svg
    # then has the white group's faint 20 % highlight arc removed by hand; regenerating brings it back.
    "io.bassi.Amberol": dict(tile=(8, 4, 120, 124), drop={0, 1, 2}, plate=("#62A0EA", "#1A5FB4"), scale=0.95,
                             offset=(0.3, 4.5)),
    # the diamond's green-to-blue field fills the squircle; the white facets unchanged
    "org.gnome.Adwaita1.Demo": dict(tile=(9, 8, 119, 119), fill={0}, drop={4}, scale=0.95),
    "org.gnome.design.AppIconPreview": dict(tile=(8, 28, 120, 112), stretch={1, 2, 3, 5, 6}, drop={0, 4},
                                            scale=0.82, offset=(0, 13)),
    "io.gitlab.metadatacleaner.metadatacleaner": dict(tile=(20, 5, 108, 113), fill={1}, drop={0}, stretch={3}, scale=0.84,
                                                      offset=(0, -7)),
    "com.github.johnfactotum.Foliate": dict(tile=(8, 21, 120, 110), stretch=set(range(0, 17)), scale=0.9,
                                            offset=(0, 6)),
    # the gauge's light housing becomes the squircle; dial, needle and buttons unchanged
    # the card's grey gradient and shine fill the squircle (its black outline is dropped); stars unchanged.
    # Brand icon: built on your own machine only, into ~/.config/haru/art (see config.user.toml)
    "net.ankiweb.Anki": dict(tile=(6, 2.5, 27, 30.5), stretch={1, 5}, drop={0}),
    # the dark picture fills the squircle (frame and metal base dropped); flower, scan line and tint unchanged.
    # The drawing sits in a group that stretches y by 1.0367 (+1.633), hence the tile's y values
    "io.gitlab.theevilskeleton.Upscaler": dict(tile=(15.508, 12.33, 112.493, 102.235), stretch={3, 4, 6, 7},
                                               drop={0, 1, 2}),
    # the typewriter's teal body runs to the edges and bottom; above it, the mint plate Eloquent had before.
    # Paper, roller, keys and check badge unchanged
    "re.sonny.Eloquent": dict(tile=(12, 2, 116, 116), fill={10}, fill_from=60, drop={0}, stretch={24},
                              scale=0.84, plate=("#D6F5F2", "#B5E3DE")),
    "org.gnome.Resources": dict(tile=(12, 20, 116, 124), fill={1}, drop={0}, scale=0.8, offset=(0, -1)),
}


def tag(e):
    return e.tag.split("}")[1]


def compose(name, cfg, src, out):
    root = ET.parse(src).getroot()
    holder = root
    drawable = [c for c in root if tag(c) not in NONDRAW]
    hold_ts = []
    while len(drawable) == 1 and tag(drawable[0]) == "g" and cfg.get("unwrap", True):
        holder = drawable[0]
        hold_ts.append(holder.attrib.get("transform", ""))
        drawable = [c for c in holder if tag(c) not in NONDRAW]
    defs = ET.Element(f"{{{SVG}}}defs")
    for c in root.iter():
        if tag(c) in NONDRAW - {"metadata", "namedview", "title", "style"} and c is not root:
            if tag(c) == "defs":
                for cc in c:
                    defs.append(copy.deepcopy(cc))
            elif c not in list(defs):
                defs.append(copy.deepcopy(c))
    x0, y0, x1, y1 = cfg["tile"]
    a, b = 6, 122
    sx, sy = (b - a) / (x1 - x0), (b - a) / (y1 - y0)
    tx, ty = a - sx * x0, a - sy * y0
    s = min(sx, sy) * cfg.get("scale", 1.0)            # optional: pictograms a bit smaller
    ox, oy = cfg.get("offset", (0, 0))                  # optional: nudge pictograms (output px)
    ux, uy = 64 - s * (x0 + x1) / 2 + ox, 64 - s * (y0 + y1) / 2 + oy
    hold_t = " ".join(t for t in hold_ts if t)      # transforms of the groups we stepped into

    out_svg = ET.Element(f"{{{SVG}}}svg", {"viewBox": "0 0 128 128", "width": "128", "height": "128"})
    d = copy.deepcopy(defs)
    ET.SubElement(d, f"{{{SVG}}}path", {"id": "tq", "d": SQ})
    cp = ET.SubElement(d, f"{{{SVG}}}clipPath", {"id": "tc"})
    ET.SubElement(cp, f"{{{SVG}}}use", {"href": "#tq"})
    out_svg.append(d)
    if "plate" in cfg:
        grad = ET.SubElement(d, f"{{{SVG}}}linearGradient", {"id": "pl", "x1": "0", "y1": "7", "x2": "0", "y2": "121",
                                                              "gradientUnits": "userSpaceOnUse"})
        for off, col in zip(("0", "1"), cfg["plate"]):
            ET.SubElement(grad, f"{{{SVG}}}stop", {"offset": off, "stop-color": col})
        g = ET.SubElement(out_svg, f"{{{SVG}}}g", {"clip-path": "url(#tc)"})
        ET.SubElement(g, f"{{{SVG}}}rect", {"x": "0", "y": "0", "width": "128", "height": "128", "fill": "url(#pl)"})
    bbox_defs = defs
    inner, g_in = cfg.get("inner"), None
    if inner:
        bx0, by0, bx1, by1 = inner["box"]
        icp = ET.SubElement(d, f"{{{SVG}}}clipPath", {"id": "inner"})
        ET.SubElement(icp, f"{{{SVG}}}path", {"d": ma.squircle_path(r=1, c=0, steps=720), "transform":
                      f"matrix({(bx1 - bx0) / 2} 0 0 {(by1 - by0) / 2} {(bx0 + bx1) / 2} {(by0 + by1) / 2})"})
    for i, e in enumerate(drawable):
        if inner and i in inner["items"]:
            if g_in is None:
                g_in = ET.SubElement(out_svg, f"{{{SVG}}}g", {"clip-path": "url(#inner)"})
                ET.SubElement(g_in, f"{{{SVG}}}rect", {"x": "0", "y": "0", "width": "128", "height": "128",
                                                       "fill": inner["fill"]})
            t = (f"matrix({s} 0 0 {s} {ux} {uy})" if i in inner.get("behind", ()) else
                 f"matrix({sx} 0 0 {sy} {tx} {ty})")
            ET.SubElement(g_in, f"{{{SVG}}}g", {"transform": f"{t} {hold_t}"}).append(copy.deepcopy(e))
            continue
        if i in cfg.get("drop", ()):
            continue
        if i in cfg.get("fill", ()):
            bb = render_bbox(bbox_defs, e, cfg["tile"])
            fill = e.attrib.get("fill") or dict(kv.split(":", 1) for kv in e.attrib.get("style", "").split(";")
                                                 if ":" in kv).get("fill", "#000")
            g = ET.SubElement(out_svg, f"{{{SVG}}}g", {"clip-path": "url(#tc)"})
            top = uy + s * cfg["fill_from"] if "fill_from" in cfg else 0
            ET.SubElement(g, f"{{{SVG}}}rect", {"x": "0", "y": f"{top:g}", "width": "128",
                                                "height": f"{128 - top:g}", "fill": fill})
            continue
        if i in cfg.get("stretch", ()):
            g = ET.SubElement(out_svg, f"{{{SVG}}}g", {"clip-path": "url(#tc)"})
            g = ET.SubElement(g, f"{{{SVG}}}g", {"transform": f"matrix({sx} 0 0 {sy} {tx} {ty}) {hold_t}"})
        else:
            g = ET.SubElement(out_svg, f"{{{SVG}}}g", {"transform": f"matrix({s} 0 0 {s} {ux} {uy}) {hold_t}"})
        g.append(copy.deepcopy(e))
    path = Path(out) / f"{name}.svg"
    path.write_bytes(ET.tostring(out_svg))
    return path


if __name__ == "__main__":
    args = sys.argv[1:]
    out = HERE.parent / "art"
    if args[:1] == ["--out"]:
        out, args = Path(args[1]), args[2:]
    Path(out).mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text())
    for name in args or list(ICONS):
        print(compose(name, ICONS[name], manifest[name].get("orig_src") or manifest[name]["src"], out))
