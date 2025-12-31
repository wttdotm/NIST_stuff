import umap
from img2vec_pytorch import Img2Vec
from PIL import Image, ImageOps
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from moviepy import ImageSequenceClip
import cv2
import os
import time
import glob
import imagehash
import hashlib

def hash_image_np(img_np):
    return hashlib.sha256(img_np.tobytes()).hexdigest()

begin_time = time.time()

import argparse

# Set up argument parser for configuration options
parser = argparse.ArgumentParser(description="UMAP and image sorting script for handwritten digits.")

parser.add_argument('--num_components', type=int, default=4, help='Number of UMAP components (eg. dimensionality of the embedding)')
parser.add_argument('--model', type=str, default='resnet18', help='Vision model to use for Img2Vec')
parser.add_argument('--letter', type=str, default='4', help='Digit (or letter) class to process')
parser.add_argument('--comparison', type=str, default='linear', choices=['similarity', 'umap', 'linear'], help='Comparison method for sorting')

args = parser.parse_args()

num_components = args.num_components
model = args.model
letter = args.letter
comparison = args.comparison


# Initialize Img2Vec
# note that in the Img2Vec model I manually set the device to 'mps' if available
# here is the block
        # if cuda:
        #     self.device = torch.device(f"cuda:{gpu}")
        # elif torch.backends.mps.is_available():
        #     self.device = torch.device("mps")
        # else:
        #     self.device = torch.device("cpu")

img2vec = Img2Vec(cuda=False, model=model)
# img2vec = Img2Vec(cuda=False, model="resnet50")

vecs_with_files = []

# BASE_DIR = '/Users/morriskolman/rand_git/NIST_stuff/by_class/'
BASE_DIR = '/Users/morriskolman/rand_git/NIST_stuff/by_write/'
png_files = glob.glob(os.path.join(BASE_DIR, "*/*/*/*.png"))
png_files = [f for f in png_files if "train" not in f]
print(f"found {len(png_files)} png files")

BASE_DIR = '/Users/morriskolman/rand_git/NIST_stuff/by_class/'
more_png_files = glob.glob(os.path.join(BASE_DIR, "*/*/*.png"))
more_png_files = [f for f in more_png_files if "train" not in f]
print(f"found {len(more_png_files)} more png files")
png_files.extend(more_png_files)
print(f"total png files: {len(png_files)}")



# BASE_DIR = '/Users/morriskolman/rand_git/NIST_stuff/by_class/34/hsf_7/'
# png_files = [f for f in os.listdir(BASE_DIR) if f.lower().endswith('.png')]
# png_files.sort()

grid_size = np.floor(np.sqrt(len(png_files)))
grid_x = int(grid_size)
grid_y = int(grid_size)
print(f"grid_x: {grid_x}, grid_y: {grid_y}")
print(f"grid_size: {grid_size}")

count = 0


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

images_np = []
images_pil = []
files_used = []
image_hashes = []   # imagehash
regular_hashes = [] # regular hash

for file in png_files:
    if count >= grid_x * grid_y:
    # if count >= 100:
        break
    if count % 20000 == 0:
        print(f"Processing image {count} of {len(png_files)}")
    full_path = os.path.join(BASE_DIR, file)
    # print("loading", full_path, count)

    img_np = cv2.imread(full_path, cv2.IMREAD_GRAYSCALE)
    if img_np.ndim == 3:
        img_np = img_np.squeeze()

    images_np.append(img_np)                     # cache numpy image

    topmost, bottommost, leftmost, rightmost, height, width = find_extremities(img_np)
    pil_image = Image.fromarray(img_np) 
    image_hash = imagehash.phash(pil_image)
    regular_hash = hash_image_np(img_np)


    image_hashes.append(image_hash)
    regular_hashes.append(regular_hash)
    crop = pil_image.crop(
        (leftmost[0], topmost[1], rightmost[0], bottommost[1])
    )

    images_pil.append(
        ImageOps.pad(crop, (128, 128), color=255)
    )
    # images_pil.append(Image.fromarray(img_np).crop((leftmost[0], topmost[1], rightmost[0], bottommost[1])).resize((128, 128)))   # cache PIL image for Img2Vec
    files_used.append(full_path)
    count += 1


print(f"Loaded {len(images_np)} images")
print("Batching Img2Vec on", len(images_pil), "images...")
start_time = time.time()

# batch img2vec

def batched_img2vec(img2vec, images, batch_size=256):
    all_vecs = []
    batch_count = 0
    for i in range(0, len(images), batch_size):
        print(f"Batching Img2Vec on {batch_count} of {len(images) // batch_size}...")
        batch = images[i:i+batch_size]
        vecs = img2vec.get_vec(batch, tensor=False)
        all_vecs.append(vecs)
        batch_count += 1        
    return np.vstack(all_vecs)

