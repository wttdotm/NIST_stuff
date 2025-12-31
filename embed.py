import pandas as pd
import umap
import numpy as np
import time
import matplotlib.pyplot as plt
from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
from PIL import Image, ImageOps
import os
import time

num_components = 1

df = pd.read_csv("CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED_MERGED_NO_WRITE_WITH_VECS.csv")
X = df.drop(columns=['file', 'top_x', 'top_y', 'bottom_x', 'bottom_y', 'left_x', 'left_y', 'right_x', 'right_y', 'height', 'width', 'image_hash', 'regular_hash', 'write', 'num', 'field', 'char', 'hsf']).to_numpy()


dims = [1, 2, 4, 8, 16]
for dim in dims:
    print("starting UMAP reduction")
    start_time = time.time()
    reducer = umap.UMAP(n_components=dim, random_state=42)
    print(f"Time taken for UMAP reduction: {time.time() - start_time} seconds") 
    reducer.fit(X)
    embedding = reducer.transform(X)
    print(f"Time taken for UMAP embedding of dimension {dim}: {time.time() - start_time} seconds")

    if embedding.shape[1] == 1:
        df[f'dim_{dim}_umap_1'] = embedding[:, 0]
    else:
        for i in range(embedding.shape[1]):
            df[f'dim_{dim}_umap_{i+1}'] = embedding[:, i]
    print(f"time taken for adding embedding of dimension {dim} to df: {time.time() - start_time} seconds")

# Sort by similarity to the first image's embedding in the UMAP-reduced space.
# Account for n_components (use the UMAP embedding vectors for similarity).



# # SIMILARITY SORT
def similarity_sort(df):
    start_time = time.time()
    print("starting similarity calculation")

    # Get the UMAP embedding vector of the first image in df_sorted
    umap_columns = [col for col in df.columns if isinstance(col, str) and col.startswith("umap_")]
    first_umap_vec = df.iloc[0][umap_columns].to_numpy()
    all_umap_vecs = df[umap_columns].to_numpy()

    from numpy.linalg import norm

    def cosine_similarity(a, b):
        return np.dot(a, b) / (norm(a) * norm(b) + 1e-10)

    similarities = np.array([cosine_similarity(first_umap_vec, vec) for vec in all_umap_vecs])

    # Add similarity as a new column
    df['similarity_to_first_umap'] = similarities

    # Sort DataFrame by similarity in UMAP space (descending: most similar first)
    new_df = df.sort_values('similarity_to_first_umap', ascending=False)

    print(f"Time taken for similarity calculation: {time.time() - start_time} seconds")

    return new_df



def umap_sort(df, column_name):
    new_df = df.sort_values('umap_1', ascending=True)
    print(df.head())
    return new_df

# if comparison == "similarity":
#     df_sorted = similarity_sort(df)
# else:
#     df_sorted = umap_sort(df, "umap_1")

# df_sorted = df.sort_values('umap_1', ascending=True)
# # plot images

# fig, ax_array = plt.subplots(grid_x, grid_y)
# axes = ax_array.flatten()

# sorted_files = df_sorted['file'].values
# file_to_img = {f: img for f, img in zip(files_used, images_np)}


#save to csv
# Ensure columns are strings before using .startswith
print("pre-saving to csv")
cols_to_keep = []
for col in df.columns:
    try:
        if not str(col)[0].isdigit():
        # if str(col).startswith("umap_") or str(col) == "file" or str(col) == "image_hash":
            cols_to_keep.append(col)
    except Exception as e:
        continue  # skip problematic columns
df[cols_to_keep].to_csv(f"test_embed.csv", index=False)

# for i in range(min(len(sorted_files), len(axes))):
#     axes[i].imshow(file_to_img[sorted_files[i]], cmap='gray')

# plt.setp(axes, xticks=[], yticks=[], frame_on=False)
# plt.tight_layout(h_pad=0.5, w_pad=0.01)
# plt.show()





# # video gen
# image_files = df_sorted['file'].tolist()
# bottommost_locs = df_sorted['bottommost'].tolist()
# topmost_locs = df_sorted['topmost'].tolist()

# frame_size = (128, 128)
# background_color = (255, 255, 255)
# output_video = f"umap_sorted_images_{letter}_{model}_{comparison}.mp4"
# fps = 24

# dest_x, dest_y = frame_size[0] // 2, int(frame_size[1] * 0.75)

# frames = []

# count = 0
# for img_path, bottommost, topmost in zip(image_files, bottommost_locs, topmost_locs):
#     count += 1
#     # print(f"Processing image {count} of {len(image_files)}")
#     if count >= 10000:
#         break
#     img_np = file_to_img[img_path]
#     img = Image.fromarray(img_np).convert('L')

#     # Safely parse bottommost and topmost tuples
#     if isinstance(bottommost, str):
#         bottommost_tuple = eval(bottommost)
#     else:
#         bottommost_tuple = bottommost
#     if isinstance(topmost, str):
#         topmost_tuple = eval(topmost)
#     else:
#         topmost_tuple = topmost

#     px_b, py_b = bottommost_tuple
#     px_t, py_t = topmost_tuple

#     # Target y-coordinates for bottommost and topmost
#     dest_bottom_y = dest_y
#     dest_top_y = int(frame_size[1] * 0.25)

#     # Desired vertical distance in output frame
#     target_height = dest_bottom_y - dest_top_y
#     orig_height = py_b - py_t

#     if orig_height == 0:
#         scale = 1.0  # Avoid division by zero; no scaling if degenerate
#     else:
#         scale = target_height / orig_height

#     # Resize image with the computed scale
#     new_size = (max(1, int(img.width * scale)), max(1, int(img.height * scale)))
#     img_resized = img.resize(new_size, Image.LANCZOS)

#     # Scale positions of topmost and bottommost in the resized image
#     px_b_s = int(px_b * scale)
#     py_b_s = int(py_b * scale)
#     px_t_s = int(px_t * scale)
#     py_t_s = int(py_t * scale)

#     # Offset so bottommost pixel lands at dest_x, dest_bottom_y
#     offset_x = dest_x - px_b_s
#     offset_y = dest_bottom_y - py_b_s

#     img_rgb = ImageOps.colorize(img_resized, black='black', white='white')
#     bg = Image.new('RGB', frame_size, background_color)
#     bg.paste(img_rgb, (offset_x, offset_y))

#     frames.append(bg)

# clip = ImageSequenceClip([np.asarray(f) for f in frames], fps=fps)
# clip.write_videofile(output_video, codec="libx264", audio=False)

print(f"Time taken for whole thing generation with \n{num_components} components, \n{grid_x}x{grid_y} grid, \nand \n{len(png_files)} images\n -->{time.time() - begin_time} seconds")



