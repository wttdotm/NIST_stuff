import pandas as pd

# # csv_path = "/Users/morriskolman/rand_git/NIST_stuff/CLASSWRITE_NO_UMAP_SORTED.csv"

# # # Read only columns that do not start with "v"
# # all_columns = pd.read_csv(csv_path, nrows=0).columns
# # print("past all_columns")
# # cols_no_v = [col for col in all_columns if not col.startswith('v')]
# # df = pd.read_csv(csv_path, usecols=cols_no_v)
# # print("past df read")
# # # print("Unique image_hash values:", df['image_hash'].nunique())
# # print("Unique regular_hash values:", df['regular_hash'].nunique())

# # hash_counts = df['regular_hash'].value_counts()
# # one_row = (hash_counts == 1).sum()
# # two_rows = (hash_counts == 2).sum()
# # three_rows = (hash_counts == 3).sum()
# # four_rows = (hash_counts == 4).sum()
# # more_rows = (hash_counts > 4).sum()
# # print(f"regular_hash count frequency:")
# # print(f"  1 row: {one_row}")
# # print(f"  2 rows: {two_rows}")
# # print(f"  3 rows: {three_rows}")
# # print(f"  4 rows: {four_rows}")
# # print(f"  >4 rows: {more_rows}")

# # # remove all the rows with hashes that appear anything other than twice
# # df = df[df['regular_hash'].isin(hash_counts[hash_counts == 2].index)]
# # print(f"removed rows with hashes that appear anything other than twice")
# # print(f"new df shape: {df.shape}")

# # # add an hsf, char, write, and field column to the df

# # def parse_write(filename):
# #     # filename is like "/Users/morriskolman/rand_git/NIST_stuff/by_write/hsf_4/f2100_97/u2100_97/u2100_97_00001.png"
# #     # find hsf by finding the first istance of "hsf_" and then the next instance of "/"
# #     hsf = filename.find("hsf_")
# #     hsf = filename[hsf:hsf+5]

# #     end_part = filename.split("/")[-1][:-4]
# #     parts = end_part.split("_")
# #     field = parts[0][0]
# #     write = int(parts[0][1:])
# #     # char = parts[1]
# #     num = parts[2]
# #     return {"hsf": hsf, "write": write, "field": field, "num": num}

# # # print(parse_write("/Users/morriskolman/rand_git/NIST_stuff/by_write/hsf_4/f2100_97/u2100_97/u2100_97_00001.png"))

# # def parse_class(filename):
# #     # filename is like "/Users/morriskolman/rand_git/NIST_stuff/by_class/72/hsf_4/hsf_4_00001.png"
# #     # find hsf by finding the first istance of "hsf_" and then the next instance of "/"
# #     hsf = filename.find("hsf_")
# #     hsf = filename[hsf:hsf+5]

# #     char = filename.split("/")[-3] #3rd to last element
# #     end_part = filename.split("/")[-1][:-4]
# #     parts = end_part.split("_")
# #     num = parts[-1]
# #     return {"hsf": hsf, "char": char, "num": num}

# # global count
# # count = 0
# # def parse_file(filename):
# #     global count
# #     count += 1
# #     if count % 1000 == 0:
# #         # print(f"parsed {count} files")
# #     return_obj = {"hsf": None, "char": None, "write": None, "num": None, "field": None}
# #     if "by_write" in filename:
# #         return_obj.update(parse_write(filename))
# #     elif "by_class" in filename:
# #         return_obj.update(parse_class(filename))
# #     else:
# #         return None
# #     # print(f"parsed file: {filename} to {return_obj}")
# #     return return_obj

# # print(parse_file("/Users/morriskolman/rand_git/NIST_stuff/by_class/72/hsf_4/hsf_4_00001.png"))
# # print(parse_file("/Users/morriskolman/rand_git/NIST_stuff/by_write/hsf_4/f2100_97/u2100_97/u2100_97_00001.png"))




