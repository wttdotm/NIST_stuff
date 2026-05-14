import subprocess
import tempfile
import textwrap
import glob
import os
import pathlib

def combine_fonts_as_family(fonts_dict, family_name, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    ff_script = textwrap.dedent(f"""
import fontforge

fonts = {fonts_dict!r}
font_objects = []

for style_name, filepath in fonts.items():
    print(f"Processing {{style_name}}: {{filepath}}")
    
    font = fontforge.open(filepath)
    
    font.familyname = "{family_name}"
    font.fontname = f"{family_name}-{{style_name}}".replace(" ", "")
    font.fullname = f"{family_name} {{style_name}}"
    font.weight = "Regular"
    
    font.appendSFNTName("English (US)", "Family", "{family_name}")
    font.appendSFNTName("English (US)", "SubFamily", style_name)
    font.appendSFNTName("English (US)", "Preferred Family", "{family_name}")
    font.appendSFNTName("English (US)", "Preferred Styles", style_name)
    font.appendSFNTName("English (US)", "UniqueID", f"{family_name}-{{style_name}}")
    font.appendSFNTName("English (US)", "Fullname", f"{family_name} {{style_name}}")
    
    font_objects.append(font)

# Generate as a single TTC file
output_path = "{output_dir}/{family_name}.ttc"
font_objects[0].generateTtc(output_path, font_objects[1:], ttcflags=("merge",), layer=1)

for font in font_objects:
    font.close()

print(f"Done! {{len(fonts)}} fonts combined into {{output_path}}")
    """)
    
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(ff_script)
        script_path = f.name
    
    subprocess.run(["fontforge", "-script", script_path], check=True)


if __name__ == "__main__":
    fonts_dict = {}

    BASE_DIR = pathlib.Path("./all_writers")
    for folder in BASE_DIR.iterdir():
        if folder.is_dir():
            otf_files = list(folder.glob("MNIST_*.otf"))
            num_chars = len(list((folder / "chars").glob("*.svg")))
            if otf_files and num_chars < 62:
                fonts_dict[folder.name] = str(otf_files[0].resolve())
            else:
                print(f"{folder.name}: no MNIST_*.otf or not 62 chars ({num_chars})")
    
    # Sort by writer number
    fonts_dict = dict(sorted(fonts_dict.items(), key=lambda x: int(x[0]) if x[0].isdigit() else x[0]))
    
    print(f"Found {len(fonts_dict)} complete fonts")
    combine_fonts_as_family(fonts_dict, "MNIST_Incomplete", os.path.abspath("./MNIST_combined"))