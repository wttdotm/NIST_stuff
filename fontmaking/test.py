# import person_1689_embeddings.csv
import pandas as pd
import numpy as np
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
import subprocess
import pathlib
import tempfile
import textwrap
import time




# # load the csv file
# df = pd.read_csv("../person_1689_embeddings.csv")

# # deduplucate teh df by the char_parsed column, keeping the first instance
# df = df.drop_duplicates(subset=["char_parsed"])


## UTILS
dip_characters = ["6a", "67", "70", "71", "79"]
def remove_small_artifacts(img, min_size=20):
    """Remove connected components smaller than min_size pixels"""
    # Convert to binary (0 = ink, 1 = background)
    binary = np.array(img) < 128
    
    # Label connected components
    labeled, num_features = ndimage.label(binary)
    
    # Get size of each component
    component_sizes = ndimage.sum(binary, labeled, range(1, num_features + 1))
    
    # Create mask of components to keep (larger than min_size)
    keep_mask = np.zeros_like(labeled, dtype=bool)
    for i, size in enumerate(component_sizes, 1):
        if size >= min_size:
            keep_mask |= (labeled == i)
    
    # Convert back to image (255 = white background, 0 = ink)
    cleaned = np.where(keep_mask, 0, 255).astype(np.uint8)
    return Image.fromarray(cleaned, mode='L')


def chars_to_font(chars, writer):
    # First pass: find tallest character height
    max_char_height = 0
    char_bboxes = {}

    output_dir = f"./all_writers/{writer}/chars"
    os.makedirs(output_dir, exist_ok=True)

    for char in chars:
        char["img"] = remove_small_artifacts(char["img"], min_size=20)
        bbox = char["img"].point(lambda x: 0 if x == 255 else 255, mode='1').getbbox()
        if bbox:
            char_height = bbox[3] - bbox[1]
            max_char_height = max(max_char_height, char_height)
            char_bboxes[char["char"]] = bbox

    # Calculate canvas dimensions
    canvas_height = int(max_char_height * 1.50)
    baseline_from_bottom = int(canvas_height * 0.25)
    baseline_from_top = canvas_height - baseline_from_bottom

    # print(f"Max char height: {max_char_height}, Canvas: {canvas_height}, Baseline from top: {baseline_from_top}")

    # Second pass: create SVGs
    for char in chars:

        bbox = char_bboxes.get(char["char"])
        if not bbox:
            continue
        
        # Crop horizontally only first
        cropped = char["img"].crop((bbox[0], bbox[1], bbox[2], bbox[3]))
        char_width = bbox[2] - bbox[0]
        char_height = bbox[3] - bbox[1]
        
        # Create new canvas with consistent height
        canvas = Image.new('L', (char_width, canvas_height), 255)
        
        if char["char"] in dip_characters:
            # Dip chars: bottom of char aligns to bottom of canvas
            y_offset = canvas_height - char_height 
        else:
            # Non-dip chars: bottom of char aligns to baseline
            y_offset = baseline_from_top - char_height
        
        canvas.paste(cropped, (0, y_offset))
        

        output_bmp_path = os.path.join(output_dir, char["char"] + ".bmp")
        output_svg_path = os.path.join(output_dir, char["char"] + ".svg")
        canvas.save(output_bmp_path)
        subprocess.run(["potrace", output_bmp_path, "-s", "-o", output_svg_path])


    ########################################################
    # MAKE FONT SECTION
    ########################################################



    BASE_DIR = pathlib.Path("./")
    OUTPUT_DIR = pathlib.Path(f"./all_writers/{writer}")
    OUTPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_FILE_NAME = 'MNIST_' + writer + f'_{time.time()}.otf'

    FOLDERS = [pathlib.Path(os.path.join(BASE_DIR, "all_writers", writer, "chars"))]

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

        # print(f"{folder.name}: {[chr(cp) for cp in sorted(glyphs.keys())]}")

        # Descent is 25% of em
        descent = 200  # 20% of 1000
        ascent = 800   # 80% of 1000

        ff_script = textwrap.dedent(f"""
        import fontforge

        font = fontforge.font()
        font.fontname = "MNIST_{writer}"
        font.fullname = "MNIST_{writer}"
        font.familyname = "MNIST_{writer}"

        font.em = 1000
        font.ascent = {ascent}
        font.descent = {descent}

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
            bbox = g.boundingBox()
            padding = 50
            g.left_side_bearing = padding
            g.width = int(bbox[2] - bbox[0] + padding * 2)
        
            
        font.generate("{(OUTPUT_DIR / OUTPUT_FILE_NAME).resolve()}")
        """)

        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(ff_script)
            script_path = f.name

        subprocess.run(
            ["fontforge", "-script", script_path],
            check=True
        )

        # print(f"Built {folder.name}")

    #### MAKE EXAMPLE IMAGE WITH ALL CHARS USING THE FONT AND PIL
    row1 = "abcdefghijklmnopqrstuvwxyz"
    row2 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    row3 = f"0123456789"
    row4 = f"writer{writer}"
    rows = [row1, row2, row3, row4]
    example_image = Image.new('L', (1500, 300), 255)
    font = ImageFont.truetype(f"./all_writers/{writer}/{OUTPUT_FILE_NAME}", 80)
    draw = ImageDraw.Draw(example_image)
    draw.text((0, 0), row1, font=font, fill=0)
    draw.text((0, 100), row2, font=font, fill=0)
    draw.text((0, 200), row3, font=font, fill=0)
    # draw.text((0, 300), row4, font=font, fill=0)
    example_image.save(f"./all_writers/{writer}/MNIST_{writer}_example.png")



if __name__ == "__main__":
    df = pd.read_csv("../sorted_by_jean_big.csv")
    #sort by write
    count = 0
    # sort by write
    df = df.sort_values(by="write")
    unique_writers = df["write"].unique()
    unique_writers.sort()
    total_count = len(unique_writers)
    for writer in unique_writers:
        count += 1
        print(f"processing writer {writer}, # {count} / {total_count}")
        # get all rows for the writer
        writer_df = df[df["write"] == writer]
        # deduplicate by char
        writer_df = writer_df.drop_duplicates(subset=["char"])

        chars = []
        for index, row in writer_df.iterrows():
            obj = { "char": str(row["char"]), "file": row["file"], "img": Image.open(row["file"]) }
            if obj["img"].mode != 'L':
                obj["img"] = obj["img"].convert('L')
            else:
                obj["img"] = obj["img"]
            chars.append(obj)
    
        chars_to_font(chars, str(int(writer)))