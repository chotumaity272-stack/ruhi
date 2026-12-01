"""Convert your real photos into the exact WebP files index.html expects.

Usage (from the ruhi/ folder):
    pip install pillow
    python tools/make_webp.py my-photos/

Put your originals in a folder named exactly like the targets, e.g.
    my-photos/g-bridal.jpg, my-photos/hero.jpg, my-photos/skincare.png ...
'hero.*' is used to make BOTH hero-640.webp and hero-1200.webp.
Each photo is center-cropped to the size the page layout uses, then saved as WebP.
"""
import sys, pathlib
from PIL import Image, ImageOps

SIZES = {  # name: (width, height) - matches width/height attributes in index.html
 "hero-640":(640,800),"hero-1200":(1200,800),
 "hair-styling":(480,600),"shampoo":(480,600),"braids":(480,600),"bridal":(480,600),
 "party":(480,600),"skincare":(480,600),"treatments":(480,600),"permanent":(480,600),
 "g-bridal":(600,800),"g-bengali":(600,600),"g-hair":(600,600),
 "g-skin":(600,800),"g-salon":(600,600),"g-makeup":(600,600),"fallback":(600,600)}
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(__file__).parent.parent/"images"
files = {p.stem.lower():p for p in src.iterdir() if p.suffix.lower() in (".jpg",".jpeg",".png",".webp")}
for name,(w,h) in SIZES.items():
    p = files.get("hero" if name.startswith("hero-") else name)
    if not p: print("skipped (no source):", name); continue
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(p)).convert("RGB"), (w,h), Image.LANCZOS)
    im.save(out/f"{name}.webp","WEBP",quality=80,method=6); print("wrote", name)
