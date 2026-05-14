# import necessary libraries
import pandas as pd
# from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
import os

# Load the sorted_by_jean.csv file into a dataframe
df = pd.read_csv("sorted_by_jean_big.csv")

files_to_frames = []

# For each char, get the top 100 and bottom 100 file names
for char, group in df.groupby("char"):
    sorted_group = group.sort_values("proximity_to_1689", ascending=False)
    # Get top 100 (closest to anchor)
    top_files = sorted_group.head(100)["file"].tolist()
    # Get bottom 100 (furthest from anchor)
    bottom_files = sorted_group.tail(100)["file"].tolist()
    files_to_frames.extend(top_files + bottom_files)

# Remove possible duplicates (in case of ties at 100th position etc) while preserving order
seen = set()
unique_files_to_frames = []
for f in files_to_frames:
    if f not in seen:
        seen.add(f)
        unique_files_to_frames.append(f)

# Optionally, print out the list for debugging
#print(unique_files_to_frames[:10])

# Check all image files exist
missing = [f for f in unique_files_to_frames if not os.path.exists(f)]
if missing:
    print("Warning: some files are missing:", missing)

# Create a grid video: for each character (char), make a "cell" that cycles through its 200 images (top 100+bottom 100 as already selected), and lay out 60 such cells in a 6x10 grid

import numpy as np
from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
from moviepy.video.compositing.CompositeVideoClip import clips_array
from moviepy.video.VideoClip import ImageClip

GRID_W, GRID_H = 6, 10  # 60 chars max on one grid
GROUP_SIZE = 200        # each cell cycles through 200 images

# Make a dictionary: char -> [list of GROUP_SIZE files]
char_to_files = {}
for char, group in df.groupby("char"):
    sorted_group = group.sort_values("proximity_to_1689", ascending=False)
    top_files = sorted_group.head(100)["file"].tolist()
    bottom_files = sorted_group.tail(100)["file"].tolist()
    files = top_files + bottom_files
    # Unique only for this char (if you want to be careful)
    seen = set()
    uniq = []
    for f in files:
        if f not in seen:
            seen.add(f)
            uniq.append(f)
    char_to_files[char] = uniq[:GROUP_SIZE]  # exactly 200, cropped if needed

# Get a fixed char ordering, e.g. sorted by value
available_chars = sorted(char_to_files.keys())
total_cells = GRID_W * GRID_H
# If less than 60, pad with empty; if more, take first 60
cell_chars = available_chars[:total_cells]
if len(cell_chars) < total_cells:
    # pad with dummy chars
    cell_chars += [None] * (total_cells - len(cell_chars))

# For each cell/char, make a cycling clip or blank if None
cell_clips = []
IMAGE_DURATION = 0.1  # seconds per image (10 fps)

for char in cell_chars:
    if char is None or char not in char_to_files:
        # Make a blank clip for this grid cell with correct duration
        blank_duration = GROUP_SIZE * IMAGE_DURATION
        # To get size, use first image in unique_files_to_frames
        if unique_files_to_frames:
            from PIL import Image
            w, h = Image.open(unique_files_to_frames[0]).size
        else:
            w, h = 128, 128
        arr = np.ones((h, w, 3), dtype=np.uint8) * 255
        from moviepy.video.VideoClip import ImageClip
        blank = ImageClip(arr, duration=blank_duration)
        cell_clips.append(blank)
    else:
        # Cycling animation for these 200 images
        imgs = [f for f in char_to_files[char] if os.path.exists(f)]
        if not imgs:
            # If all missing, fallback to blank
            from PIL import Image
            if unique_files_to_frames:
                w, h = Image.open(unique_files_to_frames[0]).size
            else:
                w, h = 128, 128
            arr = np.ones((h, w, 3), dtype=np.uint8) * 255
            from moviepy.video.VideoClip import ImageClip
            blank = ImageClip(arr, duration=GROUP_SIZE * IMAGE_DURATION)
            cell_clips.append(blank)
        else:
            # If fewer than GROUP_SIZE, cycle repeatedly
            repeat = (GROUP_SIZE + len(imgs) - 1) // len(imgs)
            imgs_used = (imgs * repeat)[:GROUP_SIZE]
            c = ImageSequenceClip(imgs_used, fps=1/IMAGE_DURATION)
            cell_clips.append(c)

# Arrange as 2d list (10 rows of 6)
grid_cells = []
for i in range(GRID_H):
    grid_cells.append(cell_clips[i*GRID_W:(i+1)*GRID_W])

final_clip = clips_array(grid_cells)
final_clip.write_videofile("sorted_by_jean_big_grid.mp4", fps=int(1/IMAGE_DURATION), codec="libx264", audio=False)




# # Make a moviepy clip from the image sequence (set fps as appropriate)
# if len(unique_files_to_frames) > 0:
#     clip = ImageSequenceClip(unique_files_to_frames, fps=25)  # adjust fps as desired
#     clip.write_videofile("sorted_by_jean_big.mp4", codec="libx264", audio=False)
# else:
#     print("No frames found; video not generated.")

# # Print the dataframe for diagnostics
# print(df)