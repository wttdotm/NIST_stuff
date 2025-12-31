import umap
from img2vec_pytorch import Img2Vec
from PIL import Image, ImageOps
import pandas as pd
import numpy as np
import cv2
import os
import time
import glob
import imagehash
import hashlib
import argparse

# ------------------------
# Utilities
# ------------------------

def hash_image_np(img_np):
    return hashlib.sha256(img_np.tobytes()).hexdigest()

def find_extremities(img_np):
    ys, xs = np.where(img_np == 0)

    if len(xs) == 0:
        return None, None, None, None, None, None

    top_idx = np.argmin(ys)
    bottom_idx = np.argmax(ys)
    left_idx = np.argmin(xs)
    right_idx = np.argmax(xs)

    topmost = (int(xs[top_idx]), int(ys[top_idx]))
    bottommost = (int(xs[bottom_idx]), int(ys[bottom_idx]))
    leftmost = (int(xs[left_idx]), int(ys[left_idx]))
    rightmost = (int(xs[right_idx]), int(ys[right_idx]))

    height = bottommost[1] - topmost[1]
    width = rightmost[0] - leftmost[0]

    return topmost, bottommost, leftmost, rightmost, height, width

def batched_img2vec(img2vec, images, batch_size=256):
    all_vecs = []
    total_batches = (len(images) - 1) // batch_size + 1
    for i in range(0, len(images), batch_size):
        print(f"Img2Vec batch {i // batch_size + 1}/{total_batches}")
        batch = images[i:i+batch_size]
        vecs = img2vec.get_vec(batch, tensor=False)
        all_vecs.append(vecs)
    return np.vstack(all_vecs)

# ------------------------
# Args
# ------------------------

parser = argparse.ArgumentParser()
parser.add_argument('--num_components', type=int, default=4)
parser.add_argument('--model', type=str, default='resnet18')
parser.add_argument('--letter', type=str, default='4')
parser.add_argument('--comparison', type=str, default='linear')
args = parser.parse_args()

# ------------------------
# Setup
# ------------------------

begin_time = time.time()
img2vec = Img2Vec(cuda=False, model=args.model)

# ------------------------
# Collect files
# ------------------------

BASE_DIR_1 = '/Users/morriskolman/rand_git/NIST_stuff/by_write/'
BASE_DIR_2 = '/Users/morriskolman/rand_git/NIST_stuff/by_class/'

png_files = glob.glob(os.path.join(BASE_DIR_1, "*/*/*/*.png"))
png_files = [f for f in png_files if "train" not in f]

more_png_files = glob.glob(os.path.join(BASE_DIR_2, "*/*/*.png"))
more_png_files = [f for f in more_png_files if "train" not in f]

png_files.extend(more_png_files)

print(f"Total PNG files found: {len(png_files)}")

grid_size = int(np.floor(np.sqrt(len(png_files))))
limit = grid_size * grid_size
print(f"Using grid {grid_size} × {grid_size} = {limit} images")

# ------------------------
# Load images + metadata (ONE PASS)
# ------------------------

images_pil = []
files_used = []
image_hashes = []
regular_hashes = []

top_x = []
top_y = []
bottom_x = []
bottom_y = []
left_x = []
left_y = []
right_x = []
right_y = []
heights = []
widths = []

for i, path in enumerate(png_files[:limit]):
    # if i >= 100:
    #     break
    if i % 20000 == 0:
        print(f"Loading image {i}/{limit}")

    img_np = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img_np is None:
        continue

    topmost, bottommost, leftmost, rightmost, height, width = find_extremities(img_np)
    if topmost is None:
        continue

    pil = Image.fromarray(img_np)

    crop = pil.crop((
        leftmost[0],
        topmost[1],
        rightmost[0],
        bottommost[1]
    ))

    images_pil.append(ImageOps.pad(crop, (128, 128), color=255))
    files_used.append(path)

    image_hashes.append(imagehash.phash(pil))
    regular_hashes.append(hash_image_np(img_np))

    top_x.append(topmost[0])
    top_y.append(topmost[1])
    bottom_x.append(bottommost[0])
    bottom_y.append(bottommost[1])
    left_x.append(leftmost[0])
    left_y.append(leftmost[1])
    right_x.append(rightmost[0])
    right_y.append(rightmost[1])
    heights.append(height)
    widths.append(width)

print(f"Loaded {len(images_pil)} images")

# ------------------------
# Img2Vec
# ------------------------

start = time.time()
vecs = batched_img2vec(img2vec, images_pil, batch_size=5000)
print(f"Img2Vec time: {time.time() - start:.2f}s")

# ------------------------
# Filter bad vectors
# ------------------------

mask = np.isfinite(vecs).all(axis=1)

vecs = vecs[mask]
files_used = [v for v, m in zip(files_used, mask) if m]
image_hashes = [v for v, m in zip(image_hashes, mask) if m]
regular_hashes = [v for v, m in zip(regular_hashes, mask) if m]

top_x = [v for v, m in zip(top_x, mask) if m]
top_y = [v for v, m in zip(top_y, mask) if m]
bottom_x = [v for v, m in zip(bottom_x, mask) if m]
bottom_y = [v for v, m in zip(bottom_y, mask) if m]
left_x = [v for v, m in zip(left_x, mask) if m]
left_y = [v for v, m in zip(left_y, mask) if m]
right_x = [v for v, m in zip(right_x, mask) if m]
right_y = [v for v, m in zip(right_y, mask) if m]
heights = [v for v, m in zip(heights, mask) if m]
widths = [v for v, m in zip(widths, mask) if m]

print(f"Remaining after filtering: {len(vecs)}")

# ------------------------
# DataFrame (METADATA LEFT, VECTORS RIGHT)
# ------------------------

vector_cols = [f"v{i}" for i in range(vecs.shape[1])]

meta_df = pd.DataFrame({
    "file": files_used,
    "top_x": top_x,
    "top_y": top_y,
    "bottom_x": bottom_x,
    "bottom_y": bottom_y,
    "left_x": left_x,
    "left_y": left_y,
    "right_x": right_x,
    "right_y": right_y,
    "height": heights,
    "width": widths,
    "image_hash": image_hashes,
    "regular_hash": regular_hashes,
})

vec_df = pd.DataFrame(vecs, columns=vector_cols)

df = pd.concat([meta_df, vec_df], axis=1)

# ------------------------
# Save unsorted
# ------------------------

df.to_csv("CLASSWRITE_NO_UMAP_UNSORTED.csv", index=False)

# ------------------------
# Sort (numeric, stable)
# ------------------------

df = df.sort_values(
    by=["top_x", "top_y", "bottom_x", "bottom_y", "left_x", "left_y", "right_x", "right_y", "regular_hash"],
    kind="mergesort"
).reset_index(drop=True)

df.to_csv("CLASSWRITE_NO_UMAP_SORTED.csv", index=False)

print(f"Total runtime: {time.time() - begin_time:.2f}s")
print(df.head())
