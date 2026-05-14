from PIL import Image, ImageDraw, ImageFont
import json

import pandas as pd
import random
# get the top and bottom 100 chars by proximity to 1689
df = pd.read_csv("sorted_by_jean_big.csv", dtype={"char": str})
df = df.sort_values(by="proximity_to_1689", ascending=False)
top_100 = df.head(100)
bottom_100 = df.tail(100)
df = df.drop_duplicates(subset=["char"])
print(top_100)
print(bottom_100)


def points_to_char_canvas(points, char_size=24, on_char="5", off_char="5"):
    """
    points: 2D list or numpy array of shape (H, W) containing 0/1 or False/True
    char_size: pixel size of each cell
    on_char: character drawn for a '1'
    off_char: character drawn for a '0'
    """

    H = len(points)
    W = len(points[0])

    canvas_w = W * char_size
    canvas_h = H * char_size

    img = Image.new("RGB", (canvas_w, canvas_h), (255,0, 255))  # white background
    draw = ImageDraw.Draw(img)

    # You can swap this for your own font path if you want
    font = ImageFont.load_default()

    # get a random set of 30 chars from the top and bottom 100, each sorted by proximity to 1689
    top_30 = top_100.sort_values(by="proximity_to_1689", ascending=False).sample(30)
    bottom_30 = bottom_100.sort_values(by="proximity_to_1689", ascending=True).sample(30)

    chars = top_30["char"].tolist() + bottom_30["char"].tolist()
    random.shuffle(chars)

    def select_char(on=False):
        if on:
            char_image = Image.open(top_30.iloc[random.randint(0, 5)]["file"]).resize((char_size, char_size))
            return char_image
        else:
            char_image = Image.open(bottom_30.iloc[random.randint(0, 29)]["file"]).resize((char_size, char_size))
            return char_image

    for y in range(H):
        for x in range(W):
            val = points[y][x]
            ch = on_char if val else off_char

            cx = x * char_size
            cy = y * char_size

            # center the text in the cell
            bbox = draw.textbbox((0, 0), ch, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]

            tx = cx + (char_size - tw) // 2
            ty = cy + (char_size - th) // 2

            #isntead of drawing the text, use the 
            char_image = select_char(val)
            img.paste(char_image, (tx, ty))

    return img

bad_apple_frames = open("/Users/morriskolman/rand_git/bad_apple_utils/arrays/bad_apple_24px.json")
bad_apple_frames = json.load(bad_apple_frames)

count = 3600
for frame in bad_apple_frames:
    if count > 3601:
        break
    count += 1
    # print(frame)
    img = points_to_char_canvas(frame)
    img.show()
    # img.save(f"../../bad_apple_utils/frames/{index}.png")
    # print(f"Saved frame {index}")