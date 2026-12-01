"""Write a contact sheet of the fetched candidates: python3 -I sheet.py SRC_DIR OUT.html [prefix ...]"""
import glob
import os
import sys

src, out, prefixes = sys.argv[1], sys.argv[2], sys.argv[3:]
files = sorted(glob.glob(os.path.join(src, "*.jpg")) + glob.glob(os.path.join(src, "*-logo.*")))
if prefixes:
    files = [f for f in files if os.path.basename(f).startswith(tuple(prefixes))]
cells = "".join(
    f'<figure><img src="file://{f}"><figcaption>{os.path.basename(f)}</figcaption></figure>' for f in files)
open(out, "w").write(f"""<!doctype html><meta charset="utf-8"><style>
body{{margin:0;background:#222;font:12px monospace;color:#ddd;padding:10px}}
main{{display:grid;grid-template-columns:repeat(6,1fr);gap:8px}}
figure{{margin:0}} img{{width:100%;aspect-ratio:16/9;object-fit:contain;background:#555;display:block}}
</style><main>{cells}</main>""")
print(len(files), "images")
