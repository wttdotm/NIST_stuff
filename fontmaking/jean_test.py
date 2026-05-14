# import person_1689_embeddings.csv
import pandas as pd
import numpy as np
import os
import subprocess
from PIL import Image



output_dir = "./1689_bound"

# load the csv file
df = pd.read_csv("../person_1689_embeddings.csv")

# deduplucate teh df by the char_parsed column, keeping the first instance
df = df.drop_duplicates(subset=["char_parsed"])


# First pass: find global vertical extent
dip_characters = ["6a", "67", "70", "71", "79"]

# First pass: find global vertical extent
top_bound = float('inf')
baseline = 0  # floor for non-dip chars
max_bottom = 0  # lowest point including dip chars

for index, row in df.iterrows():
    img = Image.open(row["file"])
    if img.mode != 'L':
        gray = img.convert('L')
    else:
        gray = img
    bbox = gray.point(lambda x: 0 if x == 255 else 255, mode='1').getbbox()
    if bbox:
        top_bound = min(top_bound, bbox[1])
        max_bottom = max(max_bottom, bbox[3])
        if row["char"] not in dip_characters:
            baseline = max(baseline, bbox[3])

# Calculate descent (how far below baseline the dip chars go)
canvas_height = max_bottom - top_bound
baseline_from_top = baseline - top_bound
descent_pixels = max_bottom - baseline

print(f"Canvas: {canvas_height}px, baseline at {baseline_from_top}px from top, descent: {descent_pixels}px")

# Second pass: create SVGs - ALL use same canvas size
for index, row in df.iterrows():
    print(row["char_parsed"], row["file"])
    img = Image.open(row["file"])
    if img.mode != 'L':
        gray = img.convert('L')
    else:
        gray = img
    bbox = gray.point(lambda x: 0 if x == 255 else 255, mode='1').getbbox()
    
    if bbox:
        # ALL chars use same vertical range to preserve positioning
        img = img.crop((bbox[0], top_bound, bbox[2], max_bottom))
    
    output_bmp_path = os.path.join(output_dir, row["char"] + ".bmp")
    output_svg_path = os.path.join(output_dir, row["char"] + ".svg")
    img.save(output_bmp_path)
    subprocess.run(["potrace", output_bmp_path, "-s", "-o", output_svg_path])
# After the second pass, before FontForge section:
descent_ratio = descent_pixels / canvas_height





########################################################
# MAKE FONT SECTION
########################################################

import subprocess
import pathlib
import tempfile
import textwrap
import os   
import time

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
    font.descent = int(1000 * {descent_ratio})
    font.ascent = 1000 - font.descent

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
        
    font.generate("{(OUTPUT_DIR / (folder.name + f'{time.time()}.otf')).resolve()}")
    """)



    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(ff_script)
        script_path = f.name

    subprocess.run(
        ["fontforge", "-script", script_path],
        check=True
    )

    print(f"Built {folder.name}")