# # # add hsf, char, write, num, and  field columns to the dataframe
# # # for each row in the dataframe 
# # # parse the file name using parse_file
# # # and do it efficiently using pandas
# # # Use .apply(parse_file) to extract dictionaries, then convert to DataFrame for column assignment
# # parsed_cols = df['file'].apply(parse_file).apply(pd.Series)
# # df[["hsf", "char", "write", "num", "field"]] = parsed_cols[["hsf", "char", "write", "num", "field"]]
# # print(df.head())



# # # save the dataframe to a csv
# # df.to_csv("CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED.csv", index=False)






# ########################################################
# ### FIND SPECIFIC WRITERS AND CHARS ####################
# ########################################################

# # # import CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED.csv
# # df = pd.read_csv("CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED.csv")
# # print(df.head())


# # writer_rows = df[df['write'].notna() & df['write'].notna()]
# # print(f"writer rows: {writer_rows.shape}")

# # print("Unique regular_hash values:", df['regular_hash'].nunique())

# # hash_counts = df['regular_hash'].value_counts()
# # one_row = (hash_counts == 1).sum()
# # two_rows = (hash_counts == 2).sum()
# # three_rows = (hash_counts == 3).sum()
# # four_rows = (hash_counts == 4).sum()
# # more_rows = (hash_counts > 4).sum()
# # print(f"regular_hash count frequency:")
# # print(f"  1 row: {one_row}")
# # print(f"  2 rows: {two_rows}")
# # print(f"  3 rows: {three_rows}")
# # print(f"  4 rows: {four_rows}")
# # print(f"  >4 rows: {more_rows}")

# # # More efficient implementation using DataFrame merging and boolean indexing

# # # Find all hashes that appear exactly twice
# # dupe_hashes = hash_counts[hash_counts == 2].index

# # # Subset DataFrame to only the relevant rows
# # dupe_rows_df = df[df['regular_hash'].isin(dupe_hashes)]

# # # Identify rows with "by_class" and "by_write" in file
# # by_class_mask = dupe_rows_df['file'].str.contains('by_class')
# # by_write_mask = dupe_rows_df['file'].str.contains('by_write')

# # # Create two DataFrames: one for by_class, one for by_write
# # df_by_class = dupe_rows_df[by_class_mask][['regular_hash', 'write', 'field', 'file']].rename(
# #     columns={'write': 'write_by_class', 'field': 'field_by_class', 'file': 'file_class'}
# # )
# # df_by_write = dupe_rows_df[by_write_mask][['regular_hash', 'write', 'field', 'file']].rename(
# #     columns={'write': 'write_by_write', 'field': 'field_by_write', 'file': 'file_write'}
# # )

# # # Merge by regular_hash to pair up class/write rows (only where both exist for a hash)
# # merged = pd.merge(df_by_class, df_by_write, on='regular_hash', how='inner')

# # # Now set the 'write' and 'field' of the by_class rows to the ones from by_write
# # for _, row in merged.iterrows():
# #     idx_class = df[df['file'] == row['file_class']].index
# #     if len(idx_class) == 1:
# #         df.loc[idx_class, 'write'] = row['write_by_write']
# #         df.loc[idx_class, 'field'] = row['field_by_write']

# # print(df.head())

# # df.to_csv("CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED_MERGED.csv", index=False)




# # import pandas as pd

# df = pd.read_csv("CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED.csv")

# # (optional) if you only care about hashes that appear twice
# hash_counts = df['regular_hash'].value_counts()
# dupe_hashes = hash_counts.index[hash_counts == 2]

# # Work only on relevant rows
# dupe = df.loc[df['regular_hash'].isin(dupe_hashes), ['regular_hash', 'file', 'write', 'field']].copy()

# # Identify the two sides
# is_class = dupe['file'].str.contains('by_class', na=False)
# is_write = dupe['file'].str.contains('by_write', na=False)

# # Build a mapping: regular_hash -> (write, field) taken from the by_write row
# write_side = (
#     dupe.loc[is_write, ['regular_hash', 'write', 'field']]
#         .rename(columns={'write': 'write_from_write', 'field': 'field_from_write'})
# )

