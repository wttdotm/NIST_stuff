import os

def count_pngs_single(base_dir, ignore_term="train"):
    count = 0
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.lower().endswith('.png'):
                full_path = os.path.join(root, file)
                if ignore_term not in full_path:
                    count += 1
    return count

if __name__ == "__main__":
    dir_class = "./by_class"
    dir_write = "./by_write"
    count_class = count_pngs_single(dir_class)
    count_write = count_pngs_single(dir_write)
    print(f"Number of .png files in '{dir_class}' (excluding any path containing 'test'): {count_class}")
    print(f"Number of .png files in '{dir_write}' (excluding any path containing 'test'): {count_write}")

    if count_class > count_write:
        print(f"{dir_class} has more .png files than {dir_write} ({count_class} vs {count_write})")
    elif count_class < count_write:
        print(f"{dir_write} has more .png files than {dir_class} ({count_write} vs {count_class})")
    else:
        print(f"Both directories have the same number of .png files: {count_class}")