vecs = batched_img2vec(img2vec, images_pil, batch_size=5000)

# control for bad vectors
mask = np.isfinite(vecs).all(axis=1)
vecs = vecs[mask]
images_np = [img for img, m in zip(images_np, mask) if m]
images_pil = [img for img, m in zip(images_pil, mask) if m]
files_used = [f for f, m in zip(files_used, mask) if m]
image_hashes = [h for h, m in zip(image_hashes, mask) if m]
assert len(vecs) == len(images_np) == len(files_used) == len(image_hashes)

print(f"Loaded {len(vecs)} images after filtering bad vectors")


print(f"Time taken: {time.time() - start_time} seconds")

# Compute extremities and assemble tuples
for file, img_np, vec, image_hash, regular_hash in zip(files_used, images_np, vecs, image_hashes, regular_hashes):
    topmost, bottommost, leftmost, rightmost, height, width = find_extremities(img_np)
    vecs_with_files.append((file, vec, topmost, bottommost, leftmost, rightmost, height, width, image_hash, regular_hash))


# dataframe stuff

vecs_np = [np.array(v).flatten() for _, v, _, _, _, _, _, _, _, _ in vecs_with_files]
df = pd.DataFrame(vecs_np)

df.insert(0, 'file', [file for file, _, _, _, _, _, _, _, _, _ in vecs_with_files])
df.insert(1, 'topmost', [topmost for _, _, topmost, _, _, _, _, _, _, _ in vecs_with_files])
df.insert(2, 'bottommost', [bottommost for _, _, _, bottommost, _, _, _, _, _, _ in vecs_with_files])
df.insert(3, 'leftmost', [leftmost for _, _, _, _, leftmost, _, _, _, _, _ in vecs_with_files])
df.insert(4, 'rightmost', [rightmost for _, _, _, _, _, rightmost, _, _, _, _ in vecs_with_files])
df.insert(5, 'height', [height for _, _, _, _, _, _, height, _, _, _ in vecs_with_files])
df.insert(6, 'width', [width for _, _, _, _, _, _, _, width, _, _ in vecs_with_files])
df.insert(7, 'image_hash', [image_hash for _, _, _, _, _, _, _, _, image_hash, _ in vecs_with_files])
df.insert(8, 'regular_hash', [regular_hash for _, _, _, _, _, _, _, _, _, regular_hash in vecs_with_files])

df.to_csv("CLASSWRITE_NO_UMAP_UNSORTED.csv", index=False)

df = df.sort_values(by=['topmost', 'bottommost', 'leftmost', 'rightmost', 'regular_hash']).reset_index(drop=True)
print("After sorting by topmost, bottommost, leftmost:")
print(df.head())

# print("sorting by image_hash")
# df = df.sort_values(by='image_hash').reset_index(drop=True)
# print(df.head())

# print("sorting by regular_hash")
# df = df.sort_values(by='regular_hash').reset_index(drop=True)
# print(df.head())




df.to_csv("CLASSWRITE_NO_UMAP_SORTED.csv", index=False)


# ## UMAP STUFF


# print("starting UMAP reduction")
# start_time = time.time()
# reducer = umap.UMAP(n_components=num_components, random_state=42)
# print(f"Time taken for UMAP reduction: {time.time() - start_time} seconds") 
# X = df.drop(columns=['file', 'topmost', 'bottommost', 'leftmost', 'rightmost', 'height', 'width', 'image_hash', 'regular_hash']).to_numpy()

# reducer.fit(X)
# embedding = reducer.transform(X)
# print(f"Time taken for UMAP embedding: {time.time() - start_time} seconds")

# if embedding.shape[1] == 1:
#     df['umap_1'] = embedding[:, 0]
# else:
#     for i in range(embedding.shape[1]):
#         df[f'umap_{i+1}'] = embedding[:, i]

# # Sort by similarity to the first image's embedding in the UMAP-reduced space.
# # Account for n_components (use the UMAP embedding vectors for similarity).



# # # SIMILARITY SORT
# def similarity_sort(df):
#     start_time = time.time()
#     print("starting similarity calculation")

#     # Get the UMAP embedding vector of the first image in df_sorted
#     umap_columns = [col for col in df.columns if isinstance(col, str) and col.startswith("umap_")]
#     first_umap_vec = df.iloc[0][umap_columns].to_numpy()
#     all_umap_vecs = df[umap_columns].to_numpy()

#     from numpy.linalg import norm

#     def cosine_similarity(a, b):
#         return np.dot(a, b) / (norm(a) * norm(b) + 1e-10)

#     similarities = np.array([cosine_similarity(first_umap_vec, vec) for vec in all_umap_vecs])

#     # Add similarity as a new column
#     df['similarity_to_first_umap'] = similarities