# # Join that mapping back onto the original df by regular_hash
# df2 = df.merge(write_side, on='regular_hash', how='left')

# # Update only the by_class rows (and only when a by_write partner exists)
# class_mask = df2['file'].str.contains('by_class', na=False) & df2['write_from_write'].notna()
# df2.loc[class_mask, 'write'] = df2.loc[class_mask, 'write_from_write']
# df2.loc[class_mask, 'field'] = df2.loc[class_mask, 'field_from_write']

# # Clean up helper cols
# df2 = df2.drop(columns=['write_from_write', 'field_from_write'])
# print(df2.head())

# print(df2.head(10).to_string(index=False))


# df1: huge, wide (500+ vector cols)
df1 = pd.read_csv("CLASSWRITE_NO_UMAP_SORTED.csv")
df1 = df1[~df1['file'].str.contains('by_write', na=False)]
print("past removal of by_write rows")

# df2: narrow lookup table
df2 = pd.read_csv(
    "CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED_MERGED_NO_WRITE.csv",
    usecols=['regular_hash', 'write', 'num', 'field', 'char', 'hsf']
).set_index('regular_hash')

print("past reading of df2")
# Align by index and overwrite / fill columns
df1 = df1.set_index('regular_hash')

print("past setting index of df1")
for col in ['write', 'num', 'field', 'char', 'hsf']:
    df1[col] = df2[col]
print("past overwriting of df1 with df2")
df1 = df1.reset_index()

print("past resetting index of df1")
df1.to_csv("CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED_MERGED_NO_WRITE_WITH_VECS.csv", index=False)



# df2.to_csv("CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED_MERGED.csv", index=False)

# df2 = df2[~df2['file'].str.contains('by_write', na=False)]
# print(df2.head())

# # print(df2.head(10).to_string(index=False))

# df2.to_csv("CLASSWRITE_NO_UMAP_SORTED_DUPES_REMOVED_MERGED_NO_WRITE.csv", index=False)



#



### SCRATCH

# more_than_3_hashes = hash_counts[hash_counts > 3]
# total_rows_more_than_3 = more_than_3_hashes.sum()
# print(f"Rows with hashes that appear >3 times: {total_rows_more_than_3}")
# # Optionally, print details per hash:
# # for hash_val, count in more_than_3_hashes.items():
# #     print(f"  Hash {hash_val} appears in {count} rows")

# # Show all the regular_hashes and file names for rows where the hash exists in 4 rows
# four_hashes = hash_counts[hash_counts == 4].index
# four_hashes_df = df[df['regular_hash'].isin(four_hashes)][['regular_hash', 'file']]
# print("All regular_hashes with 4 rows and their associated files:")
# for reg_hash in four_hashes:
#     files = four_hashes_df[four_hashes_df['regular_hash'] == reg_hash]['file'].tolist()
#     print(f"regular_hash: {reg_hash}")
#     for f in files:
#         print(f"  file: {f}")



# # Subset rows where the regular_hash appears exactly once
# single_row_hashes = hash_counts[hash_counts == 1].index
# single_row_df = df[df['regular_hash'].isin(single_row_hashes)]

# # Now, check the image_hashes within this subset for duplicates
# image_hash_counts_in_singles = single_row_df['image_hash'].value_counts()
# dupe_image_hashes = image_hash_counts_in_singles[image_hash_counts_in_singles > 1]

# print(f"Image hashes appearing more than once among rows with unique regular_hashes: {len(dupe_image_hashes)}")
# if len(dupe_image_hashes) > 0:
#     print("Details of such image_hashes and their counts:")
#     for img_hash, count in dupe_image_hashes.items():
#         print(f"image_hash: {img_hash}, count: {count}")
#         matching_rows = single_row_df[single_row_df['image_hash'] == img_hash]
#         print("  Associated files:")
#         for f in matching_rows['file']:
#             print(f"    {f}")
    



# print("Total rows:", len(df))