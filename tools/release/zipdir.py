"""zipdir.py BASE FOLDER OUT.zip — zip BASE/FOLDER with entries "FOLDER/..." ("/" separators)."""
import os
import sys
import zipfile

base, folder, out = sys.argv[1:4]
root = os.path.join(base, folder)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for dirpath, _, files in sorted(os.walk(root)):
        for name in sorted(files):
            full = os.path.join(dirpath, name)
            z.write(full, os.path.relpath(full, base).replace(os.sep, "/"))
print("wrote", out)
