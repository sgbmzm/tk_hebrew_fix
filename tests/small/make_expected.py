"""תמונת ייחוס: איך השורות אמורות להיראות (Pillow עם raqm/FriBidi, כיוון אוטומטי לפי האות החזקה הראשונה)."""
import sys
from PIL import Image, ImageDraw, ImageFont, features
from cases import CASES
assert features.check("raqm")
font = ImageFont.truetype(sys.argv[1], 17, layout_engine=ImageFont.Layout.RAQM)
W, LH = 460, 26
img = Image.new("RGB", (W, LH * len(CASES) + 40), "white")
d = ImageDraw.Draw(img)
d.text((10, 8), "EXPECTED (FriBidi/raqm)", font=ImageFont.truetype(sys.argv[1], 14), fill="blue")
for i, s in enumerate(CASES):
    w = d.textlength(s, font=font)
    d.text((W - 10 - w, 36 + i * LH), s, font=font, fill="black")
img.save(sys.argv[2])
