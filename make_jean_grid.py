import os
from PIL import Image

# Constants for grid
GRID_WIDTH = 10
GRID_HEIGHT = 18
OUTPUT_PATH = "jean_grid.png"
IMAGES_PATH = "./f1689_07"

# Collect all png filepaths from subdirectories
png_files = []
count = 0
for root, dirs, files in os.walk(IMAGES_PATH):
    for file in files:
        if file.lower().endswith(".png"):
            png_files.append(os.path.join(root, file))
            count += 1
            if count % 100 == 0:
                print(f"Collected {count} images")

png_files.sort()  # sort for reproducibility
print(f"Collected {count} images")
print(f"Sorting {len(png_files)} images")

num_cells = GRID_WIDTH * GRID_HEIGHT

# Use only as many as will fit into the grid, fill extras with blank
if len(png_files) == 0:
    raise ValueError(f"No PNG images found in {IMAGES_PATH}")

# Open all images and make sure they all have the same size
images = [Image.open(p) for p in png_files]
cell_width, cell_height = images[0].size

# Pad with blank images if necessary
if len(images) < num_cells:
    blanks_needed = num_cells - len(images)
    print(f"Padding with {blanks_needed} blank images")
    blank_img = Image.new('RGBA', (cell_width, cell_height), (255,255,255,0))
    images += [blank_img] * blanks_needed
elif len(images) > num_cells:
    images = images[:num_cells]

# Create a new blank image for the grid
grid_img = Image.new('RGBA', (cell_width * GRID_WIDTH, cell_height * GRID_HEIGHT), (255,255,255,0))

for idx, im in enumerate(images):
    x = idx % GRID_WIDTH
    y = idx // GRID_WIDTH
    grid_img.paste(im, (x * cell_width, y * cell_height))

grid_img.save(OUTPUT_PATH)
grid_img.show()
print(f"Saved grid to {OUTPUT_PATH}")