import pandas as pd

# Load the CSV files
write_csv = "WRITE_umap_sorted_images_4_resnet18_linear_ALL.csv"
class_csv = "CLASS_umap_sorted_images_4_resnet18_linear_ALL.csv"

df_write = pd.read_csv(write_csv)
df_class = pd.read_csv(class_csv)

# Check for presence of 'image_hash' column
num_overlapping = 0
if "image_hash" in df_write.columns and "image_hash" in df_class.columns:
    write_hashes = set(df_write["image_hash"])
    class_hashes = set(df_class["image_hash"])
    common_hashes = write_hashes.intersection(class_hashes)
    num_overlapping = len(common_hashes)

print(f"{num_overlapping} images with overlapping image_hash")

print("WRITE CSV:")

# for class
{ "hsf" : None, "char" : None, "num" : None }

# for write 
{ "hsf" : None, "char" : None, "writer" : None, "field" : None, "num" : None }
print(df_write.head())
print(df_class.head())



# take df class
# rename file to file_class
df_class = df_class.rename(columns={"file": "file_class"})
# take the file_class column string
# split the string by /
# only print the last 3 elements
print(df_class["file_class"].str.split("/").str[-3:])

# Efficient, vectorized version using pandas' .str.extract
df_class[["char", "hsf", "num"]] = df_class["file_class"].str.extract(r"([^/]+)/([^/]+)/([^/]+)$")



# take df_write
# rename file to file_write
df_write = df_write.rename(columns={"file": "file_write"})
# take the file_write column string
# split the string by /
# only print the last 3 elements



# Efficient vectorized extraction using pandas
def extract_info(filename):
    # filename is like .../<writer>_<char>_<num>.png
    basename = filename.split("/")[-1].replace(".png", "")
    parts = basename.split("_")
    writer_full = parts[0]
    field = writer_full[0]
    writer = writer_full[1:]
    char = parts[1]
    num = parts[2]
    return pd.Series([writer, field, char, num])

df_write[["writer", "field", "char", "num"]] = df_write["file_write"].apply(extract_info)
# Optionally print a small sample
# print(df_write[["writer", "field", "char", "num"]].head())



# Explicitly construct df_compare by iterating, not using merge

# First, index df_class by image_hash for fast lookup
class_hash_to_row = {row['image_hash']: row for idx, row in df_class.iterrows()}

# Prepare list to collect rows for df_compare
compare_rows = []

for idx, write_row in df_write.iterrows():
    image_hash_write = write_row['image_hash']
    # Look for row in df_class with the same image_hash
    class_row = class_hash_to_row.get(image_hash_write, None)
    if class_row is not None:
        print(f"Found row in df_class with image_hash {image_hash_write}")
        # Build combined row
        compare_row = {
            'file_class': class_row['file_class'],
            'file_write': write_row['file_write'],
            'topmost_class': class_row['topmost'],
            'bottommost_class': class_row['bottommost'],
            'leftmost_class': class_row['leftmost'],
            'rightmost_class': class_row['rightmost'],
            'height_class': class_row['height'],
            'width_class': class_row['width'],
            'topmost_write': write_row['topmost'],
            'bottommost_write': write_row['bottommost'],
            'leftmost_write': write_row['leftmost'],
            'rightmost_write': write_row['rightmost'],
            'height_write': write_row['height'],
            'width_write': write_row['width'],
            'image_hash_class': class_row['image_hash'],
            'image_hash_write': write_row['image_hash'],
            'hsf_class': class_row['hsf'],
            'char_class': class_row['char'],
            'num_class': class_row['num'],
            'hsf_write': write_row['hsf'],
            'char_write': write_row['char'],
            'writer_write': write_row['writer'],
            'num_write': write_row['num'],
        }
        compare_rows.append(compare_row)
    # if not found, skip

# Create dataframe with required columns, in order
df_compare = pd.DataFrame(compare_rows, columns=[
    'file_class',
    'file_write',
    'topmost_class',
    'bottommost_class',
    'leftmost_class',
    'rightmost_class',
    'height_class',
    'width_class',
    'topmost_write',
    'bottommost_write',
    'leftmost_write',
    'rightmost_write',
    'height_write',
    'width_write',
    'image_hash_class',
    'image_hash_write',
    'hsf_class',
    'char_class',
    'num_class',
    'hsf_write',
    'char_write',
    'writer_write',
    'num_write'
])


# print the head of df_compare
print(df_compare.head())

