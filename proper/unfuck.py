import os
from PIL import Image
import re
files = """hsf_0_00000.png f0000_14/c0000_14/c0000_14_00059.png
hsf_0_00001.png f0000_14/u0000_14/u0000_14_00014.png
hsf_0_00002.png f0001_41/c0001_41/c0001_41_00063.png
hsf_0_00003.png f0001_41/u0001_41/u0001_41_00011.png
hsf_0_00004.png f0002_01/c0002_01/c0002_01_00056.png
hsf_0_00005.png f0002_01/u0002_01/u0002_01_00017.png
hsf_0_00006.png f0003_42/c0003_42/c0003_42_00062.png
hsf_0_00007.png f0003_42/u0003_42/u0003_42_00013.png
hsf_0_00008.png f0004_09/c0004_09/c0004_09_00044.png
hsf_0_00009.png f0004_09/u0004_09/u0004_09_00008.png
hsf_0_00010.png f0005_26/u0005_26/u0005_26_00015.png
hsf_0_00011.png f0006_12/c0006_12/c0006_12_00051.png
hsf_0_00012.png f0006_12/c0006_12/c0006_12_00077.png
hsf_0_00013.png f0006_12/c0006_12/c0006_12_000135.png
hsf_0_00014.png f0006_12/u0006_12/u0006_12_00005.png
hsf_0_00015.png f0007_14/c0007_14/c0007_14_00062.png
hsf_0_00016.png f0008_45/c0008_45/c0008_45_00062.png
hsf_0_00017.png f0008_45/u0008_45/u0008_45_00013.png
hsf_0_00018.png f0009_06/c0009_06/c0009_06_00052.png
hsf_0_00019.png f0009_06/u0009_06/u0009_06_00024.png
hsf_0_00020.png f0010_18/c0010_18/c0010_18_00068.png
hsf_0_00021.png f0010_18/u0010_18/u0010_18_00005.png
hsf_0_00022.png f0011_13/c0011_13/c0011_13_00068.png
hsf_0_00023.png f0011_13/u0011_13/u0011_13_00021.png
hsf_0_00024.png f0012_39/c0012_39/c0012_39_00040.png
hsf_0_00025.png f0013_38/c0013_38/c0013_38_00071.png"""

# files="""hsf_0_00000.png f0000_14/c0000_14/c0000_14_00059.png
# hsf_0_00001.png f0000_14/u0000_14/u0000_14_00014.png
# hsf_0_00002.png f0001_41/c0001_41/c0001_41_00063.png
# hsf_0_00003.png f0001_41/u0001_41/u0001_41_00011.png
# hsf_0_00004.png f0002_01/c0002_01/c0002_01_00056.png
# hsf_0_00005.png f0002_01/u0002_01/u0002_01_00017.png
# hsf_0_00006.png f0003_42/c0003_42/c0003_42_00062.png
# hsf_0_00007.png f0003_42/u0003_42/u0003_42_00013.png
# hsf_0_00008.png f0004_09/c0004_09/c0004_09_00044.png
# hsf_0_00009.png f0004_09/u0004_09/u0004_09_00008.png
# hsf_0_00010.png f0005_26/u0005_26/u0005_26_00015.png
# hsf_0_00011.png f0006_12/c0006_12/c0006_12_00051.png
# hsf_0_00012.png f0006_12/c0006_12/c0006_12_00077.png
# hsf_0_00013.png f0006_12/c0006_12/c0006_12_000135.png
# hsf_0_00014.png f0006_12/u0006_12/u0006_12_00005.png
# hsf_0_00015.png f0007_14/c0007_14/c0007_14_00062.png
# hsf_0_00016.png f0008_45/c0008_45/c0008_45_00062.png
# hsf_0_00017.png f0008_45/u0008_45/u0008_45_00013.png
# hsf_0_00018.png f0009_06/c0009_06/c0009_06_00052.png
# hsf_0_00019.png f0009_06/u0009_06/u0009_06_00024.png
# hsf_0_00020.png f0010_18/c0010_18/c0010_18_00068.png
# hsf_0_00021.png f0010_18/u0010_18/u0010_18_00005.png
# hsf_0_00022.png f0011_13/c0011_13/c0011_13_00068.png
# hsf_0_00023.png f0011_13/u0011_13/u0011_13_00021.png"""

files = files.split("\n")
files = [file.split(" ") for file in files]
print(files)

matches  = []

for file in files:
    source = file[0]
    match = file[1]
    # sometimes the match has one too many 0s in the last part, so we need to:
  
    print(len(match))
    if len(match) == 37:
        #regex to remove the first "0" after the last "_"
        match = re.sub(r"_(0)(\d+)(\.\w+)$", r"_\2\3", match)
        print(len(match), match)
    source_path = os.path.join("../by_class/4a/hsf_0/", source)
    match_path = os.path.join("../by_write/hsf_0/", match)
    print(f"{source_path} {match_path}")
    source_img = Image.open(source_path)
    match_img = Image.open(match_path)
    matches.append({
        "source": source,
        "match": match,
        "source_path": source_path,
        "match_path": match_path,
        "source_img": source_img,
        "match_img": match_img,
    })


# build a stacked comparison image
w = matches[0]["source_img"].width
h = matches[0]["source_img"].height

img = Image.new("RGB", (w * 2, h * len(matches)), (255, 255, 255))

for i, m in enumerate(matches):
    y = i * h
    img.paste(m["source_img"], (0, y))
    img.paste(m["match_img"], (w, y))

img.show()