#     # Sort DataFrame by similarity in UMAP space (descending: most similar first)
#     new_df = df.sort_values('similarity_to_first_umap', ascending=False)

#     print(f"Time taken for similarity calculation: {time.time() - start_time} seconds")

#     return new_df



# def umap_sort(df, column_name):
#     new_df = df.sort_values('umap_1', ascending=True)
#     print(df_sorted.head())
#     return new_df

# # if comparison == "similarity":
# #     df_sorted = similarity_sort(df)
# # else:
# #     df_sorted = umap_sort(df, "umap_1")

# df_sorted = df.sort_values('umap_1', ascending=True)
# # # plot images

# # fig, ax_array = plt.subplots(grid_x, grid_y)
# # axes = ax_array.flatten()

# sorted_files = df_sorted['file'].values
# file_to_img = {f: img for f, img in zip(files_used, images_np)}


# #save to csv
# # Ensure columns are strings before using .startswith
# cols_to_keep = []
# for col in df_sorted.columns:
#     try:
#         if not str(col)[0].isdigit():
#         # if str(col).startswith("umap_") or str(col) == "file" or str(col) == "image_hash":
#             cols_to_keep.append(col)
#     except Exception as e:
#         continue  # skip problematic columns
# df_sorted[cols_to_keep].to_csv(f"WRITEANDCLASS_umap_sorted_images_{letter}_{model}_{comparison}_ALL.csv", index=False)

# # for i in range(min(len(sorted_files), len(axes))):
# #     axes[i].imshow(file_to_img[sorted_files[i]], cmap='gray')

# # plt.setp(axes, xticks=[], yticks=[], frame_on=False)
# # plt.tight_layout(h_pad=0.5, w_pad=0.01)
# # plt.show()





# # # video gen
# # image_files = df_sorted['file'].tolist()
# # bottommost_locs = df_sorted['bottommost'].tolist()
# # topmost_locs = df_sorted['topmost'].tolist()

# # frame_size = (128, 128)
# # background_color = (255, 255, 255)
# # output_video = f"umap_sorted_images_{letter}_{model}_{comparison}.mp4"
# # fps = 24

# # dest_x, dest_y = frame_size[0] // 2, int(frame_size[1] * 0.75)

# # frames = []

# # count = 0
# # for img_path, bottommost, topmost in zip(image_files, bottommost_locs, topmost_locs):
# #     count += 1
# #     # print(f"Processing image {count} of {len(image_files)}")
# #     if count >= 10000:
# #         break
# #     img_np = file_to_img[img_path]
# #     img = Image.fromarray(img_np).convert('L')

# #     # Safely parse bottommost and topmost tuples
# #     if isinstance(bottommost, str):
# #         bottommost_tuple = eval(bottommost)
# #     else:
# #         bottommost_tuple = bottommost
# #     if isinstance(topmost, str):
# #         topmost_tuple = eval(topmost)
# #     else:
# #         topmost_tuple = topmost

# #     px_b, py_b = bottommost_tuple
# #     px_t, py_t = topmost_tuple

# #     # Target y-coordinates for bottommost and topmost
# #     dest_bottom_y = dest_y
# #     dest_top_y = int(frame_size[1] * 0.25)

# #     # Desired vertical distance in output frame
# #     target_height = dest_bottom_y - dest_top_y
# #     orig_height = py_b - py_t

# #     if orig_height == 0:
# #         scale = 1.0  # Avoid division by zero; no scaling if degenerate
# #     else:
# #         scale = target_height / orig_height

# #     # Resize image with the computed scale
# #     new_size = (max(1, int(img.width * scale)), max(1, int(img.height * scale)))
# #     img_resized = img.resize(new_size, Image.LANCZOS)

# #     # Scale positions of topmost and bottommost in the resized image
# #     px_b_s = int(px_b * scale)
# #     py_b_s = int(py_b * scale)
# #     px_t_s = int(px_t * scale)
# #     py_t_s = int(py_t * scale)

# #     # Offset so bottommost pixel lands at dest_x, dest_bottom_y
# #     offset_x = dest_x - px_b_s
# #     offset_y = dest_bottom_y - py_b_s

# #     img_rgb = ImageOps.colorize(img_resized, black='black', white='white')
# #     bg = Image.new('RGB', frame_size, background_color)
# #     bg.paste(img_rgb, (offset_x, offset_y))

# #     frames.append(bg)

# # clip = ImageSequenceClip([np.asarray(f) for f in frames], fps=fps)
# # clip.write_videofile(output_video, codec="libx264", audio=False)

# print(f"Time taken for whole thing generation with \n{num_components} components, \n{grid_x}x{grid_y} grid, \nand \n{len(png_files)} images\n -->{time.time() - begin_time} seconds")



