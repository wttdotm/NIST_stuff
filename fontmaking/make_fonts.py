import subprocess
import pathlib
import tempfile
import textwrap
import os   

BASE_DIR = pathlib.Path("./")
OUTPUT_DIR = pathlib.Path("out_fonts")
OUTPUT_DIR.mkdir(exist_ok=True)

FOLDERS = [pathlib.Path(os.path.join(BASE_DIR, "1689_bound"))]
# FOLDERS = [p for p in BASE_DIR.iterdir() if p.is_dir()]

def glyphs_in_folder(folder):
    mapping = {}
    for p in folder.glob("*.svg"):
        try:
            codepoint = int(p.stem, 16)
        except ValueError:
            continue
        mapping[codepoint] = str(p.resolve())
    return mapping


for folder in FOLDERS:
    glyphs = glyphs_in_folder(folder)
    mapping = glyphs

    print(f"{folder.name}: {[chr(cp) for cp in sorted(glyphs.keys())]}")

    # generate a FontForge-Python script
    ff_script = textwrap.dedent(f"""
    import fontforge

    font = fontforge.font()
    font.fontname = "{folder.name}"
    font.fullname = "{folder.name}"
    font.familyname = "{folder.name}"

    font.em = 1000
    font.ascent = 800
    font.descent = 200

    # HARD RESET: remove all glyphs except .notdef
    for g in list(font.glyphs()):
        if g.unicode != -1:
            font.removeGlyph(g)

    glyphs = {mapping!r}

    for codepoint, svg_path in glyphs.items():
        g = font.createChar(codepoint)
        g.clear()
        g.importOutlines(svg_path)
        g.unicode = codepoint
        g.simplify()
        g.correctDirection()
        bbox = g.boundingBox()  # (xmin, ymin, xmax, ymax)
        padding = 50
        g.left_side_bearing = padding
        g.width = int(bbox[2] - bbox[0] + padding * 2)
        
    font.generate("{(OUTPUT_DIR / (folder.name + '5.otf')).resolve()}")
    """)



    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(ff_script)
        script_path = f.name

    subprocess.run(
        ["fontforge", "-script", script_path],
        check=True
    )

    print(f"Built {folder.name}")
