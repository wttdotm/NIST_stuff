# go through all the wrtiers in all_writers
# for each folder, check their chars folder and count the number of files in it
# print the number of files in each folder

import os
import pathlib

BASE_DIR = pathlib.Path("./all_writers")

full_font = []
incomplete_font = 0
for folder in BASE_DIR.iterdir():
    if folder.is_dir():
        chars_folder = folder / "chars"
        if chars_folder.exists():
            # print(f"{folder.name}: {len(list(chars_folder.glob('*.svg')))}")
            if len(list(chars_folder.glob('*.svg'))) == 62:
                full_font.append(folder.name)
            else:
                incomplete_font += 1
        else:
            print(f"{folder.name}: no chars folder")

print(f"Full fonts: {full_font}")
print(f"Incomplete fonts: {incomplete_font}")


