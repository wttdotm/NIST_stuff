import pandas as pd

# Load the CSV file
df = pd.read_csv("test_embed.csv")

# Filter rows where write == 1689
filtered_df = df[df["write"] == 1689]

# Remove columns that start with "v"
cols_to_keep = [col for col in filtered_df.columns if not str(col).startswith("v")]
filtered_df_no_v = filtered_df[cols_to_keep]

def ascii_hex_to_char(hex_str):
    """
    Convert an ASCII hex string (e.g., "41" or "0x41") to its character.
    """
    # Remove the optional 0x or 0X prefix if present
    if pd.isnull(hex_str):
        return None
    if isinstance(hex_str, float):  # Defensive for nan floats, treat them as missing
        return None
    s = str(hex_str)
    if s.lower().startswith("0x"):
        s = s[2:]
    try:
        return chr(int(s, 16))
    except (ValueError, TypeError):
        return None


# Add a new column "char_parsed" with the converted character from the "char" column
filtered_df_no_v["char_parsed"] = filtered_df_no_v["char"].apply(ascii_hex_to_char)

sorted_df = filtered_df_no_v.sort_values(by="char_parsed")

# Print the resulting DataFrame
print(sorted_df)

sorted_df.to_csv("person_1689_embeddings.csv", index=False)