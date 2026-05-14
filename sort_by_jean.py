#import the clean_test_embed.csv
import pandas as pd
import numpy as np

# Load the clean_test_embed.csv file into a dataframe
df = pd.read_csv("test_embed.csv")

# Get all embedding columns (assuming they are all columns starting with 'e' or named v0...v15, adjust as needed)
embed_cols = [col for col in df.columns if col.startswith("v")]
# embed_cols = [col for col in df.columns if col.startswith("dim_16_umap_")]
embeds = df[embed_cols].values

# Group by 'char'
def compute_proximity(group):
    # Find the anchor row for writer == 1689
    anchor_row = group[group["write"] == 1689]
    if anchor_row.empty:
        anchor_emb = np.full(group[embed_cols].shape[1], np.nan)  # Fill with NaN if no anchor
    else:
        anchor_emb = anchor_row[embed_cols].iloc[0].values

    # Calculate cosine similarity: sim(x, y) = x·y / (||x|| * ||y||)
    norm_group = np.linalg.norm(group[embed_cols].values, axis=1)
    norm_anchor = np.linalg.norm(anchor_emb)
    dot_products = np.dot(group[embed_cols].values, anchor_emb)
    # Avoid division by zero
    proximity = np.where((norm_group > 0) & (norm_anchor > 0),
                         dot_products / (norm_group * norm_anchor),
                         np.nan)
    group = group.copy()
    group["proximity_to_1689"] = proximity
    print("retunring group")
    return group

df_with_proximity = df.groupby("char", group_keys=False).apply(compute_proximity)

# Sort by char, then proximity_to_1689 (descending, higher cosine means more similar)
df_sorted = df_with_proximity.sort_values(by=["char", "proximity_to_1689"], ascending=[True, False])
# remove all columns that start with "v" or "dim"
df_sorted = df_sorted.drop(columns=[col for col in df_sorted.columns if col.startswith("v") or col.startswith("dim")])


# Save the sorted dataframe to a new csv file called sorted_by_jean.csv
df_sorted.to_csv("sorted_by_jean_big.csv", index=False)