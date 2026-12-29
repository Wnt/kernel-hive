import sys
from PIL import Image

Image.open(sys.argv[1]).convert("RGB").resize((1600, 1200), Image.LANCZOS).save(sys.argv[2], compression="tiff_lzw")
