import pandas as pd

# Load the test_embed.csv file into a dataframe
df = pd.read_csv("test_embed.csv")

# Remove all columns that start with "v"
cols_to_remove = [col for col in df.columns if col.startswith("v")]
df_clean = df.drop(columns=cols_to_remove)

# Save the cleaned dataframe to clean_test_embed.csv
df_clean.to_csv("clean_test_embed.csv", index=False)